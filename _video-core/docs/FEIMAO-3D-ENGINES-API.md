# 半只肥猫 · 16:9 黑棚电影动效引擎 API 速查表（`window.STUDIO` v9.0 + `window.CINEMA_FX`）

> **v9.0 唯一默认主力架构**：`black-studio-cinema.js`（`window.STUDIO` v9.0）+ `cinema-webgl.js`（`window.CINEMA_FX`），由 `scaffold_video.py --profile feimao-3d --style black-studio-cinema` 自动拷贝并接入锁定 4 秒硅晶圆金属片尾。
> **红线提醒**：旧版低面数代码 Three.js 积木引擎（`core3d.js` / `hardware-3d-pro.js` / `factory-3d-pro.js` / `micro-physics-3d.js` / `cinema-v7.js`）及备选大壹音色 `feimao-3d-h3` 已彻底清除防误触，`verify_ship.py` `[ANTI_LOWPOLY]` 仍保留底线拦截；详细负面 PPT 模板黑名单见 `_video-core/docs/ANTI-PPT-AND-QUALITY-SPEC.md`。

---

## 一、核心电影渲染底座 `window.CINEMA_FX`（`assets/cinema-webgl.js`）
- `CINEMA_FX.renderPhoto(img, t, { parallax, voiceEnergy, lightColor, bloom, grain })`
  - **Native 1920×1080 锐化输出**：内置 Unsharp Mask 消除 1344→1920 放大发虚；
  - **2.5D 深度视差与 Sobel 金属扫光**：自动按声纹能量 `voiceEnergy`（由 `audio_envelope.py` 生成）驱动高光呼吸与柔光灯箱扫光；
  - **外框 3% 无缝黑棚羽化（`edgeFade`）**：已内置 `smoothstep` 四边羽化，彻底消除偏置构图时的硬边拼缝；
  - **零抬黑 35mm 胶片颗粒**：仅作用于前景亮部，纯黑 `#000000` 影棚背景绝对纯净。

---

## 二、全动效无框电影图形库 `window.STUDIO`（`assets/black-studio-cinema.js` v9.0）

### 1. 时间、预加载与缓动
- `STUDIO.setTime(t)` · `STUDIO.preloadImages(manifestMap)` · `STUDIO.getVoiceEnergy(t)`
- `STUDIO.clamp(v, a, b)` · `STUDIO.lerp(a, b, t)` · `STUDIO.invLerp(a, b, v)`
- `STUDIO.easeOut(t)` · `STUDIO.easeInOut(t)` · `STUDIO.easeOutBack(t)` · `STUDIO.hash(n)`

### 2. 黑棚写实底图与暗幕可读性保护（防亮图压字）
- `STUDIO.clearBlack(g)` — 纯黑 `#000000` 清屏
- `STUDIO.drawPhoto(g, imgKey, { cx, cy, zoom, w, h, fit, alpha, clip, radius, panX, panY, parallax, lightColor, bloom, grain, vignette, blend, fx })`
  - `fit: "contain"` 适合独立硬件偏置/居中展示；默认 cover 铺满；`clip: { x, y, w, h }` 支持 **50/50 实景双图竖劈对决**；
- `STUDIO.drawTopBotScrim(g, topH, botH, alpha)` — **顶/底渐变暗幕**（在亮铜/晶圆大片上叠无框大字或底部节点前必铺！）
- `STUDIO.drawSideScrim(g, "left" | "right", alpha)` — **左右渐隐暗幕**（用于镜像偏置实景 `C2` 构图，确保文字锐利可读）
- `STUDIO.drawSpotlight(g, tx, ty, r, strength)` — 局部聚光灯压暗四周

### 3. 去框化电影动效原语（替代一切 PPT 边框盒！）
- `STUDIO.drawText(g, txt, x, y, { size, weight, color, align, base, mono, alpha, glow, blur, shadow })` — 自动隔离阴影，零重影
- `STUDIO.drawOdometer(g, str, x, y, prog, { size, color, align, glow, blur, alpha })`
  - **v9.0 升级**：内置 `prog <= 0.001` 隐藏防穿帮 + **CJK 全角字宽保护**（`¥5,500万`、`28遍` 绝不挤压串位）
