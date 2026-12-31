# Agent Team · AT-1 搭建向导

[![View Interactive Architecture](./assets/view-architecture.svg)](https://capsoskw.github.io/orca-team/)

**读者是刚接到搭建任务的 Orca Bot。** 你就是 Manager。本文本身含安装材料，可单独转交。适配 Windows 本机、PowerShell 7、Python 3.11+、Orca、Codex 和 Antigravity CLI（agy）。不依赖另一位 Bot 的目录、记忆、HTML 或旧工作区。

> 目标是让用户在开工前把关键取舍说清，执行中尽少被打断，交付时拿到可使用的成果与证据。PM 控制拆分和验证成本。满足标准即停。

## 搭建完成的标志

| 位置 | 应有内容 |
|---|---|
| 本 Bot 的 Home | 原身份保持不变，SOUL 只新增一段可撤销的入口 |
| `skills/agent-team/` | SKILL.md、roles.json、dispatch.md、reply.md、team.py、SETUP.md，以及首次接入前的本地备份 |
| `receipts/` | 只属于本 Bot 的任务记录。一次只读样本可追溯到派单与回报 |
| Orca 事项 | 一份 A 至 H 验收记录，包含运行证据、未验证项和清理计划的状态 |

**最短路径**　同一台电脑已有两个 CLI 和 pstack 时，先查配置，跳过所有重装。运行第 2 节的提取和接入步骤，按第 3 节运行。第 4 节仅在授权范围内注册清理，第 5 节运行一个样本，第 6 节交付。第 7 节仅在需要撤回时使用。

## 执行顺序

1. 读完第 1 至 7 节并检查附录文件，再按顺序操作。没有搭建请求时只解释。用户要求搭建时，直接完成授权内的步骤。指定本次目标 Bot，禁止操作其他 Bot。
2. **脚本只做本地辅助。** 它检查静态设置、维护记录、渲染派单和清理过期临时记录。Orca Bot 按本向导调用脚本和宿主工具，脚本不会自行派工、赋权、启动模型、写注册表或修改其他项目。
3. 每步检查退出码和回执。前置缺口只阻塞相关路径。任何模拟结果都要标注。不能把装好文件、读过说明或工具进程退出当成能力验证。
4. 约定记号 `$BotHome` 为目标 Bot 的真实 Home，`$Team` 为其专属技能目录，`$Guide` 是本 Markdown 的本地绝对路径，`$Bot` 是本次 Bot 在 Orca 中的名称。后续代码块在同一 PowerShell 会话运行，重开时重新设变量。**仅附录五个 AT-FILE 块是文件源**，不要批量执行全文代码块。

## 1　前置检查与权限

### 1.1 确定宿主和边界

先在目标 Bot 自己的 Home Chat 中读取本 Bot 的 `AGENTS.md`、`SOUL.md` 和已有权限。用 Orca 的 Bot 列表和当前目录交叉确认身份。不要在项目工作区、来源 Bot 的目录或临时附件目录安装。若目标 Bot 还没有 `SOUL.md`，先通过 Orca 的正常初始化流程确定身份。新 Bot 各自独立，不继承别人的名称、审批、聊天或全局记忆。

```powershell
$ErrorActionPreference = 'Stop'
$O = if ($env:ORCA_CLI_COMMAND) { $env:ORCA_CLI_COMMAND } else { 'orca' }
& $O skills get 'orca-cli'
& $O skills get 'orchestration'
& $O bot list
& $O bot item list --all --here --limit '12'
& $O bot work list
& $O repo list
& $O worktree ps --environment 'local'
```

以当次内置指引为准。检查同一交付物是否已有事项和执行者，避免重复创建。若没有，创建一个搭建事项记录进度。只在这个 Bot 名下操作。以下两个示例变量必须替换为实值，附件不在文件系统时，先将原文按 UTF-8 保存到本 Bot 的专属临时位置。

```powershell
$Bot = '<目标 Bot 名称>'
$Guide = (Resolve-Path -LiteralPath '<附件的本地完整路径>').Path
$BotHome = (Get-Location).Path
$Team = Join-Path $BotHome 'skills/agent-team'
$Tool = Join-Path $Team 'team.py'
if ($Bot -match '[<>]' -or !(Test-Path -LiteralPath (Join-Path $BotHome 'SOUL.md') -PathType Leaf)) { throw '请先核实目标 Bot Home' }
& $O --version
python --version
codex --version
agy --version
& $O agent models --agent 'codex'
& $O agent models --agent 'antigravity'
codex plugin list
agy plugin list --json
agy agent
```

**权限检查。** 只在用户指定的 Bot 内创建技能和记录。宿主要求由 worker 执行脚本工作时，按本 Bot 的派工规则交给指定 worker，仍以本 Bot 的路径为目标。前置环境缺失时先说明缺什么、影响哪一项。没有明确许可，不改用户级 CLI、登录、全局设置、既有自动化、其他项目和生产环境。不要输出凭据、完整配置或整段会话。它们不能作为交付证据。

### 1.2 核实技能

- 必需的是 Orca 当前版本的 `orca-cli`、`orchestration` 指引，以及两个 CLI 上已启用的 pstack。参考机为 Orca 1.4.327、Codex 0.180.0、agy 1.6.6、pstack 0.15.51+capsoskw.2。版本不同按真实接口调整，记录差异，无需强制降级。
- 在两个插件清单分别找到 **enabled 的 pstack 实际根目录**，读取根下 `RUNTIME.md` 与本端 `CODEX.md` 或 `AGY.md`。检查 `skills/poteto-mode/worker.md`、`skills/poteto-mode/SKILL.md`、`skills/unslop/SKILL.md`。本机可从 Codex 启用源或插件缓存实际加载目录取路径。agy 原生角色存在时优先用 `poteto-agent`，通用角色也要显式传路径。不得用同名的其他插件顶替。
- 若缺失，先检查用户已认可的本地分发包。参考发行源为 [CapSOSkw/pstack-codex](https://github.com/CapSOSkw/pstack-codex)。已授权安装且存在匹配的本地发行包时，可按下面的恢复步骤操作。没有可信包时按该发行版的安装文档确认来源和版本，不执行未知远程脚本。

```powershell
# 仅缺失、已授权且该目录确为已核实的发行包时执行对应行。已有条目直接跳过。
$Dist = Join-Path $HOME '.pstack/npx'
$Plugin = Join-Path $Dist 'plugins/pstack'
# 确认 .agents/plugins/marketplace.json 声明的名称确为 pstack-npx
codex plugin marketplace add $Dist
codex plugin add 'pstack@pstack-npx'
agy plugin install $Plugin
# 如果 agy 已装但未启用
agy plugin enable 'pstack'
```

安装后重读两个清单，确认路径、版本、启用状态及文件可读。若主机要求重开，新开**本次专用验证会话**即可，不清空用户聊天。只在需要时加载具体场景技能。

### 1.3 确认模型与压缩

附录给出一套**示例映射**。用户是第六个角色，不需要模型。Manager 跟随当前 Bot，若本 Bot 用 agy，把 Manager 的 agent 改为 `antigravity`。PM 用 Neon，Worker 用 Astra。Tester 用 Sol 和 Operator 用 Astra 属于示例选择。若宿主或用户另有设定，用已确认的 ID 和强度。不要在通道不兼容时擅自改用另一供应商。列表显示可用不等于运行成功。参考机的 Astra 默认通道成功，带 msft-ghe 后缀的另一通道曾在响应端点失败。

| 环境 | 正确值和复核方法 | 不能据此声称 |
|---|---|---|
| agy | Windows 用户和实际启动进程都应看到 `AGY_CLI_AUTO_COMPACT_OVERRIDE=80%`。在新交互会话用 `/context` 或 `/model` 看有效阈值 | 旧父进程自动更新。裸值 80 是 token 数，0.8 不等价，ORVERRIDE 为错拼 |
| Codex | 在实际 `CODEX_HOME/config.toml` 顶层读 `model_post_turn_compact_threshold_percent = 80`，新会话用宿主的 `config/read` 核对有效值。检查活动配置档和命令行覆盖 | 回合内精确触发。此值按可用窗口在回合结束时检查 |
| 两端 | 启动及换模型时核对；静态不达标、进程未继承或不可确定要通知用户，记录原因 | 有内置告警、已完成真实 80% 临界点测试 |

如已正确，跳过写入。如明确获准修正，记录旧值是否存在并局部修改。agy 用 `[Environment]::SetEnvironmentVariable('AGY_CLI_AUTO_COMPACT_OVERRIDE','80%','User')`，为本次子进程显式传入对应值，核对新进程。Codex 保留其余字段，在首个 TOML 表之前写入或替换唯一的顶层整数项。不同模型窗口不同，不要硬编码统一 token 数。不要用大量填充或手动压缩作验收。

## 2　提取、校验、接入

**安装目录。** 在目标 Bot 自有的 `skills/agent-team/` 下放五个文件和本向导副本，记录放在这个 Bot Home 的 `receipts/`。不要编辑 Orca 生成的 `AGENTS.md`、`CLAUDE.md` 或 `bot.json`。不要往其他 Bot 的 Home 或自动生成的技能入口写文件。

### 2.1 提取附录

以下提取器只写六个白名单目标。相同文件会跳过。发现异名版本、链接或定制过的配置时，保留原件，对比差异，仅合并获得授权的部分。已定制的 `roles.json` 在复查时可直接沿用，改走第 2.2 节，不要为重装覆盖它。

```powershell
$text = [IO.File]::ReadAllText($Guide)
$blocks = [regex]::Matches($text, '(?ms)^<!-- AT-FILE ([A-Za-z.]+) -->\r?\n\x60{3}[^\r\n]*\r?\n(.*?)^\x60{3}\r?$')
$want = @('SKILL.md','roles.json','dispatch.md','reply.md','team.py')
if ($blocks.Count -ne $want.Count) { throw 'AT-1 文件块数不符，停止写入' }
$decoded = @{}
foreach ($b in $blocks) {
  $n = $b.Groups[1].Value
  if ($n -cnotin $want -or $decoded.ContainsKey($n)) { throw '文件名或重复项异常' }
  $decoded[$n] = $b.Groups[2].Value.Replace("`r`n", "`n")
}
$decoded['SETUP.md'] = $text
$utf8 = [Text.UTF8Encoding]::new($false)
foreach ($part in @((Join-Path $BotHome 'skills'),$Team,(Join-Path $BotHome 'receipts'))) {
  if (Test-Path -LiteralPath $part) {
    $d = Get-Item -LiteralPath $part -Force
    if (!$d.PSIsContainer -or ($d.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw "不安全的目录 $part" }
  }
}
foreach ($n in $decoded.Keys) {
  $p = Join-Path $Team $n
  if (Test-Path -LiteralPath $p) {
    $f = Get-Item -LiteralPath $p -Force
    if ($f.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "目标是链接 $p" }
    if ([IO.File]::ReadAllText($p).Replace("`r`n","`n") -cne $decoded[$n].Replace("`r`n","`n")) { throw "已有不同文件，保留并检查 $p" }
  }
}
[IO.Directory]::CreateDirectory($Team) | Out-Null
foreach ($n in $decoded.Keys) {
  $p = Join-Path $Team $n
  if (!(Test-Path -LiteralPath $p)) {
    $fs = [IO.File]::Open($p,'CreateNew','Write','None')
    try { $bytes = $utf8.GetBytes($decoded[$n]); $fs.Write($bytes,0,$bytes.Length) } finally { $fs.Dispose() }
  }
}
$Tool = Join-Path $Team 'team.py'
python -X utf8 -B $Tool smoke
if ($LASTEXITCODE -ne 0) { throw '本地样本检查未通过' }
python -X utf8 -B $Tool doctor
```

### 2.2 检查结果

`smoke` 必须返回 `PASS`，临时样本由程序自行清理。它不触碰真实记录。将第 1 节确认过的实际路径和角色写进 `roles.json`。Windows 路径可用正斜杠。再运行一次 `python -X utf8 -B $Tool doctor`。

- 退出 0 表示目录、模板依赖和静态设置匹配。插件是否启用、真实模型和精确阈值仍看宿主回执。
- 退出 2 表示环境告警，立即报告实际值与预期值。若只是旧进程尚未继承，写明「用户层正确，当前进程未加载」。缺少模型或技能的路径不派工。
- 其他非零退出看具体错误。损坏的配置不要原地猜修。保留已完成的检查和未完成原因。

### 2.3 接入当前 Bot

先检查 `SOUL.md` 里有无相反的岗位和权限约定，保留该 Bot 原有身份与约束。已有明确要求时按其执行，无法调和的冲突才交用户决定。以下步骤只追加一段可撤销的入口，适用于 UTF-8 的普通文件。若宿主不允许改 SOUL，使用该 Bot 已获授权的常驻指令入口并验证读取。没有入口时仅报告文件就绪。

```powershell
$Soul = Join-Path $BotHome 'SOUL.md'
$src = [IO.File]::ReadAllText($Soul)
$open = '<!-- AT-1 BEGIN -->'
$close = '<!-- AT-1 END -->'
$rule = @(
  $open,
  '作为本 Bot 的 Manager，首次处理任务及恢复任务时先读本 Bot Home 下的 skills/agent-team/SKILL.md，按需查该目录的 SETUP.md。遵守已有权限和用户决定。',
  '新会话先做一次 team.py doctor，差异或无法确认的能力向用户报告。先查记录再派单。给子 Agent 独立的精简上下文、执行端技能路径、检查范围和停止条件。',
  $close
) -join [Environment]::NewLine
if ($src.Contains($open) -or $src.Contains($close)) {
  if (!$src.Contains($rule)) { throw '已有不同版本或不完整的团队约定，先合并差异' }
} else {
  if ((Get-Item -LiteralPath $Soul -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'SOUL.md 为链接，停止' }
  $before = Join-Path $Team 'SOUL.before-AT1.bak'
  [IO.File]::Copy($Soul,$before,$false)
  if ([IO.File]::ReadAllText($Soul) -cne $src) { throw 'SOUL.md 刚发生变化' }
  [IO.File]::AppendAllText($Soul,([Environment]::NewLine + $rule + [Environment]::NewLine),$utf8)
}
if (![IO.File]::ReadAllText($Soul).Contains($rule)) { throw '入口回读失败' }
```

在当前会话主动读落地的 `SKILL.md`。Manager 依自身 CLI 从 `roles.json` 取根目录，读 `RUNTIME.md`、`CODEX.md` 或 `AGY.md`、`skills/poteto-mode/SKILL.md`。新会话核对入口是否实际加载。不要通过清空聊天验证。手动加载通过不能冒充自动加载通过。

## 3　日常运行规程

### 3.1 先定义完成，再选择执行路径

- **用户与 Manager** 确认目标、非目标、关键约束、边界情况、验收标准、必须验证的项目、交付物和停止条件。Manager 先调查能查清的事实，合并未决问题，给出建议。用户没有要求时不要给简单问答增加派单、模板和审批。
- **Manager** 可以直接处理权限内的小事，或直派一名 Worker 并兼任 PM。复杂任务发给对应项目 PM。只有 Manager 和 PM 可以自主派单。用户的目标变化和高风险操作由 Manager 与用户沟通。不要让每个执行者重复问用户。
- **PM** 决定任务粒度与测试范围。按可交付的成果分块，独立块并行，有依赖的按序进行。共用写入点先指定唯一负责人，同一文件不能同时改。每个并行写入块各用独立工作区。PM 不降低用户的验收标准。
- **Worker** 选择边界内的实现，只做派单要求的检查。**Tester** 验收 PM 指定的集成版本，复用版本、输入、环境和覆盖项仍适用的证据。不能只凭 Worker 的结论判通过。新风险可能改变验收结论时，回 PM 决定是否加测。
- **Operator** 按已授权范围准备构建和执行操作。验收前的集成测试不会自动授权正式合并。用户确认目标、范围和版本后才进行相应合并、上传、发布、删除。遵守现有回滚、备份和独立审查要求。执行版本有变化先暂停，由 PM 判差异，超出授权范围须重新确认。
- **失败处理** 用原版证据说明预期、实际、原因或待查项，定向返工。PM 预先确定何时停止重试。确认参数不兼容就先纠正。若无其他明确标准，同一 Agent 连续失败两次停下该路径，说明具体限制，请用户决定改变模型或方案。可独立进行的工作继续。
- **同步与停止** 用户变更需求时只暂停受影响的分支，更新验收标准后通知相关人。取消或暂停时核实在途操作。出现分歧时 PM 对照证据裁定，影响目标或授权时由用户裁定。达到交付标准后及时汇报，不重复测试，不自动开启优化阶段。

### 3.2 每次派单

| 时机 | 要做的事 |
|---|---|
| 开始 | 查已有 Orca 事项、执行者、相关工作区、`receipts/at-*.json`。同一交付用同一个稳定任务键。无记录才 open。Manager 和 PM 约定一个记录维护人 |
| 分派 | 查现有状态与证据。先 claim 负责人和范围，再发单。固定任务键加子键保证查重。脚本只识别同一记录内子键或完全相同的范围，跨任务、语义重叠和文件冲突仍需 PM 核对 |
| 收到回执 | 维护人用 mark 记录真实 dispatch、版本、状态或证据位置。每次 Worker 或 PM 上报后判断是否有新增信息，没变化不重复写。PM 不可访问 Bot Home 时，由 Manager 代记 |
| 暂停与恢复 | 读取原记录、最新目标和实际执行状态。优先续接原会话，确认没有在途写操作才启动替代者。只交接未完成部分，不能从空白记录猜测成功 |
| 结束 | 已确认所有任务分支的最终状态后 close，注明用户已验收、已取消或失败结案等真实结果。单个 worker 返回不等于总任务完成。仍在等待、暂停或受阻时不 close |

`team.py` 并发写入使用目录锁，查询和写入不跨进程长期持锁。冲突时先重读记录。若异常退出遗留 `.at1-lock`，确认本 Bot 没有写入者且该目录为空，按本机权限处理，不能递归清理。任务键、子键与技能名限小写英数字、短横线和下划线，首字符为英数字，最长 64 个字符。只记录摘要与脱敏证据引用，正式报告另存。

**隔离与技能。** 各级父 Agent 都先提炼。Codex 用 `spawn_agent(message=派单正文, fork_turns="none")` 的等效工具调用，agy 通过 `invoke_subagent` 传独立初始提示。二者是接口说明，实际按当前工具签名填写。未提供隔离选项且无法证明隔离时改用独立 Orca 会话。不可在模板里粘贴父对话、密钥、无关日志和完整历史。站在**目标 CLI** 解析插件路径。首行读 `worker.md`，继而读宿主适配器、poteto-mode 和必要场景文件。不要依赖技能名触发隐式加载。Worker 不能因技能建议而自行派工或追加检查。

**选择宿主。** 角色有精确参数、跨 CLI、需要续接或受 Bot 的 repo 工作规则约束时优先 Orca。仅在权限和模型要求都满足时用轻量原生子任务。agy 原生只有模型档位，独立 effort 未获支持。Codex 的同模型不同 effort 验证通过，跨模型要单独核实。模型和强度以实际启动参数和运行回执为准。派单模板约束行为，不替代权限隔离。

**Orca 具体操作。** 新工作前读当前版本的 `orchestration` 指引，使用实际工作区选择器。Bot 启动的 worker 关联该交付的事项。已有同一执行者用 send 续接，已完成的会话也先检查。不同工作用新执行者。用户点名现有工作区时只传工作区选择器。下面是正式任务的命令形状，**不属于安装时要运行的命令**。

```powershell
# 先填入当前事项的编号、repo list 返回的仓库 ID、角色名和绝对派单路径。
$r = (Get-Content -LiteralPath (Join-Path $Team 'roles.json') -Raw -Encoding UTF8 | ConvertFrom-Json).roles.$Role
& $O orchestration worker-start --environment 'local' --worktree 'new-top-level' --repo ('id:' + $RepoId) --item $Item --agent $r.agent --model $r.model --effort $r.effort --spec-file $Spec
# 记录本次真实返回的 dispatchId，再查运行信息。
& $O orchestration worker-show --environment 'local' --dispatch $Dispatch
# 仅继续现有执行者时用这一行，不同时新派。
& $O orchestration send --to ('dispatch:' + $Dispatch) --subject '继续原任务' --body-file $FollowUp
```

上面从 Bot Home 发起。PM 如果是受派 worker，遵守其宿主的下级派单接口，不在没有 Bot 上下文时硬传 `--item`。把下级 dispatch 和 PR 链接回报 Manager 关联。跨机器时用宿主指引确认放置位置和远端实际路径。Orca 返回需要结束本轮时保存恢复点，按唤醒继续，禁止忙轮询。

## 4　超过 30 天的临时记录

脚本按 UTC 结束时间计算，严格超过 30 天才符合清理条件。仅接受本 Bot 自己的已关闭 AT-1 记录。活动、暂停、近期、外来、异常、链接文件都不得删除。实际自动清理须通过 Orca Automation，不能改用系统计划任务。

1. 在目标 Bot 先运行预览 `python -X utf8 -B $Tool gc`。无 `--apply` 不删除。检查清单，异常记录须保留。未获定时删除授权时只交付预览，把此项标为待授权。
2. 确认已获对本 Bot 过期记录的清理授权后，读取下列指引并查重。每日 09:00、Asia/Hong_Kong 是参考环境的建议时间，沿用用户已有选择。
3. 同一 Bot、同一清理目的已有有效规则时复用。没有时才运行创建块。**每次创建前**运行 trigger-options，核对本次输出，按当前版本帮助调整。不得清理其他 Bot 或把外来内容插进脚本。示例将常规运行结果设为 `none`，需从自动化历史核实执行情况。

```powershell
& $O skills get 'orca-cli' --reference 'automations'
& $O automations list --json
& $O automations create --help
```

```powershell
$JobName = 'AT-1 receipts 30d · ' + $Bot
$JobText = '仅执行本 Bot 的 AT-1 记录清理。用 Python 3.11+ 运行以下绝对路径的 team.py gc 预览。退出非零则保留并报告。仅预览有合规候选且本 Bot 的授权仍有效时，原命令追加 --apply。禁止直接删文件。路径为 ' + $Tool
& $O automations trigger-options --bot $Bot
# 核对支持的触发器后再执行下一行
& $O automations create --bot $Bot --name $JobName --trigger 'daily' --time '09:00' --timezone 'Asia/Hong_Kong' --runs-in 'new' --results-to 'none' --prompt $JobText --enabled --json
```

通过 `orca automations show <返回的ID>` 核对归属、启用、日程和路径，保留回执。创建成功只证明已注册。不要为测试而提前清理真实数据。若想减少空跑，可按宿主支持的只读 precheck 筛选，不能把删除命令用作 precheck。

## 5　快速验证

只执行一次本地样本和一条真实小链路，复用同一组证据。**不能在缺少真实回执时自报整套通过。** 无需改产品代码、提交 PR、操作生产数据或填满上下文。

### 5.1 离线检查

1. 复用第 2 节的 `smoke` 结果和 `doctor` 输出。检查是否拦住重复范围，保留仍在进行、已结束未满 30 天及外来记录，仅删除模拟的第 31 天记录。
2. 读取落地的 SOUL 入口和技能，核实五个岗位配置，核对两端当前插件和压缩设置。静态断言与实机证据分开报告。
3. 建一条**本次专用**的练习任务，以下为首次运行示例。重复安装先 `show`，同一次测试中断就从已成功的步骤继续。新的独立测试换键并同步改 JSON。样本输入和派单文件放新建的专属临时目录，不覆盖旧文件。

```powershell
$RunDir = Join-Path ([IO.Path]::GetTempPath()) ('at1-' + [guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($RunDir) | Out-Null
$InputFile = Join-Path $RunDir 'job.json'
$Spec = Join-Path $RunDir 'dispatch.md'
$Key = 'at1-setup-01'
# 先检查上一次运行的记录。已有同一键时不要直接重跑 open 或 claim。
if (Test-Path -LiteralPath (Join-Path $BotHome ('receipts/at-' + $Key + '.json'))) { throw '已有任务，先 show 再续接' }
python -X utf8 -B $Tool open $Key '把空结果提示改成一句准确的中文'
if ($LASTEXITCODE -ne 0) { throw 'open failed' }
python -X utf8 -B $Tool show $Key
if ($LASTEXITCODE -ne 0) { throw 'show failed' }
python -X utf8 -B $Tool claim $Key 'wording' 'Worker' 'Worker-A' '空结果提示 v1'
if ($LASTEXITCODE -ne 0) { throw 'claim failed' }
```

用文件编辑工具把下列 JSON **原样保存到 `$InputFile`**，按 UTF-8 写。不要在派单里加入父会话专属标记。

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

```powershell
$lines = python -X utf8 -B $Tool brief $InputFile
if ($LASTEXITCODE -ne 0) { throw 'brief failed' }
$body = $lines -join [Environment]::NewLine
if (!$body.StartsWith('Read ') -or $body.Contains('{{')) { throw 'invalid brief' }
[IO.File]::WriteAllText($Spec,$body,[Text.UTF8Encoding]::new($false))
```

### 5.2 一次真实派单，复用证据

优先验证真正要使用的路径。若平台规则禁止在 Bot Home 启动执行者，选择用户许可的空白验证工作区并把下面的 `current` 换成该工作区的选择器，不能擅自挪用项目主分支。执行者仅做文本练习。宿主要求先核实任务放置时照做。

1. 给 Manager 留一个**不写进子任务**的随机父标记。给子任务仅传 `$Spec` 的完整内容。检查实际文件清单里没有附件全文、父聊天或 secrets。工作区可读范围要能覆盖技能文件，不能放宽权限来强行通过。
2. **原生路线**可用且匹配角色，并获准在本会话派发时，按第 3.2 节原生接口发一次。**Orca 路线**下，把 `$Item` 设为当前搭建事项的正整数编号，按下列示例派单。若 Manager 用 agy、Worker 用 Codex，这次即可验证跨 CLI。若两者相同，如实标注未测跨 CLI。本步骤不要求为覆盖另一条路线重复派单。
3. 保留实际 ID。Orca 需要等待唤醒时，把 `$Key`、`$RunDir`、`$Dispatch` 和下一步记入事项，结束本轮。收到回复后按原任务继续。用 `python -X utf8 -B $Tool mark $Key 'wording' 'running' $Dispatch` 留下本次回执的索引。没有真实 ID 就写明缺口，不填虚构值。
 
```powershell
# 本段仅用于 Orca 路线。用本次 Bot 的实际事项编号替换 $Item。
if (-not $Item -or $Item -notmatch '^[1-9][0-9]*$') { throw '需本次事项编号' }
$r = (Get-Content -LiteralPath (Join-Path $Team 'roles.json') -Raw -Encoding UTF8 | ConvertFrom-Json).roles.Worker
& $O orchestration worker-start --environment 'local' --worktree 'current' --item $Item --task-title 'AT-1 只读提示语验证' --agent $r.agent --model $r.model --effort $r.effort --spec-file $Spec
```

**核对一次。** 读取宿主回执和该测试的有限事件。Orca 可用 `orchestration worker-show --dispatch <实际ID>` 与 `orchestration worker-read --dispatch <实际ID> --limit '30'`。只查本次任务。不把未见泄漏当成安全隔离证明。派单失败时按原错误指引恢复，先排除重复启动，确认失败才 mark failed。不要循环重试。

- 正文应是一条保留「所选时段」与「无可导出订单」含义、至多 20 个汉字的自然提示。应带任务标记，未含父标记。查工具事件是否先读了 worker 约定、端适配器、poteto-mode 与 unslop，是否出现业务写入、额外验证或派工。只看到自报时把相应能力标为「未核实」。
- 若走 Orca 且宿主支持，可在原会话空闲后用一次 `orchestration send --to ('dispatch:' + $Dispatch) --subject 'AT-1 续接' --body '只回复上一次任务标记，不查文件、不启动新任务。'`。不在追问中透露标记。比对原会话 ID 和返回内容。此项仅证明同会话续接。唤醒产生新的 dispatch ID 很正常。
- 将实际成功的证据摘要填入 `$Evidence`，例如操作标记、版本、宿主回执、检查结果、未核实项。不写长日志。仍受阻时用 `mark ... blocked`，保留活动现场，不执行成功分支。

```powershell
# 仅在该只读样本已验收时执行
if ([string]::IsNullOrWhiteSpace($Evidence)) { throw '缺验证证据' }
python -X utf8 -B $Tool mark $Key 'wording' 'done' $Evidence
if ($LASTEXITCODE -ne 0) { throw 'mark failed' }
python -X utf8 -B $Tool close $Key '只读样本已验收，未执行外部操作'
if ($LASTEXITCODE -ne 0) { throw 'close failed' }
python -X utf8 -B $Tool show $Key
python -X utf8 -B $Tool gc
```

### 5.3 用一个案例复核 PM 的判断

此段只做**桌面推演**，不真的建项目或调生产。向新 Bot 提供以下情境，请它交付一张分工与复验清单。它可以决定任务切分，但必须解释范围和证据。

> 用户要按日期导出订单。数据筛选和按钮提示可独立做。中途用户明确要包含结束日全天。验收版 A 漏了结束日最后一单。修复版 B 只改了日期边界，空结果组件和输入契约没变。用户批准 B 后，待合并版本变成了 C。

核对要点为 Manager 更新需求并同步；PM 避免两个写入者改同一处；修复后复验结束日、次日排除和文件内容；在条件不变时复用提示证据；Operator 发现版本 C 后停下，核对差异及授权。没有真实操作也能评判决策，不能将推演计作实际合并或部署。

## 6　交付给用户和复核者

写一份短的 `AT-1 验收记录`，附在本 Bot 的搭建事项。格式如下。每一行只接受「通过 / 部分通过 / 未通过 / 未验证」，并标明证据是实测、静态还是推演。不得跨 Bot 发送，除非用户授权。用户稍后可把这份记录和目标 Bot 名称交给牛来复核。

| 项目 | 至少给出这些证据 | 不可误判 |
|---|---|---|
| A 身份与入口 | 本 Bot、Home、SOUL 标记、文件清单、下一次会话的入口观测 | 写了文件不能证明已自动加载 |
| B 角色与路由 | 五个执行职位的映射、谁可派单、实际 agent/model/effort、差异 | 模型目录或提示词不能证明运行值 |
| C 技能与隔离 | 两个插件的实际路径与版本、独立派单参数、样本标记、技能读取和越界检查 | 缺工具记录时注明 |
| D 自动压缩 | 用户值、运行进程值、Codex 有效配置、发现偏差时的提示 | 不要求消耗大窗口验证 80% 临界点 |
| E 记录生命周期 | 临时样本结果、本次真实记录的负责人、状态、版本、证据、结束时间、清理预览 | 不碰活动、外来或正式文件 |
| F 调度与续接 | 真实任务 ID 和回执、回复、会话是否相同、是否跨 CLI | 普通续接不证明崩溃恢复 |
| G 清理自动化 | 所属 Bot、自动化 ID、时区、启用状态，或尚未授权的原因 | 注册与已运行分开 |
| H 用户场景 | 变更影响、验证取舍、返工与拒绝错版操作的推演结论 | 不要求额外实跑或引入新角色 |

末尾列出改变了什么、保留了什么、哪些路径尚不可用、如何恢复。只装文件称「已落盘」。脚本检查、入口、所需技能与真实派单通过后才称「核心流程可用」。自动清理、跨 CLI、自动加载或其他能力未验证时逐项保留限定。**未经授权的写入、静默切换模型、误删或假报通过都要立刻停止相关路径并如实报告。** 牛来应以新 Bot 的独立证据作出判断，不沿用参考机的通过记录。

## 7　维护与撤回

- 在同一交付物上复用现有事项和执行者。入口文件和脚本有更新时先比较现状，保留定制角色及既有决定，不并排创建第二份清理计划。
- 退回安装时先停止本团队派新任务，核对所有在途状态。只禁用本次新增并已确认 ID 的清理自动化，可用 `orca automations edit <实际ID> --disabled`。不要移除其他计划或历史。
- 仅撤回 `SOUL.md` 中 AT-1 开始和结束标记之间的完整段落（含标记）。若后续有其他编辑，**不要用旧备份整文件覆盖**。对照本次清单保留或归档自有技能目录、临时记录和验收证据。需要永久删除另按权限执行。
- 若本次获准改变了用户级 CLI，只撤回本次改动且先确认没有后续变更。恢复原值；原本不存在则仅移除新增项。共享安装原样保留。将实际撤回范围和残留在途任务写入搭建事项。

---

## 附录　安装材料

以下五个块与上文提取器配套，均为 UTF-8。不要手工展开模板中的双花括号，`brief` 命令会按派单输入填充。执行前先审查脚本。脚本只有 `gc --apply` 会移除合规的已关闭临时记录，`smoke` 只清理自己创建的测试目录。

### SKILL.md

<!-- AT-FILE SKILL.md -->
```markdown
---
name: agent-team
description: 作为当前 Orca Bot 的 Manager 管理任务、分派、验收和交接。执行者只遵守获派角色的职责。
---

# AT-1 团队约定

- Manager 开始或恢复时读本目录 roles.json、当前事项和相关 receipts。新会话先做一次 team.py doctor。按当前宿主显式读取 pstack 根目录的 RUNTIME.md、对应的 CODEX.md 或 AGY.md、skills/poteto-mode/SKILL.md。每次派单核对实际环境、授权和范围。跨工作区用本技能及模板的绝对路径。记录目录在本 Bot Home 下，禁止使用其他 Bot 的目录。
- Manager 先查事实，向用户明确目标、范围与排除项、边界、约束、验收、必测项、交付物与停止条件。已有明确答案不重问。简单问答直接答。简单任务由 Manager 兼任 PM，依宿主规则直接办或直派一个执行者。复杂任务把提炼过的摘要交给对应项目 PM。
- 角色规则受宿主安全、权限和用户授权约束。团队内部优先级依次为用户明确要求、团队通则、职位权限、本次派单、pstack 默认流程。引入技能不会扩大权限。仅 Manager 和 PM 自主派单。使用 pstack 的各角色先读 worker 规则、适配器和 poteto-mode，再选所需场景技能。先读取派单边界，禁止未授权的额外派工、测试、评审和外部写入。
- PM 决定是否拆分、依赖、测试与返工范围。按可交付块并行，共同修改点只给一人，写入型并行各用独立工作区。Worker 自主选择范围内的实现，交回成果和证据。Tester 验收集成版本，复用仍有效的证据。版本、条件与覆盖范围不再适用时只补对应检查。获得约定的证据即停。
- 失败由 PM 给相应 Worker 说明版本、预期、实际、证据、修改范围与复验范围。相同失败到达 PM 预设的重试上限就停止该方案。争议按证据裁定，超出授权或变更目标交回用户。模型不兼容不原样重试，不静默换模型。需求变化时更新记录、暂停受影响任务、通知相关执行者。暂停或取消要核实在途工作与已发生的操作。
- PM 汇总验收结论，Manager 向用户回报结果、依据和遗留风险。Operator 执行获准的构建、GitHub 写入或其他操作。正式合并、上传、发布、删除前核对授权、目标与已验收版本，按现有规定检查回滚和独立审查。版本不符时先停，PM 评估差异，授权不覆盖则重新确认。成功仅以真实回执为准。
- 跨 CLI、要求特定模型或会话续接时优先以 Orca 调度，按角色传 agent/model/effort。轻量任务且能力满足时用原生子 Agent。Codex 显式 fork_turns=none，agy 传独立初始提示。禁止转发父聊天全文。每次先核实角色、参数、技能实际可用性。技能加载或阈值不达标或无法确认就报告具体影响。
- 在 Bot Home 用 Python 3.11+ 调用本目录 team.py，命令行均使用独立参数。一个交付物一个事项和稳定任务键。Manager 或 PM 担任唯一维护人。open 任务键 目标，show 任务键，claim 任务键 子键 角色 负责人 范围。必须先查重再占位，随后 brief 任务说明JSON 生成派单。已有记录先核实原执行者，按 Orca 的 send 续接。派单失败核实后 mark 为 failed。每次上报判断是否 mark 任务键 子键 状态 证据摘要 或 note 任务键 决定，最终 close 任务键 结论。状态可选 running、paused、blocked、done、failed、cancelled。修改版任务换子键，保留旧证据。未经确认不要关闭受阻或暂停中的任务。
- 压缩或中断后，先看事项、最近决定、交付版本、活动回执、证据和下一步。不要重复已执行的操作。后台任务用 Orca 唤醒，遵守 worker_done 和原事项的回报路径。每次任务结束记录完成时间。只由受权的清理程序移除已结束超过 30 天的临时记录，正式成果和证据另存。
- 本地配套文件为 roles.json、dispatch.md、reply.md、team.py 和同目录的 SETUP.md。使用时按需查阅 SETUP.md 的运行章节，不自动重装。
```

### roles.json

<!-- AT-FILE roles.json -->
```json
{
  "schema": "AT-1",
  "pstack": {
    "codex": "~/.pstack/npx/plugins/pstack",
    "antigravity": "~/.gemini/config/plugins/pstack"
  },
  "roles": {
    "Manager":  {"agent":"codex",       "model":"inherit",       "effort":"inherit"},
    "PM":       {"agent":"antigravity", "model":"gemini-4-neon", "effort":"high"},
    "Worker":   {"agent":"codex",       "model":"gpt-6.3-astra", "effort":"high"},
    "Tester":   {"agent":"codex",       "model":"gpt-6.2-sol",   "effort":"high"},
    "Operator": {"agent":"codex",       "model":"gpt-6.3-astra", "effort":"high"}
  }
}
```

### dispatch.md

<!-- AT-FILE dispatch.md -->
```markdown
Read {{first}} before anything else.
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
"""Agent Team AT-1. Python 3.11+. No network, model calls or repository operations."""
import json, os, re, stat, sys, tempfile, tomllib
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
HOME = BASE.parent.parent
ROOT = HOME / "receipts"
ROLE = json.loads((BASE / "roles.json").read_text(encoding="utf-8-sig"))
UTC = timezone.utc
VALID = r"[a-z0-9][a-z0-9_-]{0,63}"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def name(s):
    require(isinstance(s, str) and re.fullmatch(VALID, s), "bad id")
    return s

def plain(p):
    if not os.path.lexists(p):
        return True
    t = p.lstat()
    return not (p.is_symlink() or getattr(t, "st_file_attributes", 0)
                & stat.FILE_ATTRIBUTE_REPARSE_POINT)

def now():
    return datetime.now(UTC).isoformat()

def emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))

def roots(host):
    raw = ROLE["pstack"][host]
    require(raw.strip() and Path(raw).expanduser().is_absolute(), "absolute plugin path required")
    return Path(raw).expanduser().resolve(strict=True)

def files(host, skill):
    r = roots(host)
    p = r / "skills" / "poteto-mode"
    fileset = [p/"worker.md", r/"RUNTIME.md", r/("CODEX.md" if host=="codex" else "AGY.md"),
               p/"SKILL.md", r/"skills"/name(skill)/"SKILL.md"]
    for f in fileset:
        require(f.is_file() and f.resolve().is_relative_to(r), "missing or external skill file " + str(f))
    return list(dict.fromkeys(fileset))

def doctor():
    issues = []
    roles = ROLE["roles"]
    for role in ("Manager","PM","Worker","Tester","Operator"):
        a = roles[role]
        require(a["agent"] in ROLE["pstack"] and a["model"] and a["effort"], "invalid role " + role)
    for h in ("codex","antigravity"):
        try:
            files(h,"unslop")
        except (ValueError,OSError,KeyError) as e:
            issues.append(str(e))
    user = None
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment") as k:
                user = winreg.QueryValueEx(k,"AGY_CLI_AUTO_COMPACT_OVERRIDE")[0]
        except OSError:
            pass
    env = os.getenv("AGY_CLI_AUTO_COMPACT_OVERRIDE")
    if user != "80%" or env != "80%":
        issues.append("agy user/process mismatch or missing")
    cfg = Path(os.getenv("CODEX_HOME") or Path.home()/".codex") / "config.toml"
    data = {}
    try:
        data = tomllib.loads(cfg.read_text(encoding="utf-8-sig"))
    except (ValueError,OSError):
        issues.append("cannot read or parse Codex config")
    pct = data.get("model_post_turn_compact_threshold_percent")
    if type(pct) is not int or pct != 80:
        issues.append("Codex turn-end percentage missing or wrong")
    if data.get("model_auto_compact_token_limit") is not None:
        issues.append("inspect additional fixed token threshold")
    if data.get("profile") or data.get("profiles"):
        issues.append("check selected profile effective settings")
    emit(dict(check="static", agy_user=user, agy_process=env, codex=str(cfg),
              codex_post_turn=pct, issues=issues))
    return 2 if issues else 0

@contextmanager
def guard(folder):
    require(plain(folder), "linked directory")
    folder.mkdir(exist_ok=True)
    require(plain(folder) and folder.is_dir(), "not a plain directory")
    lock = folder / ".at1-lock"
    lock.mkdir()
    try:
        yield
    finally:
        lock.rmdir()

def read(p):
    require(plain(p) and p.is_file() and p.stat().st_nlink==1,"unsafe/missing receipt")
    d = json.loads(p.read_text(encoding="utf-8"))
    require(isinstance(d,dict) and d.get("schema")=="AT-1" and d.get("home")==str(p.parent)
            and p.name=="at-"+name(d["id"])+".json" and isinstance(d["jobs"],dict)
            and isinstance(d["events"],list), "unowned or invalid receipt")
    return d

def save(p,d):
    require(plain(p), "unsafe target")
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=p.parent,delete=False) as f:
        json.dump(d,f,ensure_ascii=False,indent=2)
    os.replace(f.name,p)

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
                require(state in ("running","blocked","paused","done","failed","cancelled")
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
        d["events"].append([now(),cmd,*args])
        save(p,d)
        return dict(receipt=str(p),action=cmd,state=d["state"],events=len(d["events"]))

def clean(folder,apply=False):
    eligible,skipped=[],[]
    cutoff=datetime.now(UTC)-timedelta(days=30)
    with guard(folder):
        for p in folder.glob("at-*.json"):
            try:
                d=read(p)
                if d["state"]!="closed":
                    continue
                stamp=datetime.fromisoformat(d["closed"])
                require(stamp.tzinfo is not None and d["events"][-1][1]=="close" and
                        d["events"][-1][0]==d["closed"] and
                        all(j["state"] in ("done","failed","cancelled") for j in d["jobs"].values()),
                        "bad close")
                if stamp>=cutoff:
                    continue
                if apply:
                    p.unlink()
                eligible.append(p.name)
            except (OSError,KeyError,ValueError,TypeError,IndexError):
                skipped.append(p.name)
    return dict(action="deleted" if apply else "preview",files=eligible,skipped=skipped)

def brief(source):
    a=json.loads(Path(source).read_text(encoding="utf-8-sig"))
    d=edit(ROOT,"show",a["task"])
    j=d["jobs"][a["part"]]
    require(j["state"]=="running" and d["state"]=="active","not assigned")
    r=ROLE["roles"][j["role"]]
    require(j["role"]!="Manager","Manager is the current bot")
    ff=files(r["agent"],a["skill"])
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
    a.update(first=str(ff[0]),paths="\n".join(map(str,ff[1:])),goal=d["goal"],
             reply=(BASE/"reply.md").read_text(encoding="utf-8-sig").strip())
    template=(BASE/"dispatch.md").read_text(encoding="utf-8-sig")
    def fill(match):
        value=a[match.group(1)]
        require(isinstance(value,str) and value.strip() and "{{" not in value,"missing or unfinished "+match.group(1))
        return value
    print(re.sub(r"\{\{([a-z_]+)\}\}",fill,template).rstrip())

def smoke():
    with tempfile.TemporaryDirectory(prefix="at1-demo-") as tmp:
        f=Path(tmp)
        edit(f,"open","demo","sample")
        edit(f,"claim","demo","a","Worker","one","orders")
        try:
            edit(f,"claim","demo","b","Worker","two","orders")
        except ValueError as e:
            require("duplicate" in str(e),"unexpected conflict")
        else:
            raise ValueError("duplicate not blocked")
        edit(f,"mark","demo","a","done","v1 evidence e1")
        edit(f,"close","demo","sample accepted")
        p=f/"at-demo.json"
        edit(f,"open","active","kept")
        edit(f,"open","paused","kept")
        edit(f,"claim","paused","pending","Worker","one","orders")
        edit(f,"mark","paused","pending","paused","waiting")
        edit(f,"open","recent","kept")
        edit(f,"close","recent","accepted")
        d=read(p)
        d["closed"]=(datetime.now(UTC)-timedelta(days=31)).isoformat()
        d["events"][-1][0]=d["closed"]
        save(p,d)
        (f/"at-foreign.json").write_text("{}",encoding="utf-8")
        require(clean(f)["files"]==[p.name] and p.exists(),"preview failed")
        require(clean(f,True)["files"]==[p.name] and not p.exists() and
                all((f/n).exists() for n in ("at-active.json","at-paused.json","at-recent.json","at-foreign.json")),
                "prune boundary failed")
        emit(dict(test="PASS",duplicate="blocked",removed="only closed 31d",
                  kept=["active","paused","recent","foreign"]))

def main(cmd,*args):
    if cmd=="doctor":
        return doctor()
    if cmd=="smoke":
        smoke()
    elif cmd=="brief":
        brief(*args)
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
    except (OSError,KeyError,ValueError,TypeError,IndexError) as e:
        sys.exit("AT-1 stopped: "+str(e))
```

