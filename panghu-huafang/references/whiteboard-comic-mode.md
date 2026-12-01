# 胖虎的花房 · 主力模式：真·逐笔手绘漫画白板规范（方案 A）

> **2026-12-01 用户定案（当前主力默认模式）**
> 本模式与二号公众号「漫画版」（`半只肥猫写作风格/references/13-漫画版与排版配图规范.md`）**100% 视觉同源**，做到短视频与公众号漫画图文一眼认出是同一个 IP，同时与主号「半只肥猫」保持彻底隔离。
> 原有「轻奢手账画报风（`references/visual-and-bookends.md`）」完整保留作为备选模式，用户说「用手账风/画报风」时随时切回。

---

## 一、核心视觉体系（与漫画版公众号完全统一）

| 视觉元素 | 锁定值 | 用途 |
|---|---|---|
| **画幅与帧率** | `3:4` 竖屏（`1080 × 1440`, `30fps`） | 微信视频号 / 小红书 / 公众号嵌入通发 |
| **白板纸底** | `#FFFDF7` + `radial-gradient(#E2DDD0 1.4px, transparent 1.4px)`（`26px` 点阵） | 真实手绘白板/手账笔记本呼吸感，零暗黑科技流 |
| **主墨线色** | `#1B252D`（`stroke-width: 5–6.5px`, `linecap: round`, `linejoin: round`） | 所有手绘模型轮廓、气泡框、下划线 |
| **主功能色（钴蓝）** | `#0058A3` / 深蓝 `#003D73` / 浅蓝底 `#EAF3FC` | 核心芯片/产品模块、正向结构、正常标注 |
| **高亮色（马克笔黄）** | `#FFE033` / 淡黄底 `#FFF9CC` | 标题荧光笔下划线、高速通道/重点数据卡、画笔金属环 |
| **警示/冲突色（珊瑚红）** | `#D93829` / 暗红字 `#B82216` / 浅红底 `#FFF0EE` | 业绩下滑、瓶颈缺口、核心风险提示 |
| **字体声明** | `@font-face { font-family: "PingFang SC"; src: local("PingFang SC"); }` | 满足 HyperFrames 字体静态校验，中文锐利无回退 |

---

## 二、真·逐笔锁死笔尖引擎（不可降级为位图遮罩）

**铁律**：严禁用整张 AI 位图加矩形擦除遮罩来“假装画画”。核心模型、结构图、箭头、方框、标题线必须使用**纯 SVG 矢量 `<path>`**，并把画笔笔尖**逐像素锁死在正在生长的线条末端**：

1. **同坐标系原则**：整张白板图形与画笔 `<g id="pen-group">` 必须置于同一个 `<svg id="board" viewBox="0 0 1080 1440">` 内，画笔笔尖精确落在 `(0, 0)`，笔身向右上旋转 `-42°`（`transform="rotate(-42)"`），确保笔身永远不遮挡刚刚画出的线条，并加柔和纸面投影 `feDropShadow`。
2. **`drawStroke(pathId, start, dur, { fillId })` 标准模式**：
   - 初始化 `strokeDasharray = len`、`strokeDashoffset = len`；
   - 用 GSAP `fromTo` 驱动代理对象 `{ p: 0 } → { p: 1 }`，在 `onUpdate()` 中同步更新：
     - `el.style.strokeDashoffset = len * (1 - proxy.p)`
     - `const pt = el.getPointAtLength(len * proxy.p); pen.setAttribute("transform", ...)`
   - **先描黑线，再刷底色**：若传了 `fillId`，在轮廓闭合前 `0.05s` 平滑淡入钴蓝/暖黄填色（`opacity: 0 → 1, duration: 0.28`）。
3. **`writeText(rectId, x0, x1, yBase, start, dur)` 笔尖跟随逐字书写**：
   - 使用 SVG `<clipPath><rect id="rectId" width="0" .../></clipPath>` 随 `p` 从左到右匀速揭开文字；
   - 同步让笔尖沿 `x = x0 + totalW * p`、`y = yBase + Math.sin(p * 26) * 8` 模拟真实书写起伏。
4. **镜头运镜**：在父容器 `#camera-rig` 上做温和平滑的白板推拉（如 `scale: 1.07 → 1.00`, `y: 40 → 0`），避免生硬整页切换。

---

## 三、避坑与防遮挡硬规则（实测沉淀）

- **禁止对 SVG 内部 `<rect>` 做 GSAP `scale` 动画**：容易触发 SVG 坐标偏移导致底色条与文字错位；填色块/胶囊底板统一只做 `opacity` 淡入或用 `clipPath` 揭开。
- **线条避让中心文字**：垂直通道线、辅助虚线必须左右避让中间标题文字（例如分布在左侧 `x=176–272` 与右侧 `x=808–904`），绝不压字。
- **字幕安全区**：无框大字字幕（`40px`, `font-weight: 900`, `#1B252D` + `#FFFDF7` 四向描边）固定放在底部 `bottom: 78px` 区域，上方白板主体控制在 `y = 68..1198` 内，互不重叠。
- **HyperFrames 合约必过项**：
  - `index.html` 必须加载 `<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>`；
  - 所有动画使用 `fromTo`（禁止 `from`），禁用 `Date.now()`、`Math.random()`、`repeat: -1`；
  - 交付前必须用 `ffmpeg` 抽取 3–4 张绘制中段及结尾关键帧用视觉检查确认「笔尖贴线、零压字、零错位」。

---

## 四、时长与分镜节奏规范

- **快拆版（30–60 秒）**：2–4 块白板，每块 12–18 秒，聚焦 1 个核心原理或反差。
- **深度讲解版（2–3 分钟）**：8–10 块独立白板分镜（`compositions/board1.html` ~ `board10.html`），每块 15–20 秒，每块画完自动平滑推拉切下一块白板，全流程约 7–12 分钟渲染交付。
- **配音、BGM 与收口不变**：沿用 `vo_panghu.py`（豆包 2.0 小何女声 `zh_female_xiaohe_uranus_bigtts`）、`03-inspired.mp3`（`data-volume="0.12"`）、`qc_panghu.py` 0 红放行，以及专属利落收口 `这里是胖虎的花房，下期见。`。
