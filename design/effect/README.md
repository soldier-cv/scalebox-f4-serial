# 串口版 · 盒子开孔效果图（本仓库交付物）

> 单文件、离线可开的交互效果图：`ScaleBox-F4串口版-盒子开孔效果图.html`（约 5.1 MB，Three.js + GLB 全部内联）。
> 展示**一块 PCB / 一个 M12 开孔 / 三套互斥贴装**：A 模拟传感器（M12-5）、B RS232（M12-4）、C RS485（M12-4）。
> 方案依据：`docs/00-方案总纲.md`、`docs/01-外壳与机械基线.md`。

## 页面能做什么

- **A / B / C 一键切换**：同一 M12 孔换成 5P 或 4P 座子、不同颜色护套线；线束按 `docs/00-方案总纲.md` §2.1 接到板上**共用 5P 端子 J2**（A 用 1–5；B/C 用 2–5，J2.1 的 3V3_A 留空）。
- **5 孔高亮圈** + 孔位说明表随视角显示：H1 M12 Ø12.2 @+X Y100 Z22、H2 Type-C Ø16.2 @+X Y64 Z22、H3/H4 Ø8 @−X Y52/Y98 Z22、H5 透气阀 Ø12.2 @+Y X45.5 Z25。
- 视角：等轴测 / 灯面 −X / 接线面 +X / 俯视 / 布线近景；拖拽旋转、滚轮缩放、右键平移。
- 开关：孔位标注、上盖、外壳显示、自动旋转、复位。
- 右下角随模式显示面板座针数、现场线定义、贴装与 DNP 清单。

## 几何基线（与机械文档逐项一致）

- 板框 82×84 R3、4×Ø3.2 @ 67.5×76、天线 Multi 层禁空、L2 完整 GND；盒体 91.117×151.397×55.2、两端安装耳 2×Ø5.68。
- **外壳开孔只有 5 个**，H1 一个 M12 孔覆盖三版本，不额外开 RS232/RS485 孔。
- 器件坐标取 **live PCB 实测中心**（CLI `pcb list --include-pads` 的 center，mil÷39.3701→mm），不再是示意位置；例如 U5=(27.94,17.78)、J2=(71.63,55.88)、U10=(62.23,69.85)、U11=(73.66,67.31)。
- 板上无电池对象；面板红绿双色 / 琥珀灯经 J4 接线；无对外供电。

## 文件与重建

| 文件 | 作用 |
|:--|:--|
| `layout.json` | 唯一参数源：盒体 / 板 / 5 孔 / 端子 / 器件坐标 / 三模式 / 线束映射 |
| `scripts/build_scene.py` | Blender：导入实测 `design/render/{shell_A,lid,board}.stl` + 参数化座子/灯/线束，导出 `scene.glb`，渲染三张预览 |
| `vendor/*.js` | 第三方 Three.js r160 + GLTFLoader + OrbitControls + BufferGeometryUtils（随仓库自带，不依赖 sibling 仓库） |
| `scripts/build_html.py` | 把 JS 库 + GLB(base64) + `src/app.js` + `src/shell.html` 拼成单文件 HTML |
| `renders/glb-{sensor,rs232,rs485}.png` | A / B / C 三模式预览（历史文件名，对应 A / B / C） |

重建命令：

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background `
  --python design/effect/scripts/build_scene.py
python design/effect/scripts/build_html.py
```

> 模式专属对象在 GLB 里统一以 `M_A_` / `M_B_` / `M_C_` 开头，页面按前缀切换可见性；
> 公共壳体 / PCB / Type-C / LED / 透气阀 / J2 / J3 三模式共用。

## 验证记录（2026-12-01）

- Blender 5.3 导出 `scene.glb`（2.71 MB）+ 3 张 1400×1000 预览，进程退出码 0。
- 单文件 HTML 经本地 HTTP 载入：标题正确、控制台仅 favicon 404（无 JS 错误）；
  点击 B/C 后 `modeTitle`、`modeBody`、H1 孔位说明与 3D 线束颜色均随模式更新。

依据：`docs/00-方案总纲.md`。参数源：`layout.json`。采购料号见 `design/manufacture/下单文件/采购清单.md`。
