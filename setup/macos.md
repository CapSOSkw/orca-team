# Agent Team · AT-1 macOS 搭建向导（待真机验证初稿）

> **状态声明：本文为待真机验证的初稿，尚未在真实 macOS 机器上完成端到端实测。**
> 请勿宣称 macOS 路径已实测通过。文末[第 8 节](#8-mac-真机验证交接清单)列出了给 Keyuan 与 Mac 端 Agent 的最小验证步骤、需带回的反馈证据及待完善项。
>
> 本文可**单独转交**给全新 macOS Orca Bot，从零按步骤搭建，不依赖其他 Bot 的路径、身份、记忆或历史聊天。
> 浏览仓库概览见 [README.md](../README.md)；查看交互式图解见 [Agent Team 架构图解](https://capsoskw.github.io/orca-team/)。

**读者是刚接到搭建任务的 macOS Orca Bot（Manager）。** 本文内置全部安装材料，面向 macOS 原生 `zsh`（或 `bash`）、Apple Silicon / Intel 常见路径布局、LaunchServices GUI 与终端环境变量继承差异，以及 POSIX 权限与安全清理规则。

> 目标是在开工前把关键取舍说清，执行中减少打断，交付时拿到可用成果与可核实证据。PM 控制拆分与验证成本，满足标准即停。

## 核心、可选与示例配置分层

| 层级 | 组件 | 是否必需 | 技术原因与缺失时的受限路径 |
|---|---|---|---|
| **核心** | Orca（`orca-cli`、`orchestration`） | 必需 | 当前协调平台；负责 Bot 事项、工作区隔离、精确参数派单与会话续接 |
| **核心** | 至少一个可用 CLI（Codex 或 `agy`） | 必需 | 执行角色任务。仅装单 CLI 时只启用并检查该端，不承诺跨 CLI 能力 |
| **核心** | `SOUL.md` 入口 + `skills/agent-team/` + `receipts/` | 必需 | 约定六角色职责、记录生命周期和派单/回复边界 |
| **可选** | `python3` 3.9+（推荐 3.11+） | 运行 `team.py` 时必需 | macOS Xcode Command Line Tools 通常自带 Python 3.9；`team.py` 兼容 3.9+（3.11+ 用标准库 `tomllib` 解析 Codex TOML，3.9–3.10 走严格顶层回退解析）。无可用 `python3` 时只能人工维护记录与派单模板（受限路径） |
| **可选** | `pstack`（默认 `poteto-mode`） | 推荐 | 提供 `worker.md`、宿主适配器与场景技能。缺失时在 `roles.json` 将该端 `pstack` 设为 `null`，按无技能受限路径运行并标明 |
| **可选** | 第二套 CLI | 仅跨 CLI 时必需 | 单 CLI 将五个角色全部映射到已安装端即可 |
| **可选** | Orca Automation 30 天清理 | 需明确授权 | 未获授权时仅交付 `team.py gc` 预览，不创建定时任务；不得改用 `cron` 或未授权的 `launchd` 删文件任务 |
| **示例** | `roles.json` 角色与模型映射 | 显式可调 | 附录值为参考示例；保留用户或宿主已确认的供应商、模型 ID 与强度，不默认固定型号 |

## 搭建完成的标志

| 位置 | 应有内容 |
|---|---|
| 本 Bot 的 Home | 原身份保持不变，`SOUL.md` 只新增一段可撤销的 `AT-1` 入口 |
| `skills/agent-team/` | `SKILL.md`、`roles.json`、`dispatch.md`、`reply.md`、`team.py`、`SETUP.md`，以及首次接入前的 `SOUL.before-AT1.bak` |
| `receipts/` | 只属于本 Bot 的任务记录；一次只读样本可追溯到派单与回报 |
| Orca 事项 | 一份 A 至 H 验收记录，写清运行证据、未验证项、清理计划状态，以及第 8 节 Mac 验证反馈 |

## 执行顺序

1. 先读完第 1 至 8 节并检查附录文件，再按顺序操作。没有搭建请求时只解释；用户明确要求搭建时，直接完成授权范围内的步骤。仅操作本次指定的目标 Bot，禁止操作其他 Bot。
2. **脚本只做本地辅助。** `team.py` 只检查静态设置、维护本 Bot 记录、渲染派单和清理过期临时记录。它不会自行派工、赋权、启动模型、修改 `launchd` 或修改其他项目。
3. 每步检查退出码和回执。前置缺口只阻塞对应路径。所有静态检查或未真机实测项都要显式标注。
4. 约定变量：`BOT_HOME` 为目标 Bot 真实 Home，`TEAM` 为 `$BOT_HOME/skills/agent-team`，`GUIDE` 为本 Markdown 的本地绝对路径，`BOT` 为本次 Bot 在 Orca 中的名称。本文命令面向 macOS 默认 `zsh`（也兼容 `bash`），不使用 GNU 专属参数（如 GNU `sed -i` 或 `date -d`）。**仅附录五个 `AT-FILE` 块是文件源**，不要批量执行全文代码块。

---

## 1　前置检查、自动发现与权限

### 1.1 确定宿主、PATH、工具与边界

先在目标 Bot 自己的 Home Chat 中读取本 Bot 的 `AGENTS.md`、`SOUL.md` 和已有权限，用 `orca bot list` 与 `pwd` 交叉确认身份。不要在项目工作区、其他 Bot 目录或下载/附件临时目录安装。若目标 Bot 尚无 `SOUL.md`，先通过 Orca 正常初始化确定身份。

> **macOS PATH 提示**：从 Finder / Dock / Spotlight 启动的 GUI 应用（如 `Orca.app`）默认继承 `launchd` 的精简 `PATH`，可能不含 `/opt/homebrew/bin`（Apple Silicon Homebrew）、`/usr/local/bin`（Intel Homebrew）或 `$HOME/.local/bin`。发现某命令找不到时，先检查 `echo "$PATH"` 与这些常见目录，不要误判为未安装。
> **macOS `python3` 提示**：未安装 Xcode Command Line Tools 时，直接运行 `/usr/bin/python3` 可能触发系统弹窗提示安装开发者工具。先检查 `xcode-select -p` 或 Homebrew `python3` 路径。

```zsh
set -euo pipefail
ORCA="${ORCA_CLI_COMMAND:-orca}"
"$ORCA" skills get orca-cli
"$ORCA" skills get orchestration
"$ORCA" bot list
"$ORCA" bot item list --all --here --limit 12
"$ORCA" bot work list
"$ORCA" repo list
"$ORCA" worktree ps --environment local
```

以当次 Orca 内置指引为准。检查同一交付物是否已有事项和执行者；若无则新建搭建事项。以下两个占位值必须替换为实值；若向导未落盘，先按 UTF-8 保存到本 Bot 专属临时位置。

```zsh
BOT='<目标 Bot 名称>'
GUIDE='<本向导的本地完整路径>'
BOT_HOME="$(pwd -P)"
TEAM="$BOT_HOME/skills/agent-team"
TOOL="$TEAM/team.py"

if [[ "$BOT" == *'<'* || "$BOT" == *'>'* || ! -f "$BOT_HOME/SOUL.md" || -L "$BOT_HOME/SOUL.md" ]]; then
  echo "请先核实目标 Bot 名称与 Bot Home（缺少普通文件 SOUL.md）" >&2
  exit 1
fi
if [[ ! -f "$GUIDE" ]]; then
  echo "找不到向导文件: $GUIDE" >&2
  exit 1
fi

# 自动发现系统、Shell、PATH、Python、Orca 与已安装 CLI
sw_vers || true
uname -sm
echo "Shell: ${SHELL:-unknown} ; PATH: $PATH"
"$ORCA" --version

PYTHON_BIN=""
for cand in /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3 2>/dev/null || true)"; do
  if [[ -n "$cand" && -x "$cand" ]]; then
    if [[ "$cand" == "/usr/bin/python3" ]] && ! xcode-select -p >/dev/null 2>&1; then
      echo "跳过 /usr/bin/python3（未检测到 Xcode Command Line Tools，避免触发系统弹窗）"
      continue
    fi
    if "$cand" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
      PYTHON_BIN="$cand"
      break
    fi
  fi
done
if [[ -n "$PYTHON_BIN" ]]; then
  echo "Python: $PYTHON_BIN ($("$PYTHON_BIN" --version 2>&1))"
else
  echo "未发现可用的 Python 3.9+，请走第 2.4 节受限手工路径"
fi

HAS_CODEX=0; command -v codex >/dev/null 2>&1 && HAS_CODEX=1
HAS_AGY=0;   command -v agy   >/dev/null 2>&1 && HAS_AGY=1
echo "Codex installed: $HAS_CODEX ; agy installed: $HAS_AGY"
if [[ "$HAS_CODEX" -eq 0 && "$HAS_AGY" -eq 0 ]]; then
  echo "提示：未发现 codex 或 agy；若使用其他 Orca 支持的 agent，请运行 \"$ORCA\" agent installed --json 核实并注明未验证适配器"
fi
if [[ "$HAS_CODEX" -eq 1 ]]; then
  codex --version
  "$ORCA" agent models --agent codex
  codex plugin list
fi
if [[ "$HAS_AGY" -eq 1 ]]; then
  agy --version
  "$ORCA" agent models --agent antigravity
  agy plugin list --json
  agy agent
fi
```

**权限边界**：只在目标 Bot 自己的 Home 内写入技能与记录。未经用户明确授权，不修改 `~/.zprofile`、`~/.zshrc`、`~/Library/LaunchAgents/`、用户级 CLI 配置、登录态、既有自动化、其他项目或系统目录。不要输出凭据、完整配置或整段会话。

### 1.2 核实技能（`pstack` 可选但推荐）

- 必需的是 Orca 当前版本的 `orca-cli` 与 `orchestration` 内置指引。
- **仅检查实际启用的 CLI**：
  - Codex 端：从 `codex plugin list` 找到状态为 `enabled` 的 `pstack` 实际根目录（常见示例为 `~/.pstack/npx/plugins/pstack`，以清单实际输出为准），读取 `RUNTIME.md`、`CODEX.md`、`skills/poteto-mode/worker.md`、`skills/poteto-mode/SKILL.md`。
  - `agy` 端：从 `agy plugin list --json` 找到 `enabled: true` 的 `pstack` 实际 `path`（常见示例为 `~/.gemini/config/plugins/pstack`，以清单输出为准），读取 `RUNTIME.md`、`AGY.md`、`skills/poteto-mode/worker.md`、`skills/poteto-mode/SKILL.md`。原生角色存在时优先用 `poteto-agent`。
  - 不得用同名其他插件顶替。
- 若目标端未装 `pstack`：
  1. 暂不安装时，在 `roles.json` 将该端 `pstack` 设为 `null`，按受限路径运行并在验收记录 C 项标明。
  2. 已获授权且本地存在核实过的发行包（参考发行源 [CapSOSkw/pstack-codex](https://github.com/CapSOSkw/pstack-codex)）时，按下方对应行恢复；无本地可信包时按发行版文档核实来源和版本，不执行未知远程脚本。

```zsh
# 仅在缺失、已授权且该目录确为已核实的本地发行包时执行对应行；已有条目直接跳过。
DIST="$HOME/.pstack/npx"
PLUGIN="$DIST/plugins/pstack"
# 若启用 Codex（确认 .agents/plugins/marketplace.json 声明的名称确为 pstack-npx）：
codex plugin marketplace add "$DIST"
codex plugin add 'pstack@pstack-npx'
# 若启用 agy：
agy plugin install "$PLUGIN"
# 若 agy 已装但未启用：
agy plugin enable pstack
```

安装后重读插件清单，确认路径、版本、启用状态及文件可读。

### 1.3 确认模型映射与 80% 自动压缩目标（含 macOS GUI 与终端继承差异）

附录 `roles.json` 仅为**示例配置**。单 CLI 时把五个执行角色全部映射到已安装 CLI；Manager 跟随当前 Bot 的 CLI；用户或宿主已有确认的模型与 `effort` 直接保留。通道不兼容时立即报告，**不得静默切换供应商或模型**。

**仅核对 `roles.json` 中实际启用的 CLI**，不默改用户全局设置：

| 启用端 | 正确值与 macOS 复核方法 | 不能据此声称 |
|---|---|---|
| `agy` | 终端进程与 Orca GUI 拉起的进程都应看到 `AGY_CLI_AUTO_COMPACT_OVERRIDE=80%`。检查 `echo "${AGY_CLI_AUTO_COMPACT_OVERRIDE:-<unset>}"` 与 `launchctl getenv AGY_CLI_AUTO_COMPACT_OVERRIDE`；并在新交互会话用 `/context` 或 `/model` 核对有效阈值 | 写入 `~/.zshrc` 会让 Finder/Dock 启动的 `Orca.app` 自动继承。裸值 `80` 是 token 数，`0.8` 不等价，`ORVERRIDE` 为错拼 |
| `Codex` | 在 `${CODEX_HOME:-$HOME/.codex}/config.toml` 顶层读 `model_post_turn_compact_threshold_percent = 80`；新会话用宿主 `config/read` 核对有效值，检查活动 profile 与 CLI 覆盖 | 回合内精确触发。该值为**回合结束**时按可用窗口检查 |
| 通用 | 启动及换模型时核对；静态不达标、GUI/终端继承不一致或无法确定时如实报告 | 存在内置告警，或已完成完整窗口 80% 临界点压测 |

**macOS 持久化与继承差异说明（重要）**：
1. **交互终端（`zsh`）**：从 `~/.zprofile`（登录 shell）和 `~/.zshrc`（交互 shell）继承环境变量。
2. **GUI 应用（如从 Dock/Finder 启动的 `Orca.app`）**：由 `launchd` 启动，**默认不读取 `~/.zshrc`**，而是继承 `launchd` 用户会话环境（可通过 `launchctl getenv` 查看）。
3. 仅在用户明确授权修正 `agy` 环境变量时，先记录旧值再按需同时处理终端与 GUI 会话：

```zsh
# 只读核对当前状态（安全，不写入）：
echo "Process:   ${AGY_CLI_AUTO_COMPACT_OVERRIDE:-<unset>}"
echo "launchctl: $(launchctl getenv AGY_CLI_AUTO_COMPACT_OVERRIDE || true)"

# 以下三项仅在用户明确授权修改全局环境后，按需执行：
# 1) 终端持久化：向 ~/.zprofile（以及非登录交互 shell 用的 ~/.zshrc）追加 export AGY_CLI_AUTO_COMPACT_OVERRIDE='80%'
# 2) 当前登录会话的 GUI 应用立即生效（重开 Orca.app 或新拉起的子进程可继承，注销/重启后失效）：
#    launchctl setenv AGY_CLI_AUTO_COMPACT_OVERRIDE 80%
# 3) 重启后 GUI 持久生效（可选，需用户单独授权）：创建用户级 LaunchAgent
#    ~/Library/LaunchAgents/local.at1.agy-compact.plist（权限 0644，仅调用 /bin/launchctl setenv），
#    再用 launchctl bootstrap "gui/$(id -u)" <plist> 加载；禁止写入 /Library/LaunchDaemons。
```

若仅配置了终端 `export` 而未配置 `launchctl`，Orca GUI 启动的 `agy` worker 可能读不到该变量，此时必须如实标注「终端已设，GUI 进程未继承」。注意**启动顺序**：必须先执行 `launchctl setenv`（或完成 LaunchAgent 加载），再重新启动 `Orca.app`，已运行的旧 GUI 进程不会自动刷新；修改后须在重开后的新 GUI 子进程中复核 `AGY_CLI_AUTO_COMPACT_OVERRIDE`。Codex 仅在获准后于 `${CODEX_HOME:-$HOME/.codex}/config.toml` 首个 `[table]` 前写入或替换唯一顶层整数项 `model_post_turn_compact_threshold_percent = 80`，保留其余字段。

---

## 2　提取、配置、校验与接入

**安装目录**：在目标 Bot 自有的 `skills/agent-team/` 下放五个文件和本向导副本 `SETUP.md`，任务记录放在本 Bot Home 的 `receipts/`。不要编辑 Orca 生成的 `AGENTS.md`、`CLAUDE.md` 或 `bot.json`，不要往其他 Bot 的 Home 写文件。

### 2.1 提取附录材料（macOS 原生 `python3` 安全提取）

使用 `python3` 直接校验普通文件/符号链接并按白名单提取六个 UTF-8 文件，避免 macOS BSD `sed`/`awk` 差异。相同文件跳过；遇到符号链接、非普通目录或不同内容的既有文件会立即中止，保护已定制的 `roles.json`。

```zsh
"$PYTHON_BIN" -X utf8 -B - "$GUIDE" "$BOT_HOME" <<'PY'
import os, re, stat, sys
from pathlib import Path

guide = Path(sys.argv[1]).resolve(strict=True)
bot_home = Path(sys.argv[2]).resolve(strict=True)
team = bot_home / "skills" / "agent-team"
want = ("SKILL.md", "roles.json", "dispatch.md", "reply.md", "team.py")

text = guide.read_text(encoding="utf-8")
pat = re.compile(r"(?ms)^<!-- AT-FILE ([A-Za-z.]+) -->\r?\n`{3}[^\r\n]*\r?\n(.*?)^`{3}\r?$")
blocks = pat.findall(text)
if len(blocks) != len(want) or len(re.findall(r"(?m)^<!-- AT-FILE\b", text)) != len(want):
    raise SystemExit(f"AT-1 文件块数或格式不符：期望 {len(want)}，匹配 {len(blocks)}")

decoded = {}
for name, body in blocks:
    if name not in want or name in decoded:
        raise SystemExit(f"文件名或重复项异常: {name}")
    decoded[name] = body.replace("\r\n", "\n")
decoded["SETUP.md"] = text.replace("\r\n", "\n")

for part in (bot_home / "skills", team, bot_home / "receipts"):
    if os.path.lexists(part):
        st = part.lstat()
        if part.is_symlink() or not stat.S_ISDIR(st.st_mode):
            raise SystemExit(f"不安全的目录（链接或非目录）: {part}")

for name, content in decoded.items():
    p = team / name
    if os.path.lexists(p):
        st = p.lstat()
        if p.is_symlink() or not stat.S_ISREG(st.st_mode):
            raise SystemExit(f"目标不是普通文件: {p}")
        if p.read_text(encoding="utf-8").replace("\r\n", "\n") != content:
            raise SystemExit(f"已有不同文件，保留并检查: {p}")

team.mkdir(parents=True, exist_ok=True)
for name, content in decoded.items():
    p = team / name
    if not os.path.lexists(p):
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
print("Extracted OK:", sorted(decoded.keys()))
PY

"$PYTHON_BIN" -X utf8 -B "$TOOL" smoke
```

> **提示**：若在严格限制 heredoc 的自动化环境中运行，可将上方 Python 提取片段先保存为临时 `.py` 文件，再用 `"$PYTHON_BIN" -X utf8 -B /tmp/.../extract.py "$GUIDE" "$BOT_HOME"` 执行并在完成后删除该临时文件。

### 2.2 更新 `roles.json` 并运行 `doctor`

1. 确认 `smoke` 输出 `"test": "PASS"`（仅使用自清理临时目录，不触碰真实 `receipts/`）。
2. 编辑 `$TEAM/roles.json`：
   - 填入第 1 节发现的真实 `pstack` 根目录（或将未装 `pstack` 的启用端显式设为 `null`）。
   - 按实际安装的 CLI 与用户确认的模型/强度更新 `roles`，并把 `"config_status"` 改为 `"configured"`。
   - 建议收紧本 Bot 记录目录权限：`mkdir -p "$BOT_HOME/receipts" && chmod 700 "$BOT_HOME/receipts"`（仅当 `receipts` 非符号链接时）。
3. 运行静态检查：

```zsh
doctor_rc=0
"$PYTHON_BIN" -X utf8 -B "$TOOL" doctor || doctor_rc=$?
case "$doctor_rc" in
  0) echo "doctor 静态检查通过" ;;
  2) echo "doctor 有告警，请报告 issues 并核实后再继续" >&2 ;;
  *) echo "doctor 执行失败（退出码 $doctor_rc），停止并检查配置" >&2; exit "$doctor_rc" ;;
esac
```

退出码解读：
- **`0`**：角色结构、已启用端的 `pstack` 路径（若启用）与静态压缩设置匹配。实时插件状态、运行模型与有效阈值仍以宿主回执为准。
- **`2`**：存在静态告警（详见 `issues`，如 `agy` 进程值与 `launchctl` 不一致、或 Codex profile 需复核）。立即报告实际值与预期值，缺失能力路径不派工。
- **其他非零**：结构或解析错误；保留现场并排查，不原地猜修。

### 2.3 接入当前 Bot 的 `SOUL.md`

先检查 `SOUL.md` 有无冲突约束；保留原身份，无法调和的冲突交用户决定。以下片段使用 `python3` 安全校验非符号链接、创建备份 `SOUL.before-AT1.bak` 并追加可撤销的 `AT-1` 入口：

```zsh
"$PYTHON_BIN" -X utf8 -B - "$BOT_HOME" "$TEAM" <<'PY'
import os, stat, sys
from pathlib import Path

bot_home = Path(sys.argv[1]).resolve(strict=True)
team = Path(sys.argv[2]).resolve(strict=True)
soul = bot_home / "SOUL.md"
st = soul.lstat()
if soul.is_symlink() or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
    raise SystemExit("SOUL.md 不是独立普通文件，停止写入")

open_tag = "<!-- AT-1 BEGIN -->"
close_tag = "<!-- AT-1 END -->"
rule = "\n".join([
    open_tag,
    "作为本 Bot 的 Manager，首次处理任务及恢复任务时先读本 Bot Home 下的 skills/agent-team/SKILL.md，按需查该目录的 SETUP.md。遵守已有权限和用户决定。",
    "若本机具备 Python 3.9+，新会话先做一次 team.py doctor，差异或无法确认的能力向用户报告。先查记录再派单。给子 Agent 独立的精简上下文、执行端技能路径、检查范围和停止条件。",
    close_tag,
])

original = soul.read_bytes()
src = original.decode("utf-8").replace("\r\n", "\n")
if open_tag in src or close_tag in src:
    if rule not in src:
        raise SystemExit("已有不同版本或不完整的 AT-1 入口，请先人工合并差异")
else:
    backup = team / "SOUL.before-AT1.bak"
    fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(original)
    if soul.read_bytes() != original:
        raise SystemExit("SOUL.md 刚发生变化，停止写入")
    with soul.open("a", encoding="utf-8", newline="\n") as f:
        f.write("\n" + rule + "\n")

if rule not in soul.read_text(encoding="utf-8"):
    raise SystemExit("SOUL.md 入口回读校验失败")
print("SOUL.md attached OK")
PY
```

在当前会话主动读取落地的 `SKILL.md` 与已启用端的 `pstack` 核心文件。下一次新会话核对入口是否自动加载（不清空用户聊天，不把手动读取冒充自动加载）。

### 2.4 无 Python 3.9+ 的受限手工路径

若第 1.1 节未发现可用的 `python3`（>= 3.9），可按以下受限路径落地（不运行 `team.py`，并在 A 至 H 验收记录中明确标注「无 Python 3.9+，手工记录与手工核对」）：

1. **手工提取**：先确认 `$BOT_HOME/skills`、`$TEAM`、`$BOT_HOME/receipts` 与各目标文件均非符号链接且为普通目录/文件，再创建 `$TEAM` 并按 UTF-8（权限 `0600`）手工保存附录中的 `SKILL.md`、`roles.json`、`dispatch.md`、`reply.md` 及本向导副本 `SETUP.md`（已有不同内容时保留并对比，不覆盖定制文件）；跳过 `team.py` 与 `smoke`。
2. **手工配置与核对**：按第 1 节结果编辑 `$TEAM/roles.json`；人工核对已启用端的 `pstack` 文件、进程/`launchctl` 环境变量或 `config.toml`（替代 `team.py doctor`）。
3. **手工接入 `SOUL.md`**：先确认 `$BOT_HOME/SOUL.md` 为独立普通文件（非符号链接且硬链接数为 1）。若已含 `<!-- AT-1 BEGIN -->` 或 `<!-- AT-1 END -->`，仅在内容完全一致时跳过，否则先人工合并；首次接入前复制备份到 `$TEAM/SOUL.before-AT1.bak`（**若备份已存在禁止覆盖**，`chmod 600`），再向 `SOUL.md` 末尾追加入口段落，注明无 Python 时跳过 `team.py doctor` 并手工维护记录。
4. **手工记录与派单**：创建 `$BOT_HOME/receipts`（`chmod 700`）并手工维护 `at-<任务键>.json` 与派单正文，不创建依赖 `team.py gc` 的定时清理自动化。

---

## 3　日常运行规程

两端治理语义与 [setup/windows.md](./windows.md) 完全一致：

### 3.1 先定义完成，再选择执行路径

- **User 与 Manager**：明确目标、非目标、约束、边界、验收标准、必测项、交付物和停止条件。Manager 先查事实并合并未决问题；简单问答直接答，不套派单模板。
- **Manager**：权限内的小事可直接处理，或直派一名 Worker 并兼任 PM；复杂任务转交项目 PM。**只有 Manager 和 PM 可自主派单。** 目标变更与高风险操作由 Manager 统一找用户确认。
- **PM**：决定任务粒度、依赖、测试与返工范围、重试上限和停止条件。独立块并行，共用写入点指定唯一负责人，并发写入块各用独立工作区。PM 不得降低用户验收标准。
- **Worker**：在边界内自主实现，只做派单要求的必要检查并交回成果与证据；禁止自行转派或擅自加测。
- **Tester**：针对 PM 指定的具体集成版本逐项验收，复用条件未变的已有证据；不得仅凭 Worker 自报判通过。出现影响结论的新风险时回 PM 决定是否加测。
- **Operator**：按已授权范围准备测试构建或执行外部操作。验收通过不自动授予正式合并、上传、发布或删除权限；正式操作前核对用户批准的对象、范围与版本，遵守回滚、备份与独立审查要求；版本变化先停。
- **失败与重试**：用原始证据说明版本、预期、实际、原因或待查项，定向返工。模型或通道不兼容先停并报告，不静默换模型。未另定上限时，同一 Agent 同一方案连续失败两次停下该路径，交用户决定；独立分支继续。
- **同步与停止**：需求变更时只暂停受影响分支、更新记录并通知相关人；取消或暂停前核实在途写操作。分歧由 PM 依证据裁定，涉及目标或授权交用户裁定。达到交付标准即停。

### 3.2 记录生命周期与派单隔离

| 时机 | 动作 |
|---|---|
| 开始 | 查已有 Orca 事项、执行者、相关工作区与 `receipts/at-*.json`。同一交付物用稳定任务键，无记录才 `open`；约定唯一维护人 |
| 分派 | 查现有状态与证据；先 `claim` 负责人、角色与范围（记为 `running`），再发派单。跨任务、语义重叠与文件冲突仍由 PM 核对 |
| 收到回报 | 维护人按需 `mark` 记录真实 `dispatchId`、版本、状态或脱敏证据索引，用 `note` 记关键决定；无变化不重复写 |
| 暂停与恢复 | 读原记录、最新目标与真实运行状态；优先续接原会话，确认无在途写操作再启替代者；只交接未完成部分 |
| 结束 | 所有子任务均收口（`done`/`cancelled`/`failed`）后才 `close`。受阻或暂停中不得 `close` |

`team.py` 使用原子目录锁 `receipts/.at1-lock`。若异常退出遗留空锁目录，确认本 Bot 无写入进程且目录为空后仅用 `rmdir "$BOT_HOME/receipts/.at1-lock"` 清理，**禁止使用 `rm -rf`**。任务键、子键与技能名限小写英数字、`-` 和 `_`（首字符英数字，最长 64 字符）。

**隔离与宿主选择**：
- 子任务只收提炼后的精简派单，不粘贴父聊天全文、凭据或无关日志。
- 原生隔离：Codex 用 `spawn_agent(message=派单正文, fork_turns="none")` 等效接口；`agy` 通过 `invoke_subagent` 传独立初始提示。无法保证隔离时改用独立 Orca 会话。
- 按目标执行端解析 `pstack` 真实绝对路径，首行读 `worker.md`，再读 `RUNTIME.md`、适配器、`poteto-mode/SKILL.md` 与场景技能。
- 精确模型/强度、跨 CLI、会话续接或受仓库规则约束时优先 Orca 调度，始终以运行回执为准。

**正式任务 Orca 调度示例**（运行参考，**不要在安装阶段运行**）：

```zsh
# 填入 $ITEM、$REPO_ID、$ROLE 与派单绝对路径 $SPEC
IFS=$'\t' read -r R_AGENT R_MODEL R_EFFORT < <("$PYTHON_BIN" -X utf8 -B -c '
import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8-sig"))["roles"][sys.argv[2]]
print(r["agent"], r["model"], r["effort"], sep="\t")
' "$TEAM/roles.json" "$ROLE")

"$ORCA" orchestration worker-start --environment local --worktree new-top-level --repo "id:$REPO_ID" --item "$ITEM" --agent "$R_AGENT" --model "$R_MODEL" --effort "$R_EFFORT" --spec-file "$SPEC"
# 记录真实返回的 DISPATCH，核实运行回执：
"$ORCA" orchestration worker-show --environment local --dispatch "$DISPATCH"
# 仅续接原执行者时使用：
"$ORCA" orchestration send --to "dispatch:$DISPATCH" --subject '继续原任务' --body-file "$FOLLOW_UP"
```

---

## 4　超过 30 天的临时记录清理

`team.py gc` 仅清理属于本 Bot 且已关闭严格超过 30 天（按 UTC 结束时间）的合规 `AT-1` 临时记录；活动、暂停、近期、外来、损坏、符号链接及硬链接文件均保留。自动清理必须走 Orca Automation，**不得改用系统 `cron`、`launchd` 定时删文件或裸 `find ... -delete`**。

1. 先执行只读预览：`"$PYTHON_BIN" -X utf8 -B "$TOOL" gc`（无 `--apply` 绝不删除，且不会创建 `receipts/` 目录或 `.at1-lock` 锁；仅 `gc --apply` 获取目录锁并删除合规文件）。未获定时清理授权时只交付预览并标注「待授权」。
2. 获授权后查重、读取自动化指引并先运行 `trigger-options` 核对当前版本参数。
3. **macOS 自动化路径提示**：在 Automation prompt 中写明 `PYTHON_BIN` 与 `TOOL` 的**绝对路径**，避免 GUI/后台任务 `PATH` 缺少 Homebrew 目录。

```zsh
"$ORCA" skills get orca-cli --reference automations
"$ORCA" automations list --json
"$ORCA" automations create --help
```

```zsh
JOB_NAME="AT-1 receipts 30d · $BOT"
JOB_TEXT="仅执行本 Bot 的 AT-1 记录清理。使用 ${PYTHON_BIN} -X utf8 -B 运行 ${TOOL} gc 预览。退出非零则保留并报告。仅预览有合规候选且本 Bot 的授权仍有效时，原命令追加 --apply。禁止直接删文件。"
"$ORCA" automations trigger-options --bot "$BOT"
# 核对触发器选项后再执行创建：
"$ORCA" automations create --bot "$BOT" --name "$JOB_NAME" --trigger daily --time '09:00' --timezone 'Asia/Hong_Kong' --runs-in new --results-to none --prompt "$JOB_TEXT" --enabled --json
```

通过 `"$ORCA" automations show <返回的ID>` 核对归属、启用、日程与路径并保留回执。不要为测试提前清理真实历史记录。

---

## 5　最小验证

只跑一次离线检查加一条真实只读小链路，复用同一组证据。**不得在缺少真机实测回执时自报通过。**

### 5.1 离线检查与练习派单生成

```zsh
RUN_DIR="$(mktemp -d "${TMPDIR:-/tmp}/at1-XXXXXX")"
chmod 700 "$RUN_DIR"
INPUT_FILE="$RUN_DIR/job.json"
SPEC="$RUN_DIR/dispatch.md"
KEY='at1-setup-01'

if [[ -e "$BOT_HOME/receipts/at-${KEY}.json" ]]; then
  echo "已有该任务键，先 show 再续接或换新键" >&2
  exit 1
fi
"$PYTHON_BIN" -X utf8 -B "$TOOL" open "$KEY" '把空结果提示改成一句准确的中文'
"$PYTHON_BIN" -X utf8 -B "$TOOL" show "$KEY"
"$PYTHON_BIN" -X utf8 -B "$TOOL" claim "$KEY" wording Worker Worker-A '空结果提示 v1'
```

将以下 JSON 按 UTF-8 保存到 `$INPUT_FILE`（若 Worker 端未启用 `pstack`，将 `"skill"` 改为 `"none"`；不要加入父会话标记）：

```json
{
  "task": "at1-setup-01",
  "part": "wording",
  "skill": "unslop",
  "context": "虚构的订单导出。测试标记 AT1-WORD-17。原文为：很遗憾地通知您，您当前所选择的时间段暂时没有任何可以导出的订单数据。",
  "workspace": "仅输入文本 v1，无仓库操作",
  "limits": "只读清单中的技能文件，只处理这句话。不写文件，不发外部消息，不执行额外测试，不派工。",
  "accept": "提示保留所选时段和无订单可导出的含义，正文至多 20 个汉字。",
  "checks": "只检查含义与字数，附读到的技能名和测试标记，达到即停。",
  "deliver": "一条简洁提示及最小证据",
  "to": "本次派单的 Manager"
}
```

生成并校验派单文件：

```zsh
"$PYTHON_BIN" -X utf8 -B "$TOOL" brief "$INPUT_FILE" --out "$SPEC"
if grep -Fq '{{' "$SPEC"; then
  echo "派单模板存在未替换占位符" >&2
  exit 1
fi
```

### 5.2 一次真实只读派单

优先验证实际要用的路线。若宿主规则禁止在 Bot Home 启动执行者，换用用户许可的空白验证工作区选择器。

1. 给 Manager 留一个不写入 `$SPEC` 的随机父标记，仅把 `$SPEC` 全文传给子任务。
2. 原生路线按第 3.2 节原生隔离接口发送；Orca 路线将 `ITEM` 设为当前搭建事项正整数编号后执行下段。单 CLI 或两端相同则标注「未验证跨 CLI」。
3. 记录真实 `DISPATCH`，需要等待唤醒时把 `KEY`、`RUN_DIR`、`DISPATCH` 与下一步记入事项后结束本轮；收到回执后运行 `"$PYTHON_BIN" -X utf8 -B "$TOOL" mark "$KEY" wording running "$DISPATCH"`。

```zsh
# 仅用于 Orca 路线；ITEM 须为正整数事项编号
if [[ ! "${ITEM:-}" =~ ^[1-9][0-9]*$ ]]; then
  echo "需提供本次搭建事项正整数编号 ITEM" >&2
  exit 1
fi
IFS=$'\t' read -r W_AGENT W_MODEL W_EFFORT < <("$PYTHON_BIN" -X utf8 -B -c '
import json, sys
r = json.load(open(sys.argv[1], encoding="utf-8-sig"))["roles"]["Worker"]
print(r["agent"], r["model"], r["effort"], sep="\t")
' "$TEAM/roles.json")

"$ORCA" orchestration worker-start --environment local --worktree current --item "$ITEM" --task-title 'AT-1 只读提示语验证' --agent "$W_AGENT" --model "$W_MODEL" --effort "$W_EFFORT" --spec-file "$SPEC"
```

核对回执与事件（`worker-show` / `worker-read --limit 30`）：确认提示语保留含义且至多 20 汉字、带 `AT1-WORD-17`、无父标记、技能读取与无越界行为（缺工具事件时标「未核实」）。Orca 路线空闲后可选做一次续接验证（`orchestration send --to "dispatch:$DISPATCH"` 追问上次标记，不在追问中透露标记）。验收通过后填入 `EVIDENCE` 收口：

```zsh
if [[ -z "${EVIDENCE:-}" ]]; then
  echo "缺少验证证据摘要 EVIDENCE" >&2
  exit 1
fi
"$PYTHON_BIN" -X utf8 -B "$TOOL" mark "$KEY" wording done "$EVIDENCE"
"$PYTHON_BIN" -X utf8 -B "$TOOL" close "$KEY" '只读样本已验收，未执行外部操作'
"$PYTHON_BIN" -X utf8 -B "$TOOL" show "$KEY"
"$PYTHON_BIN" -X utf8 -B "$TOOL" gc
```

### 5.3 PM 判断桌面推演

同 Windows 向导：对「按日期导出订单，中途包含结束日全天，A 版漏最后一单，B 版仅修日期边界、空结果契约不变，用户批 B 但待合并变成 C」情境交付分工、复验与停止清单（仅推演，不计作实际操作）。

---

## 6　A 至 H 可核实验收记录

每项状态只填 `通过 / 部分通过 / 未通过 / 未验证`，并标明证据类型（`实测 / 静态 / 推演`）。

| 项目 | 至少给出这些证据 | 不可误判 |
|---|---|---|
| **A 身份与入口** | 本 Bot、Home、`SOUL.md` 标记、落地文件清单、下一次会话入口观测 | 写了文件不证明已自动加载 |
| **B 角色与路由** | 五执行角色映射（含单/双 CLI 说明）、谁可派单、实际 `agent/model/effort` 与差异 | 模型列表或派单文本不证明运行值 |
| **C 技能与隔离** | 已启用端 `pstack` 实际路径与版本（或无 pstack 受限说明）、隔离参数、样本标记、技能读取与越界检查 | 缺工具事件记录须注明未核实 |
| **D 自动压缩** | 已启用端的终端进程值、`launchctl` 值（macOS GUI 继承）或 `config.toml` 有效值、偏差报告；未启用端标「未启用」 | 不要求压测 80% 临界点；终端有值不代表 GUI 已继承 |
| **E 记录生命周期** | `smoke` 结果、本次真实记录负责人/状态/版本/证据/结束时间、`gc` 预览 | 不触碰活动、外来或正式文件 |
| **F 调度与续接** | 真实任务 ID 与宿主回执、回复内容、会话是否同一、是否验证跨 CLI | 普通续接不证明崩溃恢复 |
| **G 清理自动化** | 所属 Bot、自动化 ID、时区、启用状态，或未获授权原因 | 已注册不等于已执行 |
| **H 用户场景** | 变更同步、验证复用、定向返工与拒绝错版 C 的推演结论 | 推演不等于真实发布 |

---

## 7　维护与撤回

- **更新维护**：复用原事项与执行者；更新前先对比现状，保留定制 `roles.json`，不创建重复清理自动化。
- **撤回步骤**：
  1. 停止新派单并核实在途任务。
  2. 若新建了清理自动化，仅禁用本次 ID：`"$ORCA" automations edit <实际ID> --disabled`。
  3. 仅移除 `SOUL.md` 中 `<!-- AT-1 BEGIN -->` 至 `<!-- AT-1 END -->` 段落（含标记）；有后续编辑时**不要用备份整文件覆盖**。
  4. 保留或归档本 Bot 的 `skills/agent-team/`、`receipts/` 与验收记录；永久删除须另获授权。
  5. 若本次获准修改了 `~/.zprofile`、`~/.zshrc`、`launchctl`、用户 LaunchAgent plist 或 Codex `config.toml`，核实无后续变更后再仅撤回本次改动：若加载了用户 LaunchAgent，先执行 `launchctl bootout "gui/$(id -u)" ~/Library/LaunchAgents/local.at1.agy-compact.plist` 并移走该 plist；**由于 `bootout` 不会撤销当前会话中已设置的 `launchd` 环境变量**，还须接着执行 `launchctl unsetenv AGY_CLI_AUTO_COMPACT_OVERRIDE`（若安装前存在旧值则用 `launchctl setenv AGY_CLI_AUTO_COMPACT_OVERRIDE <旧值>` 恢复），并重启 `Orca.app` 在新 GUI 进程中复核生效。共享软件原样保留。

---

## 8 Mac 真机验证交接清单

面向 Keyuan 与 Mac 端 Agent：本向导尚未在真实 macOS 上实测。真机验证完成后，请回传证据以将本文从「待真机验证初稿」升级为已实测版本。

### 8.1 最小真机验证步骤

1. **环境与路径探测**：在 Mac 端 Orca Bot 会话与原生 Terminal.app 分别运行第 1.1 节探测片段，比对 `PATH`、`python3` 实际路径、`orca`/`codex`/`agy` 是否可被 Orca 子进程直接解析。
2. **提取与离线自检**：在隔离临时目录或指定测试 Bot Home 执行第 2.1 节提取与 `smoke`，确认文件权限（`0600`）、UTF-8 编码与 `smoke` 输出 `PASS`。
3. **`doctor` 与 GUI/终端继承核实**：配置 `roles.json` 后，在 Terminal 与 Orca 拉起的子进程中分别跑 `team.py doctor`；重点核对 `agy` 的 `process` vs `launchctl` 输出以及 `Codex` `config.toml` 解析（若本机 Python 为 3.9/3.10，顺带验证无 `tomllib` 回退解析行为）。
4. **一次真实只读派单**：执行第 5.1 与 5.2 节，核实派单生成、技能读取、无父标记泄漏、回执记录与 `close`/`gc` 预览。
5. **入口与撤回演练**：核实 `SOUL.md` 标记追加、下一次新会话入口观测及第 7 节局部撤回不破坏原文件；若获准测试自动化，仅核对 `automations trigger-options` 与注册回执（不提前删真实数据）。

### 8.2 需带回的反馈证据

- `sw_vers`、`uname -sm`、`orca --version`、`python3 --version` 及实际路径、已安装 CLI 与 `pstack` 版本及实际根目录。
- Terminal 与 Orca 子进程两处 `team.py doctor` 的脱敏 JSON 输出，以及 `smoke` 输出。
- 一次真实只读样本的 `dispatchId`、`worker-show` 脱敏回执、`show`/`gc` 预览输出和完整 A 至 H 验收记录。
- 任何命令报错原样（含退出码、BSD 工具兼容问题、权限/Gatekeeper 提示或 PATH 缺失细节）。

### 8.3 待真机确认并完善的事项

- `Orca.app` 从 Finder / Dock 启动时实际继承的 `PATH`（Apple Silicon `/opt/homebrew/bin` 与 Intel `/usr/local/bin` 是否默认可见）。
- `agy` 在 macOS 下通过 `launchctl setenv` 或用户 `LaunchAgent` 设置 `AGY_CLI_AUTO_COMPACT_OVERRIDE=80%` 后，新开会话 `/context` 或 `/model` 的真实生效表现。
- macOS 上 `codex plugin list` 与 `agy plugin list --json` 的实际默认插件路径（是否与 `~/.pstack/npx/plugins/pstack`、`~/.gemini/config/plugins/pstack` 一致或位于 `~/Library/Application Support/...`）。
- macOS 上 Orca Automation 运行 `team.py gc` 时的默认 `PATH` 与 `python3` 绝对路径兼容性。
- 当本机仅有 Xcode CLT Python 3.9（无 Homebrew Python 3.11+）时，`team.py doctor` 顶层 TOML 回退解析对真实 `~/.codex/config.toml` 的覆盖度。

---

## 附录　安装材料

以下五个 `AT-FILE` 块与第 2.1 节提取器配套（UTF-8），与 `setup/windows.md` 保持一致（可通过仓库内 `scripts/check_guides.py` 校验）。不要手工展开模板中的双花括号，`team.py brief` 会按任务 JSON 填充。执行前请审查脚本。

### SKILL.md

<!-- AT-FILE SKILL.md -->
```markdown
---
name: agent-team
description: 作为当前 Orca Bot 的 Manager 管理任务、分派、验收和交接。执行者只遵守获派角色的职责。
---

# AT-1 团队约定

- Manager 开始或恢复时读本目录 `roles.json`、当前事项和相关 `receipts`。若本机具备 Python 3.9+，新会话先做一次 `team.py doctor`；无可用 Python 时按人工核对与手工记录受限路径执行并标明。若当前宿主在 `roles.json` 中启用了 `pstack`，显式读取其根目录下的 `RUNTIME.md`、对应的 `CODEX.md` 或 `AGY.md` 与 `skills/poteto-mode/SKILL.md`；未启用时按受限路径执行并注明。每次派单核对实际环境、授权与范围。跨工作区使用本技能与模板的绝对路径。记录目录固定在本 Bot Home 下，禁止使用其他 Bot 的目录。
- Manager 先查事实，向用户明确目标、排除项、边界、约束、验收标准、必测项、交付物与停止条件。已有明确答案不重问；简单问答直接答。简单任务由 Manager 兼任 PM，依宿主规则直接处理或直派一名执行者；复杂任务把提炼后的摘要交给对应项目 PM。
- 角色规则受宿主安全、权限与用户授权约束。团队内部优先级依次为：用户明确要求 > 团队通则 > 职位权限 > 本次派单 > 技能默认流程。引入技能不会扩大权限。仅 Manager 和 PM 可自主派单。启用 `pstack` 的执行角色先读 `worker.md`、宿主适配器与 `poteto-mode`，再读本次必要场景技能。先读派单边界，禁止未授权的额外派工、测试、评审和外部写入。
- PM 决定任务粒度、依赖、测试范围、返工范围、重试上限与停止条件。按可交付块并行，共用写入点指定唯一负责人，并发写入块各自使用独立工作区。Worker 在边界内自主实现，只做派单要求的必要检查并交回成果与证据。Tester 针对指定集成版本验收，复用版本与前提仍适用的证据；条件变化时只补对应检查，拿齐约定证据即停。
- 失败时由 PM 向对应 Worker 说明版本、预期、实际、原始证据、修改范围与复验范围。同一方案达重试上限即停止重试（未另定上限时连续失败两次即停该路径）。分歧按证据裁定，超出授权或变更目标交用户裁定。模型或通道不兼容时不原样重试、不静默换模型。需求变化时更新记录、只暂停受影响分支并通知相关执行者；暂停或取消前核实在途写操作。
- PM 汇总验收结论，Manager 向用户回报结果、依据与遗留风险。Operator 执行获准的构建、GitHub 写入或其他外部操作。正式合并、上传、发布、删除前必须核对用户授权、操作对象与已验收版本，遵守回滚、备份与独立审查要求。版本不符先停，由 PM 判差异；授权未覆盖须重新确认。成功仅以真实回执为准。
- 需要精确模型/强度、跨 CLI 或会话续接时优先通过 Orca 调度，显式传 `agent`/`model`/`effort` 并核实回执。单 CLI 仅承诺已启用端能力。轻量任务且能力与权限满足时可用原生子 Agent：Codex 显式 `fork_turns=none`，`agy` 传独立初始提示，禁止转发父聊天全文。每次核实角色、参数与技能可用性；阈值或技能加载异常或无法确认时报告具体影响。
- 在 Bot Home 用 Python 3.9+（推荐 3.11+；Windows 用 `python`，macOS 用 `python3`）调用本目录 `team.py`，命令行使用独立参数。一个交付物对应一个事项与稳定任务键，由 Manager 或 PM 担任唯一维护人：`open` 建档、`show` 查重、`claim` 先占位再派单、`brief <job.json> [--out <spec>]` 生成派单。已有记录先核实原执行者并优先续接；派单失败核实后 `mark` 为 `failed`。每次回报按需 `mark`（状态可选 `running`/`paused`/`blocked`/`done`/`failed`/`cancelled`）或 `note`，全部子任务收口后才 `close`。改版任务换子键以保留旧证据；受阻或暂停中不得 `close`。
- 压缩或中断后，先核对事项、最近决定、交付版本、活动回执、证据与下一步，不重复已生效的外部操作。后台任务靠 Orca 唤醒，遵守 `worker_done` 与原事项回报路径，不忙轮询。每次结案记录 UTC 结束时间，仅由获授权的清理流程移除已关闭严格超过 30 天的本 Bot 临时记录，正式交付物另存。
- 同目录配套文件为 `roles.json`、`dispatch.md`、`reply.md`、`team.py` 与 `SETUP.md`。日常使用按需查阅 `SETUP.md` 运行章节，不自动重装。
```

### roles.json

<!-- AT-FILE roles.json -->
```json
{
  "schema": "AT-1",
  "config_status": "example-edit-after-discovery",
  "pstack": {
    "codex": "~/.pstack/npx/plugins/pstack",
    "antigravity": "~/.gemini/config/plugins/pstack"
  },
  "roles": {
    "Manager":  {"agent": "codex",       "model": "inherit",       "effort": "inherit"},
    "PM":       {"agent": "antigravity", "model": "gemini-4-neon", "effort": "high"},
    "Worker":   {"agent": "codex",       "model": "gpt-6.3-astra", "effort": "high"},
    "Tester":   {"agent": "codex",       "model": "gpt-6.2-sol",   "effort": "high"},
    "Operator": {"agent": "codex",       "model": "gpt-6.3-astra", "effort": "high"}
  }
}
```

### dispatch.md

<!-- AT-FILE dispatch.md -->
```markdown
{{first}}
目标 {{goal}}
职位 {{role}} · 负责人 {{owner}} · 任务 {{task}} / {{part}}
本职要求 {{duty}}
期望参数 {{agent}} / {{model}} / {{effort}}。实际值由宿主回执核实，不能凭本行认定。
读取以下执行端文件，按角色和本次范围使用技能
{{paths}}

父级提炼的必要背景 {{context}}
工作位置与输入版本 {{workspace}}
允许的工作范围 {{scope}}
限制、禁止项和授权 {{limits}}
验收标准 {{accept}}
必要检查、可复用证据与停止条件 {{checks}}
交付物 {{deliver}}
向谁回报 {{to}}

不得转发父对话或自行扩大检查。只有被派为 PM 且范围允许时才可另派。文件或能力不足时回报阻碍。若有冲突遵守宿主与上级权限。本单使用以下回复模板。

{{reply}}
```

### reply.md

<!-- AT-FILE reply.md -->
```markdown
结论  完成 / 部分完成 / 受阻，说明对应任务及角色
成果  位置、对象和版本，标出已改变的部分
证据  按验收项列预期、实际结果、版本、条件及脱敏来源。复用项注明依据
缺口  失败原因或未知项、影响、是否需要用户取舍
交接  当前状态、剩余动作及已执行的外部操作，未执行时明确写无

Worker 报必要检查。Tester 对照指定版本逐项给结论。Operator 附执行对象、授权范围和真实回执。PM 合并各方结论与未决项后回复 Manager。Orca worker 按调度指引提交 worker_done，终止与验收通过分开记录。
```

### team.py

<!-- AT-FILE team.py -->
```python
"""Agent Team AT-1. Python 3.9+. No network, model calls or repository operations."""
import json, os, re, stat, subprocess, sys, tempfile
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent / "receipts"
ROLE = json.loads((BASE / "roles.json").read_text(encoding="utf-8-sig"))
UTC = timezone.utc
VALID = r"[a-z0-9][a-z0-9_-]{0,63}"
ADAPTERS = {"codex": "CODEX.md", "antigravity": "AGY.md"}
PERCENT = "model_post_turn_compact_threshold_percent"
EVENT_LENGTHS = {"open": 3, "claim": 6, "mark": 5, "note": 3, "close": 3}
JOB_STATES = ("running", "blocked", "paused", "done", "failed", "cancelled")
AGY_ENV = "AGY_CLI_AUTO_COMPACT_OVERRIDE"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def name(s):
    require(isinstance(s, str) and re.fullmatch(VALID, s), "bad id")
    return s

def plain(p):
    try:
        t = p.lstat()
    except FileNotFoundError:
        return True
    return (not p.is_symlink() and not (getattr(t, "st_file_attributes", 0)
            & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
            and (stat.S_ISREG(t.st_mode) or stat.S_ISDIR(t.st_mode)))

def now():
    return datetime.now(UTC).isoformat()

def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def plugin(config, host):
    paths = config.get("pstack", {})
    require(isinstance(paths, dict), "pstack must be an object")
    raw = paths.get(host)
    if raw is None:
        return None
    require(isinstance(raw, str) and raw.strip(), "expected plugin path or null")
    path = Path(raw).expanduser()
    require(path.is_absolute(), "absolute plugin path required")
    return path.resolve(strict=True)

def files(root, host, skill=None):
    p = root / "skills" / "poteto-mode"
    ff = [p/"worker.md", root/"RUNTIME.md"]
    if host in ADAPTERS:
        ff.append(root/ADAPTERS[host])
    ff.append(p/"SKILL.md")
    if skill is not None:
        ff.append(root/"skills"/name(skill)/"SKILL.md")
    resolved = []
    for f in ff:
        real = f.resolve(strict=True)
        require(real.is_relative_to(root) and real.is_file(), "external or invalid file " + str(f))
        resolved.append(real)
    return list(dict.fromkeys(resolved))

def simple_toml(text):
    """Strict scalar subset for Python 3.9-3.10. Never infer top-level keys from tables."""
    data = {}
    table = ()
    tables, fields = set(), set()
    key = r"[A-Za-z0-9_-]+|'[A-Za-z0-9_-]+'|\"[A-Za-z0-9_-]+\""
    for n, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        error = f"unsupported or ambiguous TOML at line {n} (use Python 3.11+)"
        require(not re.search(r"[\x00-\x08\x0a-\x1f\x7f]", line), error)
        line = line.strip(" \t")
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            header = re.fullmatch(rf"\[[ \t]*((?:{key})(?:[ \t]*\.[ \t]*(?:{key}))*)[ \t]*\][ \t]*(?:#.*)?", line)
            require(header, error)
            table = tuple(part.strip(" \t'\"") for part in header[1].split("."))
            require(table not in tables and
                    all(table[:i] not in fields for i in range(1, len(table)+1)), error)
            tables.add(table)
            if table[0] in ("profile", "profiles"):
                data["profiles"] = True
            continue
        match = re.fullmatch(rf"({key})[ \t]*=[ \t]*" +
            r"""('[^'\x00-\x08\x0a-\x1f\x7f]*'|"(?:[^"\\\x00-\x1f\x7f]|\\["\\btnfr])*"|"""
            r"[+-]?(?:0|[1-9](?:_?[0-9])*)|true|false)[ \t]*(?:#.*)?", line)
        require(match, error)
        k, value = match.groups()
        k = k.strip("'\"")
        path = table + (k,)
        require(path not in fields and not any(t[:len(path)] == path for t in tables), error)
        fields.add(path)
        if table:
            continue
        if value.startswith("'"):
            data[k] = value[1:-1]
        elif value.startswith('"') or value in ("true", "false"):
            data[k] = json.loads(value)
        else:
            data[k] = int(value)
    return data

def valid_percent(value):
    return type(value) is int and value == 80

def codex_check(issues):
    cfg = Path(os.getenv("CODEX_HOME") or Path.home()/".codex") / "config.toml"
    result = {"config": str(cfg)}
    try:
        text = cfg.read_bytes().decode("utf-8-sig")
        if sys.version_info >= (3, 11):
            import tomllib
            data = tomllib.loads(text)
        else:
            data = simple_toml(text)
    except (OSError, ValueError) as e:
        issues.append(f"cannot read or parse Codex config: {e}")
        return result
    pct = data.get(PERCENT)
    result[PERCENT] = pct if type(pct) in (int, bool, str) else None
    if not valid_percent(pct):
        issues.append(f"Codex {PERCENT} must be integer 80")
    if "model_auto_compact_token_limit" in data:
        issues.append("inspect additional model_auto_compact_token_limit")
    if "profile" in data or "profiles" in data:
        issues.append("check selected profile effective settings")
    return result

def agy_check(issues):
    process = os.getenv(AGY_ENV)
    result = {"process": process}
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                user = winreg.QueryValueEx(key, AGY_ENV)[0]
        except OSError:
            user = None
        result["user"] = user if isinstance(user, str) else None
        if process != "80%" or user != "80%":
            issues.append(f"{AGY_ENV} must be 80% in both HKCU Environment and process")
    elif sys.platform == "darwin":
        gui = None
        try:
            check = subprocess.run(["launchctl", "getenv", AGY_ENV], capture_output=True,
                                   text=True, timeout=3, check=True)
            gui = check.stdout.rstrip("\r\n")
        except (OSError, subprocess.SubprocessError, UnicodeError):
            pass
        shell_files = []
        for filename in (".zprofile", ".zshrc", ".bash_profile", ".bashrc"):
            path = Path.home()/filename
            try:
                if path.is_file() and AGY_ENV in path.read_text(encoding="utf-8", errors="replace"):
                    shell_files.append(filename)
            except OSError:
                issues.append(f"cannot read {filename} for shell hints")
        result.update(launchctl=gui, shell_files=shell_files)
        if process != "80%" or gui != "80%":
            issues.append(f"{AGY_ENV} must be 80% in process and launchctl; GUI and terminal may inherit different values")
    else:
        if process != "80%":
            issues.append(f"{AGY_ENV} process value must be 80%")
        issues.append("antigravity persistent environment not statically verified")
    return result

def doctor():
    issues, hosts = [], {}
    roles = ROLE.get("roles") if isinstance(ROLE, dict) else None
    if not isinstance(roles, dict):
        roles = {}
    for role in ("Manager", "PM", "Worker", "Tester", "Operator"):
        if role not in roles:
            issues.append("missing role " + role)
    for role, spec in roles.items():
        for key in ("agent", "model", "effort"):
            value = spec.get(key) if isinstance(spec, dict) else None
            if not isinstance(value, str) or not value.strip():
                issues.append(f"invalid {role}.{key}")
            elif key == "agent":
                hosts.setdefault(value, {})
    for host, info in hosts.items():
        if host not in ADAPTERS:
            info.update(pstack="unverified", compression="unverified")
            issues.append(f"{host} is outside verified adapters")
            continue
        try:
            root = plugin(ROLE, host)
            if root is None:
                info["pstack"] = "disabled"
                issues.append(f"pstack disabled for {host} (degraded mode)")
            else:
                files(root, host)
                info["pstack"] = str(root)
        except (ValueError, OSError, RuntimeError) as e:
            info["pstack"] = "invalid"
            issues.append(f"{host} pstack: {e}")
        info["compression"] = codex_check(issues) if host == "codex" else agy_check(issues)
    emit(dict(check="static", platform=sys.platform, python=sys.version.split()[0],
              active_agents=list(hosts), hosts=hosts, issues=issues))
    return 2 if issues else 0

@contextmanager
def guard(folder):
    require(plain(folder), "linked directory")
    folder.mkdir(mode=0o700, exist_ok=True)
    require(plain(folder) and folder.is_dir(), "not a plain directory")
    lock = folder / ".at1-lock"
    lock.mkdir()
    try:
        yield
    finally:
        lock.rmdir()

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def timestamp(raw):
    stamp = datetime.fromisoformat(raw[:-1] + "+00:00" if raw.endswith("Z") else raw)
    require(stamp.tzinfo is not None, "missing event timezone")
    return stamp

def read(p):
    require(plain(p) and p.is_file() and p.stat().st_nlink==1,"unsafe/missing receipt")
    d = json.loads(p.read_text(encoding="utf-8"))
    require(isinstance(d,dict) and d.get("schema")=="AT-1" and d.get("home")==str(p.parent)
            and p.name=="at-"+name(d["id"])+".json" and isinstance(d["jobs"],dict)
            and nonempty(d.get("goal")) and isinstance(d["events"], list) and d["events"],
            "unowned or invalid receipt")
    require((d["state"] == "active" and d["closed"] is None) or
            (d["state"] == "closed" and nonempty(d["closed"])), "invalid receipt state")
    for i, event in enumerate(d["events"]):
        require(isinstance(event, list) and len(event) >= 2 and all(map(nonempty, event))
                and len(event) == EVENT_LENGTHS.get(event[1]), "invalid event")
        timestamp(event[0])
        cmd = event[1]
        require((cmd == "open") == (i == 0), "expected a single initial open")
        final = d["state"] == "closed" and i == len(d["events"]) - 1
        require((cmd == "close") == final and (not final or event[0] == d["closed"]),
                "invalid close event")
        if cmd in ("claim", "mark"):
            name(event[2])
        if cmd == "mark":
            require(event[3] in JOB_STATES, "invalid mark state")
    for job in d["jobs"].values():
        require(isinstance(job, dict) and job.get("state") in JOB_STATES
                and all(nonempty(job.get(k)) for k in ("role", "owner", "scope")), "invalid job")
    return d

def save(p,d):
    require(plain(p), "unsafe target")
    f = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n", dir=p.parent, delete=False)
    try:
        with f:
            if os.name == "posix":
                os.fchmod(f.fileno(), 0o600)
            json.dump(d, f, ensure_ascii=False, indent=2)
        os.replace(f.name, p)
    except BaseException:
        Path(f.name).unlink(missing_ok=True)
        raise

def edit(folder,cmd,task,*args):
    p=folder/("at-"+name(task)+".json")
    with guard(folder):
        if cmd=="open":
            require(not os.path.lexists(p) and len(args)==1 and args[0].strip(),"exists or missing goal")
            d=dict(schema="AT-1",id=task,home=str(folder),goal=args[0],
                   state="active",closed=None,jobs={},events=[])
        else:
            d=read(p)
            if cmd=="show":
                return d
            require(d["state"]=="active" and d["closed"] is None, "closed receipt")
            j=d["jobs"]
            if cmd=="claim":
                part,role,owner,scope=args
                name(part)
                require(role in ROLE["roles"] and owner.strip() and scope.strip(),"bad assignment")
                require(part not in j and all(x["scope"].strip().casefold()!=scope.strip().casefold()
                    or x["state"] in ("failed","cancelled") for x in j.values()),
                    "duplicate key/scope, inspect existing record")
                j[part]=dict(role=role,owner=owner,scope=scope,state="running")
            elif cmd=="mark":
                part,state,detail=args
                require(state in JOB_STATES
                        and detail.strip() and part in j, "bad status")
                require(j[part]["state"] not in ("done","cancelled"),"use a new key for revised scope")
                j[part].update(state=state,last=detail)
            elif cmd=="note":
                require(len(args)==1 and args[0].strip(), "missing note")
            elif cmd=="close":
                require(len(args)==1 and args[0].strip() and all(x["state"] in
                        ("done","cancelled","failed") for x in j.values()),"unsettled jobs or missing result")
                d.update(state="closed",closed=now())
            else:
                raise ValueError("unknown command")
        d["events"].append([d["closed"] or now(),cmd,*args])
        save(p,d)
        return dict(receipt=str(p),action=cmd,state=d["state"],events=len(d["events"]))

def clean(folder, apply=False, at=None):
    eligible, skipped = [], []
    if not apply:
        if not os.path.lexists(folder):
            return dict(action="preview", files=[], skipped=[])
        require(plain(folder) and folder.is_dir(), "not a plain directory")
    cutoff = (at if at is not None else datetime.now(UTC)) - timedelta(days=30)
    with guard(folder) if apply else nullcontext():
        for p in folder.glob("at-*.json"):
            try:
                d=read(p)
                if d["state"]!="closed":
                    continue
                stamp = timestamp(d["closed"])
                require(all(j["state"] in ("done","failed","cancelled") for j in d["jobs"].values()),
                        "bad close")
                if stamp>=cutoff:
                    continue
                if apply:
                    p.unlink()
                eligible.append(p.name)
            except (OSError,KeyError,ValueError,TypeError,IndexError):
                skipped.append(p.name)
    return dict(action="deleted" if apply else "preview",files=eligible,skipped=skipped)

def brief(source, *args, folder=ROOT, config=ROLE):
    a=json.loads(Path(source).read_text(encoding="utf-8-sig"))
    d=edit(folder,"show",a["task"])
    j=d["jobs"][a["part"]]
    require(j["state"]=="running" and d["state"]=="active","not assigned")
    r=config["roles"][j["role"]]
    require(j["role"]!="Manager","Manager is the current bot")
    for field in ("task","part","skill","context","workspace","limits","accept","checks","deliver","to"):
        require(isinstance(a.get(field),str) and a[field].strip(), "missing "+field)
    a.update({k:j[k] for k in ("role","owner","scope")})
    a.update(r)
    duties = {
        "PM": ("先定依赖、独立范围、必要验证、重试上限和停止条件。汇总同一版本的证据。"
               "允许转派时读 " + str(BASE/"SKILL.md") + " 及 " + str(BASE/"roles.json") +
               "。若不可读，让 Manager 代派或代记。回传下级派单和验收结果。"),
        "Worker": "只实现获派范围，复用有效证据，完成约定的必要检查即停。禁止自行转派。",
        "Tester": "只核对指定版本与标准，列出通过、失败、未核实项和依据。不改实现，不转派。",
        "Operator": "执行前核对用户授权、操作对象、版本与所需回退条件。差异先停。不转派。"
    }
    a.update(duty=duties[j["role"]])
    host = r["agent"]
    root = plugin(config, host)
    if root is None:
        require(a["skill"] == "none", "skill must be none without pstack")
        first = "No pstack plugin configured for this host; follow the role duty, scope, and limits below before acting."
        paths = "(none - degraded mode without pstack)"
    else:
        ff = files(root, host, a["skill"])
        first = f"Read {ff[0]} before anything else."
        paths = "\n".join(map(str, ff[1:]))
    a.update(first=first, paths=paths, goal=d["goal"],
             reply=(BASE/"reply.md").read_text(encoding="utf-8-sig").strip())
    template=(BASE/"dispatch.md").read_text(encoding="utf-8-sig")
    def fill(match):
        value=a[match.group(1)]
        require(isinstance(value,str) and value.strip() and "{{" not in value,"missing or unfinished "+match.group(1))
        return value
    text = re.sub(r"\{\{([a-z_]+)\}\}", fill, template).rstrip() + "\n"
    require("{{" not in text, "unfinished template")
    if not args:
        print(text, end="")
        return
    require(len(args)==2 and args[0] in ("--out", "-o"), "brief job.json [--out path]")
    out = Path(args[1])
    require(plain(out) and not os.path.lexists(out), "unsafe or existing output")
    payload = text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    stream = None
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
    except BaseException:
        if stream is None:
            os.close(fd)
        out.unlink(missing_ok=True)
        raise
    return {"out": str(out)}

def smoke_brief(f):
    for path in ("skills/poteto-mode/worker.md", "RUNTIME.md", "CODEX.md",
                 "skills/poteto-mode/SKILL.md", "skills/unslop/SKILL.md"):
        (f/path).parent.mkdir(parents=True, exist_ok=True)
        (f/path).touch()
    source = f/"job.json"
    job = dict(task="demo", part="a", context="中文样本", workspace="v1", limits="read only",
               accept="ok", checks="once", deliver="text", to="Manager")
    worker = dict(agent="codex", model="sample", effort="high")
    for root, skill in ((str(f), "unslop"), (None, "none")):
        config = {"roles": {"Worker": worker}, "pstack": {"codex": root}}
        source.write_text(json.dumps(dict(job, skill=skill)), encoding="utf-8")
        out = f/f"dispatch-{skill}.md"
        brief(source, "--out", out, folder=f, config=config)
        text = out.read_bytes().decode("utf-8")
        require(text.startswith("Read " if root else "No pstack") and "中文样本" in text
                and "{{" not in text and "\r" not in text and text.endswith("\n")
                and (str(f/"skills"/skill/"SKILL.md") if root else "degraded mode") in text,
                "brief output failed")
        original = source.read_bytes()
        try:
            brief(source, "--out", source, folder=f, config=config)
        except (ValueError, FileExistsError):
            require(source.read_bytes() == original, "existing output changed")
        else:
            raise ValueError("existing output accepted")

def smoke():
    data = simple_toml(f'{PERCENT} = 80 # comment\nprofile = "a#b"\n[profiles.a]\n{PERCENT} = 1')
    require(valid_percent(data[PERCENT]) and data["profile"]=="a#b" and "profiles" in data,
            "TOML fallback failed")
    for value in ("true", "'80'", '"80"'):
        require(not valid_percent(simple_toml(f"{PERCENT} = {value}")[PERCENT]), "bad percent accepted")
    try:
        simple_toml(f"{PERCENT} = 80\nunknown = [1, 2]")
    except ValueError:
        pass
    else:
        raise ValueError("ambiguous TOML accepted")
    parsers = [simple_toml]
    if sys.version_info >= (3, 11):
        import tomllib
        parsers.append(tomllib.loads)
    for bad in ("foo = 1\n[foo]", "foo = 1\n[foo.bar]", "[a]\n[a]", "[a]\ninvalid",
                "[a]\nx=1\nx=2", "[a.b]\n[a]\nb=1", "x\u00a0= 1", "x =\x0b1",
                "[a\x0c]", "x = 1 #\x07", "#\x7f"):
        for parse in parsers:
            try:
                parse(bad)
            except ValueError:
                continue
            raise ValueError(f"{parse.__name__} accepted {bad!r}")
    with tempfile.TemporaryDirectory(prefix="at1-demo-") as tmp:
        f=Path(tmp).resolve()
        missing = f/"missing"
        require(clean(missing, False) == dict(action="preview", files=[], skipped=[])
                and not missing.exists(), "preview created receipts")
        edit(f,"open","demo","sample")
        edit(f,"claim","demo","a","Worker","one","orders")
        try:
            edit(f,"claim","demo","b","Worker","two","orders")
        except ValueError as e:
            require("duplicate" in str(e),"unexpected conflict")
        else:
            raise ValueError("duplicate not blocked")
        smoke_brief(f)
        edit(f,"mark","demo","a","done","v1 evidence e1")
        edit(f,"close","demo","sample accepted")
        p=f/"at-demo.json"
        edit(f,"open","active","kept")
        edit(f,"open","paused","kept")
        edit(f,"claim","paused","pending","Worker","one","orders")
        edit(f,"mark","paused","pending","paused","waiting")
        edit(f,"open","recent","kept")
        edit(f,"close","recent","accepted")
        at = datetime.now(UTC)
        cutoff = at - timedelta(days=30)
        old = at - timedelta(days=31)
        for key, stamp in (("demo", old), ("missing-goal", old), ("short-close", old),
                           ("junk-history", old), ("no-open", old), ("exact", cutoff)):
            d = read(p)
            d["id"] = key
            d["closed"] = stamp.isoformat().replace("+00:00", "Z")
            d["events"][-1][0] = d["closed"]
            if key == "missing-goal":
                del d["goal"]
            if key == "short-close":
                d["events"][-1].pop()
            if key in ("junk-history", "no-open"):
                d["events"] = [[d["closed"], "close", "OK"]]
                if key == "junk-history":
                    d["events"].insert(0, ["junk"])
            save(f/f"at-{key}.json", d)
        (f/"at-foreign.json").write_text("{}", encoding="utf-8")
        invalid = {"at-missing-goal.json", "at-short-close.json", "at-foreign.json",
                   "at-junk-history.json", "at-no-open.json"}
        preview = clean(f, at=at)
        require(preview["files"] == [p.name] and set(preview["skipped"]) == invalid
                and p.exists() and not (f/".at1-lock").exists(), "preview failed")
        removed = clean(f, True, at)
        require(removed["files"] == [p.name] and set(removed["skipped"]) == invalid
                and not p.exists() and (f/"at-exact.json").exists(), "prune boundary failed")
        edge = f/"at-edge.json"
        d = read(f/"at-exact.json")
        d["id"] = "edge"
        d["closed"] = (cutoff - timedelta(microseconds=1)).isoformat()
        d["events"][-1][0] = d["closed"]
        save(edge, d)
        require(clean(f, at=at)["files"] == [edge.name] and edge.exists()
                and clean(f, True, at)["files"] == [edge.name] and not edge.exists()
                and all((f/n).exists() for n in invalid | {"at-active.json", "at-paused.json",
                        "at-recent.json", "at-exact.json"}), "strict 30-day cutoff failed")
        emit(dict(test="PASS",duplicate="blocked",removed="closed 31d and 30d + 1us",
                  brief="UTF-8 with and without pstack", toml="fallback checked",
                  kept=["active","paused","recent","exact 30d","foreign","malformed"]))

def main(cmd,*args):
    if cmd=="doctor":
        return doctor()
    if cmd=="smoke":
        smoke()
    elif cmd=="brief":
        result = brief(*args)
        if result:
            emit(result)
    elif cmd=="gc":
        require(args in ((),("--apply",)), "gc [--apply]")
        result=clean(ROOT,bool(args))
        emit(result)
        return 2 if result["skipped"] else 0
    else:
        emit(edit(ROOT,cmd,*args))
    return 0

if __name__=="__main__":
    try:
        sys.exit(main(*sys.argv[1:]))
    except (OSError,KeyError,ValueError,TypeError,IndexError,RuntimeError) as e:
        sys.exit("AT-1 stopped: "+str(e))
```
