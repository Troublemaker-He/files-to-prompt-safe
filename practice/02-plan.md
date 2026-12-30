# 作业二首次开发前记录

基线为 v1.0。按同一份 files-to-prompt-safe-development 1.0 执行。只调整 files_to_prompt/cli.py、README.md，新增 files_to_prompt/redaction.py 与 tests/test_redaction.py。保留已有测试和依赖。文档与过程记录独立保存。

使用场景是把配置片段交给大模型。v1.0 实测可跳过 .env 和 credentials.json，但 config.py 中的模拟 PASSWORD 仍在标准输出。新增可选 --redact，限定一行只有一项 ASCII 标识符赋值，行首可缩进，等号两侧可有空格或制表符。忽略大小写并完整匹配 password、passwd、api_key、token、access_token、secret_key。将整行右值（含同行注释）替换为 [REDACTED]，完整包裹的单、双引号保留。没有开关时不处理。未列入的项目字段、JSON、跨行表达式、注释内的独立密钥不在本轮承诺内。

1. 漏脱敏与误匹配。以带空格和转义符的值、空值、相近字段、同文件多行、无结尾换行作对照，对比完整文本及 stderr。
2. 原文件保护。比较源文件字节。启用 --redact 或 --safe-mode 时对 -o 只允许创建新文件，遇已有目标即报错，不得出现截断。
3. 旧功能兼容。检查单文件、递归目录、stdin、默认格式、-m、-c、-n、-o 与 --safe-mode 的组合。重新执行 40 项既有测试。
