"""数据层：SQLite + 多租户隔离。

真实项目这一层通常是 MySQL / PostgreSQL，这里用标准库 sqlite3 是为了让整个项目
零额外依赖就能跑起来。表结构、索引、事务写法都刻意做成真实的样子，迁移成本很小。

这一层只负责三件事：
    1. 读写数据；
    2. 保证每一条件查询都带上 tenant_id（多租户隔离的根）；
    3. 把"必须和写入在同一个事务里"的业务校验（比如退款不能超额）也放在这里。

注意：不要把业务校验全挪到工具层。校验和写入一旦分在两个事务里，
并发下就会出现两个请求都通过校验、然后一起写入的"超额退款"。
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from app.context import new_id
from app.errors import ToolError

# 模块级保存数据库路径。configure() 在服务启动时调用一次。
# 这里用模块级状态而不是传参，是为了让工具函数保持 "fn(ctx, args)" 的干净签名；
# 真实项目更推荐用连接池 + 依赖注入，思路是一样的。
_db_path: Path | None = None


def configure(db_path: Path) -> None:
    """指定数据库文件位置并建好目录。可重复调用（测试里会指向临时文件）。"""
    global _db_path
    _db_path = Path(db_path)
    _db_path.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    """每次操作开一个新连接，用完就关。

    SQLite 开连接非常便宜，这样写可以完全避开多线程共享连接的问题
    （FastAPI 的同步依赖会在线程池里执行）。
    """
    if _db_path is None:
        raise RuntimeError("数据层未初始化，请先在启动时调用 store.configure()。")

    conn = sqlite3.connect(_db_path, timeout=5.0)
    # row_factory 让查询结果可以按列名取值：row["status"]，比 row[3] 可读得多。
    conn.row_factory = sqlite3.Row
    # SQLite 默认不强制外键，必须每个连接单独打开。
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        # 任何异常都回滚，避免"写了一半"的脏数据。
        conn.rollback()
        raise
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 建表
# ---------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_no      TEXT PRIMARY KEY,
    tenant_id     TEXT NOT NULL,
    user_id       TEXT NOT NULL,
    status        TEXT NOT NULL,          -- paid / shipped / delivered / closed
    amount_cents  INTEGER NOT NULL,       -- 金额一律用"分"存，不用浮点
    goods         TEXT NOT NULL,
    carrier       TEXT,                   -- 未发货时为空
    tracking_no   TEXT,
    created_at    TEXT NOT NULL
);

-- 复合索引：所有查询都是"某租户下某用户"，索引顺序要和查询条件顺序一致
CREATE INDEX IF NOT EXISTS idx_orders_tenant_user
    ON orders (tenant_id, user_id);

CREATE TABLE IF NOT EXISTS refunds (
    refund_no       TEXT PRIMARY KEY,
    tenant_id       TEXT NOT NULL,
    order_no        TEXT NOT NULL,
    user_id         TEXT NOT NULL,
    amount_cents    INTEGER NOT NULL,
    reason          TEXT NOT NULL,
    status          TEXT NOT NULL,        -- processing / succeeded / rejected
    idempotency_key TEXT NOT NULL,
    created_at      TEXT NOT NULL,
    FOREIGN KEY (order_no) REFERENCES orders (order_no),
    -- 幂等的真正实现：同一个租户下，同一个幂等键只能有一条记录。
    -- 靠数据库唯一约束兜底，而不是靠"先查一下有没有"——那是有竞态的。
    UNIQUE (tenant_id, idempotency_key)
);

CREATE INDEX IF NOT EXISTS idx_refunds_order
    ON refunds (tenant_id, order_no);
"""


def init_db(*, with_seed: bool = True) -> None:
    """建表 + 可选写入演示数据。可以重复执行（幂等）。"""
    with _connect() as conn:
        # WAL 模式下读写不互相阻塞，是 SQLite 用于服务的推荐配置。
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA)

    if with_seed:
        _seed_demo_orders()


