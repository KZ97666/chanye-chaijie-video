# 半只肥猫 · 16:9 黑棚电影动效引擎 API 速查表（`window.STUDIO` v9.0 + `window.CINEMA_FX`）

> **v9.0 唯一默认主力架构**：**Google Flow 首尾帧真运动（Track 1 `<video>`，见 [FEIMAO-FLOW-I2V.md](FEIMAO-FLOW-I2V.md)）** + `black-studio-cinema.js`（`window.STUDIO` v9.0 透明 HUD 层）+ 锁定 4 秒硅晶圆金属片尾。
> 新片先执行[六期流程](FEIMAO-SIX.md)与[Google Flow 真运动流水线](FEIMAO-FLOW-I2V.md)。停用 Blender 和 D1。旧版照片视差、扫光、闪切与音量驱动高光不接入正文；视频时间窗内须 `g.clearRect(0, 0, S.W, S.H)` 透出底层真运动视频。

---

## 一、写实底材与动作分开验收

用 visual-plan.json 中的 plate 相对路径作键，脚手架预加载图片。STUDIO.drawPlate(g,key) 固定机位并关闭默认照片特效。另行实现可回拖的机制演算，或接入有授权的动态实拍。旧片 renderPhoto 只供溯源。


## 二、全动效无框电影图形库 `window.STUDIO`（`assets/black-studio-cinema.js` v9.0）

### 1. 时间、预加载与缓动
- `STUDIO.setTime(t)` · `STUDIO.preloadImages(manifestMap)` · `STUDIO.getVoiceEnergy(t)`
- `STUDIO.clamp(v, a, b)` · `STUDIO.lerp(a, b, t)` · `STUDIO.invLerp(a, b, v)`
- `STUDIO.easeOut(t)` · `STUDIO.easeInOut(t)` · `STUDIO.easeOutBack(t)` · `STUDIO.hash(n)`

### 2. 黑棚写实底图与暗幕可读性保护（防亮图压字）
- `STUDIO.clearBlack(g)` — 纯黑 `#000000` 清屏
- `STUDIO.drawTopBotScrim(g, topH, botH, alpha)` — **顶/底渐变暗幕**（在亮铜/晶圆大片上叠无框大字或底部节点前必铺！）
- `STUDIO.drawSideScrim(g, "left" | "right", alpha)` — **左右渐隐暗幕**（用于镜像偏置实景 `C2` 构图，确保文字锐利可读）
- `STUDIO.drawSpotlight(g, tx, ty, r, strength)` — 局部聚光灯压暗四周

### 3. 去框化电影动效原语（替代一切 PPT 边框盒！）
- `STUDIO.drawText(g, txt, x, y, { size, weight, color, align, base, mono, alpha, glow, blur, shadow })` — 自动隔离阴影，零重影
- `STUDIO.drawOdometer(g, str, x, y, prog, { size, color, align, glow, blur, alpha })`
  - **v9.0 升级**：内置 `prog <= 0.001` 隐藏防穿帮 + **CJK 全角字宽保护**（`¥5,500万`、`28遍` 绝不挤压串位）
- 字幕和数字按 360 宽实看。读数稳定后再切换，避免脉冲、扫光、震动和卡片套版。

### 4. 品牌与片尾
- `STUDIO.drawBrandMark(g, alpha)` — 右上角低存在感 `半只肥猫`（42% 不透明度）
- `STUDIO.drawStationBadge(g, num, name, alpha)` — 可选极简左上小标（不强制，留白更电影化）
- `STUDIO.renderLockedOutro(g, localT, imgKey)` — **永久锁定 4.0s 硅晶圆半电路胖猫金属片尾**（配合 `emblem_b_wafer_master.jpg` + `outro_sfx.wav`）

---

## 三、严禁事项（静态守门 `verify_ship.py` 自动拦截）
1. **严禁用 `fillRoundRect` 画圆角大框对比卡 / KPI 盒**：单幕 `act*.js` 若检测到大量 `fillRoundRect` 大框（`w >= 260 && h >= 120`）会触发 `[ANTI_PPT]` 警告/拦截。
2. **严禁引入低模 Three.js 积木**：在 `black-studio-cinema` 工程中出现 `THREE.BoxGeometry / CylinderGeometry / TorusGeometry` 直接触发 `[ANTI_LOWPOLY]` 拦截。
3. **严禁非确定性代码**：禁用 `Math.random()`、`Date.now()`、`requestAnimationFrame()`、GSAP `repeat:-1` 与外链 CDN。
4. **Canvas 阴影清零铁律**：任何自定义阴影绘制必须用 `g.save() / g.restore()` 隔离，或四项全清（`shadowBlur/OffsetX/OffsetY/Color`）。
