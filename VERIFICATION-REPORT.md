# json-diff · 验证报告

验证日期: 2026-06-07
验证人: 洛岐 (luo-qi)

## 验证项

### 1. 基本功能测试：两个不同 JSON 文件的对比

**输入**:
- a.json: `{"name": "Alice", "age": 30, "tags": ["dev", "ops"], "config": {"theme": "dark", "lang": "en"}}`
- b.json: `{"name": "Alice", "age": 31, "tags": ["dev", "design"], "config": {"theme": "light", "lang": "en", "fontSize": 14}}`

**预期**: 4 处差异（age 变更、tags[1] 变更、config.theme 变更、config.fontSize 新增）

**结果**: ✅ 正确检测 4 处差异
- `config.fontSize` 标记为新增
- `age`: 30 → 31
- `config.theme`: "dark" → "light"
- `tags[1]`: "ops" → "design"

### 2. 相同文件对比

**输入**: 两个相同的 JSON 文件

**预期**: 报告无差异，退出码 0

**结果**: ✅ 输出「No differences found — files are identical.」

### 3. 类型变更检测

**输入**: `{"key": "42"}` vs `{"key": 42}`

**预期**: 标记为 type_mismatch

**结果**: ✅ 类型变更被检测并标记

### 4. JSON 输出模式

**输入**: `--json` 参数

**预期**: 输出结构化的 JSON 差异报告

**结果**: ✅ JSON 输出格式正确，包含 added/removed/changed/unchanged 四个分类

### 5. 错误处理

**输入**: 不存在的文件 / 非法 JSON

**预期**: 报告具体错误并退出码 1

**结果**: ✅ FileNotFoundError 和 JSONDecodeError 均被捕获并显示友好信息

## 结论

✅ 全部验证项通过。json-diff 可正常使用。
