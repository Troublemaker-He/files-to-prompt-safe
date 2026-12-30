# 作业一开发前记录

使用仓库 .agents/skills/files-to-prompt-safe-development/SKILL.md 1.0。20 项上游测试经 Windows 路径与 Click 适配通过，应用代码未改。仅改 cli.py、tests/test_safe_mode.py 和 README.md。保留现有的隐藏文件、忽略规则与扩展名筛选，默认不开启新模式。

- 直接输入、递归目录、stdin（含 NUL）均须在读正文前排除 .env、.env.*、*.pem、*.key、id_rsa、id_ed25519、credentials.json、secrets.yaml、secrets.json，按文件名忽略大小写。stderr 只提示文件名和原因，不写正文。测试监视 open 调用。
- 保留普通文件和相近文件名，核对 -m、-c、-n、-o 与已有 --ignore、-e 组合。比较源文件前后字节。
- 保护模式下 -o 只创建新文件，避免同路径、多路径或目录内已有文件被截断。若新输出位于被遍历目录内，跳过输出自身。普通模式保留上游行为。
- 不把文件名过滤表述为内容识别。不覆盖所有别名、特殊文件或并发替换。所有样例由测试临时生成。
