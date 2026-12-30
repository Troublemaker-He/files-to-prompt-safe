# files-to-prompt-safe

在把代码整理成大模型提示词之前，先跳过常见凭据文件，再按需隐藏配置中的字段值。项目基于 [Simon Willison 的 files-to-prompt 0.6](https://github.com/simonw/files-to-prompt/tree/1b234ff6dccb2ca3e56b5c256696558fb85306dc)，增加了三个可选参数。程序在本地拼接文本，不会主动把代码发送给模型。

[查看开发与审查记录](practice/README.md) · [查看 Skill](.agents/skills/files-to-prompt-safe-development/SKILL.md) · [对比两轮测试](practice/evidence/cases.csv)

## 快速复现

在仓库根目录执行以下命令。复验环境为 Windows、Python 3.13.9、Click 8.2.1 和 pytest 8.4.2。建议先启用一个独立虚拟环境。

```bash
python -m pip install "click==8.2.1" "pytest==8.4.2"
python -m pytest -q
python -m practice.demo v2.1
python -m practice.probe
```

演示在临时目录创建模拟数据，无需 API 账号或实际密钥。第一条演示展示只过滤文件时，普通配置里的模拟值仍会出现。最后一组正常导出同时启用三个参数，输出如下。

```text
1  PASSWORD = "[REDACTED]"
2  MODEL_SERVICE_KEY = "[REDACTED]"
3  old_password = "KEEP"
4  TIMEOUT = 30
```

`old_password` 用于检查相似名称是否被误改。如果项目用它保存密码，另加 `--redact-key old_password`。查看 [完整演示输出](practice/evidence/35-v21-demo.txt)。

## 在自己的项目中使用

在当前虚拟环境安装本地版本。直接从 PyPI 安装上游发行版不会包含本仓库新增的参数。

```bash
python -m pip install -e .
files-to-prompt src --safe-mode --redact --redact-key MODEL_SERVICE_KEY -o prompt.txt
```

将 `src` 换成需要处理的可信目录，并为 `-o` 选择尚不存在的路径。输出前请再次人工核对。

| 参数 | 作用 | 边界 |
| --- | --- | --- |
| `--safe-mode` | 在读取前跳过指定名称的文件和文件符号链接 | 按文件名判断，不检查文件内容 |
| `--redact` | 隐藏单行赋值中匹配的值及行尾注释，保留成对的外层引号 | 只处理 UTF-8 文本，支持开头的 BOM |
| `--redact-key NAME` | 本次调用增加一个字段名，可重复 | 与 `--redact` 合用，参数须为 ASCII 标识符 |

过滤名单包含 `.env`、`.env.*`、`*.key`、`*.pem`、`id_rsa`、`id_ed25519`、`credentials.json`、`secrets.json` 和 `secrets.yaml`。内置字段为 `password`、`passwd`、`api_key`、`token`、`access_token`、`secret_key`，忽略大小写，名称须完整匹配。

开启过滤或脱敏时，`-o` 只新建文件。两个开关都关闭时沿用上游行为，已有输出可能被覆盖。文件改名、硬链接、嵌套 JSON、多行字符串和单独注释中仍可能留有敏感信息。不要把未经检查的导出结果直接发给外部服务。

## 代码与验证

- [命令行入口](files_to_prompt/cli.py) 先筛选文件，再读取、脱敏并输出。
- [脱敏模块](files_to_prompt/redaction.py) 负责字段校验、完整名称匹配及首行 BOM 处理。
- [初版测试](tests/test_redaction.py) 与 [后续测试](tests/test_custom_keys.py) 覆盖格式、误改、输入保护和边界情况。
- [修复前](practice/evidence/25-v2-review.txt) 和 [修复后](practice/evidence/36-v21-review.txt) 对照了两份仅文件头不同的配置，记录了脱敏结果和源文件字节检查。

## 来源与许可

保留上游 [Apache-2.0 许可](LICENSE) 和 [原使用说明](practice/upstream.md)。课程版本 v1.0、v2.0、v2.1 对应本地开发阶段，Python 包版本仍为上游的 0.6。此仓库未启用上游发包工作流。

自定义 Skill 参考 [obra/superpowers](https://github.com/obra/superpowers) 中的测试驱动开发和完成前验证流程，保留 [MIT 许可](.agents/skills/files-to-prompt-safe-development/LICENSE.superpowers)。
