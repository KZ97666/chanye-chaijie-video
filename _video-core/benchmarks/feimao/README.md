# 半只肥猫 · 黄金视觉白名单标杆库（永久锁定）

主标杆为[英伟达与昇腾六期](../../docs/FEIMAO-SIX.md)，用本地母版取帧。下列四张只补充材料与照明细节。禁止用对照图替换本期素材。

## 四张黄金标杆图

| 文件 | 对应路线 | 适用场景 | 不可退让的视觉特征 |
|---|---|---|---|
| benchmark_01_ascend_macro.jpg | 分件参考 | 冷板分层与接触面 | 看孔位、层厚、加工方向及反射差别，拆装必须分件运动。 |
| benchmark_02_ascend_cover.png | 封面 | 系列辨识度参考 | 保留识别特征与中心裁切。封面主体、构图随本期变化，主文案最多两行共 16 字。 |
| `benchmark_03_haiguang_cycles_3d.jpg` | **路线 B · Cycles Metal GPU 真 3D 机械拆解** | 必须做真空间抽拉/拆装/多部件联动的实体硬件（机柜、刀片、腔体、晶圆台） | 必须调用 `_video-core/scripts/feimao_cycles_3d.py`（`Cycles + Metal GPU + OIDN + ShaderNodeBevel + Crevice AO`）+ **90° 正交写实贴图（`assets/tex/*.jpg`）** + 高密实体零件（软管/快接头/电感电容/螺栓群）+ 纯 `#000000` 融黑地面，**零发光灯条、零 EEVEE 关光追** |
| `benchmark_04_haiguang_optical_macro.png` | **路线 A 实景 + 动态因果图形融合** | 高精密器件特写 + 量化对比/门槛/示波/数据流 | 暗黑实拍级光学微距 + 无框高对比动态数据条，零圆角 PPT 卡片、零灰底顶栏 |

## 路线 C · 抽象软件/架构概念（永久移出 Blender 3D）
- Agent 弹性沙盒、KV Cache 调度、内存总线、工作流编排等**没有真实工业实体外观的软件概念**，**严禁**在 Blender 里强行造“发光黑方块阵”，改用高精度动态拓扑、数据竞速仿真或摄影级实景隐喻。
