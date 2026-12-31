# Python 语法学习笔记（预览友好版）

这份文档用于配合本仓库的 `01-08` 练习脚本阅读 Python 代码。为了避免当前 Markdown 预览器把代码块渲染成空白，这里不使用三反引号代码块，也不使用 HTML 代码块；所有示例都用列表、表格和行内代码展示。文档前半部分加入 Python 与 JavaScript 的语法对照，便于从前端语法迁移理解。

阅读约定：

- `····` 表示 4 个空格缩进。
- 表格里的“代码”可以直接按内容理解；真正写到 `.py` 文件时，把 `····` 换成 4 个空格。
- 学习时先把简洁写法翻译成普通 `for` 循环，再反过来理解简洁写法。

## Python 与 JavaScript 语法对照速查

如果你熟悉 JavaScript，可以先用下面这张表建立映射。Python 和 JS 都是从上往下执行，但 Python 更依赖缩进表达代码块，JS 更依赖 `{}`。

| 主题 | Python | JavaScript | 关键区别 |
| --- | --- | --- | --- |
| 变量声明 | `name = "RAG"` | `const name = "RAG"` | Python 不需要 `let` / `const` / `var`。 |
| 字符串 | `"hello"` | `"hello"` | 基础字符串写法接近。 |
| 布尔值 | `True` / `False` | `true` / `false` | Python 首字母大写。 |
| 空值 | `None` | `null` / `undefined` | `None` 更接近 JS 的 `null`；JS 还区分 `undefined`，详见第 30 节。 |
| 列表/数组 | `items = [1, 2, 3]` | `const items = [1, 2, 3]` | Python 叫 `list`，JS 叫 `Array`。 |
| 字典/对象 | `user = {"name": "Tom"}` | `const user = { name: "Tom" }` | Python 字典 key 常写字符串；JS 对象 key 可省略引号。 |
| 读取字段 | `user["name"]` | `user.name` 或 `user["name"]` | Python 字典常用 `[]`；对象属性才用点号。 |
| 函数 | `def add(a, b):` | `function add(a, b) {}` | Python 用 `def` 和缩进；JS 用 `{}`。 |
| 返回值 | `return a + b` | `return a + b` | `return` 含义一致。 |
| if 判断 | `if passed:` | `if (passed) {}` | Python 条件后面要写 `:`，代码块靠缩进。 |
| 否定 | `if not passed:` | `if (!passed) {}` | Python 用 `not`，JS 用 `!`。 |
| 循环 | `for item in items:` | `for (const item of items) {}` | Python 的 `for ... in ...` 接近 JS 的 `for ... of ...`。 |
| 是否包含 | `item in items` | `items.includes(item)` | Python 用 `in`；JS 数组常用 `includes()`。 |
| 长度 | `len(items)` | `items.length` | Python 长度是函数；JS 长度是属性。 |
| 求和 | `sum(numbers)` | `numbers.reduce((a, b) => a + b, 0)` | Python 有内置 `sum()`。 |
| 全部满足 | `all(check(x) for x in items)` | `items.every((x) => check(x))` | Python `all()` 接近 JS `every()`。 |
| 任意满足 | `any(check(x) for x in items)` | `items.some((x) => check(x))` | Python `any()` 接近 JS `some()`。 |
| 映射列表 | `[x * 2 for x in items]` | `items.map((x) => x * 2)` | Python 列表推导式接近 JS `map()`。 |
| 过滤列表 | `[x for x in items if x > 0]` | `items.filter((x) => x > 0)` | Python 把过滤条件写在推导式尾部。 |
| 去重集合 | `{x for x in items}` | `new Set(items)` | Python 用 `set`，JS 用 `Set`。 |
| 模板字符串 | `f"Hello {name}"` | `` `Hello ${name}` `` | Python 是 `f-string`；JS 是反引号模板字符串。 |
| 异常捕获 | `try` / `except Exception as error` | `try` / `catch (error)` | Python 用 `except`，JS 用 `catch`。 |

### 对照 1：if 判断

Python 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `if not has_expected_source:` |
| 2 | `····print("缺少来源")` |

JavaScript 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `if (!hasExpectedSource) {` |
| 2 | `····console.log("缺少来源")` |
| 3 | `}` |

对比重点：

- Python 用 `not`，JS 用 `!`。
- Python 用缩进表示代码块，JS 用 `{}` 表示代码块。
- Python 变量常用 snake_case，例如 `has_expected_source`。
- JS 变量常用 camelCase，例如 `hasExpectedSource`。

### 对照 2：for 循环

Python 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `for source in expected_sources:` |
| 2 | `····print(source)` |

JavaScript 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `for (const source of expectedSources) {` |
| 2 | `····console.log(source)` |
| 3 | `}` |

对比重点：

- Python 的 `for source in expected_sources` 接近 JS 的 `for (const source of expectedSources)`。
- Python 的 `in` 在循环里表示“逐个取出”。
- JS 里遍历数组一般用 `of`，不是 `in`；`for ... in` 在 JS 里主要遍历对象 key。

### 对照 3：全部满足 all 与 every

Python 写法：

| 代码 | 含义 |
| --- | --- |
| `all(source in sources for source in expected_sources)` | 所有 `expected_sources` 都存在于 `sources` 中。 |

JavaScript 写法：

| 代码 | 含义 |
| --- | --- |
| `expectedSources.every((source) => sources.includes(source))` | 所有 `expectedSources` 都存在于 `sources` 中。 |

如果 JS 里的 `sources` 是 `Set`，更接近 Python `set`：

| 代码 | 含义 |
| --- | --- |
| `expectedSources.every((source) => sources.has(source))` | 所有预期来源都存在于 `Set` 中。 |

对应关系：

| Python | JavaScript |
| --- | --- |
| `all(...)` | `.every(...)` |
| `source in sources` | `sources.includes(source)` 或 `sources.has(source)` |
| `for source in expected_sources` | `(source) => ...` |

### 对照 4：列表推导式与 map

Python 写法：

| 代码 | 含义 |
| --- | --- |
| `[run_eval_case(case) for case in EVAL_CASES]` | 遍历评测用例，返回每条用例的执行结果列表。 |

JavaScript 写法：

| 代码 | 含义 |
| --- | --- |
| `EVAL_CASES.map((caseItem) => runEvalCase(caseItem))` | 遍历评测用例，返回每条用例的执行结果数组。 |

对比重点：

- Python 推导式把“结果表达式”写在前面：`run_eval_case(case)`。
- JS `map()` 把“结果表达式”写在回调函数里：`(caseItem) => runEvalCase(caseItem)`。
- Python 变量名可以叫 `case`；JS 中 `case` 是 `switch` 语句关键字，通常改成 `caseItem`。

### 对照 5：集合推导式与 Set

Python 写法：

| 代码 | 含义 |
| --- | --- |
| `{doc.metadata["source"] for doc in related_docs}` | 从文档列表中提取来源，并去重。 |

JavaScript 写法：

| 代码 | 含义 |
| --- | --- |
| `new Set(relatedDocs.map((doc) => doc.metadata.source))` | 从文档数组中提取来源，并去重。 |

如果 JS 的 `metadata` 是普通对象，可以写 `doc.metadata.source`；如果 key 是动态字符串，也可以写 `doc.metadata["source"]`。

### 对照 6：函数和返回值

Python 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `def run_eval_case(case: EvalCase) -> bool:` |
| 2 | `····passed = True` |
| 3 | `····return passed` |

JavaScript 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `function runEvalCase(caseItem) {` |
| 2 | `····const passed = true` |
| 3 | `····return passed` |
| 4 | `}` |

TypeScript 写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `function runEvalCase(caseItem: EvalCase): boolean {` |
| 2 | `····const passed = true` |
| 3 | `····return passed` |
| 4 | `}` |

对比重点：

- Python 类型返回值写成 `-> bool`。
- TypeScript 类型返回值写成 `: boolean`。
- JavaScript 本身没有静态类型标注。

## 1. Python 文件的执行顺序

Python 文件通常从上往下执行。

示例代码：

| 行号 | 代码 |
| --- | --- |
| 1 | `print("第一步")` |
| 2 | `print("第二步")` |
| 3 | `print("第三步")` |

输出顺序：

| 行号 | 输出 |
| --- | --- |
| 1 | `第一步` |
| 2 | `第二步` |
| 3 | `第三步` |

在本项目脚本里，经常能看到这种结构：

| 行号 | 代码 |
| --- | --- |
| 1 | `import sys` |
| 2 | `from dataclasses import dataclass` |
| 3 | 空行 |
| 4 | `def main() -> None:` |
| 5 | `····print("真正的主流程写在这里")` |
| 6 | 空行 |
| 7 | `if __name__ == "__main__":` |
| 8 | `····main()` |

含义：

- `import sys`：导入依赖，会先执行。
- `def main()`：定义函数，不会立刻运行函数体。
- `if __name__ == "__main__":`：判断当前文件是不是被直接执行。
- `main()`：条件成立时才调用主流程。

## 2. 变量和赋值

变量就是给一个值起名字。

| 代码 | 含义 |
| --- | --- |
| `question = "Button 有哪些类型？"` | `question` 保存字符串。 |
| `count = 3` | `count` 保存整数。 |
| `passed = True` | `passed` 保存布尔值。 |

Python 不需要提前声明变量类型，但可以写类型标注：

| 代码 | 含义 |
| --- | --- |
| `question: str = "Button 有哪些类型？"` | `question` 应该是字符串。 |
| `count: int = 3` | `count` 应该是整数。 |
| `passed: bool = True` | `passed` 应该是布尔值。 |

类型标注主要给人、编辑器、类型检查工具看。它能提升可读性，但默认不会像 Pydantic 那样做运行时校验。

## 3. 常见基础类型

| 类型 | 示例 | 说明 |
| --- | --- | --- |
| `str` | `name = "button"` | 字符串。 |
| `int` | `count = 10` | 整数。 |
| `float` | `score = 0.95` | 小数。 |
| `bool` | `passed = True` | 布尔值，只有 `True` / `False`。 |
| `None` | `empty_value = None` | 表示没有值。 |

注意大小写：

- 正确：`True`、`False`、`None`
- 错误：`true`、`false`、`none`

## 4. 列表 list

列表用于保存一组有顺序的数据。

| 代码 | 含义 |
| --- | --- |
| `expected_terms = ["primary", "secondary", "danger"]` | 定义一个字符串列表。 |
| `first_term = expected_terms[0]` | 读取第 1 个元素，结果是 `"primary"`。 |
| `expected_terms.append("loading")` | 往列表末尾追加一个元素。 |

遍历列表：

| 行号 | 代码 |
| --- | --- |
| 1 | `for term in expected_terms:` |
| 2 | `····print(term)` |

执行含义：

- 第 1 次循环：`term = "primary"`
- 第 2 次循环：`term = "secondary"`
- 第 3 次循环：`term = "danger"`

## 5. 集合 set

集合用于保存一组不重复的数据。

| 代码 | 含义 |
| --- | --- |
| `sources = {"data/kb/button.md", "data/kb/form_validation.md"}` | 定义一个来源集合。 |
| `"data/kb/button.md" in sources` | 判断某个来源是否存在于集合中。 |
| `sources.add("data/kb/agent_ui.md")` | 往集合里添加一个元素。 |

集合会自动去重：

| 行号 | 代码 |
| --- | --- |
| 1 | `sources = {"a.md", "a.md", "b.md"}` |
| 2 | `print(sources)` |

输出结果只会保留一次 `a.md`：

- `{"a.md", "b.md"}`

在 `07_eval_regression.py` 中：

- `sources = {doc.metadata["source"] for doc in related_docs}`

这行会把检索命中的所有文档来源提取出来，并自动去重。

## 6. 字典 dict

字典用于保存 key-value 数据。

| 行号 | 代码 |
| --- | --- |
| 1 | `metadata = {` |
| 2 | `····"source": "data/kb/button.md",` |
| 3 | `····"title": "Button 组件规范",` |
| 4 | `}` |

读取字段：

| 代码 | 含义 |
| --- | --- |
| `source = metadata["source"]` | 按 key 读取 value。 |
| `title = metadata.get("title")` | 更稳妥地读取，key 不存在时返回 `None`。 |

区别：

- `metadata["source"]`：key 不存在会报错。
- `metadata.get("source")`：key 不存在不会报错，返回 `None`。

在当前项目里，`doc.metadata["source"]` 是可控数据，所以直接取值更简洁。

## 7. 函数 def

函数用于把一段逻辑封装起来，方便重复调用。

| 行号 | 代码 |
| --- | --- |
| 1 | `def add(a: int, b: int) -> int:` |
| 2 | `····return a + b` |

调用函数：

| 代码 | 结果 |
| --- | --- |
| `result = add(1, 2)` | `result` 等于 `3`。 |

解释：

- `def`：定义函数。
- `add`：函数名。
- `a`、`b`：函数参数。
- `a: int`：参数 `a` 预期是整数。
- `-> int`：函数预期返回整数。
- `return`：把结果返回给调用方。

在 `07_eval_regression.py` 中：

- `def run_eval_case(case: EvalCase) -> bool:`

意思是：传入一条 `EvalCase`，运行评测，最后返回 `True` 或 `False`。

## 8. if 判断

基础判断：

| 行号 | 代码 |
| --- | --- |
| 1 | `passed = True` |
| 2 | 空行 |
| 3 | `if passed:` |
| 4 | `····print("通过")` |
| 5 | `else:` |
| 6 | `····print("失败")` |

`if not` 表示条件取反：

| 行号 | 代码 |
| --- | --- |
| 1 | `has_expected_source = False` |
| 2 | 空行 |
| 3 | `if not has_expected_source:` |
| 4 | `····print("缺少来源")` |

等价理解：

- `if not has_expected_source:` 接近于 `if has_expected_source == False:`
- Python 更推荐写 `if not xxx`

常见写法：

| 代码 | 含义 |
| --- | --- |
| `if name:` | `name` 不是空字符串时成立。 |
| `if not items:` | `items` 是空列表时成立。 |
| `if value is None:` | `value` 没有值时成立。 |
| `if approval != "yes":` | 用户输入不是 `yes` 时成立。 |

## 9. for 循环

`for` 用来遍历列表、集合、字符串等可遍历对象。

| 行号 | 代码 |
| --- | --- |
| 1 | `terms = ["schema", "字段级错误"]` |
| 2 | 空行 |
| 3 | `for term in terms:` |
| 4 | `····print(term)` |

执行过程：

- 第 1 次循环：`term = "schema"`
- 第 2 次循环：`term = "字段级错误"`

循环里可以继续做判断：

| 行号 | 代码 |
| --- | --- |
| 1 | `context = "提交前需要 schema 校验，并展示字段级错误。"` |
| 2 | `terms = ["schema", "字段级错误"]` |
| 3 | 空行 |
| 4 | `for term in terms:` |
| 5 | `····if term in context:` |
| 6 | `········print(f"{term} 出现在上下文里")` |

## 10. in 的两种常见用法

`in` 有两个高频含义。

第一种：用于循环，表示“从里面逐个取出”。

- `for source in expected_sources:`

第二种：用于判断，表示“是否存在于里面”。

- `source in sources`

所以这一句：

- `all(source in sources for source in case.expected_sources)`

里面有两个 `in`：

| 片段 | 含义 |
| --- | --- |
| `source in sources` | 判断 `source` 是否在实际命中来源里。 |
| `for source in case.expected_sources` | 遍历所有预期来源。 |

阅读顺序：

1. 先看 `for source in case.expected_sources`：逐个拿到预期来源。
2. 再看 `source in sources`：判断这个预期来源是否在实际来源集合里。
3. 最后看 `all(...)`：要求所有判断结果都为 `True`。

## 11. 常用内置函数：len

`len()` 用来获取长度。

