# 传感器版交互效果图（F4 基线，本仓库仅作参考）

> 本文件/模型由 F4 传感器版仓库原样继承，用来保留盒子与端子的几何关系。
> 本仓库是串口版（H1 现场口为 M12-5/M12-4，三套贴装版本），**效果图需按本仓库方案重建**，不能直接当交付物。
>
> 方案见 `docs/00-方案总纲.md`、`docs/01-外壳与机械基线.md`。单文件、离线可开，发客户用。
> 只展示传感器一种接法：H1 装 M12-5 + 5 芯线 → 板上专用 5P 端子（T_SENSOR，C3646874）。

## 几何基线

- 板框 82×84 R3、4×Ø3.2 @ 67.5×76、天线四层禁空、L2 完整 GND。
- 五孔（外壳未开孔，这是首次开孔依据）：H1 M12-5 @ +X Y100 Z22 Ø12.2；
  H2 防水 Type-C 6P @ +X Y64 Z22 Ø16.2；H3/H4 面板插焊 LED @ −X Y52/Y98 Z22 Ø8；
  H5 透气阀 @ +Y X45.5 Z25 Ø12.2。H1/H2 中心距 36 mm。
- 板上端子 T_SENSOR 5P @ (60,60)、T_USBC 6P @ (60,30)，同在 x=60 一列、竖排、螺丝朝上，
  线从 +X 同侧扇形进线；与面板接口内伸体留 ≥10 mm 操作空间。
- 板上无电池，效果图无电池对象；面板红绿双色 / 琥珀灯经 J4 接线。
- 灯：5mm 直插低亮雾面（红绿双色 3 脚 / 琥珀 2 脚）+ O 圈螺母灯座；
  亮度按总纲 §6：默认 15%（故障闪 20% / 空闲 30% / night 5%）。

## 模型怎么来的（Blender → GLB → Three.js）

1. `scripts/build_scene.py` 复用实测的 `design/render/shell_A.stl`、`lid.stl`、`board.stl`，
   参数化生成 M12-5 座、防水 Type-C、透气阀、面板 LED 灯座与螺丝端子、扇形线束。
2. 对象按功能命名，导出 `scene.glb`。
3. `scripts/build_html.py` 把 Three.js、GLTFLoader、OrbitControls 与 GLB（base64）拼成单文件 HTML。
   器件位置为**指示性**，不是最终 PCB 摆放。

重建命令：

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background `
  --python design/effect/scripts/build_scene.py
python design/effect/scripts/build_html.py
```

## 页面能做什么

- 视角：等轴测 / 灯面 −X / 接线面 +X / 俯视 / 布线近景；拖拽旋转、滚轮缩放、右键平移。
- 开关：孔位标注、上盖、外壳显示、自动旋转、复位。
- 右侧孔位表随视角移动，无模式切换。

依据：`docs/00-方案总纲.md`。参数源：`layout.json`。采购料号见 `design/manufacture/下单文件/采购清单.md`。