- `STUDIO.drawGlowBar(g, x, y, w, h, col, alpha)` — **发光等离子体动态横条**（带高光顶边与末端亮斑，用于对比/位宽/占比可视化）
- `STUDIO.drawStamp(g, cx, cy, txt, col, bg, rot, prog, alpha)` — **迪士尼 `easeOutBack` 倾斜裁决印章**（用于反转/腰斩预警砸屏）
- `STUDIO.drawLetterbox(g, barH, alpha)` — **2.39:1 宽银幕电影上下黑边**（打破全程 16:9 单一画幅的节奏变奏利器）
- `STUDIO.drawDiagonalSplit(g, leftKey, rightKey, { cx, slant, lineColor, leftOpts, rightOpts, alpha })` — **12° 斜切动态劈屏对决**（打破永远 50/50 垂直竖劈的单一分屏）
- `STUDIO.drawBleedBackdropText(g, txt, cx, cy, { size, color, stroke, strokeWidth, align, alpha })` — **240–320px 超大出血景深背景字**（置于硬件后景形成真景深穿插排版）
- `STUDIO.drawFramelessCallout(g, { x, y, tx, ty, title, line1, line2, color, alpha, active, align })` — **无框引线锚点**（声纹脉动圆环 + 折线 + 零边框标注）
- `STUDIO.drawLoupe(g, imgKey, { x, y, r, mag, srcU, srcV, color, label, alpha })` — **光学放大镜巡检**（v9.0 已内置黑底描边标签背衬，零叠字）
- `STUDIO.drawParticleStream(g, x0, y0, x1, y1, t, { count, speed, spread, color, size, stretch, alpha })` — **实时数据流/激光粒子束**
- `STUDIO.drawPulsePath(g, pts, t, color, lw, speed, count)` — **流光脉冲路径**（用于 50/50 竖劈中缝光脉、电路连线、备用车道绕行）
- `STUDIO.drawShockwave(g, cx, cy, t, hitT, color, maxR)` + `STUDIO.shakeOffset(t, hitT, amp)` — 重磅数字落地微震 + 双环冲击波
- `STUDIO.drawEmbers(g, t, x0, y0, w, h, count, alpha)` · `STUDIO.drawScanGrid(g, t, alpha, color)` · `STUDIO.drawSweep(g, prog, angle, alpha)`
- `STUDIO.drawFlareCut(g, prog, color)` — **大章转折瞬时横向光学眩光切镜**（替代 0.28s 闪黑）

### 4. 限频材质破屏与永久品牌资产
- `STUDIO.drawWarmDossierCard(g, cx, cy, w, h, tilt, t, startT, badge, title, items, hlIdx, alpha)`
  - 2.5D 倾斜暖纸工程档案卡 + 实时黄色荧光笔划亮；**全片严格限用 1–2 次**，绝不滥用；
- `STUDIO.drawBrandMark(g, alpha)` — 右上角低存在感 `半只肥猫`（42% 不透明度）
- `STUDIO.drawStationBadge(g, num, name, alpha)` — 可选极简左上小标（不强制，留白更电影化）
- `STUDIO.renderLockedOutro(g, localT, imgKey)` — **永久锁定 4.0s 硅晶圆半电路胖猫金属片尾**（配合 `emblem_b_wafer_master.jpg` + `outro_sfx.wav`）

---

## 三、严禁事项（静态守门 `verify_ship.py` 自动拦截）
1. **严禁用 `fillRoundRect` 画圆角大框对比卡 / KPI 盒**：单幕 `act*.js` 若检测到大量 `fillRoundRect` 大框（`w >= 260 && h >= 120`）会触发 `[ANTI_PPT]` 警告/拦截。
2. **严禁引入低模 Three.js 积木**：在 `black-studio-cinema` 工程中出现 `THREE.BoxGeometry / CylinderGeometry / TorusGeometry` 直接触发 `[ANTI_LOWPOLY]` 拦截。
3. **严禁非确定性代码**：禁用 `Math.random()`、`Date.now()`、`requestAnimationFrame()`、GSAP `repeat:-1` 与外链 CDN。
4. **Canvas 阴影清零铁律**：任何自定义阴影绘制必须用 `g.save() / g.restore()` 隔离，或四项全清（`shadowBlur/OffsetX/OffsetY/Color`）。
