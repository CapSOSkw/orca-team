# Agent Team · AT-1 Windows 搭建向导

> 本文可**单独转交**给全新 Windows Orca Bot，从零按步骤搭建，不依赖其他 Bot 的路径、身份、记忆或历史聊天。
> 浏览仓库概览见 [README.md](../README.md)；查看交互式图解见 [Agent Team 架构图解](https://capsoskw.github.io/orca-team/)。

**读者是刚接到搭建任务的 Orca Bot（Manager）。** 本文内置全部安装材料。支持 Windows 本机环境，兼容 Windows PowerShell 5.1 与 PowerShell 7（推荐 `pwsh`），自动发现当前宿主、Python、已安装 CLI（Codex / Antigravity `agy`，单端或双端均可）及 `pstack` 实际路径。

> 目标是在开工前把关键取舍说清，执行中减少打断，交付时拿到可用成果与可核实证据。PM 控制拆分与验证成本，满足标准即停。

## 核心、可选与示例配置分层

| 层级 | 组件 | 是否必需 | 技术原因与缺失时的受限路径 |
|---|---|---|---|
| **核心** | Orca（`orca-cli`、`orchestration`） | 必需 | 当前协调平台；负责 Bot 事项、工作区隔离、精确参数派单与会话续接 |
| **核心** | 至少一个可用 CLI（Codex 或 `agy`） | 必需 | 执行角色任务。仅装单 CLI 时只启用并检查该端，不承诺跨 CLI 能力 |
| **核心** | `SOUL.md` 入口 + `skills/agent-team/` + `receipts/` | 必需 | 约定六角色职责、记录生命周期和派单/回复边界 |
| **可选** | Python 3.9+（推荐 3.11+） | 运行 `team.py` 时必需 | 3.9+ 使用 `Path.is_relative_to`；3.11+ 提供标准库 `tomllib` 解析 Codex TOML（3.9–3.10 走严格顶层回退解析，复杂语法报待核实）。完全无 Python 时无法用 `team.py`，只能人工维护记录与模板（受限路径） |
| **可选** | PowerShell 7（`pwsh`） | 非必需（推荐） | Windows 内置 PowerShell 5.1 可执行本文全部步骤（`brief --out` 绕开控制台编码问题）；`pwsh` 原生 UTF-8 更稳 |
| **可选** | `pstack`（默认 `poteto-mode`） | 推荐 | 提供 `worker.md`、宿主适配器与场景技能。缺失时在 `roles.json` 将该端 `pstack` 设为 `null`，按无技能受限路径运行，并在验收记录标明 |
| **可选** | 第二套 CLI | 仅跨 CLI 时必需 | 单 CLI 全部角色映射到已安装端即可 |
| **可选** | Orca Automation 30 天清理 | 需明确授权 | 未获授权时仅交付 `team.py gc` 预览，不创建定时任务 |
| **示例** | `roles.json` 角色与模型映射 | 显式可调 | 附录值为参考示例；保留用户或宿主已确认的供应商、模型 ID 与强度，不默认固定型号 |

## 搭建完成的标志

| 位置 | 应有内容 |
|---|---|
| 本 Bot 的 Home | 原身份保持不变，`SOUL.md` 只新增一段可撤销的 `AT-1` 入口 |
| `skills/agent-team/` | `SKILL.md`、`roles.json`、`dispatch.md`、`reply.md`、`team.py`、`SETUP.md`，以及首次接入前的 `SOUL.before-AT1.bak` |
| `receipts/` | 只属于本 Bot 的任务记录；一次只读样本可追溯到派单与回报 |
| Orca 事项 | 一份 A 至 H 验收记录，写清运行证据、未验证项和清理计划状态 |

**最短路径**：本机已有至少一个 CLI（及可选 `pstack`）时，先做第 1 节自动发现与核对，跳过重装；按第 2 节提取、填写 `roles.json` 并接入入口；按第 3 节日常运行；第 4 节仅在授权后注册清理；第 5 节跑一次离线检查加一次只读样本；第 6 节交付。第 7 节仅用于维护或撤回。

## 执行顺序

1. 先读完第 1 至 7 节并检查附录文件，再按顺序操作。没有搭建请求时只解释；用户明确要求搭建时，直接完成授权范围内的步骤。仅操作本次指定的目标 Bot，禁止操作其他 Bot。
2. **脚本只做本地辅助。** `team.py` 只检查静态设置、维护本 Bot 记录、渲染派单和清理过期临时记录。它不会自行派工、赋权、启动模型、写注册表或修改其他项目。
3. 每步检查退出码和回执。前置缺口只阻塞对应路径。所有模拟或静态结果都要标注；写好文件、读过说明或进程退出不等于能力验证通过。
4. 约定变量：`$BotHome` 为目标 Bot 真实 Home，`$Team` 为 `$BotHome\skills\agent-team`，`$Guide` 为本 Markdown 的本地绝对路径，`$Bot` 为本次 Bot 在 Orca 中的名称。后续代码块在同一 PowerShell 会话中运行；重开会话需重新设置变量。**仅附录五个 `AT-FILE` 块是文件源**，不要批量执行全文代码块。

---

## 1　前置检查、自动发现与权限

### 1.1 确定宿主、工具与边界

先在目标 Bot 自己的 Home Chat 中读取本 Bot 的 `AGENTS.md`、`SOUL.md` 和已有权限，用 Orca Bot 列表与当前工作目录交叉确认身份。不要在项目工作区、其他 Bot 目录或临时附件目录安装。若目标 Bot 尚无 `SOUL.md`，先按 Orca 正常流程完成初始化。新 Bot 各自独立，不继承他人名称、审批、聊天或全局记忆。

```powershell
$ErrorActionPreference = 'Stop'
$utf8 = [Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8
$O = if ($env:ORCA_CLI_COMMAND) { $env:ORCA_CLI_COMMAND } else { 'orca' }
& $O skills get 'orca-cli'
& $O skills get 'orchestration'
& $O bot list
& $O bot item list --all --here --limit '12'
& $O bot work list
& $O repo list
& $O worktree ps --environment 'local'
```

以当次 Orca 内置指引为准。检查同一交付物是否已有事项和执行者，避免重复创建；若没有，新建一个搭建事项记录进度。以下两个占位值必须替换为实值；若向导以附件形式收到而未落盘，先按 UTF-8 保存到本 Bot 专属临时位置。

```powershell
$Bot = '<目标 Bot 名称>'
$Guide = (Resolve-Path -LiteralPath '<本向导的本地完整路径>').Path
$BotHome = (Get-Location).Path
$Team = Join-Path $BotHome 'skills\agent-team'
$Tool = Join-Path $Team 'team.py'
if ($Bot -match '[<>]' -or !(Test-Path -LiteralPath (Join-Path $BotHome 'SOUL.md') -PathType Leaf)) {
  throw '请先核实目标 Bot 名称与 Bot Home（缺少 SOUL.md）'
}

# 自动发现 Shell、Python、Orca、已安装 CLI 及可用模型
Write-Output ("PowerShell: " + $PSVersionTable.PSVersion.ToString() + " (" + $PSVersionTable.PSEdition + ")")
& $O --version
$PyCmd = Get-Command python -ErrorAction SilentlyContinue
if ($PyCmd) {
  & $PyCmd.Source --version
  & $PyCmd.Source -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'
  if ($LASTEXITCODE -ne 0) { $PyCmd = $null }
}
if (!$PyCmd) { Write-Output '未发现可用的 Python 3.9+，请走第 2.4 节受限手工路径' }

$HasCodex = [bool](Get-Command codex -ErrorAction SilentlyContinue)
$HasAgy   = [bool](Get-Command agy   -ErrorAction SilentlyContinue)
Write-Output ("Codex installed: $HasCodex ; agy installed: $HasAgy")
if (-not $HasCodex -and -not $HasAgy) {
  Write-Output '提示：未发现 Codex 或 agy；若使用其他 Orca 支持的 agent，请用 orca agent installed --json 核实并注明未验证适配器'
}
if ($HasCodex) {
  codex --version
  & $O agent models --agent 'codex'
  codex plugin list
}
if ($HasAgy) {
  agy --version
  & $O agent models --agent 'antigravity'
  agy plugin list --json
  agy agent
}
```

**权限边界**：只在用户指定的 Bot 内创建技能与记录。宿主要求由 worker 执行脚本时，按派工规则交由指定 worker，仍以本 Bot 路径为目标。环境缺口先说明缺什么、影响哪条路径。未经明确许可，不修改用户级 CLI、登录态、全局设置、既有自动化、其他项目或生产环境。不要输出凭据、完整配置文件或整段会话。

### 1.2 核实技能（`pstack` 可选但推荐）

- 必需的是 Orca 当前版本的 `orca-cli` 与 `orchestration` 内置指引。参考验证机版本为 Orca 1.4.327、Codex 0.180.0、agy 1.6.6、pstack 0.15.51+capsoskw.2；实际版本不同时按真实接口调整并记录差异，无需强制降级。
- **仅检查实际启用的 CLI**：
  - Codex 端：从 `codex plugin list` 找到状态为 `enabled` 的 `pstack` 实际根目录（如 `C:\Users\<user>\.pstack\npx\plugins\pstack`），读取 `RUNTIME.md`、`CODEX.md`、`skills\poteto-mode\worker.md`、`skills\poteto-mode\SKILL.md`（及所需场景技能如 `skills\unslop\SKILL.md`）。
  - `agy` 端：从 `agy plugin list --json` 找到 `enabled: true` 的 `pstack` 实际 `path`，读取 `RUNTIME.md`、`AGY.md`、`skills\poteto-mode\worker.md`、`skills\poteto-mode\SKILL.md`。`agy` 原生角色存在时优先用 `poteto-agent`，通用角色也要显式传路径。
  - 不得用同名其他插件顶替。
- 若目标端未装 `pstack`：
  1. 若用户暂不安装，可在 `roles.json` 将该端 `pstack` 设为 `null`，按受限路径运行并在验收记录 C 项标明「未启用 pstack」。
  2. 若用户授权安装且存在已认可的本地发行包（参考发行源 [CapSOSkw/pstack-codex](https://github.com/CapSOSkw/pstack-codex)），仅对缺失且启用的端执行对应恢复行；无本地可信包时按该发行版安装文档核实来源和版本，不执行未知远程脚本。

```powershell
# 仅在缺失、已授权且该目录确为已核实的发行包时执行对应行；已有条目直接跳过。
$Dist = Join-Path $HOME '.pstack\npx'
$Plugin = Join-Path $Dist 'plugins\pstack'
# 若启用 Codex：确认 .agents\plugins\marketplace.json 声明的名称确为 pstack-npx
codex plugin marketplace add $Dist
codex plugin add 'pstack@pstack-npx'
# 若启用 agy：
agy plugin install $Plugin
# 若 agy 已装但未启用：
agy plugin enable 'pstack'
```

安装后重读对应插件清单，确认路径、版本、启用状态及文件可读。若宿主需要新会话生效，新开本次专用验证会话即可，不清空用户聊天。

### 1.3 确认模型映射与 80% 自动压缩目标

附录 `roles.json` 给出的是**示例配置**。User 是第六个角色，不配置模型。

- **单 CLI 映射**：仅装 Codex 时，五个角色都配 `codex` 与已确认的 model/effort，不启用 `antigravity`；仅装 `agy` 时同理。不要为了匹配示例去硬装第二套 CLI。
- **Manager 跟随当前 Bot**：若本 Bot 运行在 `agy`，将 Manager 的 `agent` 改为 `antigravity`。
- **用户选择优先**：宿主或用户已有确认过的供应商、模型 ID 和 `effort` 时直接保留。列表显示存在不等于运行通道可用（例如参考机上默认 `gpt-6.3-astra` 可用，而带企业后缀的通道曾出现端点不兼容）。遇到通道不兼容时立即报告并等待用户确认，**不得静默切换供应商或模型**。

**仅核对 `roles.json` 中实际启用的 CLI**，不默改用户全局设置：

| 启用端 | 正确值与复核方法 | 不能据此声称 |
|---|---|---|
| `agy` | Windows 用户环境变量与当前实际运行进程均应为 `AGY_CLI_AUTO_COMPACT_OVERRIDE=80%`。在新交互会话用 `/context` 或 `/model` 看有效阈值 | 旧父进程会自动更新。裸值 `80` 是 token 数，`0.8` 不等价，`ORVERRIDE` 为错拼 |
| `Codex` | 在实际 `CODEX_HOME\config.toml`（默认 `%USERPROFILE%\.codex\config.toml`）顶层读 `model_post_turn_compact_threshold_percent = 80`；新会话用宿主 `config/read` 核对有效值，并检查活动 profile 与命令行覆盖 | 回合内精确触发。该配置是按可用窗口在**回合结束**时检查 |
| 通用 | 启动及换模型时核对；静态不达标、进程未继承或无法确定时如实报告 | 存在内置告警，或已完成完整窗口 80% 临界点压测 |

如已达标则跳过写入。仅在用户明确授权修正时，先记录旧值是否存在再局部修改：

```powershell
# 仅在明确获准修改 agy 用户环境变量时执行
$old = [Environment]::GetEnvironmentVariable('AGY_CLI_AUTO_COMPACT_OVERRIDE', 'User')
if ($null -eq $old) { $old = '<unset>' }
Write-Output ("Old user value: " + $old)
[Environment]::SetEnvironmentVariable('AGY_CLI_AUTO_COMPACT_OVERRIDE', '80%', 'User')
$env:AGY_CLI_AUTO_COMPACT_OVERRIDE = '80%'
```

Codex 如获准修正，须保留原文件其余字段，仅在首个 `[table]` 之前写入或替换唯一顶层整数项 `model_post_turn_compact_threshold_percent = 80`。不同模型窗口不同，不要硬编码统一 token 上限，也不要用大量填充或手动压缩充当验收。

---

## 2　提取、配置、校验与接入

**安装目录**：在目标 Bot 自有的 `skills\agent-team\` 下写入五个配套文件和本向导副本 `SETUP.md`，任务记录放在本 Bot Home 的 `receipts\`。不要编辑 Orca 自动生成的 `AGENTS.md`、`CLAUDE.md` 或 `bot.json`，不要往其他 Bot 的 Home 写文件。

### 2.1 提取附录材料（兼容 PowerShell 5.1 与 PowerShell 7）

以下提取器只写六个白名单文件；内容相同自动跳过；遇到符号链接/重解析点或已有不同内容的文件会立即停止，保护已定制的 `roles.json` 等文件不被误覆盖。复查或升级时若 `roles.json` 已定制，对比差异后再人工合并。

```powershell
$utf8 = [Text.UTF8Encoding]::new($false, $true)
$text = [IO.File]::ReadAllText($Guide, $utf8)
$blocks = [regex]::Matches($text, '(?ms)^<!-- AT-FILE ([A-Za-z.]+) -->\r?\n\x60{3}[^\r\n]*\r?\n(.*?)^\x60{3}\r?$')
$want = @('SKILL.md','roles.json','dispatch.md','reply.md','team.py')
if ($blocks.Count -ne $want.Count -or [regex]::Matches($text, '(?m)^<!-- AT-FILE\b').Count -ne $want.Count) {
  throw ('AT-1 文件块数或格式不符：期望 ' + $want.Count + '，匹配 ' + $blocks.Count)
}
$decoded = @{}
foreach ($b in $blocks) {
  $n = $b.Groups[1].Value
  if ($n -cnotin $want -or $decoded.ContainsKey($n)) { throw ('文件名或重复项异常: ' + $n) }
  $decoded[$n] = $b.Groups[2].Value.Replace("`r`n", "`n")
}
$decoded['SETUP.md'] = $text.Replace("`r`n", "`n")
foreach ($part in @((Join-Path $BotHome 'skills'), $Team, (Join-Path $BotHome 'receipts'))) {
  if (Test-Path -LiteralPath $part) {
    $d = Get-Item -LiteralPath $part -Force
    if (!$d.PSIsContainer -or ($d.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw ('不安全的目录: ' + $part) }
  }
}
foreach ($n in $decoded.Keys) {
  $p = Join-Path $Team $n
  if (Test-Path -LiteralPath $p) {
    $f = Get-Item -LiteralPath $p -Force
    if ($f.PSIsContainer -or ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw ('目标不是普通文件，停止: ' + $p) }
    if (![IO.File]::ReadAllText($p, $utf8).Replace("`r`n","`n").Equals($decoded[$n])) { throw ('已有不同文件，保留并检查: ' + $p) }
  }
}
[IO.Directory]::CreateDirectory($Team) | Out-Null
foreach ($n in $decoded.Keys) {
  $p = Join-Path $Team $n
  if (!(Test-Path -LiteralPath $p)) {
    $fs = [IO.File]::Open($p, 'CreateNew', 'Write', 'None')
    try { $bytes = $utf8.GetBytes($decoded[$n]); $fs.Write($bytes, 0, $bytes.Length) } finally { $fs.Dispose() }
  }
}
$Tool = Join-Path $Team 'team.py'
python -X utf8 -B $Tool smoke
if ($LASTEXITCODE -ne 0) { throw '本地 smoke 检查未通过' }
```

### 2.2 更新 `roles.json` 并运行 `doctor`

1. `smoke` 必须返回 `"test": "PASS"`；其临时目录由脚本自动清理，不触碰真实 `receipts\`。
2. 编辑 `$Team\roles.json`：
   - 将第 1 节自动发现的**实际 `pstack` 根目录**填入对应启用端（Windows 路径可用正斜杠 `/` 或双反斜杠 `\\`）；若某启用端未装 `pstack`，显式设为 `null`。
   - 按已安装的 CLI 与用户确认的供应商、模型 ID 和 `effort` 调整 `roles`；移除未安装端在 `roles` 中的引用。
   - 把 `"config_status"` 改为 `"configured"`（或保留备注说明），避免继续当作示例文件。
3. 运行静态检查：

```powershell
python -X utf8 -B $Tool doctor
```

退出码解读：
- **`0`**：角色结构、已启用端的 `pstack` 文件路径（若启用）与静态压缩设置均匹配。插件实时启用状态、实际运行模型和精确阈值仍以宿主回执为准。
- **`2`**：存在静态告警（详见输出 `issues` 字段）。立即报告实际值与预期值；若仅是旧父进程尚未继承 `AGY_CLI_AUTO_COMPACT_OVERRIDE`，注明「用户环境变量正确，当前进程未继承」。缺失模型或技能的路径不得派工。
- **其他非零**：存在结构或解析错误；不要原地猜修，保留原样并排查。

### 2.3 接入当前 Bot 的 `SOUL.md`

先检查 `SOUL.md` 是否有与本团队冲突的职责或权限要求；保留原有身份与约束，无法调和的冲突交用户裁定。以下脚本只追加一段带起止标记的可撤销入口（UTF-8 普通文件），并在首次接入前创建备份 `SOUL.before-AT1.bak`。若宿主禁止改 `SOUL.md`，改用已获授权的常驻指令入口并实测读取；无常驻入口时仅报告文件已落盘。

```powershell
$utf8 = [Text.UTF8Encoding]::new($false, $true)
$Soul = Join-Path $BotHome 'SOUL.md'
$file = Get-Item -LiteralPath $Soul -Force
if ($file.PSIsContainer -or $file.LinkType -eq 'HardLink' -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
  throw 'SOUL.md 不是独立普通文件，停止写入'
}
$src = $utf8.GetString([IO.File]::ReadAllBytes($Soul))
$open = '<!-- AT-1 BEGIN -->'
$close = '<!-- AT-1 END -->'
$rule = @(
  $open,
  '作为本 Bot 的 Manager，首次处理任务及恢复任务时先读本 Bot Home 下的 skills/agent-team/SKILL.md，按需查该目录的 SETUP.md。遵守已有权限和用户决定。',
  '若本机具备 Python 3.9+，新会话先做一次 team.py doctor，差异或无法确认的能力向用户报告。先查记录再派单。给子 Agent 独立的精简上下文、执行端技能路径、检查范围和停止条件。',
  $close
) -join [Environment]::NewLine
if ($src.Contains($open) -or $src.Contains($close)) {
  if (!$src.Replace("`r`n","`n").Contains($rule.Replace("`r`n","`n"))) { throw '已有不同版本或不完整的 AT-1 入口，请先人工合并差异' }
} else {
  $before = Join-Path $Team 'SOUL.before-AT1.bak'
  [IO.File]::Copy($Soul, $before, $false)
  if (!$utf8.GetString([IO.File]::ReadAllBytes($Soul)).Equals($src)) { throw 'SOUL.md 刚发生变化，停止写入' }
  [IO.File]::AppendAllText($Soul, ([Environment]::NewLine + $rule + [Environment]::NewLine), $utf8)
}
if (![IO.File]::ReadAllText($Soul, $utf8).Replace("`r`n","`n").Contains($rule.Replace("`r`n","`n"))) { throw 'SOUL.md 入口回读校验失败' }
```

在当前会话主动读取落地的 `SKILL.md`；若本端启用了 `pstack`，从 `roles.json` 取本端根目录读取 `RUNTIME.md`、`CODEX.md` 或 `AGY.md` 及 `skills/poteto-mode/SKILL.md`。下一次新会话核对入口是否自动加载（不要通过清空用户聊天来验证，也不要把手动读取冒充自动加载）。

### 2.4 无 Python 3.9+ 的受限手工路径

若第 1.1 节未发现 Python 3.9+，可按以下受限路径落地（不运行 `team.py`，并在 A 至 H 验收记录中明确标注「无 Python，手工记录与手工核对」）：

1. **手工提取**：先核实 `$BotHome\skills`、`$Team`、`$BotHome\receipts` 与各目标文件均非符号链接或重解析点，再在 `$Team` 下按 UTF-8（无 BOM）依次保存附录中的 `SKILL.md`、`roles.json`、`dispatch.md`、`reply.md` 以及本向导副本 `SETUP.md`（已有不同内容时保留并对比，不覆盖定制文件）；跳过 `team.py` 与 `smoke`。
2. **手工配置与核对**：按第 1 节探测结果编辑 `roles.json`；人工复核启用端的 `pstack` 目录与第 1.3 节 80% 自动压缩设置（替代 `team.py doctor`）。
3. **接入 `SOUL.md`**：先确认 `SOUL.md` 为独立普通文件（非目录、非重解析点、非硬链接）。若已含 `<!-- AT-1 BEGIN -->` 或 `<!-- AT-1 END -->`，仅在内容完全一致时跳过，否则先人工合并；首次接入前备份 `SOUL.md` 为 `$Team\SOUL.before-AT1.bak`（**若备份已存在禁止覆盖**），再追加入口段落并写明无 Python 时跳过 `team.py doctor`、人工查 `receipts\`。
4. **手工记录与派单**：在 `$BotHome\receipts\` 下手工维护 `at-<任务键>.json`（遵循 `schema: "AT-1"` 与第 3.2 节状态边界），对照 `dispatch.md` 手工填充纯文本派单文件；不创建依赖 `team.py gc` 的自动清理规则。

---

## 3　日常运行规程

### 3.1 先定义完成，再选择执行路径

- **User 与 Manager**：明确目标、非目标、关键约束、边界情况、验收标准、必测项、交付物和停止条件。Manager 先查能查清的事实，合并未决问题并给建议。用户未要求时，简单问答直接答，不套派单流程。
- **Manager**：权限内的小事可直接处理，或直派一名 Worker 并兼任 PM；复杂任务转交项目 PM。**只有 Manager 和 PM 可自主派单。** 目标变更和高风险操作由 Manager 统一与用户沟通，避免每个执行者重复打扰用户。
- **PM**：决定任务粒度、依赖顺序、测试范围、返工范围、重试上限与停止条件。按可交付成果分块，独立块并行，有依赖按序推进；共用写入点指定唯一负责人，同一文件不可并发修改；每个并行写入块使用独立工作区。PM 不得降低用户验收标准。
- **Worker**：在边界内自主选择实现方式，只做派单要求的必要检查，交回成果与证据；禁止自行转派或擅自加测。
- **Tester**：针对 PM 指定的具体集成版本逐项验收，复用版本、输入、环境和覆盖范围仍适用的证据；不得仅凭 Worker 自报判通过。发现可能改变结论的新风险时，交 PM 决定是否加测。
- **Operator**：按已授权范围准备测试构建或执行外部操作。验收通过不等于正式合并/发布授权；用户确认目标、范围和版本后才执行合并、上传、发布或删除，遵守回滚、备份与独立审查要求。发现待操作版本与批准版本不一致时先停，交 PM 判差异；超出授权须重新确认。
- **失败与重试**：用原始证据说明版本、预期、实际、原因或待查项，定向返工。发现模型或通道不兼容先停并报告，不原样重试也不静默换模型。若 PM 未另定上限，同一 Agent 同一方案连续失败两次即停该路径，汇报具体限制请用户裁定；互不影响的分支继续推进。
- **同步与停止**：需求变更时只暂停受影响分支，更新记录与验收标准后通知相关人；取消或暂停前核实在途写操作。分歧由 PM 依证据裁定，涉及目标或授权交用户裁定。达到验收标准及时汇报并停止，不重复测试、不自动开启额外优化。

### 3.2 记录生命周期与派单隔离

| 时机 | 动作 |
|---|---|
| 开始 | 查已有 Orca 事项、活动执行者、相关工作区与 `receipts/at-*.json`。同一交付物共用一个稳定任务键；无记录才 `open`。Manager 与 PM 约定唯一记录维护人 |
| 分派 | 查现有状态与证据；先 `claim` 负责人、角色与范围（自动记为 `running`），再发派单。脚本拦截同任务内重复子键或完全相同范围；跨任务、语义重叠与文件冲突仍由 PM 核对 |
| 收到回报 | 维护人判断是否有新增信息，按需用 `mark` 记录真实 `dispatchId`、版本、状态或脱敏证据索引，用 `note` 记关键决定；无变化不重复写。PM 不可访问 Bot Home 时由 Manager 代记 |
| 暂停与恢复 | 读取原记录、最新目标与真实运行状态；优先续接原会话，确认无在途写操作才启替代者；只交接未完成部分，不从空白记录猜成功 |
| 结束 | 确认所有子任务均已收口（`done`/`cancelled`/`failed`）后才 `close`，写明真实结案结论。单个 worker 返回不等于总任务完成；受阻或暂停中不得 `close` |

`team.py` 通过目录锁 `receipts\.at1-lock` 防止并发写坏记录，不在进程间长期持锁。若异常退出残留 `.at1-lock`，确认本 Bot 无写入进程且该目录为空后再删除该空目录，**禁止递归清理**。任务键、子键与技能名限小写英数字、`-` 和 `_`（首字符英数字，最长 64 字符）。记录中只放摘要与脱敏证据引用，正式报告另存。

**隔离与技能加载**：
- 各级父 Agent 派单前先提炼必要上下文；禁止粘贴父聊天全文、凭据、无关日志或完整历史。
- 原生子任务隔离：Codex 使用 `spawn_agent(message=派单正文, fork_turns="none")` 等效接口；`agy` 通过 `invoke_subagent` 传入独立初始提示（以当前工具真实签名为准）。若原生接口无法提供隔离，改用独立 Orca 会话。
- 站在**目标执行端 CLI** 解析 `pstack` 真实绝对路径：首行读取 `worker.md`，继而读 `RUNTIME.md`、本端适配器（`CODEX.md` / `AGY.md`）、`poteto-mode/SKILL.md` 及本次必要场景技能；不依赖技能名隐式触发。Worker 不得因技能建议而自行派工或扩大检查。

**宿主选择**：需要精确模型/强度、跨 CLI、会话续接或受仓库工作区规则约束时，优先使用 Orca 调度；仅当原生子任务满足权限与模型要求时用于轻量独立工作（例如 `agy` 原生仅选模型档位、不支持独立 `effort`；Codex 同模型不同 `effort` 可验证、跨模型需单独核实）。实际模型与强度始终以宿主运行回执为准。派单文本约束行为，不替代系统权限隔离。

**正式任务 Orca 调度示例**（仅作运行参考，**不要在安装阶段直接运行**）：

```powershell
# 填入当前事项编号 $Item、repo list 返回的 $RepoId、角色名 $Role 和派单绝对路径 $Spec
$r = (Get-Content -LiteralPath (Join-Path $Team 'roles.json') -Raw -Encoding UTF8 | ConvertFrom-Json).roles.$Role
& $O orchestration worker-start --environment 'local' --worktree 'new-top-level' --repo ('id:' + $RepoId) --item $Item --agent $r.agent --model $r.model --effort $r.effort --spec-file $Spec
# 记录真实返回的 dispatchId，再查运行回执
& $O orchestration worker-show --environment 'local' --dispatch $Dispatch
# 仅在续接原执行者时使用（不同时新派）
& $O orchestration send --to ('dispatch:' + $Dispatch) --subject '继续原任务' --body-file $FollowUp
```

PM 作为受派 worker 转派下级时，遵守自身宿主的下级派单接口（无 Bot 上下文时不硬传 `--item`），将下级 `dispatchId` 与 PR 链接回报 Manager 关联。Orca 提示结束本轮等待唤醒时，保存恢复点并结束当前轮次，禁止忙轮询。

---

## 4　超过 30 天的临时记录清理

`team.py gc` 按 UTC 结束时间计算，**严格超过 30 天**且属于本 Bot 的合规已关闭 `AT-1` 记录才进入清理候选。活动、暂停、未满 30 天、外来、损坏、硬链接或符号链接文件一律跳过保留。自动清理必须通过 Orca Automation，不得改用 Windows 计划任务。

1. 先运行只读预览：`python -X utf8 -B $Tool gc`（不带 `--apply` 绝不删除，且不会创建 `receipts\` 目录或 `.at1-lock` 锁；仅 `gc --apply` 获取目录锁并删除合规文件）。检查候选和 `skipped` 清单；未获定时删除授权时仅交付预览结果，标明「待授权」。
2. 确认已获得本 Bot 过期临时记录的清理授权后，先查重并读取最新自动化指引（示例时间 `09:00` / `Asia/Hong_Kong` 可按用户偏好调整）。
3. 同一 Bot、同一清理目的已有有效规则时直接复用；无规则时，**先运行 `trigger-options`** 核对当前版本支持的触发器再创建。

```powershell
& $O skills get 'orca-cli' --reference 'automations'
& $O automations list --json
& $O automations create --help
```

```powershell
$JobName = 'AT-1 receipts 30d · ' + $Bot
$JobText = '仅执行本 Bot 的 AT-1 记录清理。用 Python 3.9+ 运行以下绝对路径的 team.py gc 预览。退出非零则保留并报告。仅预览有合规候选且本 Bot 的授权仍有效时，原命令追加 --apply。禁止直接删文件。路径为 ' + $Tool
& $O automations trigger-options --bot $Bot
# 核对触发器选项后再执行创建：
& $O automations create --bot $Bot --name $JobName --trigger 'daily' --time '09:00' --timezone 'Asia/Hong_Kong' --runs-in 'new' --results-to 'none' --prompt $JobText --enabled --json
```

用 `& $O automations show <返回的ID>` 核对归属、启用状态、日程与路径并保留回执。注册成功不等于已实际运行；不要为测试提前清理真实历史记录。

---

## 5　最小验证

只执行一次离线检查和一条真实只读小链路，复用同一组证据。**缺少真实回执时不得自报整套通过。** 无需修改产品代码、提交 PR、触碰生产数据或填满上下文。

### 5.1 离线检查与练习派单生成

1. 复用第 2 节的 `smoke` 与 `doctor` 输出（核对查重拦住同范围、保留活动/暂停/未满 30 天/外来记录、仅清理 31 天模拟记录）。
2. 检查落地的 `SOUL.md` 入口、`SKILL.md` 与 `roles.json` 五岗位映射，分开记录静态检查与运行证据。
3. 在独立临时目录建立本次练习任务（同键已存在时先 `show` 续接，新独立测试换任务键并同步改 JSON）：

```powershell
$RunDir = Join-Path ([IO.Path]::GetTempPath()) ('at1-' + [guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($RunDir) | Out-Null
$InputFile = Join-Path $RunDir 'job.json'
$Spec = Join-Path $RunDir 'dispatch.md'
$Key = 'at1-setup-01'
if (Test-Path -LiteralPath (Join-Path $BotHome ('receipts\at-' + $Key + '.json'))) { throw '已有该任务键，先 show 再续接或换新键' }
python -X utf8 -B $Tool open $Key '把空结果提示改成一句准确的中文'
if ($LASTEXITCODE -ne 0) { throw 'open failed' }
python -X utf8 -B $Tool show $Key
if ($LASTEXITCODE -ne 0) { throw 'show failed' }
python -X utf8 -B $Tool claim $Key 'wording' 'Worker' 'Worker-A' '空结果提示 v1'
if ($LASTEXITCODE -ne 0) { throw 'claim failed' }
```

将下列 JSON 按 UTF-8（无 BOM）保存到 `$InputFile`（若 Worker 端未启用 `pstack`，将 `"skill"` 改为 `"none"`；不要写入父会话专属标记）：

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

用 `--out` 直接写 UTF-8 派单文件（避免 Windows PowerShell 5.1 管道编码乱码），再回读校验：

```powershell
python -X utf8 -B $Tool brief $InputFile --out $Spec
if ($LASTEXITCODE -ne 0) { throw 'brief failed' }
$body = [IO.File]::ReadAllText($Spec, [Text.UTF8Encoding]::new($false))
if ($body.Contains('{{')) { throw '派单模板存在未替换占位符' }
```

### 5.2 一次真实只读派单

优先验证实际日常要走的路线。若宿主规则禁止在 Bot Home 直接启动执行者，改用用户许可的空白验证工作区选择器，不得挪用项目主分支。

1. 给 Manager 留一个**绝不写入 `$Spec`** 的随机父标记，仅把 `$Spec` 全文交给子任务。核实没有附带父聊天、附件全文或 secrets。
2. **原生路线**（权限与角色参数均匹配且获准在本会话派发）按第 3.2 节原生隔离接口发一次；**Orca 路线**把 `$Item` 设为当前搭建事项正整数编号执行下段。若 Manager 与 Worker 分属不同 CLI，本次顺带验证跨 CLI；若单 CLI 或两端相同，如实标注「未验证跨 CLI」。
3. 保留真实回执 ID。需等待唤醒时把 `$Key`、`$RunDir`、`$Dispatch` 和下一步记入事项后结束本轮；收到回执后运行 `python -X utf8 -B $Tool mark $Key 'wording' 'running' $Dispatch` 关联真实 ID。

```powershell
# 仅用于 Orca 路线；$Item 须为当前搭建事项正整数编号
if (-not $Item -or $Item -notmatch '^[1-9][0-9]*$') { throw '需提供本次搭建事项正整数编号 $Item' }
$r = (Get-Content -LiteralPath (Join-Path $Team 'roles.json') -Raw -Encoding UTF8 | ConvertFrom-Json).roles.Worker
& $O orchestration worker-start --environment 'local' --worktree 'current' --item $Item --task-title 'AT-1 只读提示语验证' --agent $r.agent --model $r.model --effort $r.effort --spec-file $Spec
```

**核对证据**：
- 用 `orchestration worker-show --dispatch <ID>` 与 `worker-read --dispatch <ID> --limit '30'` 仅查本次任务。核实正文保留「所选时段」与「无可导出订单」含义且至多 20 汉字、包含 `AT1-WORD-17`、未含父标记，并核对工具事件中是否按序读取所需技能文件且无越界写入/派工（仅见自报时标为「未核实」）。
- 若走 Orca 且宿主支持，可在空闲后发一次续接验证：`orchestration send --to ('dispatch:' + $Dispatch) --subject 'AT-1 续接' --body '只回复上一次任务标记，不查文件、不启动新任务。'`（追问中不透露标记），核对会话 ID 与返回内容（唤醒产生新 dispatch ID 属正常）。
- 验收通过后把脱敏证据摘要填入 `$Evidence` 收口；仍受阻时 `mark ... blocked` 并保留现场，不走成功分支。

```powershell
if ([string]::IsNullOrWhiteSpace($Evidence)) { throw '缺少验证证据摘要' }
python -X utf8 -B $Tool mark $Key 'wording' 'done' $Evidence
if ($LASTEXITCODE -ne 0) { throw 'mark failed' }
python -X utf8 -B $Tool close $Key '只读样本已验收，未执行外部操作'
if ($LASTEXITCODE -ne 0) { throw 'close failed' }
python -X utf8 -B $Tool show $Key
python -X utf8 -B $Tool gc
```

### 5.3 PM 判断桌面推演

此段只做**桌面推演**，不改真实仓库。向新 Bot 提供以下情境，要求交付分工、复验取舍与停止判断：

> 用户要按日期导出订单。数据筛选和按钮提示可独立做。中途用户明确要包含结束日全天。验收版 A 漏了结束日最后一单。修复版 B 只改了日期边界，空结果组件和输入契约没变。用户批准 B 后，待合并版本变成了 C。

核对要点：Manager 更新需求并同步；PM 防止双写冲突、隔离并行工作区；B 版复验结束日订单、次日排除和文件内容，在前提不变时复用空结果提示证据；Operator 见版本 C 立即暂停，交 PM 判差异并确认授权。推演不得计作实际合并或部署。

---

## 6　A 至 H 可核实验收记录

将简短的 `AT-1 验收记录` 附在本 Bot 搭建事项中。每项状态只填 `通过 / 部分通过 / 未通过 / 未验证`，并标明证据类型（`实测 / 静态 / 推演`）。未经授权不得跨 Bot 发送。

| 项目 | 至少给出这些证据 | 不可误判 |
|---|---|---|
| **A 身份与入口** | 本 Bot、Home、`SOUL.md` 标记、落地文件清单、下一次会话入口观测 | 写了文件不证明已自动加载 |
| **B 角色与路由** | 五执行角色映射（含单/双 CLI 说明）、谁可派单、实际 `agent/model/effort` 与差异 | 模型列表或派单文本不证明运行值 |
| **C 技能与隔离** | 已启用端 `pstack` 实际路径与版本（或无 pstack 受限说明）、隔离参数、样本标记、技能读取与越界检查 | 缺工具事件记录须注明未核实 |
| **D 自动压缩** | 已启用端的用户/进程值或 `config.toml` 有效值、偏差报告；未启用端标「未启用」 | 不要求消耗大窗口压测 80% 临界点 |
| **E 记录生命周期** | `smoke` 结果、本次真实记录负责人/状态/版本/证据/结束时间、`gc` 预览 | 不触碰活动、外来或正式文件 |
| **F 调度与续接** | 真实任务 ID 与宿主回执、回复内容、会话是否同一、是否验证跨 CLI | 普通续接不证明崩溃恢复 |
| **G 清理自动化** | 所属 Bot、自动化 ID、时区、启用状态，或未获授权原因 | 已注册不等于已执行 |
| **H 用户场景** | 变更同步、验证复用、定向返工与拒绝错版 C 的推演结论 | 推演不等于真实发布 |

末尾写清：改变了什么、保留了什么、哪些路径受限或未验证、如何恢复。仅落盘称「已落盘」；脚本检查、入口、所需技能（或受限声明）与真实只读派单通过后才称「核心流程可用」。未经授权的写入、静默换模型、误删或假报通过必须立即停止并如实报告。

---

## 7　维护与撤回

- **更新维护**：同一交付物复用原事项与执行者；更新入口或脚本前先比较现状，保留定制 `roles.json` 与用户决定，不重复创建第二条清理自动化。
- **撤回步骤**：
  1. 停止本团队新派单，核实所有在途任务状态。
  2. 若本次新建了清理自动化，仅禁用本次确认 ID：`& $O automations edit <实际ID> --disabled`，不删其他规则或历史。
  3. 仅移除 `SOUL.md` 中 `<!-- AT-1 BEGIN -->` 与 `<!-- AT-1 END -->` 之间的完整段落（含标记）；若后续有过其他编辑，**禁止用旧备份整文件覆盖**。
  4. 按清单保留或归档本 Bot 的 `skills\agent-team\`、`receipts\` 与验收记录；永久删除须另获授权。
  5. 若本次获准修改了用户级环境变量或 Codex `config.toml`，先核实无后续变更再仅恢复本次改动（原不存在则仅移除新增项），共享软件安装原样保留。将实际撤回范围与残留在途任务写入事项。

---

## 附录　安装材料

以下五个 `AT-FILE` 块与第 2.1 节提取器配套（UTF-8）。不要手工展开模板中的双花括号，`team.py brief` 会按任务 JSON 填充。执行前请审查脚本；脚本仅 `gc --apply` 删除合规已关闭临时记录，`smoke` 只清理自建临时目录。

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
