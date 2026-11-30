# AGENTS.md · F4 串口版（4 层板）

> 60 kg 商业台秤采数盒的 **4 层 PCB · 串口版**：模拟传感器 / RS232 / RS485 三种贴装版本 + USB-C / BLE。
> 无电池，USB-C 5V 受电；面板灯经 J4 接线。
> 一块 PCB、一个 M12 现场开孔、三套 BOM：A 模拟传感器 / B RS232 / C RS485，互斥贴装。
> 所有 PCB 操作都通过本地 `easyeda` CLI + `easyeda-agent` 技能完成。

---

## 0. 先干什么

按顺序读，不要跳：

1. 本文件（环境 + 调用方式 + 禁令）
2. **`docs/00-方案总纲.md`** —— 唯一方案（终版）：机械 + 功能 + 器件 + 叠层布局 + 灯语 + 验收 + 工具链要点
2b. **`docs/01-外壳与机械基线.md`** —— 盒子属性（外形/壁厚/净空/5 孔/安装耳/防护）+ 原始几何与派生文件
3. **审核 / 复核任务**：先读 §7 的审核清单，再动手；不要拿 DRC 绿灯当审核结论

---

## 1. 铁律

1. **全新画板。** 新建工程、新建原理图、新建空白 PCB，从 0 器件 / 0 走线 / 0 铺铜 / 0 禁布区开始。
   不要用"改层数"的办法得到 4 层板（残留过孔/铺铜会误导判断）。
2. **需求是唯一依据。** 电路按 `docs/00-方案总纲.md` 重新设计；
   要改需求先改文档并说明理由，不要在图纸里静默偏离。
3. **没有确认不动工。** 需求已定稿（`docs/00-方案总纲.md`）；
   摆放 / 布线 / 出 Gerber 前确认方案无变更，改需求先改文档。
4. **机械是硬的，板是软的。** 板框 82×84、4 × Ø3.2 @ 67.5×76 由外壳实测决定，不许"优化"。
5. **"布通"不等于"能用"。** 这是 24 位 mV 级前端，关键 6 组网络的实际走法见总纲 §5；
   当前未做等长、未锁定走线，靠实际距离与实测验收，不靠"已锁定"的口头声明。
6. **每次改铜之后**：`pcb pour-rebuild` → `pcb save`（要有 `saved: true`）→ `doc reload` → 再 `pcb drc`。
7. **过程输出不入库。** 每次判定性操作的 CLI 输出写到本地临时目录；不建证据目录、
   不提交过程文件，仓库只留与当前设计一致的文档。

---

## 2. 目录

```
F4/
  AGENTS.md                     本文件
  README.md                     一页纸索引
  docs/
    00-方案总纲.md              ★ 唯一方案（终版）：机械 + 功能 + 器件 + 叠层 + 灯语 + 验收 + 工具链
  design/
    cad/                        板框 DXF（82×84 R3 + 4×Ø3.2 + Ø6 禁布环）
    render/                     壳/盖/板 STL + 开孔 CAD 源（01-build-shells.py）
    effect/                     当前效果图（layout.json + Blender + 单文件 HTML）
    manufacture/下单文件/        Gerber ZIP + 贴片坐标 + 各版本 BOM + 采购清单（同目录，便于上传）
  F3-2座产品图.stp              外壳原始 3D（几何权威）
  F3-2 产品图.dwg              外壳 2D 图（AC1015，本机无可解析器）
```

---

## 3. 环境：怎么连上 EasyEDA

### 3.1 用本地 CLI，不要用 MCP 的 lceda

MCP 的 `tools.lceda.*` 连的是局域网桥 `http://100.64.0.88:49374/mcp`，
**EasyEDA 里的 connector 没连到那台服务器时它永远是 `No EDA window connected`**。
本地 CLI 走 `127.0.0.1:60832-60841`，这才是能用的那条路。

```powershell
$bin = "$env:USERPROFILE\.local\bin\easyeda.exe"
& $bin health                     # 看到 "就绪：可以开始操作 EasyEDA" 才算通
& $bin daemon start               # daemon 不在时（health 会提示）
```

`health` 里这几行要全绿：

| 检查 | 期望 |
|:--|:--|
| daemon | ok，v1.x 运行在 60832 |
| connector | 1 个窗口已连接 |
| easyeda | EasyEDA Pro 4.1.x |
| project | **ok**（⚠️ warn 表示窗口里没打开工程，先开工程） |

### 3.2 命令行输出的编码坑

Windows 控制台是 GBK，CLI 输出 UTF-8 中文会在终端里变乱码（**只是显示问题**）。
要把 JSON 落盘给脚本读时，**用 cmd 重定向**，不要用 PowerShell 管道：