# 演示数据。故意包含一条属于别的用户的订单，用来演示越权拦截。
_SEED_ORDERS: list[tuple[str, str, str, str, int, str, str | None, str | None, str]] = [
    # order_no, tenant, user, status, cents, goods, carrier, tracking_no, created_at
    ("ORD20240115001", "t_demo", "u_1001", "shipped",   12900, "轻舟保温杯 500ml ×1",  "顺丰速运", "SF1234567890", "2024-01-15 10:20:00"),
    ("ORD20240118007", "t_demo", "u_1001", "delivered", 45800, "轻舟机械键盘 ×1",       "京东物流", "JD9876543210", "2024-01-18 14:05:00"),
    ("ORD20240120013", "t_demo", "u_1001", "paid",       3990, "轻舟数据线 1m ×2",       None,       None,           "2024-01-20 09:31:00"),
    ("ORD20240122009", "t_demo", "u_2002", "delivered", 99900, "轻舟 27 寸显示器 ×1",    "顺丰速运", "SF5566778899", "2024-01-22 16:40:00"),
]


def _seed_demo_orders() -> None:
    with _connect() as conn:
        for row in _SEED_ORDERS:
            # INSERT OR IGNORE：主键已存在就跳过，保证重复启动不会报错。
            conn.execute(
                """
                INSERT OR IGNORE INTO orders
                    (order_no, tenant_id, user_id, status, amount_cents,
                     goods, carrier, tracking_no, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                row,
            )


# ---------------------------------------------------------------------------
# 读操作
# ---------------------------------------------------------------------------

def _to_order_dict(row: sqlite3.Row) -> dict[str, Any]:
    """把数据库行转成给模型看的结构。

    两个刻意的处理：
    - 金额转成"元"并保留两位小数，因为模型和用户都按元理解，给分容易算错；
    - 不返回 tenant_id / user_id，模型不需要，也不该看到。
    """
    return {
        "order_no": row["order_no"],
        "status": row["status"],
        "status_text": _STATUS_TEXT.get(row["status"], row["status"]),
        "amount_yuan": round(row["amount_cents"] / 100, 2),
        "goods": row["goods"],
        "carrier": row["carrier"],
        "tracking_no": row["tracking_no"],
        "created_at": row["created_at"],
    }


_STATUS_TEXT = {
    "paid": "已付款待发货",
    "shipped": "已发货",
    "delivered": "已签收",
    "closed": "已完成/已关闭",
}


def get_order(tenant_id: str, order_no: str) -> dict[str, Any] | None:
    """按订单号查订单。tenant_id 是必填的，不是可选过滤条件。"""
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE tenant_id = ? AND order_no = ?",
            (tenant_id, order_no),
        ).fetchone()
    return _to_order_dict(row) if row else None


def get_order_owner(tenant_id: str, order_no: str) -> str | None:
    """只取订单归属人，用于越权判断。

    单独开一个函数是为了让"查订单"和"验权限"在代码上分开，
    避免某天有人复制了 get_order() 却忘了加归属校验。
    """
    with _connect() as conn:
        row = conn.execute(
            "SELECT user_id FROM orders WHERE tenant_id = ? AND order_no = ?",
            (tenant_id, order_no),
        ).fetchone()
    return row["user_id"] if row else None


def search_orders(
    tenant_id: str, user_id: str, keyword: str, limit: int
) -> list[dict[str, Any]]:
    """在当前用户自己的订单里按关键词搜索。

    注意 WHERE 里同时带了 tenant_id 和 user_id：
    租户隔离挡的是"别的公司"，user_id 挡的是"同公司的别人"，两者缺一不可。
    """
    like = f"%{keyword}%"
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM orders
             WHERE tenant_id = ?
               AND user_id = ?
               AND (order_no LIKE ? OR goods LIKE ?)
             ORDER BY created_at DESC
             LIMIT ?
            """,
            (tenant_id, user_id, like, like, limit),
        ).fetchall()
    return [_to_order_dict(row) for row in rows]


