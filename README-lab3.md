# Lab 3 AttackLab 仓库说明

本仓库是复旦大学 2026 年秋季学期《计算机系统基础》Lab3 AttackLab 的提交，包含：

- 四个 exploit payload 生成脚本（`payload*.py`）
- 实验报告（`report.pdf` / `report.md` / `report-simple.md`）
- 助教提供的靶子程序（`attack/`，**未做任何修改**，sha256 与原始文件一致）

## 目录结构

| 路径 | 说明 |
|---|---|
| `attack/dark-calc` | 靶子一、二：栈被 `init_fixed_stack()` 做成了固定地址的 RWX 内存 |
| `attack/dark-calc-nx` | 靶子三：栈不可执行 + ASLR，非 PIE |
| `attack/dark-log` | 靶子四：在靶子三的基础上开启 Stack Protector（Canary） |
| `attack/malware` | 任务一的目标脚本，会检查父进程是否为 `dark-calc` |
| `payload.py` | 任务一：缓冲区溢出执行 `./malware` |
| `payload_dark.py` | 任务二：在栈上执行 shellcode 调用 `grade_eval(4)` |
| `payload_rop.py` | 任务三：ROP 链调用 `grade_eval(4)` |
| `payload_canary.py` | 任务四：绕过 Canary 调用 `grade_eval(4)` |
| `report.pdf` | 实验报告（PDF） |
| `report.md` / `report-simple.md` | 报告源文件（完整版 / 简版） |
| `figs/` | 报告中引用的截图 |
| `demo.sh` | 一键运行四个 exploit 的演示脚本 |
| `src/` | 助教提供的源码（仅供阅读） |

## 四个任务速查

| 任务 | 靶子 | payload | 手法 | 期望输出 |
|---|---|---|---|---|
| 一 | `dark-calc` | `payload.py`（40 B） | 覆盖返回地址，跳到 `eval()` 里现成的 `system` 调用 | `You have successfully detonated the bomb!` |
| 二 | `dark-calc` | `payload_dark.py`（41 B） | 把 shellcode 写在栈上，返回到栈执行 | `Hope A will be your grade!` |
| 三 | `dark-calc-nx` | `payload_rop.py`（64 B） | ROP：`pop rdi; ret` + `grade_eval` | `Hope A will be your grade!` |
| 四 | `dark-log` | `payload_canary.py`（260 B） | 改 `len` 让 `memcpy` 跳过 canary | `Hope A will be your grade!` |

## 关键地址速查

`dark-calc`：

| 符号 | 地址 | 说明 |
|---|---|---|
| `input()` | `0x401977` | 漏洞函数；缓冲区 `[rbp-0x10]`，返回地址 `[rbp+8]`（偏移 **0x18**） |
| `eval()` | `0x4019d7` | 拼接并执行命令 |
| `system(command_buf)` | `0x401a6b` / `0x401a70` | `mov edi, 0x6030d0` + `call system@plt` |
| `grade_eval` | `0x401a87` | 参数 `edi = 4` 时打印 `Hope A will be your grade!` |
| `exit@plt` | `0x401880` | |
| `pop rdi; ret` | `0x401c93` | 由 `__libc_csu_init` 尾部 `41 5f c3` 的中间字节得到 |
| `command_buf` | `0x6030d0` | 全局缓冲区 |
| 栈上缓冲区 | `0x721000800fd0` | `init_fixed_stack()` 固定 |
| guard page | `0x721000801000` | 缓冲区往上只有 **48 字节**可写 |

`dark-calc-nx`：`grade_eval` `0x401978`，`pop rdi; ret` `0x401a33`，`ret` `0x401a34`，`exit@plt` `0x4016e0`。

`dark-log`：`grade_eval` `0x401677`，`pop rdi; ret` `0x4018a3`，`ret` `0x4018a4`；栈帧 `expression[128]`@`rbp-0x120`、`logMsg[128]`@`rbp-0xa0`、`len`@`rbp-0x20`、`canary`@`rbp-0x8`。

## 复现方法

所有 payload 都必须**在 `attack/` 目录下**运行（任务一的 `system("./malware")` 使用相对路径）：

~~~bash
cd attack

# 任务一：执行 ./malware
python3 ../payload.py | ./dark-calc

# 任务二：栈上 shellcode
python3 ../payload_dark.py | ./dark-calc

# 任务三：ROP
python3 ../payload_rop.py | ./dark-calc-nx

# 任务四：绕过 Canary
python3 ../payload_canary.py | ./dark-log
~~~

或者一行跑完全部：

~~~bash
bash demo.sh
~~~

预期结果（逐条）：

~~~
任务一  ### You have successfully detonated the bomb! Congratulations! ###
任务二   Hope A will be your grade!        exit=0
任务三   Hope A will be your grade!        exit=16
任务四   Hope A will be your grade!        （随后段错误，属预期）
~~~

## 自动检查

`.github/workflows/lab3-checks.yml` 会在 push 时执行两项检查：

1. 仓库根目录存在 PDF 报告；
2. 四个 `attack/` 文件的 sha256 未被改动，然后依次用对应的 payload 攻击靶子，检查 stdout 中是否出现规定字符串。

## 实验环境

| 项目 | 版本 |
|---|---|
| 操作系统 | Ubuntu 24.04 LTS（x86-64，glibc 2.39） |
| 调试器 | GNU gdb 15.1 + GEF |
| Python | 3.12.3 |

## 说明

- `attack/` 下的四个文件是实验资产，未做任何修改（CI 会校验 sha256）。
- 所有 exploit 只利用靶子自身的漏洞，未修改二进制、未使用 gdb 注入。