```powershell
cmd /c "`"$bin`" pcb drc --project <uuid> > C:\Users\13262\AppData\Local\Temp\drc-01.json 2>nul"
node -e "const j=JSON.parse(require('fs').readFileSync('C:/Users/13262/AppData/Local/Temp/drc-01.json','utf8'));console.log(j.result?.summary)"
```

### 3.3 每个工程都要记的三个标识

`health` 里的 `projectUuid`、`doc ls` 里的原理图页 uuid 和 PCB uuid，
写进 `docs/00-方案总纲.md`。**脚本里一律用 uuid，不写中文工程名**。

---

## 4. 怎么调用 `easyeda-agent` 技能

**技能 ID：`easyeda-agent`**（本地安装，基准目录
`C:\Users\13262\.config\opencode\skills\easyeda-agent`）。
在 OpenCode 里用 `skill` 工具按 ID 加载：

```
skill({ id: "easyeda-agent" })
```

同一个 id 在一个会话里只需加载一次。加载后按技能里的**工作循环**执行：

| 步骤 | 本项目的做法 |
|:--|:--|
| 1. 明确约束 | `docs/00-方案总纲.md` 给全（机械数见其 §1） |
| 2. `easyeda health` | 确认已打开的窗口/工程/文档，见 §3.1 |
| 3. 保留原始快照 | `pcb dump --include-copper`、`pcb list --include-bbox --include-pads` 输出到临时目录，不入库 |
| 4. 从零建 | `project create` → `sch page-new` / 画原理图 → `pcb new-board` |
| 5. `--help` 核对接口 | 命令参数以当前 `--help` 为准，技能里的示例当参考不当合同 |
| 6. 回读对账 | 身份、逐脚连接、实际几何都要读回来比 |
| 7. 显式保存 | `pcb save` / `sch save` 必须返回布尔 `saved: true`；`ok: true` 不算数 |
| 8. 交付结论 | 当前设计与验证结论写进总纲 §9；过程输出留临时目录，不入库 |

### 4.1 按任务读技能的 references

只读当前任务需要的，别一次全读：

| 任务 | 读 |
|:--|:--|
| 原理图数据、放置、连接 | `references/schematic.md`、`schematic-placement.md`、`schematic-wiring.md` |
| PCB 布局、机械、板框 | `references/pcb.md`、`references/pcb-layout.md` |
| 布线、铺铜、禁布区 | `references/pcb-routing.md` |
| 规则、网络类 | `references/pcb-config.md` |
| 新建/导入/导出工程 | `references/project-import.md` |
| 连接或保存异常 | `references/environment-setup.md`、`references/actions.md` |

### 4.2 另一个技能 `easyeda-api` 什么时候用

它是 EasyEDA Pro 原生 `eda.*` API 的字典 + WebSocket 桥，**只在**这两种情况用：

- `easyeda` 子命令确实缺一个能力，要先在原生 API 里确认签名；
- 需要看枚举 / 类结构（120+ 类、62 枚举）。

**不要**用 `easyeda-api` 的桥去绕过 CLI 做画布编辑 —— 技能里明确禁止
`debug.exec_js` 和 GUI 自动化。

---

## 5. 标准调用序列（空工程 → 空板 → 板框）

真开工时按这个顺序，**每一步回读校验之后再走下一步**：

```powershell
$bin = "$env:USERPROFILE\.local\bin\easyeda.exe"

# 0. 读环境
& $bin health

# 1. 建一个全新的空工程
& $bin project create --name "ScaleBox-F4-Serial" --open
& $bin project find --name "ScaleBox-F4-Serial"
& $bin doc ls --project <uuid>

# 2. 新建原理图页 + 空白 PCB，改成 4 层
& $bin sch pages --project <uuid>
& $bin pcb new-board --project <uuid>
& $bin pcb stackup set --layers 4 --project <uuid>
& $bin doc ls --project <uuid>

# 3. 确认这是空板：0 器件 / 0 走线 / 0 过孔 / 0 铺铜 / 0 禁布区，4 层
& $bin pcb layers --project <uuid>     # copperLayerCount: 4（内层 SIGNAL，L2 整片铺 GND）
& $bin pcb list --project <uuid>
& $bin pcb track-list --project <uuid>
& $bin pcb pour-list --project <uuid>
& $bin pcb region list --project <uuid>

# 4. 板框（数值见 docs/00-方案总纲.md §1.4；单位 mil，y 向上）
& $bin pcb outline-round --rect 0,0,3228.3,3307.1 --radius 118.1 --project <uuid>
& $bin pcb outline-get --project <uuid>            # 回读：3228.3 × 3307.1

# 5. 4 个 Ø3.2 安装孔 + 安装孔禁布区
#    孔心（板坐标 mil，与 docs/00-方案总纲.md §1.4 一致）：
#    (285.4,157.5) (2942.9,157.5) (285.4,3149.6) (2942.9,3149.6)
& $bin pcb slot --points ... --project <uuid>
& $bin pcb region create --rect ... --rule no-pours --rule no-fills --rule no-wires --project <uuid>
& $bin pcb region list --project <uuid>

