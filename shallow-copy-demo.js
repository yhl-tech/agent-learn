/**
 * 浅拷贝 vs 深拷贝 —— JS 版验证脚本
 *
 * 运行方式：
 *     node shallow-copy-demo.js
 *
 * 用法建议：先别看注释里的"预期值"，自己在纸上猜一遍结果，跑完再对。
 */

// ────────────────────────────────────────────────────────────
// 1. 数组浅拷贝：容器独立，元素共享
// ────────────────────────────────────────────────────────────
console.log("=== 1. 数组浅拷贝 ===");

const oldArr = [{ role: "user" }];
const newArr = [...oldArr]; // 等价于 oldArr.slice() / Array.from(oldArr)

console.log("oldArr === newArr       :", oldArr === newArr); // false 容器不同
console.log("oldArr[0] === newArr[0] :", oldArr[0] === newArr[0]); // true 元素相同

// 操作容器：只影响自己
newArr.push({ role: "tool" });
console.log(
  "push 后  old 长度 =",
  oldArr.length,
  " new 长度 =",
  newArr
);

// 操作元素：两边一起变，因为改的是同一个对象
newArr[0].role = "assistant";
console.log("改 newArr[0] 后 oldArr :", JSON.stringify(oldArr));
console.log("改 newArr[0] 后 newArr :", JSON.stringify(newArr));

// 反过来验证一次：给 old 加元素，也影响不到 new
oldArr.push({ role: "system" });
console.log("oldArr.push 后  newArr :", JSON.stringify(newArr));

// ────────────────────────────────────────────────────────────
// 2. 深拷贝：连元素一起复制，彻底断开
// ────────────────────────────────────────────────────────────
console.log("\n=== 2. structuredClone 深拷贝 ===");

const src = [{ role: "user" }];
const deep = structuredClone(src);

deep[0].role = "assistant";
console.log("改 deep[0] 后 src  :", JSON.stringify(src)); // 原数组没变
console.log("deep[0] === src[0] :", deep[0] === src[0]); // false，已是两个对象

// ────────────────────────────────────────────────────────────
// 3. 陷阱一：fill({}) 让所有格子共享同一个对象
// ────────────────────────────────────────────────────────────
console.log("\n=== 3. fill({}) 陷阱 ===");

const filled = new Array(3).fill({});
filled[0].x = 1;
console.log("filled              :", JSON.stringify(filled)); // 三个都变了
console.log("filled[0] === [1]   :", filled[0] === filled[1]); // true

// 正确写法：每次回调都造一个新对象
const safe = Array.from({ length: 3 }, () => ({}));
safe[0].x = 1;
console.log("safe                :", JSON.stringify(safe)); // 只有第一个有 x

// ────────────────────────────────────────────────────────────
// 4. 陷阱二：JSON 往返会丢类型
// ────────────────────────────────────────────────────────────
console.log("\n=== 4. JSON 往返的损失 ===");

const data = {
  when: new Date("2026-12-31"),
  missing: undefined,
  greet: () => "hi",
  keep: "ok",
};

console.log("原始   :", data);
console.log("往返后 :", JSON.parse(JSON.stringify(data)));
// Date 变成字符串；undefined 和函数整个消失

// ────────────────────────────────────────────────────────────
// 5. 陷阱三：structuredClone 会丢原型
// ────────────────────────────────────────────────────────────
console.log("\n=== 5. structuredClone 丢原型 ===");

class Order {
  constructor(no) {
    this.no = no;
  }
  label() {
    return `订单 ${this.no}`;
  }
}

const order = new Order("ORD1");
const orderCopy = structuredClone(order);

console.log("orderCopy instanceof Order :", orderCopy instanceof Order); // false
console.log("orderCopy.label 类型       :", typeof orderCopy.label); // undefined
console.log("orderCopy.no               :", orderCopy.no); // 数据还在

// ────────────────────────────────────────────────────────────
// 6. 循环引用：structuredClone 能处理，JSON 会抛错
// ────────────────────────────────────────────────────────────
console.log("\n=== 6. 循环引用 ===");

const loop = { name: "a" };
loop.self = loop;

const loopCopy = structuredClone(loop);
console.log("structuredClone 成功，自引用:", loopCopy.self === loopCopy); // true

try {
  JSON.parse(JSON.stringify(loop));
} catch (err) {
  console.log("JSON 往返报错:", err.constructor.name); // TypeError
}

// ────────────────────────────────────────────────────────────
// 7. 顺带一个反直觉点：const 不阻止修改内容
// ────────────────────────────────────────────────────────────
console.log("\n=== 7. const 不等于不可变 ===");

const arr = [1];
arr.push(2); // 合法：const 锁的是"绑定"，不是"内容"
console.log("const arr 依然能 push:", arr);

Object.freeze(arr); // 这才是冻结内容
try {
  arr.push(3);
} catch (err) {
  // push 内部用的是会抛错的写入方式，所以即使是非严格模式也会 TypeError
  console.log("freeze 之后 push 报错:", err.constructor.name);
}
console.log("freeze 之后 :", arr);
