# 短视频动效与包装专业术语速查表（导演与 GSAP 动效词典）

> 制作每期 `产业拆解视频` 时，分镜表与 GSAP 动画直接从本表点菜调用，避免笼统写“加点动效”。

---

## 一、运镜与空间转场（Camera & Spatial Motion）
- **无限画布 / 大画布运镜（Infinite Canvas / Spatial Camera）**：把多个模块排在同一张大画布上，靠虚拟摄像机移动串联内容，不清场硬切。
- **推镜 / 拉镜（Zoom In / Zoom Out / Dolly）**：镜头向主体推进放大，或向后拉远露出全局。
- **重点急推 / 跳推（Punch-in / Jump Zoom）**：讲到金句或强调点时，以主体为中心快速放大一档（如 `1.0x → 1.15x`），说完平滑拉回。
- **呼吸感 / 肯·伯恩斯效应（Camera Breathing / Ken Burns Effect）**：静态图或主卡片持续缓慢推拉缩放（`1.00 → 1.03`），消除画面僵死感。
- **横移 / 跟随平移（Pan / Truck / Camera Track）**：镜头水平或沿路径平移，顺着步骤节点一站站推进。
- **甩镜（Whip Pan / Swish Pan）**：带动态模糊的高速横移切换，节奏干脆、冲击力强。
- **视差滚动（Parallax Scrolling）**：前景、中景、背景按不同速度移动（背景慢于前景），拉出空间层次与纵深感。
- **全景导览与单点聚焦（Overview-to-Detail）**：先给全局鸟瞰再推近看细节，或特写走完流程后拉远收全景。
- **镜头微震 / 冲击抖动（Camera Shake / Impact Shake）**：重击、盖章、报错瞬间给画面加极短的高频震动，增强物理打击感。

## 二、人物与画面合成（Compositing & Layout）
- **A-roll / B-roll**：A-roll 指口播主体人像镜头；B-roll 指穿插或叠加的录屏、截图、实拍空镜、图解素材。
- **人像抠像 / 透明通道（Matting / Rotoscoping / Alpha Channel）**：去掉实拍背景只留人物，直接融入动效画布。
- **画中画 / 圆形小窗（Picture-in-Picture / PiP）**：把口播人像缩到角落圆窗或方窗，把主舞台让给图解、截图或录屏。
- **遮罩揭露 / 蒙版转场（Mask Reveal / Clip-Path Transition）**：用圆形、矩形或形状裁剪画面，通过遮罩扩张或收缩完成过渡。
- **人物身后大字 / 遮挡层次（Text Behind Subject / Depth Layering）**：大标题放在抠像人物图层后方，形成人在字前、头部微压字的立体纵深。
- **聚光聚焦与压暗（Spotlight / Dim & Focus）**：高亮当前主角，同时将其余元素降亮度、降透明度或去饱和（Desaturate）退居次要位置。
- **动态让位 / 弹性重排（Dynamic Reflow）**：新元素出场前，已有内容整体平滑位移腾出空间，避免拥挤和遮挡。
- **分屏构图（Split Screen）**：画面切分为左右或上下多格，用于前后对比、正反对照或人像与演示同屏。
- **安全区（Title Safe / Action Safe）**：避开平台右侧互动按钮、底部字幕和画面边缘的安全排版范围。

## 三、元素入场、停留与退场（Entrance, Idle & Exit）
- **上浮渐显（Fade Up / Slide & Fade In）**：元素从下方小幅上移同时淡入，最克制百搭的通用入场。
- **弹性弹出 / 过冲回弹（Pop-in / Overshoot & Bounce）**：从小尺寸放大并略微超过目标大小再弹回，适合标签、胶囊、图标。
- **模糊落定 / 对焦入场（Blur-in / Focus Pull）**：从放大加高模糊状态迅速清晰落定，适合巨型数字、核心观点。
- **3D 翻入 / 透视转正（3D Tilt-in / Perspective Swing）**：带透视景深地沿 X/Y 轴从侧面转正进入，立体感强。
- **3D 翻牌 / 翻面揭晓（3D Card Flip）**：卡片绕中轴旋转 180° 露出背面，适合反转、揭秘、旧观念到新结论的切换。
- **悬浮漂浮 / 待机微动（Floating / Idle Drift）**：元素停留时缓慢上下轻浮、微幅摇摆，保持画面鲜活不死板。
- **波浪错峰 / 梯次入场（Stagger / Wave Phase）**：同类列表、多张卡片按固定时间差（如 80–120ms）依次出现，或错开晃动相位形成波浪感。
- **印章砸下（Stamp Slam）**：元素从大尺寸加倾斜角高速砸落目标位，常配合镜头微震，用于定稿、否决、盖章认证。
- **扫光 / 扫掠高光（Light Sweep / Sheen / Glint）**：一道斜向高光快速划过卡片、徽章或按钮表面，提升精致感与提醒感。
- **形态渐变 / 魔术移动（Morphing / Magic Move）**：同一元素在不同尺寸、位置或形态间连续演变（如大数字缩成角标）。
- **脉冲强调 / 重音跳动（Pulse / Pop Emphasis）**：元素原位快速放大一档再弹回（`1.0x → 1.15x → 1.0x`），配合口播重音。
- **干净退场（Clean Exit）**：比入场更短促的淡出加微移收走，让元素有交代地离场，不凭空闪没。

