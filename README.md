# F4 串口版 · 采数盒（4 层板）

> 在 F4 传感器版基础上做串口版：**一块 PCB、一个 M12 现场开孔、三套互斥贴装 BOM**。
> A 模拟称重传感器（HX711）/ B RS232 / C RS485，按订单选一种贴装，其余器件不贴（DNP）。
> USB-C 5V 受电 + BLE + 面板灯沿用 F4；RS232/RS485 不同时使用。

## 唯一依据

| 想干什么 | 读 |
|:--|:--|
| 方案与需求（机械 / 接口 / 贴装版本 / 验收 / 当前状态） | **`docs/00-方案总纲.md`** |
| 盒子属性（外形 / 壁厚 / 净空 / 5 个面板孔 / 安装耳 / 防护） | **`docs/01-外壳与机械基线.md`** |
| 外壳 3D / 2D 原始几何 | `F3-2座产品图.stp`、`F3-2 产品图.dwg` |
| 板框 DXF / 壳盖 STL / 效果图参数 | `design/cad`、`design/render`、`design/effect` |
| 下单文件（Gerber / 坐标 / 三套 BOM） | `design/manufacture/下单文件/` |
| 工作规范（环境 / 命令 / 禁令 / 审核清单） | `AGENTS.md` |

## 当前状态

| 项 | 状态 |
|:--|:--|
| 原理图 | 55 器件 / 46 网络；`sch drc` **0 violation**（passed） |
| PCB | 4 层、板框 82×84 R3、4×Ø3.2 + 安装孔禁布区、天线 Multi 层禁空；布线与 4 层 GND 铺铜完成 |
| DRC | **passed=true，0 violation**（挪孔后 `pour-rebuild → save → reload → DRC` 新鲜回读） |
| DFM | **ERROR=0 / WARN=90**（原 S_NEG 过孔间距 ERROR 已下移 39mil 消除，net-path 验证 PASS，Gerber 已重导），见总纲 §9.2 |
| 审板 | 功能脚逐脚对手册通过（总纲 §9.3）；已知项/未覆盖项见总纲 §9 |
| 制造文件 | Gerber ZIP + 贴片坐标 CSV + A/B/C 三套 BOM CSV 已导出 |
| 盒子开孔效果图 | **已重建**：单文件 HTML（A/B/C 三模式）+ 3 张预览，见 `design/effect/README.md`；浏览器验证通过 |
| 待实物验证 | 真实秤读帧、RS232/RS485 回环、电源纹波、IP65 喷淋、灯语 |

## 与 F4 的关系

- F4（`scalebox-f4`）是模拟传感器版，已定稿，独立维护。
- 本仓库是新板，结构/规范沿用 F4，但原理图、PCB、BOM、Gerber 全部独立。
- 外壳开孔按 F4 原方案只做一个 M12 孔；不同版本换的是面板座子的**尾部线束**，不是板子开孔。
