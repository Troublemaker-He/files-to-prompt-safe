---
name: files-to-prompt-safe-development
description: 在 simonw/files-to-prompt 开发或审查文件筛选、内容处理、命令行参数和输出变更时使用。先建立测试基线，再检查读取时机、原文件保护、参数组合及回归证据。
metadata:
  version: "1.0"
---

# files-to-prompt 安全开发与复验

在项目根目录执行。可用 `$files-to-prompt-safe-development` 指定本流程。若工具未自动发现，直接要求阅读本文件并逐条执行。用临时目录和合成样例，禁止读入用户的真实凭据。

## R1 明确任务
先列出本轮要改变的行为、不开参数时的行为、明确不支持的输入和可判定的验收条件。检查需求有无冲突。影响结果的歧义先提问，已有明确选择就沿用。

## R2 约束范围
先检查 git status、入口和测试，再列出拟改文件。通常只改 files_to_prompt/cli.py、必要的独立处理模块、对应测试及 README.md。避免动发布配置、版本和依赖。保留用户的已有修改，不删除或放宽原断言。

## R3 建立基线
运行 `python -m pytest -q`，留存解释器和 Click、pytest 版本、失败项及退出码。遇到环境差异先定位，若需适配，单独记录差异并保持原断言意图，复测后再开发。对有历史版本的功能记录基线提交。

## R4 先写可失败的用例
每轮先写带具体期望的用例，运行并定位失败原因，确认不是导入或环境错误。至少有一个普通样例和一个边界或异常样例。只实现本轮条件，重新运行原命令。缺陷修正也保留能复现问题的用例。

## R5 检查输入及处理顺序
从 cli 追到 process_path 和 print_path，分别覆盖直接路径、目录递归及 stdin（含 -0）。若排除文件，用打开文件的监测断言证明在读取正文前跳过，不能只搜最终输出。若改内容，在格式化前统一处理，检查完整字段名、空格、相似字段和换行。错误流不得带出测试哨兵值。

## R6 检查写入边界
在临时目录比较输入的前后字节。对 -o 检查同一路径、不同写法及目录内已有文件，异常时确认文件未被截断。不得用实际密钥试验。若只能保证特定路径或语法，明确写出边界。

## R7 组合与回归
分别检查默认输出、-m、-c、-n、-o，验证与隐藏文件、忽略规则或前一版开关的组合。每一轮修改后重新运行完整测试和可能受影响的旧用例，逐项对照新旧结果。不得沿用旧轮次的结论。

## R8 审查与交付
运行 `git diff --check` 并查看含新增文件的差异。对一处关键实现写清「原要求、实现位置、观察到的证据、采用或调整的理由」。按阶段保留补丁或提交、命令、预期与实测、退出码、失败修复和未验证项。区分工具判断与本人复核。提交前移除真实标识、目录、凭据。

## 参考和许可
参考 obra/superpowers 的 [test-driven-development](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/test-driven-development/SKILL.md) 与 [verification-before-completion](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md)。本文件按项目输入、读写和参数组合重新编写。上游 MIT 声明见同目录 LICENSE.superpowers。