def list_refunds(tenant_id: str, order_no: str) -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT refund_no, amount_cents, reason, status, created_at
              FROM refunds
             WHERE tenant_id = ? AND order_no = ?
             ORDER BY created_at DESC
            """,
            (tenant_id, order_no),
        ).fetchall()
    return [
        {
            "refund_no": row["refund_no"],
            "amount_yuan": round(row["amount_cents"] / 100, 2),
            "reason": row["reason"],
            "status": row["status"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


# ---------------------------------------------------------------------------
# 写操作：提交退款
# ---------------------------------------------------------------------------

def create_refund(
    *,
    tenant_id: str,
    user_id: str,
    order_no: str,
    amount_cents: int,
    reason: str,
    idempotency_key: str,
) -> dict[str, Any]:
    """提交一笔退款。

    这个函数是整项目最值得看的一段，因为它同时体现了三件事：

    1. 幂等：同一个幂等键重复调用，返回第一次的结果，不重复退款。
    2. 事务：金额校验和插入在同一个事务里，杜绝并发下的超额退款。
    3. 业务规则下沉：退款上限是业务不变量，放在数据层才不会被绕过。

    失败一律抛 ToolError，由 dispatch 转成 JSON 回填给模型。
    """
    with _connect() as conn:
        # --- 第一步：幂等检查 ---
        existing = conn.execute(
            "SELECT * FROM refunds WHERE tenant_id = ? AND idempotency_key = ?",
            (tenant_id, idempotency_key),
        ).fetchone()
        if existing:
            return _to_refund_dict(existing, deduplicated=True)

        # --- 第二步：业务校验（和写入同一个事务） ---
        order = conn.execute(
            "SELECT * FROM orders WHERE tenant_id = ? AND order_no = ?",
            (tenant_id, order_no),
        ).fetchone()
        if order is None:
            raise ToolError("ORDER_NOT_FOUND", f"订单 {order_no} 不存在，请先确认订单号。")
        if order["user_id"] != user_id:
            # 不提示"这是别人的订单"，避免泄露订单是否存在。
            raise ToolError(
                "FORBIDDEN",
                "当前用户无权对该订单发起退款。",
                retryable=False,
            )
        if order["status"] == "closed":
            raise ToolError(
                "ORDER_CLOSED",
                "该订单已完成关闭，无法退款。",
                retryable=False,
            )

        refunded = conn.execute(
            "SELECT COALESCE(SUM(amount_cents), 0) AS total"
            "  FROM refunds WHERE tenant_id = ? AND order_no = ?"
            "   AND status != 'rejected'",
            (tenant_id, order_no),
        ).fetchone()["total"]

        remaining = order["amount_cents"] - refunded
        if remaining <= 0:
            raise ToolError(
                "REFUND_EXHAUSTED",
                f"订单 {order_no} 已全额退款，没有可退余额。",
                retryable=False,
            )
        if amount_cents > remaining:
            raise ToolError(
                "REFUND_EXCEEDS_LIMIT",
                f"本次退款 {amount_cents / 100:.2f} 元超过可退余额 {remaining / 100:.2f} 元，"
                f"请调整金额后重试。",
            )

        # --- 第三步：写入 ---
        refund_no = new_id("RF")
        try:
            conn.execute(
                """
                INSERT INTO refunds
                    (refund_no, tenant_id, order_no, user_id,
                     amount_cents, reason, status, idempotency_key, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'processing', ?, datetime('now', 'localtime'))
                """,
                (refund_no, tenant_id, order_no, user_id,
                 amount_cents, reason, idempotency_key),
            )
        except sqlite3.IntegrityError:
            # 并发场景：两个请求同时通过了上面的幂等检查，其中一条会撞唯一约束。
            # 这不是错误，而是"对方先写成功了"，重新读一次返回即可。
            row = conn.execute(
                "SELECT * FROM refunds WHERE tenant_id = ? AND idempotency_key = ?",
                (tenant_id, idempotency_key),
            ).fetchone()
            if row is None:
                raise
            return _to_refund_dict(row, deduplicated=True)

        row = conn.execute(
            "SELECT * FROM refunds WHERE refund_no = ?", (refund_no,)
        ).fetchone()
        return _to_refund_dict(row, deduplicated=False)


def _to_refund_dict(row: sqlite3.Row, *, deduplicated: bool) -> dict[str, Any]:
    return {
        "refund_no": row["refund_no"],
        "order_no": row["order_no"],
        "amount_yuan": round(row["amount_cents"] / 100, 2),
        "reason": row["reason"],
        "status": row["status"],
        "status_text": "退款处理中" if row["status"] == "processing" else row["status"],
        "created_at": row["created_at"],
        # 告诉模型"这笔是之前就提交过的"，它才不会告诉用户"又退了一次"。
        "deduplicated": deduplicated,
    }
