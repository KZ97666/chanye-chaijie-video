# 半只肥猫 · 16:9 Three.js 真 3D 视觉引擎速查表（`window.VFX3D` v3.0）

> 所有底层库（`three.min.js`、`core.js`、`core3d.js`、`engine.js`）由 `scaffold_video.py --profile feimao-3d` 自动拷贝。模型只写分幕编排 `assets/act01.js..actNN.js`（单文件 **≤220 行**）；遇到复杂专题（如光刻镜头、芯片测试机等）可在 `assets/engine.js` 中基于 `window.VFX3D` 装配多场景专属 3D 舞台。

## 一、公共 3D 底座 `window.VFX3D` (`assets/core3d.js` v3.0)
- `const stage = VFX3D.createStage(glCanvas, hudCanvas, { theme, bg, fov, floorY, exposure, fogDensity, dust })`
  - **双影棚模式**：`theme: "dark"`（默认，暗黑电影级影棚 + 确定性悬浮微粒 `dustPoints` + 5 面柔光灯箱环境贴图）与 `theme: "light"`（C4D 瓷白明调日光影棚 + 工业橙点缀，适配 `factory-3d-pro`）。
  - 内置 `ACESFilmicToneMapping`、`PCFSoftShadowMap`（2048px 软阴影）、径向渐隐无地平线反射地面（`floorTex` / `floorLightTex`）、三点电影布光（`stage.lights.{keyLight, rimLight, accentLight, hemi}`）。
- **CNC 精密几何 & 着色器工具**：
  - `VFX3D.applyBoxUV(geo, scale)`（三平面盒式 UV 投影，彻底消除 `ExtrudeGeometry` 侧面倒角纹理拉伸条纹）
  - `VFX3D.makeBeveledBox(w, h, d, r, bevel)` · `VFX3D.makeBeveledFrame(ow, od, iw, id, h, r, bevel)` · `VFX3D.makeLatheNozzle()`
  - `VFX3D.makeOpticalGlassMat({ tint, rimA, rimB, opacity })`（菲涅尔多层增透镀膜光学玻璃 GLSL 着色器，青紫掠射虹彩 + 棚顶高光）
  - `VFX3D.makeScaleRingTex(labels)`（可定制激光蚀刻精密刻度环纹理）
- **PBR 材质库 `stage.mat`**：
  - 暗黑金属/芯片：`titanium` / `chrome` / `slateMetal` / `darkChassis` / `copper` / `copperBright` / `gold` / `pcb` / `silicon` / `hbmDie` / `glass` / `arGlass` / `crimsonSteel`
  - 光学/实验室/地质：`breadboard`（M6 光学面包板孔阵）/ `scaleRing`（刻度环）/ `rock`（花岗岩地层剖面）
  - 明调 C4D 工厂：`cleanWhite` / `industrialOrange` / `industrialOrangeBright` / `passBlue` / `passEmerald` / `rejectRed` / `beltDark` / `skylightGlass`
  - 发光体：`emissiveCyan` / `emissiveEmerald` / `emissiveAmber` / `emissiveRed`
- **相机与投影**：`stage.setCamera([x,y,z], [tx,ty,tz], fov)` · `VFX3D.lerpVec3(a, b, t)` · `stage.project(worldVec3)` → `{ x, y, z, visible }`
- **电影后处理与 2D 精密工程 HUD 叠层（叠加在 WebGL 之上的独立 2D Canvas，零糊字）**：
  - `VFX3D.drawCinemaPostFX(ctx, W, H, { bloomPt, bloomAlpha, bloomColor, flare, bloomPt2, bloomAlpha2, noVignette })`（双点光学泛光 + 横向变形宽银幕眩光 + 暗角）
  - `VFX3D.drawCallout3D(ctx, ax, ay, lx, ly, title, val, accent, alpha, { light })`（锚点发光环 + 折线 + L 型角标玻璃标签，自动避让底部字幕区）
  - `VFX3D.drawTelemetryCard(ctx, x, y, w, h, label, valueStr, unit, accent, p, { curve, bar, light })`（实时曲线/进度条工程仪表卡）
  - `VFX3D.drawMinimalTag(ctx, x, y, title, sub, accent, p, { w, light })`（极简两行建筑标签，反 PPT 化、把 85% 画面让给 3D 主体）
  - `VFX3D.drawBrandChrome(ctx, W, H, { topic, alpha, light })`（右上角专属铜金几何猫徽标 + `半只肥猫`，绝不出现 `逻辑黑箱` / `胖虎的花房`）

## 二、3 套预置电影级 3D 引擎 `window.VFX.style`

| 编号 | 风格 ID | 影棚基调 | 专属 BGM | 核心装配 API 与可控状态 | 适配选题 |
|---|---|---|---|---|---|
| **M1** | **`hardware-3d-pro`** | 暗黑电影 PBR（v2.0） | `05-industrial-cinematic.mp3` | `buildHardwareRig(stage)` → `rig.update(t, { explode, heat, coolant, airFail, yaw })` · `rig.getAnchors()`（CNC 倒角硬件、BGA 焊球阵、车削快接头、GLSL 红外热波、气动风道、液冷微流） | 芯片、AI 服务器、测试机、光模块、液冷板、机器人关节 |
| **M2** | **`factory-3d-pro`** | 明调 C4D 工业橙（v2.0） | `06-perspectives.mp3` | `buildFactoryRig(stage)` → `rig.update(t, { conveyorSpeed, pillarProgress, scan, yaw })`（锯齿天窗瓷白洁净厂房 + 工业橙双机械臂 + 激光龙门 + 蓝绿/红废料分拣滑槽 + 3D 良率柱） | 晶圆厂、算力机房、固态电池产线、产能扩张 |
| **M3** | **`micro-physics-3d`** | 暗黑物理光学场 | `04-ambiment.mp3` | `buildPhysicsRig(stage)` → `rig.update(t, { thermalNoise, laser, yaw })`（108 原子 3D 晶格热振动 + 介质反射镜光路 + 光子脉冲 + 电磁共振环） | 半导体物理极限、光通信折射、材料热管理 |

## 三、2–4 分钟长片「多场景 3D 世界」防疲劳架构（v3.0 推荐）
制作 2 分钟以上深度科技长片时，避免全片死盯同一个 3D 物体旋转：
- 在 `assets/engine.js` 中为不同论述阶段构建 **3–5 个彼此隔离的 `THREE.Group` 3D 世界**（如核心部件解剖台 / 实验室干涉台 / 地下防震或产线剖面 / 园区产能实景），通过各幕 `visible` 精准切换，每 20–35 秒更换一次视觉空间；
- HUD 优先使用 `drawCallout3D` + `drawMinimalTag`（单屏 ≤2 枚），严禁堆叠大块文字卡片遮挡 3D 主体。

## 四、3D 防踩坑铁律
1. 凡 `THREE.InstancedMesh` 必设 `mesh.frustumCulled = false`，避免相机推近（Dive-in）时实例被错误裁切。
2. 凡 `ExtrudeGeometry` 必过 `VFX3D.applyBoxUV(geo)`（`makeBeveledBox / makeBeveledFrame` 已内置），杜绝侧面纹理拉伸条纹。
3. `ACESFilmicToneMapping` 下，发光体 `emissiveIntensity` 控制在 `1.1–1.8` 以保留饱和色相（超过 `3.0` 易过曝发白）。
4. 严禁 `requestAnimationFrame`、`Math.random()`、`Date.now()`；全部通过 `window.__ACTS_3D` 与 `hf-seek(t)` 确定性驱动。
