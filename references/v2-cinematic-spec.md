# 产业视频 2.0 电影级视觉与极简少字标准（可复用工程配方）

> **定案日期**：2026-12-06｜**适用范围**：`产业拆解视频`（长版）与 `产业快拆爆款视频`（60 秒短版）默认启用。

## 一、画面极简少字铁律（反 PPT 拥挤）

1. **绝不复述口播**：语音和底部 `46px` 字幕已经在讲的完整句子，画面不再写第二遍；屏幕只保留 **核心数字 + 3–6 字短名词标签 + 动态图形/结构剖面 + 唯一金句**。
2. **禁止底部冗长注释**：禁止出现 `注：...` 等超 12 字的解释小段；辅助口径交给口播消化。
3. **单行短标签 + 图标自表意**：
   - SVG 结构剖面右侧标注框保持 **1 行极短词**（如 `CDU 液冷` / `高压铜母排` / `电源冷板`），字号 `32–34px`；
   - 图标本身已表意时（如小太阳热源、芯片阵列）下方仅标核心数值（`2kW` / `5.5kW`）。

---

## 二、第 0 帧内置封面规范（含主体公司名）

- 挂载 `compositions/cover.html` 于 `0.00–0.55s`（或 `0.60s`），置于最顶层 `z-index: 40`，确保 MP4 第 0 帧即完整封面，同时另存 `cover.png`。
- **中间 `1080×1080` 核心安全区**（`y: 180–1260`，左右边距 `≥ 84px`）必含：
  - 顶部栏标（`34px`）
  - **醒目公司全称或常用简称**（`≥ 86–90px`，如 `— 中国长城 —`；严禁出现股票代码、K 线或交易暗示词）
  - 巨型主标题（`108–118px`，2 行 × 4 字）
  - 反差事实条（红/青撞色，`42px`）
  - 无字 3D 精密工业底图（`opacity: 0.80–0.85` + 中心通透暗角渐变）

---

## 三、6 大 2.0 视觉与声音工程配方（HyperFrames + GSAP 3）

### 1. 机械里程表滚轮数字（`digit-roll-odometer`）
- 每位数字放入独立 `overflow: hidden; height: 112px` 视窗，内置 `<span>0</span>..<span>9</span>` 纵向长条，用 `gsap.to(strip, { y: -digit * 112, duration: 0.95..1.5, ease: "expo.out" })` 错峰滚动落位。

### 2. 迪士尼 12 原则物理砸章（Stamp Slam + Squash & Shockwave）
- **预备与极速下砸**：`fromTo(stamp, { opacity: 0, scale: 1.55, y: -42, rotation: -14 }, { opacity: 1, scale: 1.0, y: 0, rotation: -4, duration: 0.16, ease: "power4.in" })`
- **底卡受力压缩回弹**：命中瞬间底卡 `scaleY: 0.92, scaleX: 1.03, y: +10 (0.07s)` → 回弹 `scaleY: 1.02, y: -2 (0.11s)` → 归位 `1.00 (0.14s)`。
- **冲击波环（注意 `immediateRender: false`）**：`fromTo(ring, { opacity: 0.9, scale: 0.82 }, { opacity: 0, scale: 1.55, duration: 0.42, ease: "power2.out", immediateRender: false })`。

### 3. 动态 SVG 硬件 / 机理剖面（`Trim Paths` + 模块滑入）
- 硬件模块逐槽滑入：`stagger` + `back.out(1.5)`；
- 铜母排/电路通电：`stroke-dasharray` / `stroke-dashoffset` 描边点亮；
- 液冷管路流体穿梭：底层深色管壁 + 顶层青色虚线连续推移 `strokeDashoffset: -320, ease: "none"`；
- 热源对比：青色光幕横扫后，对应热源卡片降透明度熄灭、负荷条实时减半并由红转青。

### 4. 异质材质破屏：2.5D 倾斜暖纸档案卡片
- 跳出深色科技风，采用暖米纸底 `#F5EFE2` + 深墨字 `#122026`（对比度 > 13:1）+ 顶部胶带装饰 + `perspective: 1200px` 倾斜翻入（`rotation: -1.8deg`）。
- **金色荧光笔实时划亮**：底层 `#F7CF5B` 矩形 `scaleX: 0 → 1` 同步 `marker.wav`。
- **SVG 手绘红圈**：手绘不规则椭圆路径 `stroke-dashoffset: 960 → 0` 同步 `stamp.wav`，圈定核心盲区或关键指标。

### 5. 极简铜金几何「半只肥猫」IP 客串
- 用轻量化矢量 SVG 线稿（戴圆框眼镜的几何猫头）在反转节点附带 `?!` 弹出，在片尾致意卡轻微点头（`rotation: -7 → +6 → 0`），既有人格记忆点又不抢正文焦点。

### 6. 电影级声音与真空留白（`scripts/audio_master.py`）
- **7 轨标配拟音**：`whoosh.wav`、`ding.wav`、`click.wav`、`boom.wav`（低频重击）、`stamp.wav`（重章敲击）、`marker.wav`（荧光笔摩擦纸面）、`type.wav`（机械账本打字）。
- **0.25s BGM 真空静音**：将 `index.html` 的 `<audio id="bgm">` 在核心反转与封顶金句前切段，留出 `0.22–0.28s` 真空停顿，随后以 `boom + stamp` 双轨叠加命中关键词。
- **终片母带规范**：`ffmpeg -c:v copy -af "loudnorm=I=-15:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -movflags +faststart`，实测须落在 `-14.5 ~ -16.5 LUFS`、真峰值 `≤ -1.0 dBTP`。
