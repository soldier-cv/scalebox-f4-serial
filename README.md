# ScaleBox-F4-Serial · 4 层串口与传感器采数盒

一块 4 层 PCB、一个 M12 外壳开孔，通过三套互斥贴装 BOM 分别支持 **模拟称重传感器（HX711）/ RS232 / RS485**，以 USB-C 5V 受电并通过 ESP32-S3 提供 USB CDC 与 BLE 数据输出。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
![PCB](https://img.shields.io/badge/PCB-4--Layer%2082%C3%9784mm-green)
![MCU](https://img.shields.io/badge/MCU-ESP32--S3-orange)
![EDA](https://img.shields.io/badge/EDA-EasyEDA%20Pro-blueviolet)

| A 版 · 模拟传感器（HX711 / M12-5） | B 版 · RS232（MAX3232 / M12-4） | C 版 · RS485（MAX13487E / M12-4） |
| :---: | :---: | :---: |
| ![A 版模拟传感器渲染图](design/effect/renders/glb-sensor.png) | ![B 版 RS232 渲染图](design/effect/renders/glb-rs232.png) | ![C 版 RS485 渲染图](design/effect/renders/glb-rs485.png) |

- **交互式 3D 开孔效果图**：克隆或下载后用浏览器直接打开 [`design/effect/ScaleBox-F4串口版-盒子开孔效果图.html`](design/effect/ScaleBox-F4串口版-盒子开孔效果图.html)（单文件离线可看，支持 A/B/C 三模式切换）。
- **直接打样下单**：前往 [`design/manufacture/下单文件/`](design/manufacture/下单文件/) 获取现成的 Gerber、贴片坐标与 A/B/C 三套 BOM。

---

## 核心特性

- **一板三用，按单贴装**：共用同一张 4 层 PCB Gerber 与同一个外壳 M12 开孔，只需更换 BOM 与面板尾部线束即可切换模拟传感器、RS232 或 RS485。
- **物理防呆接口**：A 版采用 M12-5 针面板座，B/C 版采用 M12-4 针面板座，统一通过板上 J2（5P）端子映射，避免现场误插。
- **ESP32-S3 主控与双通信输出**：沿用成熟主控方案（ESP32-S3-MINI-1-N4R2），支持 USB-C CDC 串口与 BLE 蓝牙输出，带 3 路面板状态指示灯。
- **工业级接口防护**：USB-C 端具备 TVS + eFuse 过压/过流保护；RS485 采用自动方向收发器 MAX13487E（自带 ±15 kV ESD）并外加 SM712 总线保护。
- **完整机械与制造交付物**：随仓提供外壳 2D/3D 原始几何、板框 DXF、壳盖 STL、3D 效果图及可直接投板的制造文件包。

---

## 是什么

ScaleBox-F4-Serial 是面向工业/商业称重与串口仪表采数场景的开源硬件设计，适用于需要将电子秤称重电桥、RS232 串口设备或 RS485 Modbus 设备接入上位机/蓝牙终端的场合。

**明确不做什么**：
- **不给外部现场设备供电**：板子仅通过 USB-C 5V 给自身供电，现场 M12 接口不含电源输出脚。
- **不支持多接口并发**：模拟传感器、RS232、RS485 为三套互斥贴装版本，同一块板卡只能按一种版本贴片使用。
- **不做电气隔离**：第一版优先控制面积与成本，RS485 / RS232 为非隔离方案。
- **与 F4 传感器版独立维护**：本板机械结构沿用已定稿的私有上游项目（`scalebox-f4` 模拟传感器版），但本仓库的原理图、PCB、BOM、Gerber 全部独立自包含，无需访问上游私有仓库即可完整打样。

---

## 快速开始：如何查看、选型与打样下单

### 1. 工具与查看方式

- **仅打样/贴片**：无需安装 EDA 软件，直接使用 [`design/manufacture/下单文件/`](design/manufacture/下单文件/) 中的导出文件即可下单。
- **查看 3D 装配与开孔效果**：下载仓库后，用任意现代浏览器打开 [`design/effect/ScaleBox-F4串口版-盒子开孔效果图.html`](design/effect/ScaleBox-F4串口版-盒子开孔效果图.html)。
- **修改原理图与 PCB**：本工程使用 **EasyEDA Pro（嘉立创 EDA 专业版）** 设计，工程与器件信息记录在 [`docs/00-方案总纲.md`](docs/00-方案总纲.md)。

### 2. 三套 BOM 选型对照

根据你要对接的现场设备，只选择其中 **一套** BOM 贴片：

| 版本 | 适用场景 | 面板座与针序 | 主要贴装器件 | 不贴（DNP）器件 |
| :--- | :--- | :--- | :--- | :--- |
| **A 版（模拟传感器）** | 称重电桥 mV 模拟信号 | **M12-5**：1=E+、2=E−、3=S+、4=S−、5=屏蔽 | HX711 + 模拟前端 RC + 3V3_A LDO（LP2985） | RS232、RS485 收发器及外围 |
| **B 版（RS232）** | 3 线 RS232 仪表/电子秤 | **M12-4**：1=TX、2=RX、3=GND、4=屏蔽 | MAX3232 + 电荷泵电容 + 去耦电容 | HX711、3V3_A LDO、模拟前端、RS485 |
| **C 版（RS485）** | RS485 / Modbus RTU 设备 | **M12-4**：1=A、2=B、3=GND、4=屏蔽 | MAX13487E（自动方向）+ SM712 TVS + 分压电阻 | HX711、3V3_A LDO、模拟前端、RS232 |

### 3. 下单文件说明（`design/manufacture/下单文件/`）

| 文件 | 用途 |
| :--- | :--- |
| [`ScaleBox-F4-Serial-Gerber.zip`](design/manufacture/下单文件/ScaleBox-F4-Serial-Gerber.zip) | 4 层 PCB 制造文件（含 4 铜层、双面丝印/阻焊、钢网、板框、钻孔与飞针测试信息），三版本共用 |
| [`ScaleBox-F4-Serial-坐标.csv`](design/manufacture/下单文件/ScaleBox-F4-Serial-坐标.csv) | SMT 贴片机位号与坐标文件，三版本共用 |
| [`ScaleBox-F4-Serial-BOM-A.csv`](design/manufacture/下单文件/ScaleBox-F4-Serial-BOM-A.csv) | **A 版（模拟传感器）** 物料清单，含 LCSC 编号与贴装/DNP 标记 |
| [`ScaleBox-F4-Serial-BOM-B.csv`](design/manufacture/下单文件/ScaleBox-F4-Serial-BOM-B.csv) | **B 版（RS232）** 物料清单，含 LCSC 编号与贴装/DNP 标记 |
| [`ScaleBox-F4-Serial-BOM-C.csv`](design/manufacture/下单文件/ScaleBox-F4-Serial-BOM-C.csv) | **C 版（RS485）** 物料清单，含 LCSC 编号与贴装/DNP 标记 |

### 4. 常见硬件缩写说明

- **DNP（Do Not Populate）**：该版本**不贴装**的器件。焊盘保留在 PCB 上但保持空焊，不影响目标版本的电气工作。
- **DRC（Design Rule Check）**：EDA 软件内对线距、线宽、孔距、铺铜间距等设计规则的电气/几何检查。
- **DFM（Design for Manufacturability）**：板厂工艺视角的可制造性检查（如丝印压焊盘、焊盘间距、过孔工艺余量等）。

---

## 部署（打样、贴片与外壳装配）

1. **PCB 打样参数**：4 层板，外形尺寸 `82.0 × 84.0 mm`（四角 R3），板厚 `1.6 mm`，单面贴装。
2. **SMT 贴片下单**（以嘉立创 / JLCPCB 为例）：
   - 上传 `ScaleBox-F4-Serial-Gerber.zip`；
   - 开启 SMT 贴片，上传 **对应版本的一份 BOM**（A / B / C 三选一）和 `ScaleBox-F4-Serial-坐标.csv`；
   - 在物料确认页核对所有标注为 `DNP` 的位号已取消贴装。
3. **外壳与线束装配**：
   - 配套外壳为 **F3-2**（几何文件见根目录 [`F3-2座产品图.stp`](F3-2座产品图.stp) 与 [`F3-2 产品图.dwg`](F3-2%20产品图.dwg)，开孔规范见 [`docs/01-外壳与机械基线.md`](docs/01-外壳与机械基线.md)）；
   - 外壳仅开一个 M12 现场孔，不同版本按下方 J2 端子定义压接对应的尾部线束。

---

## 配置（电气接口与默认参数）

### 板上 J2（5P 现场端子）线束映射

| J2 脚 | 板上网络 | A 版（传感器线） | B 版（RS232 线束） | C 版（RS485 线束） |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `3V3_A` | E+ 激励 | 空 | 空 |
| 2 | `GND` | E− | GND | GND |
| 3 | `S_POS` | S+ | TX | A |
| 4 | `S_NEG` | S− | RX | B |
| 5 | `GND` | 屏蔽 | 屏蔽 | 屏蔽 |

### 关键硬件参数

| 项目 | 规格 / 默认设置 | 说明 |
| :--- | :--- | :--- |
| 供电输入 | USB-C 5V | 经 TVS + SGM2521 eFuse 生成 `5V_SYS`，降压至 `3V3`；仅 A 版贴装 `3V3_A` 模拟 LDO |
| RS232（UART1） | `IO4` (TX) / `IO5` (RX) | 3 线无握手（TX/RX/GND），MAX3232 3.3V 供电 |
| RS485（UART2） | `IO6` (TX) / `IO7` (RX) | 默认 Modbus RTU 主站（9600 8N1，固件可配至 115200）；MAX13487E 5V 供电，RO 经 2.2k/3.3k 分压入 `IO7` |
| RS485 终端/偏置电阻 | `R23`（120 Ω）、`R24` / `R25`（4.7 kΩ）默认不贴 | 短距离点对点无需贴装；长距离或多站总线按需补焊 |

---

## 已知限制

- **尚未完成实物验证（重要风险提示）**：
  - 当前状态：原理图（55 器件 / 46 网络）ERC 0 违规；4 层 PCB 新鲜 DRC **0 violation**；DFM **ERROR = 0 / WARN = 90**；功能脚已逐脚核对手册并重新导出 Gerber。
  - **DRC / DFM 通过不等于硬件可直接量产**。真实称重秤读帧、RS232/RS485 通信回环、电源纹波、IP65 喷淋测试与面板灯语均**尚未经过实物验证**。首次投板建议小批量打样测试，并在下单前仔细复核 [`docs/00-方案总纲.md`](docs/00-方案总纲.md) 第 9 节记录的 P2/P3 已知项（如部分 3V3 去耦电容距离、丝印朝向与压焊盘提示等）。
- **无外部板厂 DFM 报告**：制造目录下暂未附带第三方板厂 DFM 审核报告，下单时请以所选板厂在线 DFM 提示为准。
- **非隔离串口**：工业强干扰或长距离跨地电位场景下，请注意 RS485 共地与浪涌防护限制。

---

## 文档与开发

| 文档 / 文件 | 说明 |
| :--- | :--- |
| [`docs/00-方案总纲.md`](docs/00-方案总纲.md) | 完整硬件方案、引脚分配、审板结论（§9）与已知项记录 |
| [`docs/01-外壳与机械基线.md`](docs/01-外壳与机械基线.md) | 外壳外形、壁厚、净空、5 个面板孔与安装耳基线 |
| [`design/effect/README.md`](design/effect/README.md) | 3D 盒子开孔效果图构建说明与参数说明 |
| [`design/cad/ScaleBox-板框-82x84.dxf`](design/cad/ScaleBox-板框-82x84.dxf) | PCB 板框与安装孔 DXF 轮廓 |
| [`design/render/`](design/render/) | 板卡与外壳 STL 3D 模型及生成脚本 |
| [`AGENTS.md`](AGENTS.md) | 仓库协作规范与提交检查说明 |

---

## 许可与致谢

本项目采用 [MIT License](LICENSE) 开源。