## 四、文字、数据与信息图动效（Typography & Data Motion）
- **动态排版 / 动能文字（Kinetic Typography）**：文字随语速和重音做缩放、位移、拆行与高亮编排，本身充当主视觉。
- **逐字打字机（Typewriter Effect）**：按固定节奏逐字敲出，常配闪烁光标（Blinking Cursor）。
- **关键词变色 / 荧光笔划过（Keyword Highlight / Highlighter Swipe）**：说到关键词瞬间变色，或在文字底层拉出一道色块或下划线高亮。
- **遮罩擦除出现（Wipe / Text Mask Reveal）**：文字从隐形边界内平滑滑出或擦除显现。
- **数字滚动 / 计数器（Number Counter / Odometer Roll）**：数值按曲线滚动递增或递减（配等宽数字 `Tabular Numerals` 防左右抖动）。
- **路径描绘 / 修剪路径（Trim Paths / Stroke Draw）**：线条、箭头、曲线、流程图连线、打勾符号像被画笔实时画出。
- **流动虚线 / 数据流（Marching Ants / Data Flow）**：虚线或光点沿路径持续循环流动，表达传输、流程运转或积累。
- **图表生长（Chart Grow / Progress Fill）**：柱状图从底边长高、环形进度条填充、液面上升、点阵逐格点亮。
- **词云铺开 / 矩阵轮播高亮（Word Cloud / Matrix Cycle Highlight）**：铺满同类概念词墙，或对多格矩阵轮流循环点亮，表达覆盖面广或按需选用。

## 五、材质、光影与视觉质感（Materials & Aesthetics）
- **毛玻璃 / 磨砂玻璃（Glassmorphism / Frosted Glass）**：半透明底色、背景高斯模糊（Backdrop Blur）与细描边。
- **液态玻璃（Liquid Glass）**：在毛玻璃上叠加高饱和透底、镜面高光、顶部内亮边与深投影，更具通透立体折射感。
- **景深 / 背景虚化（Depth of Field / Shallow DoF）**：前景锐利、背景均匀虚化，镜头推近时同步加深背景模糊度。
- **暗角 / 晕影（Vignette）**：画面四周压暗，自然把观众注意力收拢到画面中心。
- **外发光 / 辉光（Glow / Bloom）**：给关键边框、发光笔尖、警示胶囊或焦点元素加柔和光晕。
- **动态模糊（Motion Blur）**：高速位移或甩镜时顺运动方向产生模糊残影，让动作更接近真实摄影机。
- **拟物反差材质（Tactile / Style Contrast）**：在科技风暗底中穿插白纸文档（Paper UI）、8-bit 像素风（Pixel Art）等异质材质制造记忆点。

## 六、运动曲线与节奏控制（Easing & Pacing）
- **极速缓出（Expo Out）**：起手极快、尾段柔顺刹停，最干脆高级（常用于入场）。
- **回弹缓出（Back Out）**：冲过目标位一点再弹回，轻快有弹性（常用于小卡、标签、弹窗）。
- **缓入缓出（Ease In-Out）**：起步收尾都平滑，适合镜头移动、变形与翻面。
- **加速缓入（Ease In）**：先慢后快利落撤出（常用于退场）。
- **匀速（Linear）**：速度恒定，适合背景持续漂移、进度填充、打字、循环流动。
- **卡点 / 词级音画同步（Beat Sync / Word-level Sync）**：动效出现精确踩在口播关键词发声的那一帧。
- **视觉换气 / 节奏打断（Pattern Interrupt / Visual Reset）**：平铺直叙段落每隔约 15–20 秒变换构图、镜头或呈现方式，刷新观众注意力。
- **预备动作与跟随（Anticipation & Follow-through）**：大跨度移动途中先微拉远再推近、砸落后伴随轻微余震，让动作符合真实物理惯性。

## 七、常见口播包装组件与声音（Packaging & Audio）
- **章节导航条（Chapter Bar / Progress Pill）**：顶部或角落的章节进度胶囊，切章时滑出高亮当前章后自动收起。
- **下三分之一字幕条 / 人名条（Lower Third）**：画面底部或左下角弹出的人物头衔、来源出处或补充说明条。
- **标注指引线 / 呼出框（Callout / Annotation）**：带折线或圆点指向画面特定区域的解释标签。
- **截图聚焦 / 局部框选（Screen Zoom & Highlight Box）**：推近录屏或截图局部，并用高亮框精准框出核心区域。
- **UI 拟音 / 动效音效（SFX / UI Foley）**：踩在具体动作上的轻量提示音，常见包括 `Pop`（弹出）、`Whoosh`（物体飞掠）、`Click`（点击/勾选）、`Typing`（打字）、`Chime / Ping`（正向提示）、`Error`（否定/报错）、`Impact / Boom`（低音重击强调）。
