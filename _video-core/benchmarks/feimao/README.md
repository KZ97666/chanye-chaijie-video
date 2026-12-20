# 半只肥猫 · 黄金视觉白名单标杆库（永久锁定）

> **开工第 1 步铁律**：每次启动半只肥猫（`feimao-3d` / `feimao-bef`）新项目，必须先 `read_file` 查看本目录标杆图，再用同一档次作为 Gate A 验收底线。任何低于本目录肉眼质感的塑料方块、素模、灰地板、发光线条拼装，一律不许进入视频渲染。

## 四张黄金标杆图

| 文件 | 对应路线 | 适用场景 | 不可退让的视觉特征 |
|---|---|---|---|
| `benchmark_01_ascend_macro.jpg` | **路线 A · 写实微距底材 + HyperFrames v9.0 动态机理** | 芯片封装、冷板微通道、浸润物镜、异形精密器件特写 | 使用 Antigravity **免费内置 `image-generator`** 生成纯 `#000000` 黑棚摄影级微距底图（真实微通道鳍片、沉孔螺栓、拉丝铜氧化色差），再用 `black-studio-cinema.js` + `cinema-webgl.js` 演动态粒子/光路/剖面引线，**严禁拿 Blender 素模硬仿** |
| `benchmark_02_ascend_cover.png` | **封面标杆 · HyperFrames v9.0 纯黑棚大字** | 所有半只肥猫 16:9 / 3:4 封面 | 纯 `#000000` 上半居中三行巨字（居中安全区）+ 下半写实微距硬件浮出 + 极简底栏，**严禁退回 Pillow 静态硬贴字或灰底横线** |
| `benchmark_03_haiguang_cycles_3d.jpg` | **路线 B · Cycles Metal GPU 真 3D 机械拆解** | 必须做真空间抽拉/拆装/多部件联动的实体硬件（机柜、刀片、腔体、晶圆台） | 必须调用 `_video-core/scripts/feimao_cycles_3d.py`（`Cycles + Metal GPU + OIDN + ShaderNodeBevel + Crevice AO`）+ **90° 正交写实贴图（`assets/tex/*.jpg`）** + 高密实体零件（软管/快接头/电感电容/螺栓群）+ 纯 `#000000` 融黑地面，**零发光灯条、零 EEVEE 关光追** |
| `benchmark_04_haiguang_optical_macro.png` | **路线 A 实景 + 动态因果图形融合** | 高精密器件特写 + 量化对比/门槛/示波/数据流 | 暗黑实拍级光学微距 + 无框高对比动态数据条，零圆角 PPT 卡片、零灰底顶栏 |

## 路线 C · 抽象软件/架构概念（永久移出 Blender 3D）
- Agent 弹性沙盒、KV Cache 调度、内存总线、工作流编排等**没有真实工业实体外观的软件概念**，**严禁**在 Blender 里强行造“发光黑方块阵”，改用高精度动态拓扑、数据竞速仿真或摄影级实景隐喻。
