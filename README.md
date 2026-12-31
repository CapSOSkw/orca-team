# Agent Team · AT-1

[![View Interactive Architecture](./assets/view-architecture.svg)](https://capsoskw.github.io/orca-team/)

一套面向 **Orca Bot** 的轻量级多 Agent 协作协议与搭建向导。用户和 Manager 在开工前明确目标、约束与验收标准；PM 控制拆分粒度、验证范围和停止条件；执行中减少打断，交付时给出可核实的成果与证据。

> 想先看直观图解？打开 [交互式架构图解](https://capsoskw.github.io/orca-team/)（对应仓库根目录 [index.html](./index.html)）。
> 如果你是刚收到本仓库的 Orca Bot，直接跳到[快速开始与搭建向导](#快速开始)。

## 解决什么问题

多 Agent 协作常见四个问题：需求未说清就开干、重复派单或多人改同一文件、测试范围失控或只凭自报判通过、中断后无法续接。

AT-1 通过三层分离解决这些问题：

- **核心层（必需）**：以 Orca 为协调平台，定义六个角色、权限优先级、任务记录（`receipts/`）生命周期、精简派单模板和 A 至 H 可核实验收清单。
- **可选增强**：`pstack` 技能包（默认 `poteto-mode`）、本地辅助脚本 `team.py`（Python 3.9+，推荐 3.11+）、双 CLI 跨端调度、超过 30 天临时记录的 Orca Automation 定时清理。
- **示例配置**：`roles.json` 提供可修改的默认映射，安装时自动发现宿主、路径、能力与版本，保留用户已确认的选择，不绑定固定供应商或要求同时安装多套 CLI。

## 设计理念

1. **先定义完成，再开工**：开工前确认目标、排除项、边界、验收标准和停止条件；满足标准即停，不顺手扩张范围。
2. **明确决策边界**：只有 Manager 和 PM 可以自主派单；技术实现由 Worker 决定；拆分、验证与返工由 PM 决定；目标变更与高风险外部操作由用户授权。
3. **复用有效证据，拒绝自报通过**：Tester 针对具体集成版本验收；条件未变时复用已有证据，版本或边界变化时定向复验。
4. **独立上下文，先查后派**：子任务只收提炼后的精简派单，不转发父对话全文；派单前查 `receipts/`，派单时登记负责人和范围，中断后凭记录续接。
5. **诚实汇报边界**：区分已验证事实与未验证项；单 CLI 只承诺单端可用能力；通道或参数不兼容时立即报告，不静默换模型。

## 六个角色与职责

| 角色 | 担当方式 | 核心职责 | 权限边界 |
|---|---|---|---|
| **User（用户）** | 项目所有者 | 提目标、定取舍、确认验收与外部操作授权 | 最终裁定权；不需要配置模型 |
| **Manager（总管）** | 当前 Orca Bot | 统一对接用户、澄清需求、选择路线、汇总交付 | 可自主派单；小任务可直接处理或兼任 PM |
| **PM（项目负责人）** | 复杂任务委派 | 拆分可交付块、定接口与依赖、控测试/返工范围与停止条件 | 可自主派单；不降低用户验收标准 |
| **Worker（执行员）** | 按块分派 | 在边界内完成实现、只做派单要求的必要检查、交成果与证据 | 禁止自行转派或扩大检查范围 |
| **Tester（验收员）** | 独立验收 | 对指定集成版本逐项核对，复用仍适用证据，报告可复现差异 | 不改实现，不转派，不只凭 Worker 结论判通过 |
| **Operator（操作员）** | 授权后执行 | 准备测试构建；经用户授权后执行合并、上传、发布、删除 | 验收不等于正式操作授权；版本不符先停 |

**团队内部优先级**（受宿主安全与用户授权约束）：用户明确要求 > 团队通则 > 职位权限 > 本次派单 > 技能默认流程。引入技能不会扩大权限。

## 任务流

### 简单任务（单点改动或小范围交付）

简单问答直接回答，不套派单模板。小任务由 Manager 兼任 PM，在权限内直接完成或直派一名 Worker。

```mermaid
flowchart LR
    U["用户：确认目标与标准"] --> M["Manager（兼 PM）：限定范围并查记录"]
    M --> W["Worker：实现并做约定检查"]
    W --> M2["Manager：按标准核对并交付"]
    M2 --> U2["用户：确认收尾"]
```

### 复杂任务（并行开发、集成验收与授权操作）

并行写入块各自使用独立工作区；共用写入点先指定唯一负责人。验收通过后，正式合并或发布仍需用户确认目标、范围与版本。

```mermaid
flowchart TD
    U["用户：目标、约束与验收标准"] --> M["Manager：整理需求并转交项目 PM"]
    M --> PM["PM：拆块、定接口、查重并登记 receipts"]
    PM --> WA["Worker A（独立工作区）"]
    PM --> WB["Worker B（独立工作区）"]
    WA --> T["Tester：针对指定集成版本验收"]
    WB --> T
    T -->|"未通过：附差异与证据"| PM
    T -->|"通过：复用有效证据并汇总"| PM2["PM：汇总结论与遗留风险"]
    PM2 --> M2["Manager：向用户汇报成果与依据"]
    M2 -->|"需正式合并/发布且获用户授权"| OP["Operator：核对批准版本后执行并交回执"]
```

## 快速开始

根据目标 Bot 所在操作系统选择对应向导。两份向导均可**单独转交**给全新 Orca Bot，从零按步骤搭建，不依赖其他 Bot 的目录、身份、记忆或历史对话。

| 平台 | 搭建向导 | 当前状态 | 宿主环境说明 |
|---|---|---|---|
| **Windows** | [setup/windows.md](./setup/windows.md) | 已在参考机实测，新 Bot 仍需独立验收 | Windows PowerShell 5.1 / PowerShell 7（推荐）、Python 3.9+（推荐 3.11+）、Orca |
| **macOS** | [setup/macos.md](./setup/macos.md) | **待真机验证初稿（未在真实 Mac 上实测）** | 原生 `zsh` / `bash`、Python 3.9+（推荐 3.11+）、Orca；含 Mac 验证交接清单 |

### 可直接复制的 Bot 启动语

#### 1. 自动识别平台（把整个仓库交给新 Bot）

```text
请先阅读本仓库的 README.md，核实你当前运行的操作系统、Bot Home 和已安装的 CLI 工具。
Windows 环境按 setup/windows.md 从零搭建 Agent Team（AT-1）；macOS 环境按 setup/macos.md 执行，并注意该文档为待真机验证初稿，如实记录本机验证结果与差异。
仅在你自己的 Bot Home 下安装，不修改其他 Bot、其他项目或未经授权的全局设置。完成后在本 Bot 搭建事项中提交 A 至 H 验收记录。
```

#### 2. 指定 Windows Bot 搭建

```text
请完整阅读 setup/windows.md，严格按第 1 至 7 节在你自己的 Bot Home 中从零搭建 Agent Team（AT-1）。
先自动发现本机已安装的 Orca、Python、Codex / agy 与 pstack 路径，再按实际启用端配置 roles.json 并完成提取、检查、入口接入和一次只读样本验证。
不要修改用户全局 CLI 设置或创建定时清理（除非我已明确授权）。最后交付 A 至 H 验收记录，并区分实测、静态与未验证项。
```

#### 3. 指定 macOS Bot 搭建与真机验证

```text
请完整阅读 setup/macos.md（当前为待真机验证初稿），在你自己的 Bot Home 中按步骤验证并搭建 Agent Team（AT-1）。
重点核实本机 shell 与 Orca GUI 进程的 PATH/环境变量继承（包括 launchctl 与终端差异）、Python 与 CLI/pstack 自动发现、team.py 静态检查与只读派单样本。
不要修改未经授权的全局配置或系统目录。完成后提交 A 至 H 验收记录，并按文档第 8 节反馈 Mac 真机验证证据与待完善项。
```

## 支持范围与当前状态

| 能力项 | 支持情况 | 边界与说明 |
|---|---|---|
| 协调平台 | **Orca**（当前唯一协调层） | 通过 `orca-cli` 与 `orchestration` 内置指引工作 |
| 单 CLI 运行 | **支持**（仅 Codex 或仅 `agy`） | `team.py doctor` 只检查 `roles.json` 实际启用的端；单 CLI 不承诺跨 CLI 能力 |
| 双 CLI 跨端调度 | **支持**（Codex + `agy` + Orca） | 精确模型/强度与跨 CLI 通过 Orca 调度，以宿主运行回执为准 |
| `pstack` 技能集成 | **推荐（可选）** | 默认按目标端解析真实路径并读取 `poteto-mode`；缺失时可走受限无技能路径 |
| 80% 上下文压缩目标 | **静态检查 + 人工复核** | `agy` 用 `AGY_CLI_AUTO_COMPACT_OVERRIDE=80%`；Codex 用顶层 `model_post_turn_compact_threshold_percent = 80`（回合结束策略）。未做完整大窗口 80% 临界点压测，无内置自动告警 |
| 30 天临时记录清理 | **支持（需授权）** | 仅通过 Orca Automation 调用 `team.py gc`，严格清理本 Bot 已关闭超过 30 天的临时记录 |
| 平台实测状态 | Windows 参考机已实测；**macOS 未实测** | Windows 参考环境为 Orca 1.4.327、Codex 0.180.0、agy 1.6.6、pstack 0.15.51+capsoskw.2；macOS 尚待真机验证 |

**当前未实现或未验证的能力（不作承诺）**：崩溃恢复自动接管、完整模型窗口 80% 临界点实测、跨机器自动放置、`agy` 原生子 Agent 独立 `effort` 参数、Codex 原生跨模型子 Agent、以及未在真机跑通前的 macOS 端到端结论。

## 仓库结构

- [README.md](./README.md) — 项目概览、角色与流程、快速开始入口
- [index.html](./index.html) — GitHub Pages 交互式架构图解（[在线访问](https://capsoskw.github.io/orca-team/)）
- [setup/windows.md](./setup/windows.md) — Windows 独立搭建向导（含全部 AT-1 内嵌安装材料）
- [setup/macos.md](./setup/macos.md) — macOS 独立搭建向导（待真机验证初稿，含全部 AT-1 内嵌安装材料与 Mac 验证交接清单）
- [scripts/check_guides.py](./scripts/check_guides.py) — 低成本一致性检查脚本（核对双平台共享 AT-FILE 块、链接完整性与 `team.py` 语法及 `smoke`）
