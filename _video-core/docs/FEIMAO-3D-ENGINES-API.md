# 半只肥猫 · 16:9 Three.js 真 3D 视觉引擎速查表（`window.VFX3D`）

> 所有底层库（`three.min.js`、`core.js`、`core3d.js`、`engine.js`）由 `scaffold_video.py --profile feimao-3d` 自动拷贝。模型只写分幕编排 `assets/act01.js..actNN.js`（单文件 **≤220 行**）。

## 一、公共 3D 底座 `window.VFX3D` (`assets/core3d.js`)
- `const stage = VFX3D.createStage(glCanvas, hudCanvas, { bg, fov, floorY, exposure })`
  - 内置 `ACESFilmicToneMapping`、`PCFSoftShadowMap`、程序化影棚柔光环境贴图（零外链）、三点电影布光（`stage.lights.{keyLight, rimLight, accentLight, hemi}`）、反射网格地面。
  - PBR 材质库 `stage.mat`：`titanium` / `slateMetal` / `darkChassis` / `copper` / `copperBright` / `gold` / `pcb` / `silicon` / `hbmDie` / `glass` / `cleanWhite` / `emissiveCyan` / `emissiveAmber` / `emissiveRed`。
- 相机控制：`stage.setCamera([x,y,z], [tx,ty,tz], fov)` · `VFX3D.lerpVec3(a, b, t)`
- 3D→2D 精准投影：`const pt = stage.project(worldVec3)` → `{ x, y, z, visible }`
- 2D 精密工程 HUD 叠层（叠加在 WebGL 之上的独立 2D Canvas，零糊字）：
  - `VFX3D.drawCallout3D(ctx, ax, ay, lx, ly, title, val, accent, alpha)`（锚点发光环 + 折线指示 + 暗玻璃标签）
  - `VFX3D.drawTelemetryCard(ctx, x, y, w, h, label, valueStr, unit, accent, p, { bar })`
  - `VFX3D.drawBrandChrome(ctx, W, H, { topic, alpha })`（右上角专属铜金几何猫徽标 + `半只肥猫`，绝不出现 `逻辑黑箱` / `胖虎的花房`）

## 二、首批 3 套真 3D 引擎 `window.VFX.style`

| 编号 | 风格 ID | 专属 BGM | 核心装配 API 与可控状态 | 适配选题 |
|---|---|---|---|---|
| **M1** | **`hardware-3d-pro`** | `05-industrial-cinematic.mp3` | `buildHardwareRig(stage)` → `rig.update(t, { explode, heat, coolant, airFail, yaw })` · `rig.getAnchors()`（`pcb/gpu/hbm/coldPlate/nozzle`） | 芯片、AI 服务器、光模块、液冷板、机器人关节 |
| **M2** | **`factory-3d-pro`** | `06-perspectives.mp3` | `buildFactoryRig(stage)` → `rig.update(t, { conveyorSpeed, pillarProgress, scan, yaw })`（洁净室传送带晶圆 + 双多轴机械臂 + 激光扫描门 + 3D 良率柱） | 晶圆厂、算力机房、固态电池产线、产能扩张 |
| **M3** | **`micro-physics-3d`** | `04-ambiment.mp3` | `buildPhysicsRig(stage)` → `rig.update(t, { thermalNoise, laser, yaw })`（108 原子 3D 晶格热振动 + 介质反射镜光路 + 光子脉冲 + 电磁共振环） | 半导体物理极限、光通信折射、材料热管理 |

## 三、3D 防踩坑铁律
1. 凡 `THREE.InstancedMesh` 必设 `mesh.frustumCulled = false`，避免相机推近（Dive-in）时实例被错误裁切。
2. `ACESFilmicToneMapping` 下，发光体 `emissiveIntensity` 控制在 `1.1–1.8` 以保留饱和色相（超过 `3.0` 易过曝发白）。
3. 严禁 `requestAnimationFrame`、`Math.random()`、`Date.now()`；全部通过 `window.__ACTS_3D` 与 `hf-seek(t)` 确定性驱动。
