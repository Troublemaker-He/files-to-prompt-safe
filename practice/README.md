# 开发、审查与复验记录

以下编号来自开发时的本地 Git 历史，见 [提交记录](commits.txt)。GitHub 整理版剔除了上游工作流，提交号与本地不同。各阶段的代码差异和原始测试结果均可直接打开。

| 版本 | 需求和变更 | 本地实现 | 结果 |
| --- | --- | --- | --- |
| 作业一 v1.0 | [文件排除计划](01-plan.md) · [读取前过滤](patches/10-safe.patch) | `6f39a7d` | [40 项通过](evidence/13-v1-clean.txt) |
| 作业二 v2.0 | [开发要求](02-plan.md) · [新增单行脱敏](patches/20-redact.patch) | `5366ccc` | [62 项通过](evidence/23-v2-clean.txt)，[额外对照发现漏检](evidence/25-v2-review.txt) |
| 作业二 v2.1 | [审查与处理决定](03-review.md) · [修复首行并支持自定义字段](patches/30-custom.patch) | `2e7fdc0` | [75 项通过](evidence/34-final.txt)，[对照通过](evidence/36-v21-review.txt) |

## 1. 怎样证明被过滤的文件没有被打开

如果只检查导出结果，先读取后删除的实现也能通过。按 [Skill 1.0](../.agents/skills/files-to-prompt-safe-development/SKILL.md) 的 R5 规则，[测试](../tests/test_safe_mode.py) 记录了打开指定文件的操作。直接指定文件、目录递归、换行分隔和空字符分隔的标准输入共四种入口，都要求打开记录为空，普通文件内容仍可见。

开发前另行处理了 Windows 路径分隔符和 Click 参数的测试兼容问题。[适配补丁](patches/01-portability.patch) 没有修改应用代码。[只开启文件过滤的演示](evidence/14-v1-demo.txt) 显示普通配置文件里的模拟值仍然可见，由此确定第二次开发的范围。

## 2. 为什么 62 项通过后还要修改

按 R4 先提交 22 个新增用例（`176543b`），再实现脱敏。保留过滤后、格式化前调用脱敏函数的设计，因为目录和单文件入口以及不同输出格式都能共用一次处理。

审查行首匹配时，用 [同一段测试代码](probe.py) 对比普通 UTF-8 和带 BOM 的 UTF-8。两次命令退出码都是 0，但带 BOM 的文件首行多了 U+FEFF，模拟密码仍在结果里。修复时仅在开头暂时分离 BOM，替换完成后再放回去，保留对完整字段名的限制。

初版还会保留 `MODEL_SERVICE_KEY`。它不在原来六个字段的范围内，因此单独增加了可重复的 `--redact-key`。后续用例（`f00323f`）覆盖非法字段、缺少主开关、重复名称、相似名称、BOM 等情况。

## 3. 怎样复验原有要求

在仓库根目录使用与 README 相同的环境运行以下命令。

```bash
python -m pytest -q tests/test_files_to_prompt.py tests/test_safe_mode.py tests/test_redaction.py
python -m pytest -q
python -m practice.probe
```

按 R7 [单独重跑原有 62 项](evidence/33-previous62.txt)，再与 [75 项全量结果](evidence/34-final.txt) 对照。[逐项记录](evidence/cases.csv) 中的 N/A 表示相应轮次未选取该用例。62 项已经包含在 75 项内。探针脚本分别打印每个样例的 PASS 或 FAIL，需要检查两条结果。

日志里的测试值均为合成样例。更多边界见 [项目说明](../README.md)。