# 6. 保存 + 重载 + 回读
& $bin pcb save --project <uuid>
& $bin doc reload <pcb uuid> --project <uuid>
& $bin pcb outline-get --project <uuid>
```

> 具体的 `slot` / `region` 参数在开工时用 `--help` 现查，不要照抄省略号。

---

## 6. 禁令（踩过，别再试）

| 不要 | 原因 |
|:--|:--|
| 用 MCP `tools.lceda.*` | 走局域网桥，connector 没连上就永远失败 |
| 脚本里写中文工程名 | 编码乱码，时灵时不灵；一律用 uuid |
| 用"改层数"得到 4 层板 | 残留的过孔/走线/铺铜/禁布区会一直误导判断 |
| 从任何既有工程搬 PCB 内容 | Gerber、坐标、布线、层叠、摆放都不可复用 |
| 选 0.5 mm 间距的 WSON | 4 层也撞 24/12 mil 过孔规则，DRC 收不干净 |
| `pcb import-changes --sync-attrs` | 会引出永久的 `Netlist Error` 误报 |
| 把 `pcb drc` 的 `pos` 当焊盘坐标 | 它不是，要从 `errData.obj1Suffix` 反查 |
| 改完铜不 `pour-rebuild` | DRC 会暴涨几十条假错 |
| `rip-up` 后不重跑铺铜/缝合 | 连 GND 缝合过孔一起删了 |
| 拿自动布线结果直接投板 | 自动布线只管连通 |
| 信中间缓存文件 | 网表比对一律用活体 |
| 用 GUI / `debug.exec_js` 绕过 CLI | 技能明确禁止 |

---

## 7. 审核清单（举一反三）

**DRC / ERC / DFM 全绿只证明“内部自洽”，不证明“能用”。**
它们检查间距、线宽、短路、开路、网络声明一致性；不读器件手册，不知道
“ENUV 必须接输入”“USB_D+ 固定在 IO20”“-N4R2 的 IO26 被 PSRAM 占用”。
原理图与 PCB 是同一份网表同步出来的，网表比对只会确认两者一样错。
总纲如果写错，按总纲核对反而把错误当标准答案——**冲突时以手册为准**。

审核一律先只读回读活体，再下结论；写操作另按 §8“停下来问人”取得授权。

| 必查项 | 做法 | 反例（本板踩过的） |
|:--|:--|:--|
| 功能脚逐脚对手册 | 按 `library.device.get` / LCSC 找到真实型号手册，核对 EN/UVLO/OVP、USB PHY、strapping、专用脚、型号变体脚位说明 | ENUV 接了 OUT；D+ 接 IO18；nFLT 接 IO26 |
| 库符号引脚名 | 引脚名若是纯数字（如 `1/1、2/2`），ERC 没有功能语义可比，一律按手册核验 pin→pad 映射并画图确认成对通道 | USBLC6-2SC6 的 pin5/pin6 接反，5V 直连 D− |
| 关键网络的**实际距离** | 从焊盘坐标量，不看“连上没有”：去耦/自举/反馈电容到芯片脚、SW 节点长度、差分对等长、S± 耦合 | C4 距 VIN 26.7mm、C6 距 VBST 20mm、USB 差 710mil |
| 铺铜 | 回读**填充数**和层用途，不只看“铺铜对象存在” | L3 定义了 3V3 铺铜但填充为 0；L4 无 GND |
| 过孔 / 焊盘 | `pcb check` 的 via-in-pad、single-layer-via、danglingEnds 逐条看，别只数 ERROR | 曾有 21 处 GND 孔落焊盘、2 个无意义过孔（已修至 10 处合规例外） |
| 丝印 | 字号 ≥32mil、线宽 ≥6mil，位号不出板、不倒置，脚名不压焊盘/孔 | U5 位号在板外且倒置、J3 脚名压焊盘 |
| 外部报告对齐 | Gerber DFM 报告必须和当前 Gerber、当前工艺参数一致；报告日期/工艺栏先看一眼 | 报告用旧 Gerber、工艺被设成“有铅喷锡”，与无铅 OSP 不符 |

每次审核输出：结论（能不能投板）+ 按严重度分级的发现 + 每条的实测证据（坐标/距离/手册出处）
并写明“未覆盖项”。**没有量测数据的判断不写进结论。**

---

## 8. 什么时候必须停下来问人

- 要改需求（增删功能、换接口、改针序）；
- 要动板框 / 孔位 / 安装方式；
- 精度指标要不要写进这一版的验收；
- DRC 剩的错要不要走白名单 —— 白名单必须逐条写"为什么不是缺陷"；
- 要不要下单（出 Gerber 可以，下单不行）。

---

## 9. 提交与版本

本目录是 git 仓库（origin: github.com:soldier-cv/scalebox-f4.git，分支 main）。
任务产出的提交当场推走，不要让只存在本机的提交过夜。