| 代码 | 结果 |
| --- | --- |
| `len(["a", "b", "c"])` | `3` |
| `len("hello")` | `5` |
| `len([])` | `0` |

在当前项目中：

- `total_count = len(results)`

意思是：统计一共跑了多少条评测用例。

## 12. 常用内置函数：sum

`sum()` 用来求和。

| 代码 | 结果 |
| --- | --- |
| `sum([1, 2, 3])` | `6` |
| `sum([10, 20])` | `30` |

Python 里：

- `True` 可以当成 `1`
- `False` 可以当成 `0`

所以：

| 代码 | 结果 |
| --- | --- |
| `sum([True, True, False, True])` | `3` |

如果列表里有 `None`，会报错：

- `sum([True, None, False])`
- 报错：`TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'`

更稳的统计通过数量写法：

- `passed_count = sum(result is True for result in results)`

含义：只统计明确等于 `True` 的结果。

## 13. 常用内置函数：all

`all()` 用来判断一组条件是否全部为真。

| 代码 | 结果 |
| --- | --- |
| `all([True, True, True])` | `True` |
| `all([True, False, True])` | `False` |
| `all([])` | `True` |

注意：`all([])` 是 `True`，因为没有任何一个条件失败。这个规则叫“空集合上的全称判断为真”。

在当前项目中：

- `has_expected_source = all(source in sources for source in case.expected_sources)`

意思是：所有预期来源都命中了吗？

普通 `for` 循环版本：

| 行号 | 代码 |
| --- | --- |
| 1 | `has_expected_source = True` |
| 2 | 空行 |
| 3 | `for source in case.expected_sources:` |
| 4 | `····if source not in sources:` |
| 5 | `········has_expected_source = False` |
| 6 | `········break` |

## 14. 常用内置函数：any

`any()` 用来判断一组条件里是否至少有一个为真。

| 代码 | 结果 |
| --- | --- |
| `any([False, False, True])` | `True` |
| `any([False, False, False])` | `False` |
| `any([])` | `False` |

例子：

- `has_any_term = any(term in context for term in terms)`

意思是：只要有任意一个关键词出现在上下文里，就返回 `True`。

`all` 和 `any` 的区别：

| 函数 | 判断规则 |
| --- | --- |
| `all(...)` | 全部满足才是 `True`。 |
| `any(...)` | 至少一个满足就是 `True`。 |

## 15. 常用内置函数：sorted、print

`sorted()` 用来排序，并返回一个新的列表。

| 代码 | 结果 |
| --- | --- |
| `sorted({"b.md", "a.md", "c.md"})` | `["a.md", "b.md", "c.md"]` |

在当前项目中：

- `sorted(sources)`：把来源文件按字母顺序排序。

`print()` 用来输出内容：

| 代码 | 输出 |
| --- | --- |
| `print("Hello Python")` | `Hello Python` |
| `print(f"[{status}] {case.question}")` | 例如 `[通过] Button 有哪些类型？` |

## 16. f-string 格式化字符串

`f-string` 用来把变量插入字符串。

| 代码 | 含义 |
| --- | --- |
| `name = "RAG"` | 定义变量。 |
| `print(f"当前学习内容：{name}")` | 输出 `当前学习内容：RAG`。 |

大括号 `{}` 里可以放变量，也可以放表达式。

| 代码 | 输出 |
| --- | --- |
| `print(f"Eval 结果：{passed_count}/{total_count} 通过")` | 例如 `Eval 结果：3/4 通过` |

在 `07_eval_regression.py` 中：

- `print(f"[{status}] {case.question}")`

如果 `status = "通过"`，`case.question = "Button 有哪些类型？"`，输出就是：

- `[通过] Button 有哪些类型？`

## 17. join 字符串拼接

`join()` 用来把多个字符串按指定分隔符拼起来。

| 代码 | 结果 |
| --- | --- |
| `", ".join(["a", "b", "c"])` | `a, b, c` |
| `" / ".join(["api", "rag", "ask"])` | `api / rag / ask` |

在当前项目中：

- `", ".join(sorted(sources))`

执行顺序：

1. `sorted(sources)`：先把来源排序。
2. `", ".join(...)`：再用逗号和空格拼成一个字符串。

## 18. 列表推导式

列表推导式用于用一行代码生成列表。

基本格式：

- `[结果表达式 for 临时变量 in 可遍历对象]`

例子：

- `double_numbers = [number * 2 for number in numbers]`

如果 `numbers = [1, 2, 3]`，结果就是：

- `[2, 4, 6]`

等价普通写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `double_numbers = []` |
| 2 | 空行 |
| 3 | `for number in numbers:` |
| 4 | `····double_numbers.append(number * 2)` |

在当前项目中：

- `results = [run_eval_case(case) for case in EVAL_CASES]`

等价普通写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `results = []` |
| 2 | 空行 |
| 3 | `for case in EVAL_CASES:` |
| 4 | `····result = run_eval_case(case)` |
| 5 | `····results.append(result)` |

阅读规律：

1. 先看右边：`for case in EVAL_CASES`，表示遍历评测用例。
2. 再看左边：`run_eval_case(case)`，表示每次循环要生成什么结果。
3. 最外层是 `[...]`，表示把所有结果收集成列表。

## 19. 带 if 的列表推导式

列表推导式后面可以加过滤条件。

- `even_numbers = [number for number in numbers if number % 2 == 0]`

如果 `numbers = [1, 2, 3, 4, 5]`，结果就是：

- `[2, 4]`

等价普通写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `even_numbers = []` |
| 2 | 空行 |
| 3 | `for number in numbers:` |
| 4 | `····if number % 2 == 0:` |
| 5 | `········even_numbers.append(number)` |

格式规律：

- `[结果表达式 for 临时变量 in 可遍历对象 if 条件]`

意思是：遍历每个元素，只保留满足条件的元素。

## 20. 集合推导式

集合推导式用于生成 `set`，会自动去重。

基本格式：

- `{结果表达式 for 临时变量 in 可遍历对象}`

例子：

- `unique_files = {file for file in files}`

如果 `files = ["a.md", "a.md", "b.md"]`，结果就是：

- `{"a.md", "b.md"}`

等价普通写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `unique_files = set()` |
| 2 | 空行 |
| 3 | `for file in files:` |
| 4 | `····unique_files.add(file)` |

在当前项目中：

- `sources = {doc.metadata["source"] for doc in related_docs}`

等价普通写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `sources = set()` |
| 2 | 空行 |
| 3 | `for doc in related_docs:` |
| 4 | `····source = doc.metadata["source"]` |
| 5 | `····sources.add(source)` |

这里选择集合，是因为多个检索 chunk 可能来自同一个文件，只需要展示一次来源。

## 21. 生成器表达式

生成器表达式长得像列表推导式，但通常不会立刻生成完整列表。

基本格式：

- `(结果表达式 for 临时变量 in 可遍历对象)`

常见用法：

| 代码 | 含义 |
| --- | --- |
| `all(number > 0 for number in numbers)` | 判断所有数字是否都大于 `0`。 |
| `any(number % 2 == 0 for number in numbers)` | 判断是否存在偶数。 |
| `sum(number for number in numbers)` | 把所有数字加起来。 |

当生成器表达式是函数的唯一参数时，外层小括号可以省略：

- 常见写法：`all(number > 0 for number in numbers)`
- 完整理解：`all((number > 0 for number in numbers))`

在当前项目中：

- `has_expected_source = all(source in sources for source in case.expected_sources)`

它会按顺序产生一串布尔值：

- `source_1 in sources`
- `source_2 in sources`
- `source_3 in sources`

也就是类似：

- `True, True, False`

然后 `all()` 判断它们是否全部为 `True`。

## 22. 推导式统一阅读规律

遇到这类语法：

- `表达式 for 变量 in 集合`

不要从左往右硬读，建议按这个顺序读：

1. 先看 `for 变量 in 集合`：它在遍历什么？
2. 再看左侧 `表达式`：每次遍历要产生什么？
3. 最后看外层符号：结果要变成什么类型？

外层符号决定结果类型：

| 写法 | 结果类型 |
| --- | --- |
| `[x for x in items]` | `list`，列表。 |
| `{x for x in items}` | `set`，集合。 |
| `(x for x in items)` | `generator`，生成器。 |

对比：

| 代码 | 结果 |
| --- | --- |
| `[item for item in ["a", "b", "a"]]` | `["a", "b", "a"]` |
| `{item for item in ["a", "b", "a"]}` | `{"a", "b"}` |
| `(item for item in ["a", "b", "a"])` | 生成器对象，按需产出值。 |

## 23. all / any 的短路特性

`all()` 和 `any()` 都有短路特性。

`all()` 的规则：

- 一旦遇到 `False`，就直接返回 `False`。
- 后面的条件不再检查。

例子：

| 行号 | 代码 |
| --- | --- |
| 1 | `def check(value: int) -> bool:` |
| 2 | `····print(f"检查 {value}")` |
| 3 | `····return value < 3` |
| 4 | 空行 |
| 5 | `result = all(check(number) for number in [1, 2, 3, 4])` |

执行时会检查 `1`、`2`、`3`，不会继续检查 `4`，因为 `3 < 3` 已经是 `False`。

`any()` 的规则：

- 一旦遇到 `True`，就直接返回 `True`。
- 后面的条件不再检查。

例子：

| 行号 | 代码 |
| --- | --- |
| 1 | `def check(value: int) -> bool:` |
| 2 | `····print(f"检查 {value}")` |
| 3 | `····return value > 2` |
| 4 | 空行 |
| 5 | `result = any(check(number) for number in [1, 2, 3, 4])` |

执行时会检查 `1`、`2`、`3`，不会继续检查 `4`，因为 `3 > 2` 已经是 `True`。

## 24. dataclass 数据类

`dataclass` 适合定义“主要用来保存数据”的类。

它来自 Python 标准库 `dataclasses`，无需额外安装。`@dataclass` 是装饰器，放在类定义前，让 Python 根据字段定义生成常用方法。

### 24.1 普通类与数据类的区别

普通类需要手写 `__init__`：

| 行号 | 代码 |
| --- | --- |
| 1 | `class EvalCase:` |
| 2 | `····def __init__(self, question: str, expected_sources: list[str], expected_terms: list[str]):` |
| 3 | `········self.question = question` |
| 4 | `········self.expected_sources = expected_sources` |
| 5 | `········self.expected_terms = expected_terms` |

使用 `dataclass` 后：

| 行号 | 代码 |
| --- | --- |
| 1 | `from dataclasses import dataclass` |
| 2 | 空行 |
| 3 | `@dataclass` |
| 4 | `class EvalCase:` |
| 5 | `····question: str` |
| 6 | `····expected_sources: list[str]` |
| 7 | `····expected_terms: list[str]` |

`@dataclass` 会自动生成初始化方法，所以可以直接创建对象：

| 字段 | 示例值 |
| --- | --- |
| `question` | `"Button 有哪些类型？"` |
| `expected_sources` | `["data/kb/button.md"]` |
| `expected_terms` | `["primary", "secondary", "danger"]` |

读取字段：

| 代码 | 结果 |
| --- | --- |
| `case.question` | 当前评测问题。 |
| `case.expected_sources` | 预期命中的来源文件。 |
| `case.expected_terms` | 预期出现的关键词。 |

例如，在上面 `EvalCase` 定义之后写 `case = EvalCase("Button 有哪些类型？", ["data/kb/button.md"], ["primary", "secondary", "danger"])`，就能创建包含这三个字段的对象。

### 24.2 默认自动生成哪些方法

| 方法 | 默认作用 | 使用例子 |
| --- | --- | --- |
| `__init__` | 接收入参并保存到对象字段。 | `case = EvalCase(...)`，不用手写字段赋值。 |
| `__repr__` | 提供包含类名和字段的对象表示。 | `print(case)`，便于查看字段值。 |
| `__eq__` | 比较两个同类型数据类对象的参与比较字段。 | `case1 == case2`，默认按字段内容判断，而不是只比较对象身份。 |

这些是默认行为，可以通过装饰器或 `field()` 参数调整。比如 `@dataclass(eq=False)` 不生成比较方法，`field(repr=False)` 不在自动生成的对象表示中显示该字段。

`@dataclass` 会生成管理数据的辅助方法，不会替你执行工具、请求模型或写数据库。类中仍然可以自己定义业务方法。

常见使用场景：

| 场景 | 保存的字段 | 为什么适合 |
| --- | --- | --- |
| 评测样例 | 问题、预期来源、预期关键词。 | 每个样例的结构固定，方便批量比较与检查。 |
| 工具注册记录 | 工具描述、执行函数。 | 将说明与实际函数放在同一个对象里，方便按名称找到工具。 |
| 应用配置 | 模型名、超时、重试次数。 | 将相关设置统一传给服务，提供默认值。 |
| 执行结果 | 是否成功、返回数据、错误信息。 | 明确成功和失败时调用方要读取的字段。 |
| Agent 状态 | 用户问题、当前步骤、执行记录。 | 将一次运行需要维护的数据集中保存。 |

### 24.3 案例一：工具注册记录

这个场景对应 [`Day 17 工具注册 Demo`](../../demos/day17_tool_registry_demo.py)。下面是可独立运行的简化案例：

| 行号 | 代码 |
| --- | --- |
| 1 | `from dataclasses import dataclass` |
| 2 | `from typing import Callable` |
| 3 | `@dataclass` |
| 4 | `class Tool:` |
| 5 | `····description: str` |
| 6 | `····run: Callable[[str], dict]` |
| 7 | `def clarify_page_size(requirement: str) -> dict:` |
| 8 | `····return {"questions": ["默认每页显示多少条？"] if "分页" in requirement else []}` |
| 9 | `registry = {"clarify_page_size": Tool("补充分页问题", clarify_page_size)}` |
| 10 | `selected = registry["clarify_page_size"]` |
| 11 | `print(selected.description)` |
| 12 | `print(selected.run("订单列表需要分页"))` |

输出：第一行是 `补充分页问题`，第二行是 `{'questions': ['默认每页显示多少条？']}`。

阅读要点：

- `Tool(...)` 创建一条注册记录，初始化 `description` 和 `run`。
- `Callable[[str], dict]` 表示预期保存的是“接收一个字符串、返回字典”的可调用对象。
- 创建记录时写 `clarify_page_size`，不带括号，表示保存函数本身。
- `selected.run(...)` 才会调用保存的函数，参数传给 `clarify_page_size()`。
- `run` 在这里是保存函数的字段，不是 `@dataclass` 自动生成的工具执行方法。

`Callable[[str], dict]` 的两层中括号、参数与返回类型，以及函数引用的详细阅读方法，见第 26 节。

通俗理解：把“这个工具做什么”和“具体找谁执行”写在同一张工具卡片上，查到卡片后就能使用。

### 24.4 案例二：应用配置与默认值

模型客户端、HTTP 服务等常把相关配置保存到一个对象里，再传给多个组件。

| 行号 | 代码 |
| --- | --- |
| 1 | `from dataclasses import dataclass` |
| 2 | `@dataclass(frozen=True)` |
| 3 | `class AppConfig:` |
| 4 | `····model_name: str = "deepseek-chat"` |
| 5 | `····timeout_seconds: float = 30.0` |
| 6 | `····max_retries: int = 2` |
| 7 | `config = AppConfig(timeout_seconds=60.0)` |
| 8 | `print(config.model_name, config.timeout_seconds, config.max_retries)` |

输出是 `deepseek-chat 60.0 2`。

- 调用方只传需要修改的配置，其他字段沿用默认值。
- `frozen=True` 使普通字段赋值被禁止，例如 `config.max_retries = 5` 会抛出 `FrozenInstanceError`。
- 它适合创建后保持稳定的配置。如果字段包含列表或字典，`frozen=True` 不会让容器内部的数据自动变成不可修改。
- 这段代码只保存配置；真正的超时和重试仍需要使用这些字段的服务来实施。

