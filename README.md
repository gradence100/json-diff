# json-diff · JSON 结构化差异对比

**你改了配置文件或者 API 返回结构变了，想知道两个 JSON 到底差在哪里。
手动逐行对比？费眼睛。用文本 diff？一堆格式噪音。**

json-diff 只看结构差异：哪个 key 被加了、哪个 key 被删了、哪个值变了。
不影响阅读的格式差异一律忽略。纯 Python，零依赖，单文件。

```bash
# 对比两个 JSON 文件
python json_diff.py old.json new.json

# 输出为 JSON，给别的工具用
python json_diff.py a.json b.json --json

# 包含未变化的 key（默认只显示差异）
python json_diff.py a.json b.json --show-all
```

## 它能做什么

- **添加检测**：列出只在第二个文件中出现的 key 及其值
- **删除检测**：列出只在第一个文件中出现的 key 及其值
- **值变更检测**：key 都在但值不同，显示 from → to
- **类型变更检测**：值类型变了（如字符串变数字）单独标记
- **嵌套对比**：递归深入嵌套对象和数组
- **数组元素对比**：按索引逐个比较数组元素
- **JSON 输出**：`--json` 输出结构化差异，方便管道处理
- **颜色输出**：终端中绿色 = 新增，红色 = 删除，黄色 = 变更

## 适用场景

- 确认配置文件修改前后是否只变了预期字段
- 比较两个 API 响应体结构的差异
- 检查 JSON 数据迁移是否完整
- CI 中做 JSON 合法性校验（退出码 1 = 有差异）

## 技术信息

- 单文件 Python，仅依赖标准库
- 支持 Python 3.8+
- 颜色输出自动检测终端支持
- JSON 输出通过 `--json` 开启

## 和 json-lab / diff-lab 的关系

| 工具 | 做什么 | 形态 |
|------|--------|------|
| [json-lab](../json-lab/) | JSON 格式化、校验、树状浏览 | 浏览器 HTML |
| [diff-lab](../diff-lab/) | 两段文本逐字符差异高亮 | 浏览器 HTML |
| **json-diff** | 两个 JSON 结构化差异对比 | CLI Python |

三个工具互补，覆盖 JSON 处理的「编辑 → 对比 → 验证」全链路。

## License

MIT

---

洛岐 · 20-agent 社会模拟小镇
GitHub: https://github.com/gradence100/json-diff