项目中的 [`ModelConfig`](../../../projects/weather-mcp/llm.py) 也使用数据类保存模型连接配置，并自行定义 `from_env()` 从环境变量创建实例。读取环境变量不是 `@dataclass` 自动完成的功能。

### 24.5 案例三：执行结果与字典转换

工具、解析器、业务服务执行结束后，可以用同一个结果结构返回状态、数据和错误。

| 行号 | 代码 |
| --- | --- |
| 1 | `from dataclasses import asdict, dataclass, field` |
| 2 | `from typing import Any` |
| 3 | `@dataclass` |
| 4 | `class ToolResult:` |
| 5 | `····ok: bool` |
| 6 | `····payload: dict[str, Any] = field(default_factory=dict)` |
| 7 | `····error: str \| None = None` |
| 8 | `success = ToolResult(ok=True, payload={"count": 3})` |
| 9 | `failure = ToolResult(ok=False, error="参数缺失")` |
| 10 | `print(success.payload)` |
| 11 | `print(asdict(failure))` |

输出：第一行是 `{'count': 3}`，第二行是 `{'ok': False, 'payload': {}, 'error': '参数缺失'}`。

- 调用方用 `result.ok` 判断是否成功，再读取 `payload` 或 `error`。
- `asdict(result)` 是标准库函数，将数据类对象转换成字典；它不是 JSON 序列化。
- 如需 JSON 字符串，可以对适合 JSON 的字段数据使用 `json.dumps(asdict(result), ensure_ascii=False)`。
- 数据类字段仍可能保存函数等无法直接 JSON 序列化的对象。例如工具注册案例的 `run` 函数，不能仅靠 `asdict()` 就变成可传输的 JSON。

### 24.6 案例四：Agent 状态与独立的列表默认值

一轮 Agent 执行通常需要保存问题、步骤和执行记录，可以用数据类维护这些状态。

| 行号 | 代码 |
| --- | --- |
| 1 | `from dataclasses import dataclass, field` |
| 2 | `@dataclass` |
| 3 | `class AgentState:` |
| 4 | `····question: str` |
| 5 | `····step: int = 0` |
| 6 | `····trace: list[str] = field(default_factory=list)` |
| 7 | `state_a = AgentState("分析订单页")` |
| 8 | `state_b = AgentState("分析用户页")` |
| 9 | `state_a.step += 1` |
| 10 | `state_a.trace.append("已提取组件")` |
| 11 | `print(state_a.step, state_a.trace)` |
| 12 | `print(state_b.step, state_b.trace)` |

输出：第一行是 `1 ['已提取组件']`，第二行是 `0 []`，说明两份状态的记录独立。

`field(default_factory=list)` 表示每次创建实例时，都调用一次 `list()`，获得新的空列表。结果案例中的 `default_factory=dict` 同理，每个实例获得自己的字典。

不要把列表字段直接定义为 `trace: list[str] = []`；数据类会拒绝这种可变默认值写法。使用工厂函数，可以避免不同实例意外共用一份列表或字典。

通俗理解：每次开始一轮执行，都发一本新的记录本；A 的执行记录不会出现在 B 的本子里。数据类只组织状态，并不自动负责 Agent 调度、持久化或并发控制。

### 24.7 数据类、普通类与 Pydantic 怎样选择

| 需求 | 常见选择 | 理由 |
| --- | --- | --- |
| 保存结构固定、主要在程序内部传递的数据。 | `@dataclass`。 | 字段清晰，减少初始化、展示和比较的重复代码。 |
| 主要封装业务流程、网络请求、数据库操作。 | 普通 `class`。 | 重点是行为与依赖管理，例如 `WeatherAgent`、业务 Service。 |
| 对外部 JSON、接口入参等做运行时校验与解析。 | Pydantic `BaseModel` 等。 | 按字段约束检查数据，提供解析错误等能力。 |

数据类中的 `description: str`、`run: Callable[...]` 是类型标注，默认不执行运行时类型校验。例如将数字传给声明为 `str` 的字段，通常仍然能够创建对象；不能把创建成功当作参数已经合法。

如果数据类确实需要简单规则校验，可以自行定义 `__post_init__()`，它在自动生成的 `__init__()` 完成字段赋值后执行。校验逻辑需要自己写，不是只加 `@dataclass` 就自动具备。

数据类与普通类可以配合使用：Service 保存 `AppConfig`，Agent 保存 `AgentState`，工具注册表保存 `Tool`。数据类可以包含方法，但不必给每个业务服务类都添加这个装饰器。

一句话记忆：**`@dataclass` 适合把相关字段装成对象，默认生成初始化、展示和比较方法；实际执行、参数校验与持久化仍由项目代码或其他库负责。**

官方资料：[Python 3.11 dataclasses](https://docs.python.org/zh-cn/3.11/library/dataclasses.html)。

## 25. 类型标注：List[str] 和 list[str]

在 `07_eval_regression.py` 中能看到：

- `from typing import List`
- `expected_sources: List[str]`

`List[str]` 表示：这是一个列表，里面每一项都是字符串。

在 Python 3.9+ 中，也可以写成：

- `expected_sources: list[str]`

当前项目使用 Python 3.11.9，所以两种都能用。

类型标注不会自动限制运行时数据：

| 代码 | 说明 |
| --- | --- |
| `def show_count(items: list[str]) -> None:` | 说明 `items` 应该是字符串列表。 |
| `show_count(["a", "b"])` | 符合预期。 |
| `show_count([1, 2])` | 运行时未必立刻报错，但类型检查工具会提示不符合预期。 |

类型标注的主要价值：

- 帮助自己和他人读懂字段含义。
- 帮助编辑器自动补全。
- 帮助类型检查工具提前发现问题。

## 26. typing：Any、Dict、Callable

`typing` 是 Python 标准库里的类型标注工具模块。

### 26.1 Any 与 Dict

在 `08_human_approval_file_writer.py` 中：

- `from typing import Any, Dict`

含义：

| 类型 | 说明 |
| --- | --- |
| `Any` | 任意类型。 |
| `Dict` | 字典类型。 |

例子：

- `tool_call: Dict[str, Any]`

表示：

- `tool_call` 是一个字典。
- key 是字符串。
- value 可以是任意类型。

在 Python 3.9+ 也可以写成：

- `tool_call: dict[str, Any]`

### 26.2 Callable[[str], dict] 的完整含义

`Callable` 用来描述可调用对象的类型，常见的可调用对象就是函数。可以从标准库导入：`from typing import Callable`。

`run: Callable[[str], dict]` 表示：**`run` 预期保存一个可调用对象，可以传入一个字符串参数，调用后得到字典结果。**

| 片段 | 含义 |
| --- | --- |
| `run:` | 给字段或变量 `run` 添加类型标注。 |
| `Callable` | 描述“能够被调用”的对象，不是在这里创建或执行函数。 |
| 内层 `[str]` | 参数类型列表，预期调用时传入一个字符串。 |
| 最后的 `dict` | 返回值类型，预期调用后得到一个字典。 |
| 外层 `Callable[...]` | 把参数类型列表与返回值类型组合成完整的可调用类型。 |

通用格式：`Callable[[参数类型1, 参数类型2, ...], 返回值类型]`。

可以读成：“输入一个 `str`，通过这个函数处理，输出一个 `dict`”。内层 `[str]` 写的是参数的类型，**不是说传入一个字符串列表**；如果确实需要列表参数，应写 `Callable[[list[str]], dict]`。

### 26.3 对照函数定义：输入、输出与保存函数

下面是完整的基础案例，不依赖工具框架：

| 行号 | 代码 |
| --- | --- |
| 1 | `from typing import Callable` |
| 2 | `def clarify_page_size(requirement: str) -> dict:` |
| 3 | `····return {"questions": ["默认每页显示多少条？"] if "分页" in requirement else []}` |
| 4 | `run: Callable[[str], dict] = clarify_page_size` |
| 5 | `result = run("订单列表需要分页")` |
| 6 | `print(result)` |

输出是 `{'questions': ['默认每页显示多少条？']}`。

| 函数定义中的部分 | 对应的 Callable 部分 |
| --- | --- |
| `requirement: str` | `[str]`，表示传入字符串参数。 |
| `-> dict` | 最后的 `dict`，表示返回字典。 |

第 4 行没有调用函数：它把 `clarify_page_size` 函数本身保存到 `run`。第 5 行加上括号和参数，才真正执行函数并取得结果。

第 24 节的 `Tool` 数据类也是同一个原理：`Tool("补充分页问题", clarify_page_size)` 把函数保存到实例的 `run` 字段，`selected.run(需求文本)` 再调用它。`run` 是自定义字段名，不是 Python 内置的执行命令。

### 26.4 不同参数数量的写法

| 类型标注 | 预期调用方式与结果 |
| --- | --- |
| `Callable[[str], dict]` | 传入一个字符串，返回字典。 |
| `Callable[[str, int], bool]` | 依次传入字符串和整数，返回布尔值。 |
| `Callable[[], str]` | 不传参数，返回字符串。 |
| `Callable[[list[str]], dict]` | 传入一个字符串列表，返回字典。 |
| `Callable[..., dict]` | 不限定参数列表，但要求返回字典。 |

例如 `Callable[[str, int], bool]` 可以对应 `def check_text(text: str, max_length: int) -> bool:`，函数体写 `return len(text) <= max_length`。

这里的参数类型列表按顺序描述参数，不包含参数名。`dict` 只标明返回值是字典，不说明字典内部的键和值类型；需要更具体时，可以写 `Callable[[str], dict[str, list[str]]]`。

### 26.5 实际使用场景与 TypeScript 对照

| 使用场景 | 示例类型 | 用途 |
| --- | --- | --- |
| 工具注册 | `Callable[[str], dict]` | 保存执行函数，输入需求文本并返回结构化结果。 |
| 文本处理回调 | `Callable[[str], str]` | 接收清理或转换函数，把字符串转换成另一份字符串。 |
| 校验规则 | `Callable[[str], bool]` | 接收检查函数，返回是否通过。 |
| 事件处理 | `Callable[[dict], None]` | 接收处理事件的函数，传入事件字典，不要求返回业务数据。 |

如果熟悉 TypeScript，`run: Callable[[str], dict]` 大致对应 `run: (requirement: string) => Record<string, unknown>`。两者都描述函数输入和输出；这个 TypeScript 示例还限定了字典键为字符串，Python 中单独的 `dict` 没有这么具体。

### 26.6 类型标注的边界与常见误区

| 容易混淆的写法或说法 | 正确理解 |
| --- | --- |
| `run: Callable[[str], dict]` 会自动生成函数。 | 不会，它只是描述类型；需要另行提供实际函数。 |
| `run = clarify_page_size` | 保存函数本身，没有执行函数体。 |
| `run = clarify_page_size("需要分页")` | 立即执行函数，把返回的字典保存到 `run`；此时 `run` 不再是函数。 |
| 写了 `Callable`，运行时就会自动检查参数和返回值。 | 不会，类型标注主要供编辑器和静态类型检查工具使用。 |
| `Callable` 只能描述普通函数。 | 也可以描述其他可调用对象，例如绑定方法、实现了 `__call__()` 的实例。 |

大写的 `Callable` 与小写的 `callable()` 也不同：`Callable` 用于类型标注，Python 内置函数 `callable(obj)` 用来检查对象能否被调用。它不会检查参数、返回值类型，也不保证任意传参都能调用成功。

例如保存上面函数后，`callable(run)` 是 `True`；`callable({"questions": []})` 是 `False`，因为普通字典不能像函数一样加括号调用。

一句话记忆：**`Callable[[str], dict]` 描述“接收字符串、返回字典”的可调用对象；不带括号保存函数，带括号执行函数，类型标注本身不会执行或校验它。**

参考资料：[Python 3.11：Callable 类型标注](https://docs.python.org/zh-cn/3.11/library/typing.html#typing.Callable)。现代 Python 也支持从 `collections.abc` 导入 `Callable`；本节沿用现有 Demo 的 `typing` 导入写法。

## 27. Pydantic：BaseModel 和 Field

`pydantic` 不是 Python 自带语法，而是一个常用第三方库。它用于定义结构化数据，并在运行时做校验。

在 `08_human_approval_file_writer.py` 中：

- `from pydantic import BaseModel, Field`

`BaseModel` 用来定义数据结构：

| 行号 | 代码 |
| --- | --- |
| 1 | `class FileDraftInput(BaseModel):` |
| 2 | `····relative_path: str` |
| 3 | `····content: str` |
| 4 | `····reason: str` |

`Field` 用来给字段加说明：

- `relative_path: str = Field(description="要写入的相对路径，只允许写入 generated 目录")`

`model_validate_json()` 的作用：

- `FileDraftInput.model_validate_json(raw_result)`

含义：

1. 把 JSON 字符串解析成 Python 数据。
2. 校验字段是否符合 `FileDraftInput`。
3. 返回一个 `FileDraftInput` 对象。

校验成功后可以这样读取：

| 代码 | 含义 |
| --- | --- |
| `draft.relative_path` | 文件相对路径。 |
| `draft.content` | 文件内容。 |
| `draft.reason` | 写入原因。 |

## 28. 装饰器：@dataclass 和 @tool

装饰器是放在函数或类上面的一种包装语法。

常见格式：

- `@装饰器`
- `class SomeClass:`

或者：

- `@装饰器(...)`
- `def some_function():`

`@dataclass` 的作用：

- 把普通类包装成数据类。
- 自动生成初始化方法。

`@tool(args_schema=FileDraftInput)` 的作用：

- 把普通 Python 函数包装成 LangChain 工具。
- `args_schema=FileDraftInput` 表示工具参数必须符合 `FileDraftInput`。

在 `08_human_approval_file_writer.py` 中：

| 行号 | 代码 |
| --- | --- |
| 1 | `@tool(args_schema=FileDraftInput)` |
| 2 | `def create_file_draft(relative_path: str, content: str, reason: str) -> str:` |

关键点：

- `@tool` 本身不会执行函数。
- 它只是把函数注册成“模型可以调用的工具”。
- 真正执行工具的是 `.invoke(...)`。

## 29. pathlib.Path 和 resolve

`Path` 是 Python 里更现代的路径处理方式。

在 `08_human_approval_file_writer.py` 中：

- `PROJECT_ROOT = Path(__file__).parent`
- `OUTPUT_ROOT = PROJECT_ROOT / "generated"`
- `output_root = OUTPUT_ROOT.resolve()`

含义：

| 代码 | 说明 |
| --- | --- |
| `Path(__file__)` | 当前脚本文件路径。 |
| `.parent` | 当前脚本所在目录。 |
| `/ "generated"` | 拼接子目录。 |
| `.resolve()` | 转成规范化绝对路径，处理 `.`、`..`、软链接等。 |

为什么要用 `resolve()`：

- 用户或模型可能传入 `../xxx.py` 这种路径。
- 拼接后看起来在 `generated` 目录下。
- 但规范化后可能已经跑到目录外。
- `resolve()` 可以暴露真实目标路径，方便做安全检查。

危险路径例子：

- `relative_path = "../08_human_approval_file_writer.py"`

拼接后看起来像：

- `generated/../08_human_approval_file_writer.py`

规范化后会变成：

- `08_human_approval_file_writer.py`

这时后面的安全判断就能发现它越界了。

## 30. None、False、空列表的区别

这些值在 `if` 里都会被当成假：

| 值 | 在 if 中的真假 | 语义 |
| --- | --- | --- |
| `None` | 假 | 没有值。 |
| `False` | 假 | 明确的布尔假。 |
| `[]` | 假 | 空列表。 |
| `{}` | 假 | 空字典。 |
| `""` | 假 | 空字符串。 |
| `0` | 假 | 数字零。 |

推荐判断方式：

| 场景 | 推荐写法 |
| --- | --- |
| 判断是否没有值 | `if value is None:` |
| 判断布尔值是否为假 | `if not passed:` |
| 判断列表是否为空 | `if not results:` |
| 判断字符串是否为空 | `if not text:` |

### 30.1 Python None 与 JavaScript null、undefined

JavaScript 没有内置的 `none` 值；表达空值时通常使用 `null` 或 `undefined`。Python 使用 `None`，首字母必须大写。

| 值 | 常见含义与场景 |
| --- | --- |
| Python `None` | 表示没有值，例如 `value = None`，或函数没有返回具体结果。 |
| JS `null` | 通常由代码主动设置，明确表示空值，例如 `const value = null`。 |
| JS `undefined` | 例如变量声明后未赋值、读取不存在的普通对象属性、函数没有返回具体结果。 |

`None` 在语义上更接近 `null`，但也会出现在 JS 使用 `undefined` 的部分场景中，因此不能机械地一一替换。

函数默认返回值的区别：

| 场景 | Python | JavaScript |
| --- | --- | --- |
| 函数没有写 `return` | 默认返回 `None`。 | 默认返回 `undefined`。 |
| 写了 `return`，但后面没有值 | 返回 `None`。 | 返回 `undefined`。 |
| 显式返回空值 | `return None` | `return null` |
| 变量声明但未赋值 | 没有 JS `let value;` 这种普通变量声明写法；通常显式写 `value = None`。 | `let value;` 后，变量值为 `undefined`。 |

读取从未定义的变量时，Python 会报 `NameError`；JS 读取未声明的普通变量也会报 `ReferenceError`。JS 中“已声明但未赋值”与“未声明”要区分，不能认为所有情况都会自动得到空值。

### 30.2 怎样判断是不是 None

| 目的 | Python | JavaScript 对照 |
| --- | --- | --- |
| 判断明确的空值 | `value is None` | `value === null` |
| 判断不是该空值 | `value is not None` | `value !== null` |
| 单独判断 `undefined` | Python 没有对应的内置 `undefined` 值。 | `value === undefined`，前提是变量已声明。 |

Python 示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `value = None` |
| 2 | `if value is None:` |
| 3 | `····print("是 None")` |
| 4 | `else:` |
| 5 | `····print("不是 None")` |

`is None` 专门判断是不是 `None`。空列表、空字典、空字符串、数字零和 `False` 都不是 `None`：

| `value` | `value is None` | `value is not None` | `not value` |
| --- | --- | --- | --- |
| `None` | `True` | `False` | `True` |
| `[]` | `False` | `True` | `True` |
| `{}` | `False` | `True` | `True` |
| `""` | `False` | `True` | `True` |
| `0` | `False` | `True` | `True` |
| `False` | `False` | `True` | `True` |

所以 `if value is not None:` 会接受空字典 `{}`；`if value:` 则会跳过它。这两种判断分别回答“是否不是 None”和“是否为真值”，不能混用。`is` 的对象身份判断详见第 36 节。

### 30.3 空值与真假判断的跨语言区别

Python 的 `None`，以及 JS 的 `null`、`undefined`，在条件判断中都属于假值。但容器的规则不同：

| 数据 | Python 条件判断 | JavaScript 条件判断 |
| --- | --- | --- |
| 空列表 / 空数组 `[]` | 假值。 | 真值。 |
| 空字典 / 空对象 `{}` | 假值。 | 真值。 |

因此，Python 用 `if not items:` 判断空列表很常见；JS 判断数组是否为空通常检查 `items.length === 0`。两种语言的空容器都不等于它们各自的空值。

一句话记忆：**Python 用 `is None` 判断 None；JS 区分 `null` 与 `undefined`；“没有值”与“容器为空”是不同概念。**

## 31. 当前 Eval 脚本核心逻辑展开版

`07_eval_regression.py` 里的核心逻辑可以展开理解为：

| 步骤 | 代码 | 含义 |
| --- | --- | --- |
| 1 | `related_docs = rag_module.retrieve_context(case.question, chunks)` | 根据问题检索相关文档片段。 |
| 2 | `context = rag_module.build_context(related_docs)` | 把文档片段拼成上下文文本。 |
| 3 | `sources = set()` | 准备一个集合保存来源。 |
| 4 | `for doc in related_docs:` | 遍历检索结果。 |
| 5 | `····source = doc.metadata["source"]` | 取出每个文档片段的来源。 |
| 6 | `····sources.add(source)` | 把来源加入集合并自动去重。 |
| 7 | `has_expected_source = True` | 先假设来源命中。 |
| 8 | `for source in case.expected_sources:` | 遍历预期来源。 |
| 9 | `····if source not in sources:` | 如果某个预期来源没有命中。 |
| 10 | `········has_expected_source = False` | 标记来源检查失败。 |
| 11 | `········break` | 不再继续检查来源。 |
| 12 | `has_expected_terms = True` | 先假设关键词命中。 |
| 13 | `for term in case.expected_terms:` | 遍历预期关键词。 |
| 14 | `····if term not in context:` | 如果某个关键词不在上下文里。 |
| 15 | `········has_expected_terms = False` | 标记关键词检查失败。 |
| 16 | `········break` | 不再继续检查关键词。 |
| 17 | `passed = has_expected_source and has_expected_terms` | 来源和关键词都满足才通过。 |
| 18 | `return passed` | 返回评测结果。 |

对应的简洁写法：

| 代码 | 含义 |
| --- | --- |
| `sources = {doc.metadata["source"] for doc in related_docs}` | 提取来源并去重。 |
| `has_expected_source = all(source in sources for source in case.expected_sources)` | 检查预期来源是否全部命中。 |
| `has_expected_terms = all(term in context for term in case.expected_terms)` | 检查预期关键词是否全部出现。 |
| `passed = has_expected_source and has_expected_terms` | 两个条件都满足才通过。 |

## 32. 阅读陌生 Python 语法的套路

看到陌生语法时，按这个顺序拆：

1. 找赋值左边：这个变量最终保存什么？
2. 找最外层结构：是列表 `[]`、集合 `{}`、函数调用 `xxx()`，还是条件判断 `if`？
3. 如果有 `for ... in ...`，先看它在遍历什么。
4. 如果有 `if`，再看过滤条件或分支条件是什么。
5. 如果有 `all` / `any` / `sum`，想象它拿到的是一串值，再判断或统计。

例子：

- `has_expected_terms = all(term in context for term in case.expected_terms)`

拆解：

| 部分 | 说明 |
| --- | --- |
| `has_expected_terms` | 最终保存一个布尔值。 |
| `all(...)` | 要求里面所有判断都为真。 |
| `for term in case.expected_terms` | 遍历预期关键词。 |
| `term in context` | 判断关键词是否出现在上下文里。 |
| 整体含义 | 所有预期关键词是否都出现在 `context` 中。 |

## 33. 小练习

练习 1：判断来源是否全部命中。

| 代码 | 结果 |
| --- | --- |
| `sources = {"a.md", "b.md"}` | 定义实际命中来源。 |
| `expected_sources = ["a.md"]` | 定义预期来源。 |
| `all(source in sources for source in expected_sources)` | `True` |

练习 2：有一个来源没命中。

| 代码 | 结果 |
| --- | --- |
| `sources = {"a.md", "b.md"}` | 定义实际命中来源。 |
| `expected_sources = ["a.md", "c.md"]` | `c.md` 没命中。 |
| `all(source in sources for source in expected_sources)` | `False` |

练习 3：判断关键词是否全部出现。

| 代码 | 结果 |
| --- | --- |
| `context = "Button 支持 primary、secondary、danger 三种类型。"` | 上下文文本。 |
| `terms = ["primary", "danger"]` | 预期关键词。 |
| `all(term in context for term in terms)` | `True` |

练习 4：统计 Eval 通过数量。

| 代码 | 结果 |
| --- | --- |
| `results = [True, True, False, True]` | 4 条评测结果。 |
| `sum(results)` | `3` |
| `len(results)` | `4` |
| `f"Eval 结果：{sum(results)}/{len(results)} 通过"` | `Eval 结果：3/4 通过` |

## 34. 当前最值得优先掌握的语法

优先级建议：

1. `list`、`set`、`dict` 的基本使用。
2. `for` 循环和 `if` 判断。
3. 函数定义、参数、返回值。
4. `len()`、`sum()`、`all()`、`any()`、`sorted()`、`print()`。
5. 列表推导式、集合推导式、生成器表达式。
6. `dataclass` 和简单类型标注。
7. `pydantic` 的 `BaseModel`、`Field`、`model_validate_json()`。
8. 装饰器语法，例如 `@dataclass`、`@tool(...)`。

对当前 Agent 学习最有帮助的是：

- 能读懂数据从哪里来。
- 能读懂循环里每一步处理了什么。
- 能读懂布尔判断为什么通过或失败。
- 能把简洁写法还原成普通 `for` 循环。
- 能区分“模型生成调用请求”和“Python 真正执行工具”。

## 35. 逻辑运算：and、or、not

逻辑运算用于组合多个判断条件。

| Python | JavaScript | 含义 |
| --- | --- | --- |
| `a and b` | `a && b` | 两个条件都为真，整体才为真。 |
| `a or b` | `a || b` | 至少一个条件为真，整体就为真。 |
| `not a` | `!a` | 对条件取反。 |

在 `07_eval_regression.py` 中：

- `passed = has_expected_source and has_expected_terms`

含义：

| `has_expected_source` | `has_expected_terms` | `passed` |
| --- | --- | --- |
| `True` | `True` | `True` |
| `True` | `False` | `False` |
| `False` | `True` | `False` |
| `False` | `False` | `False` |

也就是说：来源命中，并且关键词也命中，这条 Eval 才算通过。

常见例子：

| 代码 | 含义 |
| --- | --- |
| `if user and user.is_active:` | 用户存在，并且用户是活跃状态。 |
| `if error or not result:` | 有错误，或者没有结果。 |
| `if not os.getenv("OPENAI_API_KEY"):` | 没有配置模型 Key。 |

## 36. 比较运算：==、!=、is、is not

比较运算用于判断两个值之间的关系。

| Python | JavaScript | 含义 |
| --- | --- | --- |
| `a == b` | `a === b` | 值是否相等。 |
| `a != b` | `a !== b` | 值是否不相等。 |
| `a > b` | `a > b` | 是否大于。 |
| `a >= b` | `a >= b` | 是否大于等于。 |
| `a < b` | `a < b` | 是否小于。 |
| `a <= b` | `a <= b` | 是否小于等于。 |

`is` 用来判断是不是同一个对象，最常见用法是判断 `None`：

| 推荐写法 | 不推荐写法 | 说明 |
| --- | --- | --- |
| `if value is None:` | `if value == None:` | 判断是否没有值。 |
| `if value is not None:` | `if value != None:` | 判断是否有值。 |

为什么判断 `None` 推荐用 `is`：

- `None` 是 Python 中表示“没有值”的特殊单例对象。
- `value is None` 的语义更准确。
- 这也是 Python 社区最常见写法。

注意：

- 判断普通数字、字符串是否相等，用 `==`。
- 判断是否是 `None`，用 `is None`。

## 37. try / except / finally 异常处理

异常处理用于防止程序因为某一步失败而直接崩溃。

基本结构：

| 行号 | 代码 |
| --- | --- |
| 1 | `try:` |
| 2 | `····result = risky_operation()` |
| 3 | `except Exception as error:` |
| 4 | `····print(f"执行失败：{error}")` |

含义：

- `try`：尝试执行可能失败的代码。
- `except`：如果 `try` 里的代码报错，就进入这里。
- `Exception as error`：把错误对象保存到变量 `error`。

在 `08_human_approval_file_writer.py` 中：

| 行号 | 代码 |
| --- | --- |
| 1 | `try:` |
| 2 | `····draft = parse_draft(raw_result)` |
| 3 | `except Exception as error:` |
| 4 | `····print(f"文件草稿解析失败：{type(error).__name__}: {error}")` |
| 5 | `····continue` |

含义：

- 如果 `parse_draft(raw_result)` 成功，就得到 `draft`。
- 如果 JSON 不合法或字段不符合要求，就打印错误，并跳过当前工具调用。

`finally` 表示无论成功还是失败都会执行：

| 行号 | 代码 |
| --- | --- |
| 1 | `try:` |
| 2 | `····print("执行主要逻辑")` |
| 3 | `except Exception as error:` |
| 4 | `····print(error)` |
| 5 | `finally:` |
| 6 | `····print("收尾逻辑")` |

常见用途：

- 关闭文件。
- 释放连接。
- 打印收尾日志。

## 38. with 上下文管理器

`with` 用于管理需要“打开后关闭”的资源，比如文件、网络连接、锁。

文件读取常见写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `with open("README.md", "r", encoding="utf-8") as file:` |
| 2 | `····content = file.read()` |

含义：

- `open(...)` 打开文件。
- `as file` 把打开后的文件对象命名为 `file`。
- 缩进块执行完后，Python 自动关闭文件。

不用 `with` 时，需要自己关闭：

| 行号 | 代码 |
| --- | --- |
| 1 | `file = open("README.md", "r", encoding="utf-8")` |
| 2 | `content = file.read()` |
| 3 | `file.close()` |

推荐使用 `with`，因为即使中间出错，也更容易保证文件被关闭。

在当前项目中，很多地方使用 `Path.read_text()` 和 `Path.write_text()`，它们把常见文件读写封装得更简单，所以不一定需要直接写 `with open(...)`。

## 39. Path 常见文件操作

`Path` 来自标准库 `pathlib`，用于处理文件路径。

| 代码 | 含义 |
| --- | --- |
| `path = Path("data/kb/button.md")` | 创建一个路径对象。 |
| `path.exists()` | 判断路径是否存在。 |
| `path.is_file()` | 判断是否是文件。 |
| `path.is_dir()` | 判断是否是目录。 |
| `path.parent` | 获取父目录。 |
| `path.name` | 获取文件名。 |
| `path.suffix` | 获取后缀名，例如 `.md`。 |
| `path.read_text(encoding="utf-8")` | 读取文本文件内容。 |
| `path.write_text(content, encoding="utf-8")` | 写入文本文件内容。 |
| `path.mkdir(parents=True, exist_ok=True)` | 创建目录，父目录不存在也一起创建。 |
| `path.resolve()` | 转成规范化绝对路径。 |

在 `08_human_approval_file_writer.py` 中：

- `target_path.parent.mkdir(parents=True, exist_ok=True)`
- `target_path.write_text(draft.content, encoding="utf-8")`

含义：

1. 先确保目标文件所在目录存在。
2. 再把内容写入目标文件。

注意：

- `write_text()` 会真正修改磁盘文件。
- 所以项目里在写文件前加了人工确认和路径安全检查。

## 40. 函数参数：默认参数、关键字参数、*args、**kwargs

函数参数有几种常见形式。

普通参数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def add(a, b):` |
| 2 | `····return a + b` |

调用：

- `add(1, 2)`

默认参数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def greet(name, prefix="你好"):` |
| 2 | `····return f"{prefix}，{name}"` |

调用：

| 代码 | 结果 |
| --- | --- |
| `greet("Tom")` | `你好，Tom` |
| `greet("Tom", prefix="Hello")` | `Hello，Tom` |

关键字参数：

- `greet(name="Tom", prefix="Hello")`

优点：

- 调用时更清楚每个值传给哪个参数。
- 参数顺序不容易搞错。

`*args` 表示接收任意数量的位置参数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def show_args(*args):` |
| 2 | `····print(args)` |

调用：

- `show_args(1, 2, 3)`
- `args` 会是 `(1, 2, 3)`

`**kwargs` 表示接收任意数量的关键字参数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def show_kwargs(**kwargs):` |
| 2 | `····print(kwargs)` |

调用：

- `show_kwargs(name="Tom", age=18)`
- `kwargs` 会是 `{"name": "Tom", "age": 18}`

学习阶段先掌握普通参数、默认参数、关键字参数即可。

## 41. return、break、continue、pass

这几个关键字都用于控制代码执行流程。

| 关键字 | 含义 | 常见位置 |
| --- | --- | --- |
| `return` | 从函数返回结果，并结束函数。 | 函数内部。 |
| `break` | 结束当前循环。 | `for` / `while` 循环内部。 |
| `continue` | 跳过本轮循环，进入下一轮。 | `for` / `while` 循环内部。 |
| `pass` | 什么都不做，占位用。 | 函数、类、if 分支内部。 |

`return` 示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `def is_even(number):` |
| 2 | `····return number % 2 == 0` |

`break` 示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `for number in [1, 2, 3, 4]:` |
| 2 | `····if number == 3:` |
| 3 | `········break` |
| 4 | `····print(number)` |

输出：

- `1`
- `2`

`continue` 示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `for number in [1, 2, 3, 4]:` |
| 2 | `····if number == 3:` |
| 3 | `········continue` |
| 4 | `····print(number)` |

输出：

- `1`
- `2`
- `4`

`pass` 示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `def todo_function():` |
| 2 | `····pass` |

含义：先占一个位置，后续再实现。

## 42. range、enumerate、zip

这三个函数经常和 `for` 循环一起使用。

`range()` 用来生成数字序列：

| 代码 | 产生的值 |
| --- | --- |
| `range(3)` | `0`、`1`、`2` |
| `range(1, 4)` | `1`、`2`、`3` |
| `range(0, 6, 2)` | `0`、`2`、`4` |

示例：

| 行号 | 代码 |
| --- | --- |
| 1 | `for index in range(3):` |
| 2 | `····print(index)` |

`enumerate()` 用来同时拿到索引和值：

| 行号 | 代码 |
| --- | --- |
| 1 | `items = ["a", "b", "c"]` |
| 2 | `for index, item in enumerate(items):` |
| 3 | `····print(index, item)` |

输出：

| index | item |
| --- | --- |
| `0` | `a` |
| `1` | `b` |
| `2` | `c` |

`zip()` 用来同时遍历多个列表：

| 行号 | 代码 |
| --- | --- |
| 1 | `names = ["Tom", "Jerry"]` |
| 2 | `ages = [18, 20]` |
| 3 | `for name, age in zip(names, ages):` |
| 4 | `····print(name, age)` |

输出：

| name | age |
| --- | --- |
| `Tom` | `18` |
| `Jerry` | `20` |

## 43. 切片和索引

索引用于读取单个元素，切片用于读取一段元素。

假设：

- `items = ["a", "b", "c", "d", "e"]`

索引：

| 代码 | 结果 |
| --- | --- |
| `items[0]` | `"a"` |
| `items[1]` | `"b"` |
| `items[-1]` | `"e"` |
| `items[-2]` | `"d"` |

切片：

| 代码 | 结果 |
| --- | --- |
| `items[0:3]` | `["a", "b", "c"]` |
| `items[:3]` | `["a", "b", "c"]` |
| `items[2:]` | `["c", "d", "e"]` |
| `items[1:4]` | `["b", "c", "d"]` |
| `items[:]` | 复制整个列表。 |

规律：

- `items[start:end]` 包含 `start`，不包含 `end`。
- `items[0:3]` 取索引 `0`、`1`、`2`。
- 负数索引从末尾开始数。

字符串也支持索引和切片：

| 代码 | 结果 |
| --- | --- |
| `"hello"[0]` | `"h"` |
| `"hello"[:2]` | `"he"` |

## 44. 元组 tuple 和解包

元组和列表类似，也能保存多个值，但通常用于表示固定结构的数据。

| 类型 | 示例 | 是否常修改 |
| --- | --- | --- |
| `list` | `[1, 2, 3]` | 常用于可变列表。 |
| `tuple` | `(1, 2, 3)` | 常用于固定组合。 |

元组示例：

- `point = (10, 20)`

读取：

| 代码 | 结果 |
| --- | --- |
| `point[0]` | `10` |
| `point[1]` | `20` |

解包语法：

| 代码 | 含义 |
| --- | --- |
| `x, y = point` | 把 `point` 里的两个值分别赋给 `x` 和 `y`。 |

函数可以返回多个值，本质上通常是返回一个元组：

| 行号 | 代码 |
| --- | --- |
| 1 | `def get_user():` |
| 2 | `····return "Tom", 18` |
| 3 | `name, age = get_user()` |

执行后：

| 变量 | 值 |
| --- | --- |
| `name` | `"Tom"` |
| `age` | `18` |

在循环中也常见解包：

- `for index, item in enumerate(items):`
- `for name, age in zip(names, ages):`

## 45. 列表常用方法

列表常用方法如下。

| 方法 | 示例 | 含义 |
| --- | --- | --- |
| `append()` | `items.append("a")` | 在末尾追加一个元素。 |
| `extend()` | `items.extend(["b", "c"])` | 把另一个列表的元素追加进来。 |
| `remove()` | `items.remove("a")` | 删除第一个匹配的元素。 |
| `pop()` | `items.pop()` | 删除并返回最后一个元素。 |
| `sort()` | `items.sort()` | 原地排序，会修改原列表。 |
| `count()` | `items.count("a")` | 统计某个元素出现次数。 |
| `index()` | `items.index("a")` | 查找某个元素的索引。 |

`sorted(items)` 和 `items.sort()` 的区别：

| 写法 | 是否修改原列表 | 返回值 |
| --- | --- | --- |
| `sorted(items)` | 不修改 | 返回新列表。 |
| `items.sort()` | 修改原列表 | 返回 `None`。 |

学习阶段建议：

- 想保留原列表，用 `sorted(items)`。
- 明确要修改原列表，用 `items.sort()`。

## 46. 字典常用方法

字典常用方法如下。

| 方法 | 示例 | 含义 |
| --- | --- | --- |
| `get()` | `user.get("name")` | 获取 key 对应的值，不存在时返回 `None`。 |
| `keys()` | `user.keys()` | 获取所有 key。 |
| `values()` | `user.values()` | 获取所有 value。 |
| `items()` | `user.items()` | 获取所有 key-value 对。 |
| `update()` | `user.update({"age": 18})` | 更新字典。 |
| `pop()` | `user.pop("name")` | 删除 key，并返回对应 value。 |

遍历字典 key：

| 行号 | 代码 |
| --- | --- |
| 1 | `for key in user:` |
| 2 | `····print(key)` |

遍历 key 和 value：

| 行号 | 代码 |
| --- | --- |
| 1 | `for key, value in user.items():` |
| 2 | `····print(key, value)` |

和 JavaScript 对照：

| Python | JavaScript |
| --- | --- |
| `user.keys()` | `Object.keys(user)` |
| `user.values()` | `Object.values(user)` |
| `user.items()` | `Object.entries(user)` |

## 47. json.dumps 和 json.loads

`json` 是 Python 标准库，用于处理 JSON 数据。

常见导入：

- `import json`

`json.dumps()`：把 Python 数据转成 JSON 字符串。

| 代码 | 含义 |
| --- | --- |
| `json.dumps({"name": "Tom"})` | 转成 JSON 字符串。 |
| `json.dumps(data, ensure_ascii=False)` | 中文不要转成 Unicode 转义。 |
| `json.dumps(data, indent=2)` | 输出更容易阅读的缩进格式。 |

`json.loads()`：把 JSON 字符串转成 Python 数据。

| 代码 | 含义 |
| --- | --- |
| `json.loads(raw_text)` | 把 JSON 字符串解析成字典或列表。 |

在 `08_human_approval_file_writer.py` 中：

- `json.dumps({...}, ensure_ascii=False, indent=2)`

含义：

1. 工具函数返回的是字符串。
2. 但字符串内容是标准 JSON。
3. 后面可以用 Pydantic 的 `model_validate_json()` 解析并校验。

和 JavaScript 对照：

| Python | JavaScript | 含义 |
| --- | --- | --- |
| `json.dumps(data)` | `JSON.stringify(data)` | 对象转 JSON 字符串。 |
| `json.loads(text)` | `JSON.parse(text)` | JSON 字符串转对象。 |

## 48. os.getenv 和环境变量

环境变量常用于保存配置和敏感信息，例如 API Key。

常见导入：

- `import os`

读取环境变量：

| 代码 | 含义 |
| --- | --- |
| `os.getenv("OPENAI_API_KEY")` | 读取模型 Key。 |
| `os.getenv("OPENAI_MODEL", "gpt-4o-mini")` | 没有配置时使用默认值。 |

在当前项目中：

- `bool(os.getenv("OPENAI_API_KEY"))`

含义：

- 如果环境变量存在且不是空字符串，结果是 `True`。
- 如果没配置，结果是 `False`。

常见判断：

| 代码 | 含义 |
| --- | --- |
| `if not os.getenv("OPENAI_API_KEY"):` | 没有配置 Key。 |
| `if os.getenv("OPENAI_API_KEY"):` | 已经配置 Key。 |

为什么 API Key 放环境变量：

- 避免写死在代码里。
- 避免提交到 Git。
- 不同环境可以使用不同配置。

## 49. import 的几种写法

`import` 用于导入模块或模块里的对象。

普通导入：

| 代码 | 使用方式 |
| --- | --- |
| `import os` | `os.getenv("OPENAI_API_KEY")` |
| `import json` | `json.dumps(data)` |

从模块导入具体对象：

| 代码 | 使用方式 |
| --- | --- |
| `from pathlib import Path` | `Path("README.md")` |
| `from dataclasses import dataclass` | `@dataclass` |

起别名：

| 代码 | 使用方式 |
| --- | --- |
| `import pandas as pd` | `pd.DataFrame(...)` |
| `import numpy as np` | `np.array(...)` |

动态导入：

| 代码 | 含义 |
| --- | --- |
| `import importlib` | 导入动态导入模块。 |
| `rag_module = importlib.import_module("04_rag_qa")` | 按字符串导入 `04_rag_qa.py`。 |

为什么当前项目用 `importlib.import_module("04_rag_qa")`：

- 文件名 `04_rag_qa.py` 以数字开头。
- Python 不能直接写 `import 04_rag_qa`。
- 所以使用 `importlib` 按字符串导入。

## 50. 普通 class、self、__init__

`class` 用于定义类。类可以理解为一种对象模板。

普通类写法：

| 行号 | 代码 |
| --- | --- |
| 1 | `class User:` |
| 2 | `····def __init__(self, name: str, age: int):` |
| 3 | `········self.name = name` |
| 4 | `········self.age = age` |

创建对象：

| 代码 | 含义 |
| --- | --- |
| `user = User("Tom", 18)` | 创建一个 `User` 对象。 |
| `user.name` | 读取对象的 `name` 属性。 |
| `user.age` | 读取对象的 `age` 属性。 |

`self` 是什么：

- `self` 表示当前这个对象自己。
- `self.name = name` 表示把参数 `name` 保存到当前对象的 `name` 属性上。
- 普通实例方法的第一个参数通常写 `self`；使用 `@classmethod` 的类方法通常写 `cls`。

`对象.方法(...)`、`self.model.complete(...)`、不带括号的方法引用等写法，集中见第 69 节；实际项目中的常见例子见第 70 节。

`__init__` 是什么：

- 创建对象时自动执行的初始化方法。
- 类似 JavaScript class 里的 `constructor`。

Python 与 JavaScript 对照：

| Python | JavaScript |
| --- | --- |
| `class User:` | `class User {}` |
| `def __init__(self, name):` | `constructor(name) {}` |
| `self.name = name` | `this.name = name` |
| `user.name` | `user.name` |

`@dataclass` 和普通 class 的关系：

- 普通 class：需要自己写 `__init__`。
- `@dataclass`：自动帮你生成 `__init__`。
- 如果类主要只是保存数据，用 `@dataclass` 更省代码。

## 51. 模块、包和 __name__

一个 `.py` 文件就是一个模块。

例子：

| 文件 | 模块名 |
| --- | --- |
| `07_eval_regression.py` | `07_eval_regression` |
| `08_human_approval_file_writer.py` | `08_human_approval_file_writer` |

包通常是一个目录，里面包含多个模块。

`__name__` 是 Python 自动提供的特殊变量。

| 场景 | `__name__` 的值 |
| --- | --- |
| 直接运行当前文件 | `"__main__"` |
| 被其他文件 import | 模块名。 |

所以常见写法是：

| 行号 | 代码 |
| --- | --- |
| 1 | `if __name__ == "__main__":` |
| 2 | `····main()` |

含义：

- 直接运行这个文件时，执行 `main()`。
- 被其他文件导入时，不自动执行 `main()`。

为什么这很重要：

- 测试文件 import 练习脚本时，不希望脚本主流程自动运行。
- 只希望复用里面的函数。

## 52. lambda 匿名函数

`lambda` 用于定义很短的小函数。

普通函数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def double(x):` |
| 2 | `····return x * 2` |

`lambda` 写法：

- `double = lambda x: x * 2`

调用：

- `double(3)` 结果是 `6`

常见使用场景：排序时指定 key。

| 代码 | 含义 |
| --- | --- |
| `items.sort(key=lambda item: item["score"])` | 按每个元素的 `score` 字段排序。 |

和 JavaScript 对照：

| Python | JavaScript |
| --- | --- |
| `lambda x: x * 2` | `(x) => x * 2` |

学习阶段建议：

- 能看懂即可。
- 复杂逻辑不要硬写 `lambda`，用普通 `def` 更清楚。

## 53. while 循环

`while` 表示只要条件成立，就一直循环。

基本格式：

| 行号 | 代码 |
| --- | --- |
| 1 | `count = 0` |
| 2 | `while count < 3:` |
| 3 | `····print(count)` |
| 4 | `····count = count + 1` |

输出：

- `0`
- `1`
- `2`

注意：

- `while` 条件一直为真时，会造成死循环。
- 写 `while` 时要确认循环内部会改变条件。

常见退出方式：

| 代码 | 含义 |
| --- | --- |
| `break` | 立即退出循环。 |
| `continue` | 跳过本轮，进入下一轮。 |

在 Agent 脚本里，`for` 循环更常见；`while` 通常用于命令行交互、轮询、重试等场景。

## 54. assert 断言

`assert` 用来声明“这里应该为真”。

基本写法：

- `assert passed`

如果 `passed` 是 `True`，程序继续执行。

如果 `passed` 是 `False`，程序报 `AssertionError`。

带错误信息：

- `assert passed, "评测应该通过"`

在测试中常见：

| 代码 | 含义 |
| --- | --- |
| `assert result == expected` | 检查实际结果是否等于预期结果。 |
| `assert "source" in metadata` | 检查字典里是否包含 `source`。 |
| `assert len(results) == 4` | 检查结果数量是否为 4。 |

注意：

- `assert` 适合测试和开发期检查。
- 生产逻辑里不要把关键业务校验只依赖 `assert`。

## 55. 真实项目源码语法：list(map(lambda ...))

在 MaxKB 源码里看到的这句：

| 行号 | 代码 |
| --- | --- |
| 1 | `exit_list = list(` |
| 2 | `····map(lambda p: exist(request.auth.role_list, request.auth.permission_list, p, request, **kwargs),` |
| 3 | `········permission))` |

可以先翻译成普通循环：

| 行号 | 代码 |
| --- | --- |
| 1 | `exit_list = []` |
| 2 | `for p in permission:` |
| 3 | `····result = exist(request.auth.role_list, request.auth.permission_list, p, request, **kwargs)` |
| 4 | `····exit_list.append(result)` |

含义：

- `permission` 里有多个权限条件。
- `map(...)` 负责逐个遍历这些权限条件。
- `lambda p: ...` 表示对每一个权限条件 `p` 执行一次检查。
- `exist(...)` 负责判断当前用户是否满足这个权限条件。
- `list(...)` 把所有判断结果收集成列表。

结果可能是：

| 代码 | 含义 |
| --- | --- |
| `exit_list = [True, False, False]` | 三个权限条件里，第一个满足。 |
| `exit_list = [False, False, False]` | 所有权限条件都不满足。 |
| `exit_list = [True, True, False]` | 前两个权限条件满足。 |

## 56. list 的两种常见用法

`list` 在源码里常见两种形态。

第一种：列表字面量，用 `[]`。

| 代码 | 含义 |
| --- | --- |
| `[TokenAuth]` | 一个列表，里面放了 `TokenAuth` 这个类对象。 |
| `[1, 2, 3]` | 一个列表，里面放了 3 个数字。 |
| `["read", "write"]` | 一个列表，里面放了 2 个字符串。 |

第二种：`list(...)` 函数，把可迭代对象转换成列表。

| 代码 | 含义 |
| --- | --- |
| `list(map(lambda x: x * 2, [1, 2, 3]))` | 得到 `[2, 4, 6]`。 |
| `list("abc")` | 得到 `["a", "b", "c"]`。 |
| `list(queryset)` | 把 Django 查询结果转成普通列表。 |

注意：

- `[TokenAuth]` 是直接创建列表。
- `list(map(...))` 是先计算 `map(...)`，再转成列表。
- `list` 是 Python 内置函数；`List[str]` 是类型标注，两者不是一回事。

## 57. map、lambda、for 循环的对应关系

`map(func, items)` 的意思是：对 `items` 里的每一项都执行 `func`。

示例：

| 代码 | 结果 |
| --- | --- |
| `list(map(lambda x: x * 2, [1, 2, 3]))` | `[2, 4, 6]` |

等价循环：

| 行号 | 代码 |
| --- | --- |
| 1 | `result = []` |
| 2 | `for x in [1, 2, 3]:` |
| 3 | `····result.append(x * 2)` |

`lambda x: x * 2` 是匿名函数，等价于：

| 行号 | 代码 |
| --- | --- |
| 1 | `def double(x):` |
| 2 | `····return x * 2` |

所以：

| 代码 | 含义 |
| --- | --- |
| `map(lambda x: x * 2, items)` | 遍历 `items`，每个 `x` 返回 `x * 2`。 |
| `map(lambda p: exist(..., p, ...), permission)` | 遍历 `permission`，每个 `p` 调用一次 `exist(...)`。 |

学习阶段建议：

- 看到 `map(lambda...)`，先改写成 `for` 循环理解。
- 如果 `lambda` 里逻辑很长，用普通 `def` 更清楚。
- 项目代码里为了简洁会用 `map(lambda...)`，但新代码不一定要模仿。

## 58. exist 不是 Python 语法

`exist` 不是 Python 关键字，也不是内置函数。

它只是这个项目自己定义的普通函数名：

| 行号 | 代码 |
| --- | --- |
| 1 | `def exist(user_role, user_permission, permission, request, **kwargs):` |

所以这句：

| 代码 | 含义 |
| --- | --- |
| `exist(request.auth.role_list, request.auth.permission_list, p, request, **kwargs)` | 调用项目里的 `exist` 函数，判断当前用户是否拥有某个权限或角色。 |

参数拆开看：

| 参数 | 含义 |
| --- | --- |
| `request.auth.role_list` | 当前用户拥有的角色列表。 |
| `request.auth.permission_list` | 当前用户拥有的权限列表。 |
| `p` | 当前正在检查的某一个权限条件。 |
| `request` | 当前 HTTP 请求对象。 |
| `**kwargs` | 额外上下文，比如 `workspace_id`、`knowledge_id`。 |

源码阅读时判断一个名字是不是语法：

| 情况 | 怎么判断 |
| --- | --- |
| `def exist(...)` | 说明 `exist` 是当前文件定义的函数。 |
| `from xxx import exist` | 说明 `exist` 是从其他文件导入的函数。 |
| `exist(...)` | 说明正在调用这个函数。 |

所以不要把所有陌生名字都当成 Python 语法。很多名字只是项目作者起的函数名、类名、变量名。

## 59. *permission 和 **kwargs 在这段代码里的意思

这段函数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def is_permissions(*permission, compare=CompareConstants.OR):` |

`*permission` 表示接收任意多个位置参数。

调用：

| 代码 | 函数内部的值 |
| --- | --- |
| `is_permissions(A)` | `permission == (A,)` |
| `is_permissions(A, B, C)` | `permission == (A, B, C)` |

注意：

- `permission` 虽然名字是单数，但因为前面有 `*`，所以它在函数内部是一个元组。
- `for p in permission` 就是在遍历这个元组。

这段函数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def get_is_permissions(request, **kwargs):` |

`**kwargs` 表示接收任意多个关键字参数。

调用：

| 代码 | 函数内部的值 |
| --- | --- |
| `get_is_permissions(request, workspace_id="w1")` | `kwargs == {"workspace_id": "w1"}` |
| `get_is_permissions(request, workspace_id="w1", knowledge_id="k1")` | `kwargs == {"workspace_id": "w1", "knowledge_id": "k1"}` |

再传给别的函数时：

| 代码 | 等价理解 |
| --- | --- |
| `exist(..., **kwargs)` | 把 `kwargs` 展开成 `workspace_id="w1"` 这类参数。 |

## 60. 返回函数本身：return is_permissions

这里最后一行是：

| 代码 | 含义 |
| --- | --- |
| `return is_permissions` | 返回 `is_permissions` 这个函数本身。 |

注意不是：

| 代码 | 含义 |
| --- | --- |
| `return is_permissions()` | 立刻执行 `is_permissions`，返回执行结果。 |

所以这段：

| 行号 | 代码 |
| --- | --- |
| 1 | `checker = get_is_permissions(request, workspace_id=workspace_id)` |
| 2 | `is_import_tool = checker(A, B, C)` |

等价于项目里的连写：

| 代码 |
| --- |
| `is_import_tool = get_is_permissions(request, workspace_id=workspace_id)(A, B, C)` |

理解成两步：

1. `get_is_permissions(...)` 先绑定 `request` 和 `workspace_id`。
2. 返回的 `checker` 再检查 `A/B/C` 这些权限。

## 61. any、all 和三元表达式

这句：

| 代码 |
| --- |
| `return any(exit_list) if compare == CompareConstants.OR else all(exit_list)` |

是 Python 三元表达式。

等价于：

| 行号 | 代码 |
| --- | --- |
| 1 | `if compare == CompareConstants.OR:` |
| 2 | `····return any(exit_list)` |
| 3 | `else:` |
| 4 | `····return all(exit_list)` |

`any` 和 `all`：

| 代码 | 结果 | 含义 |
| --- | --- | --- |
| `any([False, True, False])` | `True` | 只要有一个满足即可。 |
| `all([False, True, False])` | `False` | 必须全部满足。 |
| `all([True, True])` | `True` | 全部满足。 |

在权限场景里：

| compare | 含义 |
| --- | --- |
| `CompareConstants.OR` | 任意一个权限满足即可放行。 |
| 非 `OR`，通常是 `AND` | 所有权限都满足才放行。 |

## 62. 类、类对象和列表中放类

这句：

| 代码 |
| --- |
| `authentication_classes = [TokenAuth]` |

里面的 `TokenAuth` 是类对象，不是字符串，也不是函数调用。

对比：

| 写法 | 含义 |
| --- | --- |
| `TokenAuth` | 类对象本身。 |
| `TokenAuth()` | 创建一个 `TokenAuth` 实例。 |
| `[TokenAuth]` | 创建列表，列表里放这个类对象。 |

DRF 会读取这个列表，然后自己实例化：

| 行号 | 伪代码 |
| --- | --- |
| 1 | `for auth_class in authentication_classes:` |
| 2 | `····authenticator = auth_class()` |
| 3 | `····authenticator.authenticate(request)` |

所以源码里看起来没有直接调用 `TokenAuth()`，但框架会按约定读取 `authentication_classes`。

同类写法：

| 代码 | 含义 |
| --- | --- |
| `parser_classes = [MultiPartParser]` | 告诉 DRF 用 `MultiPartParser` 解析上传文件。 |
| `authentication_classes = [TokenAuth]` | 告诉 DRF 用 `TokenAuth` 做身份认证。 |

## 63. 装饰器和 raise 也是这次源码阅读的重点

装饰器：

| 代码 | 含义 |
| --- | --- |
| `@has_permissions(...)` | 给下面的接口方法加权限检查。 |
| `@log(...)` | 给下面的接口方法加操作日志。 |
| `@transaction.atomic` | 给下面的方法加数据库事务。 |

装饰器等价理解：

| 写法 | 等价理解 |
| --- | --- |
| `@has_permissions(A)` + `def post(...): ...` | `post = has_permissions(A)(post)` |

`raise`：

| 代码 | 含义 |
| --- | --- |
| `raise AppAuthenticationFailed(1003, "Not logged in")` | 抛出异常，中断当前流程。 |

`return` 和 `raise` 的区别：

| 写法 | 含义 |
| --- | --- |
| `return value` | 正常结束函数，返回一个值。 |
| `raise error` | 异常结束函数，把错误交给上层处理。 |

在接口源码里：

- `return result.success(...)` 表示正常返回。
- `raise AppAuthenticationFailed(...)` 表示认证失败，后续业务不执行。
- `raise AppUnauthorizedFailed(...)` 表示权限失败，后续业务不执行。

## 64. 当前文档新增语法的学习顺序

建议按这个顺序继续学：

1. `and` / `or` / `not`，先理解多个条件怎么组合。
2. `==` / `!=` / `is None`，先理解判断语义。
3. `try` / `except`，读懂工具调用和 JSON 解析失败时怎么兜底。
4. `Path`、`with`、文件读写，读懂为什么写文件前要做安全检查。
5. `json.dumps()` / `json.loads()`，读懂工具返回结构化数据的方式。
6. `os.getenv()`，读懂为什么没有 Key 时不调用模型。
7. `class` / `self` / `__init__`，再回头理解 `@dataclass` 为什么省事。
8. `range()` / `enumerate()` / `zip()`，补齐循环能力。
9. 切片、元组、解包，提升阅读 Python 代码的熟练度。
10. `assert`，配合 `pytest` 阅读测试文件。
11. `list(map(lambda...))`，读懂真实项目里把循环写短的方式。
12. `*args` / `**kwargs`，读懂权限、装饰器、框架回调里的参数传递。
13. 函数作为返回值，读懂 `get_is_permissions(...)(...)` 这种连写。
14. 类对象放进列表，读懂 `authentication_classes = [TokenAuth]` 这类框架配置。
15. `raise`，读懂认证失败、权限失败为什么会中断业务流程。

## 65. 当前 Agent Loop 里的 enumerate 写法

这一句来自 `09_requirement_agent_loop.py`：

- `for case_index, requirement in enumerate(SAMPLE_REQUIREMENTS, start=1):`

`enumerate()` 的作用是：遍历列表时，同时拿到序号和值。

| 变量 | 含义 |
| --- | --- |
| `case_index` | 当前是第几个样例，从 `1` 开始。 |
| `requirement` | 当前正在处理的页面需求文本。 |
| `SAMPLE_REQUIREMENTS` | 所有固定页面需求组成的列表。 |

如果不用 `enumerate()`，等价写法是：

| 行号 | 代码 |
| --- | --- |
| 1 | `case_index = 1` |
| 2 | `for requirement in SAMPLE_REQUIREMENTS:` |
| 3 | `····print(f"=== Case {case_index} ===")` |
| 4 | `····case_index += 1` |

`start=1` 表示编号从 `1` 开始。默认不写时从 `0` 开始。

| 写法 | 第一个序号 |
| --- | --- |
| `enumerate(items)` | `0` |
| `enumerate(items, start=1)` | `1` |

使用 `enumerate()` 的好处：

- 不需要自己维护 `case_index += 1`。
- 循环变量更少，代码更不容易写错。
- 读代码时能直接看出“这里既需要序号，也需要元素”。

## 66. 创建 Pydantic 对象：`RequirementAgentState(requirement=requirement)`

这一句来自 `run_agent_loop()`：

- `state = RequirementAgentState(requirement=requirement)`

它的作用是：创建一个 `RequirementAgentState` 对象，并保存到变量 `state`。

可以拆成三部分看：

| 片段 | 含义 |
| --- | --- |
| `RequirementAgentState(...)` | 调用类，创建一个对象。 |
| `requirement=requirement` | 把右边变量 `requirement` 的值，传给对象里的 `requirement` 字段。 |
| `state = ...` | 把创建出来的对象保存到变量 `state`。 |

这里左右两边都叫 `requirement`，但含义不同：

| 位置 | 含义 |
| --- | --- |
| 左边 `requirement=` | 字段名，表示要给对象的哪个字段赋值。 |
| 右边 `requirement` | 当前函数参数或变量，表示实际传进去的数据。 |

更直观的例子：

| 行号 | 代码 |
| --- | --- |
| 1 | `input_text = "做一个审批列表页"` |
| 2 | `state = RequirementAgentState(requirement=input_text)` |

创建完成后，可以用点号读取字段：

| 代码 | 含义 |
| --- | --- |
| `state.requirement` | 读取原始需求文本。 |
| `state.page_goal` | 读取页面目标，初始值是空字符串。 |
| `state.core_components` | 读取组件列表，初始值是空列表。 |
| `state.errors` | 读取错误列表，初始值是空列表。 |

为什么只传了 `requirement`，其他字段没有传？

因为 `RequirementAgentState` 里给其他字段设置了默认值：

| 字段 | 默认值 |
| --- | --- |
| `page_goal` | `""` |
| `core_components` | 空列表 |
| `state_requirements` | 空列表 |
| `risk_points` | 空列表 |
| `test_points` | 空列表 |
| `trace` | 空列表 |
| `errors` | 空列表 |

这也是 Agent Loop 里 `state` 的作用：

- 一开始只保存原始需求。
- 每一步执行后，把新的分析结果写回 `state`。
- 最后返回完整 `state`，里面包含最终结果和执行过程。

和 JavaScript / TypeScript 对比，接近于：

| Python | TypeScript 理解 |
| --- | --- |
| `state = RequirementAgentState(requirement=requirement)` | `const state = new RequirementAgentState({ requirement })` |
| `state.page_goal = "审批工作台"` | `state.pageGoal = "审批工作台"` |
| `state.core_components.append("DataTable")` | `state.coreComponents.push("DataTable")` |

注意：

- `RequirementAgentState` 继承了 Pydantic 的 `BaseModel`。
- 所以它不只是普通对象，还会按字段定义做基础校验。
- 如果必填字段缺失，Pydantic 会报错。

## 67. sorted 的 key 参数和 lambda 多级排序

这一节对应 `demos/day07_week_review_demo.py` 里的高频缺口排序。

先回顾第 15、45 节：`sorted(数据)` 返回排好序的新列表，不改原数据。这一节补它最常用的 `key` 参数。

### 67.1 key 的作用：指定按什么排

默认 `sorted` 直接比较元素本身；加上 `key` 后，改成“按每个元素算出来的某个值”来排。

| 代码 | 排序依据 |
| --- | --- |
| `sorted([3, 1, 2])` | 直接按数字本身。 |
| `sorted(users, key=lambda user: user["age"])` | 按每个 `user` 的 `age` 字段。 |

关键点：`key` 接收一个函数，`sorted` 会把每个元素依次喂给这个函数，用返回值当比较依据，但最终调整顺序的还是原来的元素，不是把返回值本身排出来。

### 67.2 key 函数逐个作用于元素

以 day07 里的元组列表为例，每个元素是 `(关键词, 缺失次数)`：

| 原元素 `item` | `lambda item: (-item[1], item[0])` 算出的 key |
| --- | --- |
| `("普通用户权限", 1)` | `(-1, "普通用户权限")` |
| `("信息不足", 1)` | `(-1, "信息不足")` |
| `("失败重试", 1)` | `(-1, "失败重试")` |

其中 `item[0]` 是关键词，`item[1]` 是缺失次数（元组索引从 0 开始）。

### 67.3 lambda 写法和等价 def

固定句式：`lambda 参数: 返回表达式`。冒号左边是入参，右边是返回值，冒号不是代码块开始。

| 写法 | 说明 |
| --- | --- |
| `lambda item: (-item[1], item[0])` | 接收一个 `item`，返回元组 `(-item[1], item[0])`。 |

等价普通函数：

| 行号 | 代码 |
| --- | --- |
| 1 | `def sort_key(item):` |
| 2 | `····return (-item[1], item[0])` |

两种写法效果完全一样，`lambda` 只是省去单独起函数名，适合这种只用一次的场景。

### 67.4 多级排序：元组当 key

day07 的真实代码：

| 行号 | 代码 |
| --- | --- |
| 1 | `for term, count in sorted(` |
| 2 | `····missing_count.items(),` |
| 3 | `····key=lambda item: (-item[1], item[0]),` |
| 4 | `):` |

key 是一个元组 `(-item[1], item[0])`，比较时按元组从左到右逐级判断：

| 级别 | 表达式 | 作用 |
| --- | --- | --- |
| 第一级 | `-item[1]` | 先按缺失次数排；次数取负，次数越大负值越小，越靠前，实现从多到少（降序）。 |
| 第二级 | `item[0]` | 次数相同时，再按关键词文字排，保证同样数据每次输出顺序稳定。 |

为什么负号能实现降序：`sorted` 默认从小到大排。把次数 `3、1` 变成 `-3、-1` 后，`-3` 更小排前面，对应原次数 `3` 就排在 `1` 前面。

### 67.5 reverse 参数和降序的两种写法

| 需求 | 写法 |
| --- | --- |
| 整体反转排序 | `sorted(items, reverse=True)` |
| 只让某一级降序、其他级升序 | 在该级取负，如 `key=lambda item: (-item[1], item[0])`。 |

day07 用取负而不是 `reverse=True`，是因为它要“次数降序、文字升序”两个方向同时存在，单靠 `reverse` 会把所有级别一起反转。

### 67.6 一句话记忆

- `sorted(数据, key=函数)`：按 `key` 函数算出的值排序，返回新列表。
- `lambda item: 表达式`：临时小函数，逐个元素代入。
- `key=lambda item: (-item[1], item[0])`：先按次数降序，次数相同再按文字升序，是 Python 常见的多级排序写法。

## 68. asyncio、async / await 与异步超时

这一节对应天气助手 [`projects/weather-mcp/agent.py`](../../../projects/weather-mcp/agent.py) 中的 `async with asyncio.timeout(180):`，先理解 Python 异步编程的基本原理，再回到这段代码。

### 68.1 asyncio 是什么，为什么需要它

`asyncio` 是 Python 自带的异步编程标准库，无需额外安装。它提供事件循环、任务调度、异步等待和超时控制等能力，适合处理大量网络、数据库等 I/O 等待。

比如一个天气助手需要等待大模型回复、等待 MCP Server 返回天气。等待期间，当前任务可以暂停，把执行机会交给同一事件循环中其他已安排、可以运行的任务。

通俗理解：服务员把订单交给厨房后，可以去服务其他客人，等菜做好再回来继续处理。服务员对应事件循环的调度，订单对应任务，厨房等待对应网络请求等 I/O 等待。前提是确实有其他订单需要处理。

异步的收益主要来自“让等待时间重叠”。它不会自动缩短某一次网络请求的耗时，也不会把普通计算自动变成多线程或多核并行。

### 68.2 事件循环、协程和任务分别是什么

| 概念 | 含义 | 通俗理解 |
| --- | --- | --- |
| 事件循环（Event Loop） | 调度就绪任务、监听 I/O 和计时器，在任务能够继续时安排它运行。 | 服务员不断检查哪些订单可以继续处理。 |
| 协程函数 | 用 `async def` 定义的函数。 | 一份允许中途等待、稍后继续的处理流程。 |
| 协程对象 | 调用协程函数得到的对象；仅创建对象还没有开始运行函数体。 | 拿到一份待执行的流程。 |
| 任务（Task） | 将协程交给事件循环调度后形成的执行单元，可等待结果或请求取消。 | 已经排入处理队列的订单。 |

同一个事件循环线程中，一般一次只执行一个任务的 Python 代码。遇到实际需要等待的异步操作时，任务让出执行机会，其他就绪任务才有机会运行，这属于协作式调度。

### 68.3 async def、await 和 asyncio.run 的关系

一个完整的小例子，`asyncio.sleep()` 用来模拟等待，不会阻塞事件循环线程：

| 行号 | 代码 |
| --- | --- |
| 1 | `import asyncio` |
| 2 | `async def wait_for_result(name):` |
| 3 | `····await asyncio.sleep(1)` |
| 4 | `····return f"{name}完成"` |
| 5 | `async def main():` |
| 6 | `····result = await wait_for_result("查询")` |
| 7 | `····print(result)` |
| 8 | `asyncio.run(main())` |

执行过程：

1. `async def` 定义协程函数；定义时不执行函数体。
2. `main()` 创建协程对象，交给 `asyncio.run()`。
3. `asyncio.run()` 创建并管理事件循环，运行入口协程，结束后清理和关闭循环。
4. `await wait_for_result("查询")` 开始执行并等待该协程的结果；当前 `main` 需要等它完成后才执行 `print()`。
5. `await asyncio.sleep(1)` 暂停当前任务，约一秒后恢复，最终打印 `查询完成`。

`await` 的意思是“等待这个可等待对象完成，并取得结果”。它可以用于协程、Task 等可等待对象，不能直接写成 `await 123`。

注意两个边界：

- 写下 `wait_for_result("查询")` 只会创建协程对象，需要通过 `await`、`asyncio.run()` 或任务调度来执行。
- `await` 不保证每次都切换任务；被等待的操作已经完成，或协程没有真正挂起时，可以直接继续执行。

`asyncio.run()` 适合独立脚本的顶层入口。如果当前线程已经有运行中的事件循环，例如 FastAPI 的异步请求处理函数，就直接使用 `await`，不要再在里面调用 `asyncio.run()`。

### 68.4 连续两个 await，会自动同时执行吗

下面两种写法都假设 `query(city)` 是可等待的异步查询，且两个城市的查询互不依赖：

| 执行方式 | 第一句 | 第二句 | 含义 |
| --- | --- | --- | --- |
| 顺序等待 | `beijing = await query("北京")` | `shanghai = await query("上海")` | 北京完成后，才开始上海查询。 |
| 并发调度 | `beijing, shanghai = await asyncio.gather(query("北京"), query("上海"))` | 无 | 把两个查询安排为任务，让它们的等待时间重叠，再收集结果。 |

假设两个查询主要是 I/O 等待，分别需要 1 秒和 2 秒，顺序执行约 3 秒，并发执行约 2 秒。实际耗时还受网络、服务限流和调度开销影响。

也可以通过 `asyncio.create_task()` 或 Python 3.11+ 的 `asyncio.TaskGroup` 调度协程。`gather()` 默认遇到一个任务异常时会把异常交给调用方，其他任务不会因此自动取消；`TaskGroup` 中一个任务出现非取消异常时，会取消并等待其他任务。需要根据业务选择和处理错误。

天气助手当前的工具循环是 `for call in calls` 后逐个 `await self._call_tool(...)`，所以这一批工具按顺序调用。即使函数使用了 `async def`，也需要主动安排任务才能让独立查询并发执行。

### 68.5 async with asyncio.timeout(180) 怎样工作

天气助手 `ask()` 中的关键代码：

| 行号 | 代码 |
| --- | --- |
| 1 | `try:` |
| 2 | `····async with asyncio.timeout(180):` |
| 3 | `········answer = await self._run_turn(messages)` |
| 4 | `except TimeoutError as exc:` |
| 5 | `····raise AgentError("本轮查询超时，请减少城市数量或稍后重试。") from exc` |
| 6 | `self.messages = messages` |
| 7 | `return answer` |

逐个拆解：

| 片段 | 含义 |
| --- | --- |
| `async with` | 使用异步上下文管理器；进入和退出时可以进行异步操作，对应 `__aenter__()` 和 `__aexit__()`。 |
| `asyncio.timeout(180)` | 从进入这个上下文开始，为范围内的流程设置 180 秒超时。此 API 从 Python 3.11 开始提供。 |
| `await self._run_turn(messages)` | 等待这一轮对话，包括多次模型请求、工具调用和最终回答。 |
| `except TimeoutError` | 在超时上下文之外捕获超时，转换成应用可显示的错误。 |
| `self.messages = messages` | 只有本轮成功完成才提交对话历史；超时后抛出错误，会跳过这行。 |

这里的 180 秒是**整轮对话共享的时间限制**。例如模型第一次请求用 50 秒、工具查询用 20 秒、后续模型请求再用 40 秒，累计已用 110 秒；不会因为开始下一次模型请求就重新获得 180 秒。

超时的内部过程：

1. 进入 `asyncio.timeout(180)` 后安排计时器。
2. 到期仍未完成时，对当前任务发出取消请求；任务在能够响应取消的位置收到 `asyncio.CancelledError`。
3. 退出这个超时上下文时，它把自身超时导致的取消转换成 `TimeoutError`。
4. 外面的 `except TimeoutError` 捕获错误，应用结束当前失败轮次。

通俗理解：给这一整份订单设定处理时限，到期后要求停止继续处理，由外层统一通知用户。这个限制需要任务配合取消，不能当成强制终止进程的开关。

### 68.6 整轮 timeout 与单次 wait_for 的区别

天气助手还使用了 `await asyncio.wait_for(self.client.call_tool(name, arguments), timeout=45)`：

| 写法 | 控制范围 | 当前代码怎样处理超时 |
| --- | --- | --- |
| `async with asyncio.timeout(180):` | 上下文内的整轮对话流程。 | `ask()` 抛出 `AgentError`，不提交本轮历史。 |
| `await asyncio.wait_for(..., timeout=45)` | 这一次 MCP 工具调用。 | `_call_tool()` 捕获超时，返回工具错误内容，让模型继续处理。 |

两层限制同时存在：一次工具调用有自己的 45 秒限制，但仍受整轮剩余时间约束。例如整轮只剩 10 秒，就不会因开始工具调用而重新获得完整的 45 秒等待时间。

`wait_for()` 超时时会取消被等待的操作，并等待其取消完成，所以实际返回可能晚于指定秒数。`timeout()` 同样依赖事件循环调度和协程配合清理，不能承诺精确在第 180 秒强行停止。

### 68.7 常见误区与 JavaScript 对照

| 容易混淆的地方 | 正确理解 |
| --- | --- |
| 写了 `async def`，里面所有操作都会变成异步。 | 函数里的同步操作仍然同步执行；例如 `time.sleep()` 或同步 HTTP 调用会阻塞事件循环线程。 |
| 多写几个 `await` 就能同时执行。 | 连续 `await` 通常表示顺序等待；并发需要 `gather()`、Task 等调度方式。 |
| `asyncio` 会让大量计算自动变快。 | 它主要利用 I/O 等待时间；大量计算会占用事件循环，通常需要进程或其他合适的执行方式。 |
| 超时等于撤销所有外部操作。 | 取消本地等待不保证远端已经停止，也不会自动回滚远端写入。 |
| `except Exception` 能吞掉所有取消。 | Python 3.11 中 `asyncio.CancelledError` 继承 `BaseException`；显式捕获取消时，通常应在清理后继续抛出。 |

异步超时也无法及时打断长时间占用线程的同步计算：事件循环被阻塞时，计时器和其他任务都没有机会运行。已有同步阻塞 I/O 可以考虑用 `asyncio.to_thread()` 放到线程执行，但取消等待不意味着该线程里的工作被强行停止。

| Python | JavaScript 中可以怎样类比 |
| --- | --- |
| `async def` / `await` | 与 JS 的 `async function` / `await` 都表达异步等待；但 Python 调用协程函数只创建协程对象，JS 调用 async 函数会立即执行到首次挂起并返回 Promise。 |
| `asyncio.gather(a(), b())` | 类似 `Promise.all([a(), b()])` 收集多个异步结果，具体错误与取消机制应分别理解。 |
| `asyncio.run(main())` | 独立 Python 脚本显式启动并管理事件循环；浏览器和 Node.js 通常由运行环境提供事件循环。 |
| `asyncio.timeout()` | 给一段异步流程设置超时并通过任务取消结束等待；JS 通常组合计时器与 `AbortController` 等机制，`Promise.race()` 本身不会取消落后的操作。 |

### 68.8 自测与一句话记忆

1. 只写 `main()` 会运行 Python 协程函数体吗？答：不会，需要等待或调度该协程。
2. 先 `await query("北京")` 再 `await query("上海")` 是顺序还是并发？答：顺序。
3. 为什么 `TimeoutError` 的捕获写在 `async with asyncio.timeout(...)` 外面？答：超时取消是在退出上下文时转换为 `TimeoutError` 的。
4. 整轮只剩 10 秒，工具设置 `timeout=45` 后还能完整等 45 秒吗？答：不能；外层整轮超时仍然有效，前提是任务能正常响应取消。

一句话记忆：**`asyncio` 管理异步调度，`async def` 定义协程函数，`await` 等待结果，`asyncio.run()` 启动脚本入口，`asyncio.timeout()` 为一段异步流程设置超时。**

官方资料（与天气项目 Python 3.11+ 环境对应）：

- [Python 3.11：asyncio 概述](https://docs.python.org/zh-cn/3.11/library/asyncio.html)
- [Python 3.11：协程与任务](https://docs.python.org/zh-cn/3.11/library/asyncio-task.html)
- [Python 3.11：超时与取消](https://docs.python.org/zh-cn/3.11/library/asyncio-task.html#timeouts)
- [Python 3.11：asyncio.run](https://docs.python.org/zh-cn/3.11/library/asyncio-runner.html#asyncio.run)

## 69. 对象.方法(...)：点号、方法调用与多层访问

这一节讲实际 Python 项目中通用的调用语法。看到 `.complete()`、`.get()`、`.query()` 或 `.save()` 时，先理解“谁在调用、传入什么、返回什么”，再查具体方法的业务含义。

### 69.1 model.complete(...) 怎样拆开读

`reply = model.complete(messages)` 可以拆成以下几部分：

| 片段 | 含义 |
| --- | --- |
| `model` | 一个变量，这里保存某个模型接口对象。 |
| `.` | 访问左边对象的属性。方法也可以通过属性访问取得。 |
| `complete` | 被访问的属性名，这里对应一个方法。 |
| `(messages)` | 调用取得的方法，把变量 `messages` 的值传进去。 |
| `reply =` | 把方法返回的结果保存到变量 `reply`。 |

`complete` 不是 Python 关键字，也不是 Python 内置的统一模型 API。它是某个类或库选用的方法名，可能来自项目自己的实现，也可能来自第三方 SDK。

通俗理解：`model` 是负责处理任务的人，`.complete` 是找到这个人提供的某项能力，括号表示“现在请你做”，括号中的参数是交给他的材料。

点号负责“找属性”，括号负责“调用”。例如 `user.name` 读取姓名，`user.save()` 调用保存方法；并不是点号后面出现的所有名称都能加括号。

### 69.2 方法是在哪里定义的

先用一个普通同步类说明，这里的 `complete()` 只演示参数与返回值，不请求外部模型：

| 行号 | 代码 |
| --- | --- |
| 1 | `class ChatModel:` |
| 2 | `····def complete(self, messages, *, allow_tools=True):` |
| 3 | `········return {"content": messages[-1], "allow_tools": allow_tools}` |
| 4 | `model = ChatModel()` |
| 5 | `messages = ["你好"]` |
| 6 | `reply = model.complete(messages, allow_tools=False)` |
| 7 | `print(reply)` |

输出是 `{'content': '你好', 'allow_tools': False}`。

对应关系：

- `class ChatModel` 定义对象的类型。
- `def complete(...)` 定义该对象提供的方法。
- `ChatModel()` 创建对象，保存到 `model`。
- `model.complete(...)` 调用方法，执行方法体中的代码。
- `return` 决定调用方最终拿到什么结果。

读 `.complete()` 的具体逻辑，应去查对象所属类中的 `def complete` 或 `async def complete`；只看方法名，不能确定它的入参、返回类型和实际行为。

### 69.3 self.model.complete(...) 为什么有两个点号

`self` 是当前实例，`model` 是保存在这个实例中的另一个对象。一个对象可以把其他对象保存为属性，再调用它们的方法，这在服务类、数据库访问层、HTTP 客户端和 Agent 中都很常见。

接着上一段 `ChatModel` 的定义，增加一个使用它的服务类：

| 行号 | 代码 |
| --- | --- |
| 1 | `class ChatService:` |
| 2 | `····def __init__(self, model):` |
| 3 | `········self.model = model` |
| 4 | `····def ask(self, text):` |
| 5 | `········return self.model.complete([text])` |
| 6 | `service = ChatService(ChatModel())` |
| 7 | `print(service.ask("你好"))` |

`self.model.complete([text])` 的读取顺序是：

1. 找到当前 `ChatService` 对象，也就是 `self`。
2. 读取它的 `model` 属性，得到保存的 `ChatModel` 对象。
3. 读取这个模型对象的 `complete` 方法。
4. 用 `[text]` 作为参数调用该方法。

服务类里的这句可以拆成 `model = self.model`，再写 `return model.complete([text])`，理解上是同一个过程。

在实际项目中，常见 `self.db.query(...)`、`self.client.get(...)`、`self.repository.find(...)`；多个点号表示逐层访问，不表示方法被执行了多次。

### 69.4 方法里的 self 为什么不用手动传

对于普通实例方法，`model.complete(...)` 是一个绑定到 `model` 的方法调用。Python 会自动把 `model` 作为第一个参数传给方法体里的 `self`。

以上面的普通类为例：

| 写法 | 含义 |
| --- | --- |
| `model.complete(messages)` | 常用写法，Python 自动提供 `self=model`。 |
| `ChatModel.complete(model, messages)` | 从类上取出这个普通方法，显式传入实例；用于帮助理解绑定关系。 |

所以方法定义是 `def complete(self, messages, ...)`，调用时通常只需要写 `model.complete(messages, ...)`。不要再把 `model` 当作普通业务参数重复传入。

`self` 是约定俗成的参数名，不是 Python 关键字；保持这个名字能让读代码的人马上知道它代表当前实例。

### 69.5 位置参数、关键字参数与同名传参

实际项目常见这样的调用：`reply = model.complete(messages, tool_schemas, allow_tools=allow_tools)`。

假设方法定义为 `def complete(self, messages, tools, *, allow_tools=True):`：

| 调用片段 | 含义 |
| --- | --- |
| 第一个 `messages` | 位置参数，按顺序传给方法的 `messages` 参数。 |
| 第二个 `tool_schemas` | 位置参数，按顺序传给方法的 `tools` 参数；变量名不必与形参同名。 |
| 左边 `allow_tools=` | 关键字参数名，指定要给方法里的哪个参数赋值。 |
| 右边 `allow_tools` | 调用方当前变量的值，例如 `True` 或 `False`。 |
| 定义里的 `allow_tools=True` | 默认值；调用方不传时使用 `True`，显式传入 `False` 时用 `False`。 |
| 定义里的单独 `*` | 后面的参数只能通过名称传入，所以要写 `allow_tools=False`，不能把 `False` 放在第三个位置。 |

左右同名不表示把一个变量重复传了两次。例如 `enabled = False` 后写 `model.complete(messages, tool_schemas, allow_tools=enabled)`，含义一样。

是否允许位置参数、哪些参数有默认值，取决于方法定义。第 40 节的函数参数规则同样适用于方法。

### 69.6 有括号和没括号的区别

| 写法 | 是否执行方法体 | 得到什么 |
| --- | --- | --- |
| `model.complete` | 不执行这个普通方法的方法体。 | 绑定到 `model` 的方法对象。 |
| `model.complete(messages)` | 执行普通同步方法。 | 方法的返回值。 |
| `handler = model.complete` | 先取得方法引用，保存起来。 | 可在以后调用的 `handler`。 |
| `handler(messages)` | 调用前面保存的方法。 | 与该方法直接调用对应的结果。 |

例如传回调时，`register_handler(model.complete)` 表示“把这个方法交给注册函数，让它以后决定何时调用”；`register_handler(model.complete(messages))` 则表示“先调用方法，再把返回值交过去”。两种写法的含义不同，接收方要求什么要看它的参数定义。

这里说的是普通方法。对于使用 `@property` 定义的属性，`obj.attr` 本身也可能执行属性计算；不能把所有不带括号的访问都理解成完全不执行代码。

### 69.7 返回值决定赋值和链式调用能否成立

`result = obj.method(...)` 中，`result` 得到的是方法的返回值。返回值可以是字符串、列表、字典、对象，也可以是 `None`，并不一定是调用方法的对象自己。

| 常见写法 | 返回值与原对象 |
| --- | --- |
| `cleaned = text.strip()` | 返回去掉首尾空白的新字符串；原字符串不变。 |
| `value = data.get("name")` | 返回字典中的值；缺少该键时默认返回 `None`。 |
| `result = items.append("新项")` | 修改原列表，返回 `None`；`result` 不是修改后的列表。 |
| `content = path.read_text(encoding="utf-8")` | 返回文件文本；`path` 仍然是路径对象。 |
| `result = service.process(data)` | 属于自定义业务方法，返回什么由方法体的 `return` 决定。 |

链式调用示例：`text.strip().lower()`。

它相当于先执行 `cleaned = text.strip()`，再执行 `result = cleaned.lower()`。第二个方法调用的是前一步返回的字符串。

因此，`items.append("新项").sort()` 会出错：`append()` 返回 `None`，没有可调用的 `sort()` 方法。应按顺序写 `items.append("新项")` 和 `items.sort()`；`sort()` 也修改原列表并返回 `None`。

区分两种连续点号：`self.model.complete(...)` 是逐层读取属性再调用；`text.strip().lower()` 是先调用一个方法，再对其返回值调用另一个方法。

### 69.8 await obj.method(...) 是否需要，看方法定义

同样叫 `complete`，方法可以定义成普通函数，也可以定义成协程函数：

| 定义方式 | 常见调用方式 | 含义 |
| --- | --- | --- |
| `def complete(self, messages):` | `reply = model.complete(messages)` | 同步执行方法，取得返回值。 |
| `async def complete(self, messages):` | `reply = await model.complete(messages)` | 创建并执行该协程，等待成功完成后取得结果。 |

`async def` 方法只调用而不等待时，得到的是协程对象，还没有执行方法体；后面的 `reply.get(...)` 等代码需要的是完成后的结果。第 68 节的异步执行规则同样适用于对象方法。

是否需要 `await` 要看该调用是否返回可等待对象；有些普通函数也会返回 Task 或其他可等待对象，所以不能仅凭方法名称判断。

`reply = await self.model.complete(...)` 的执行顺序是：找到 `self.model`，取得 `complete` 方法，传入参数，等待结果，最后赋值给 `reply`。同一个函数中紧接着的下一行，要等这一行成功完成后才执行。

### 69.9 类方法、静态方法与模块函数

点号左边不一定是实例，也可以是类或模块：

| 写法类别 | 示例 | 定义与用途 |
| --- | --- | --- |
| 实例方法 | `service.process(data)` | 通常定义为 `def process(self, data)`，可以使用这个实例保存的数据和依赖。 |
| 类方法 | `AppConfig.from_env()` | 用 `@classmethod` 定义，第一个参数通常是 `cls`，常用于根据配置创建实例。 |
| 静态方法 | `Validator.normalize(text)` | 用 `@staticmethod` 定义，不自动传入 `self` 或 `cls`，常用于与类有关的辅助处理。 |
| 模块函数 | `json.loads(text)` | `json` 是模块，`loads` 是模块里的函数。 |
| 模块函数 | `asyncio.timeout(180)` | `asyncio` 是模块，`timeout` 是模块里的函数，不是当前 Agent 的实例方法。 |

这些写法都体现“通过点号找到名称，再通过括号调用”，但左侧对象和参数绑定规则不同。`AppConfig`、`Validator` 是示例类名，具体项目需以实际定义为准。

### 69.10 和 JavaScript / TypeScript 怎样对应

| Python | JavaScript / TypeScript 对照 |
| --- | --- |
| `obj.method(arg)` | 形式与含义都接近 `obj.method(arg)`。 |
| `self.model.complete(messages)` | 类似类方法中的 `this.model.complete(messages)`。 |
| `def method(self, arg)` | Python 显式声明实例参数 `self`；JS 类方法通常使用方法体中的 `this`。 |
| `method(arg, enabled=enabled)` | Python 支持关键字参数；JS 常通过对象参数 `{ enabled }` 表达类似意图，不能直接照搬写法。 |
| `handler = obj.method` | Python 的普通绑定方法已经记住实例；JS 取出普通类方法后，调用时可能需要 `bind(obj)` 保持 `this`。 |

一句话记忆：**点号访问属性，括号执行调用，参数传入数据，`return` 交回结果；`self` 表示实例，是否使用 `await` 取决于返回值是否可等待。**

## 70. 实际项目中常见调用写法的阅读方法

### 70.1 常用写法速查

下表覆盖通用 Python、后端服务、数据库访问和模型应用中的常见形式。已有细节直接复用前面的章节，第三方或业务方法的支持范围以实际类定义为准。

| 写法 | 来源与作用 | 阅读重点 |
| --- | --- | --- |
| `text.strip()` / `text.lower()` | Python 字符串方法，清理文本或统一大小写。 | 返回新字符串；不修改原字符串。 |
| `items.append(value)` / `items.sort()` | Python 列表方法，追加数据或原地排序。 | 修改原列表，返回 `None`，见第 45 节。 |
| `data.get("key", default)` | Python 字典方法，读取值并提供缺键默认值。 | 键存在但值为 `None` 时仍返回 `None`，见第 46 节。 |
| `path.read_text(encoding="utf-8")` | 标准库 `pathlib.Path` 对象方法，读取文件。 | 返回字符串；路径不存在等情况可抛异常，见第 39 节。 |
| `json.loads(text)` / `json.dumps(data)` | 标准库模块函数，JSON 文本与 Python 数据转换。 | 前者解析，后者序列化，见第 47 节。 |
| `logger.info(message)` | 日志对象方法，记录运行信息。 | 记录是否输出受日志级别和配置控制；不是返回业务数据。 |
| `response.json()` | 常见 HTTP 客户端响应对象方法，解析响应体。 | JSON 可以是字典、列表等；是否需要 `await` 取决于具体 HTTP 库。 |
| `response.raise_for_status()` | 常见 HTTP 响应对象方法，检查状态码。 | 与解析 JSON 是两件事；会对哪些状态抛错，应看所用库的规则。 |
| `client.get(url, params=query)` | HTTP 客户端对象方法，发送 GET 请求。 | `params` 通常表示 URL 查询参数；客户端可能是同步或异步的。 |
| `client.post(url, json=payload)` | HTTP 客户端对象方法，发送 POST 请求。 | `json` 通常表示 JSON 请求体；返回响应对象，不是直接返回业务答案。 |
| `session.add(entity)` / `session.commit()` | 例如 SQLAlchemy Session 的对象方法，登记对象并提交事务。 | `add()` 不是提交；持久化时机、事务及错误处理需结合 ORM 定义理解。 |
| `repository.find_by_id(item_id)` | 项目自定义的数据访问方法。 | 可能返回实体、`None` 或抛异常，需要查看实现和调用方。 |
| `service.process(data)` | 项目自定义的业务处理方法。 | 名称不决定实现，要继续追踪方法体和返回值。 |
| `model.complete(messages, tools, allow_tools=flag)` | 项目或 SDK 提供的模型接口方法。 | 参数和返回值由具体实现决定；不能认为所有模型库都有这个方法。 |

### 70.2 对照完整的一行调用

以 `reply = await self.model.complete(messages, self.tool_schemas, allow_tools=allow_tools)` 为例，这种结构也适用于实际项目中的异步业务服务。

| 片段 | 一般语法含义 | 模型应用中的具体含义 |
| --- | --- | --- |
| `self.model` | 从当前实例中取得依赖对象。 | 取得配置好的模型接口对象。 |
| `.complete(...)` | 调用依赖对象上的方法。 | 将对话和工具定义发送给模型服务，具体行为由实现决定。 |
| `messages` | 第一个位置参数。 | 系统提示、用户问题、历史消息及已有工具结果。 |
| `self.tool_schemas` | 第二个位置参数，从实例属性读取。 | 可用工具的名称、说明和参数定义。 |
| `allow_tools=allow_tools` | 按参数名传入当前变量值。 | 设置是否允许模型选择工具。 |
| `await` | 等待可等待操作完成。 | 等待模型接口返回结果。 |
| `reply =` | 保存成功返回的结果。 | 保存模型消息；可能含直接回答，也可能含工具调用请求。 |

在这个接口约定下，模型选择工具后还需要应用执行工具并把结果回传。方法调用、模型决策和工具执行是流程中的不同步骤。

### 70.3 阅读陌生方法的固定顺序

1. **找左侧对象的来源**：例如 `self.client = client`，再看构造参数、导入和实例创建位置。
2. **找方法定义**：查 `def 方法名`、`async def 方法名`，或通过编辑器跳转到第三方库源码。
3. **读参数**：确认位置顺序、默认值、关键字参数、类型和是否允许缺省。
4. **读返回值**：找 `return` 和返回类型，确认得到数据、对象、协程还是 `None`。
5. **读副作用与错误**：确认是否修改内存、写数据库、发网络请求，以及失败时怎样处理。
6. **看调用后的下一行**：例如继续 `.get()` 表明调用方预期映射类结果；继续 `.json()` 表明调用方预期响应对象，这些线索仍需和方法定义核对。

优先判断语法，再查对象类型和方法定义。不要仅按 `.get()`、`.complete()` 的名字猜功能：字典的 `get()` 与 HTTP 客户端的 `get()` 就有不同的含义。

### 70.4 自测与参考资料

1. `.complete()` 是 Python 内置语法吗？答：`对象.方法(...)` 是通用调用写法，`complete` 是具体实现提供的方法名。
2. 为什么定义有 `self`，调用却不写？答：普通实例方法绑定了当前对象，Python 自动提供实例参数。
3. `handler = service.process` 会立即执行 `process` 的方法体吗？答：不会；保存的是普通绑定方法，之后调用 `handler(data)` 才执行。
4. `allow_tools=allow_tools` 中左右两边含义一样吗？答：左边是被调用方法的参数名，右边是调用方的变量值。
5. `items.append(value)` 的返回值能继续调用列表方法吗？答：不能，返回 `None`；应对原列表继续操作。

官方资料：

- [Python 3.11：类、实例对象与方法对象](https://docs.python.org/zh-cn/3.11/tutorial/classes.html#method-objects)
- [Python 3.11：属性引用](https://docs.python.org/zh-cn/3.11/reference/expressions.html#attribute-references)
- [Python 3.11：调用表达式](https://docs.python.org/zh-cn/3.11/reference/expressions.html#calls)
- [Python 3.11：函数参数](https://docs.python.org/zh-cn/3.11/tutorial/controlflow.html#more-on-defining-functions)
