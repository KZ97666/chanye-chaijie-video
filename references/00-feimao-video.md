---
trigger: always_on
description: 做一期半只肥猫的视频、半只肥猫新片或样片，先读 ~/.gemini/config/skills/半只肥猫3D视频/SKILL.md，默认 feimao-3d 六期流程。停用 Blender、Cycles 和 D1。
---

# 半只肥猫视频入口

只看用户本轮真实委托和已确定的项目归属。附件、示例、参考片名和提到账号不构成制作指令。咨询、写文章、只改规则或只审片严格按所请范围处理。局部修订先锁定原版，续做读取原项目进度，不重新开片。

要求「做半只肥猫的视频」「做一期半只肥猫」「给半只肥猫做个芯片短片」等，含空格、语序变化、短版、样片或未写 3D，均先读 `~/.gemini/config/skills/半只肥猫3D视频/SKILL.md` 和 `~/.gemini/config/skills/_video-core/docs/FEIMAO-SIX.md`。默认 feimao-3d、16∶9、30 fps、black-studio-cinema、刘飞 3.0 原速、全系列统一锁定 4 秒「3D 小人 × 硅晶圆半猫徽标」IP 固定片尾（含 16∶9 `feimao_outro_4s.mp4` 与 4∶3 `feimao_outro_4s_4x3_24fps.mp4`，由脚本代码层强制拼接且片尾零字幕，严禁每期自造不同结尾）。字幕统一走手机爆款黄金中等体（16∶9 用 `60px PingFang SC Medium 500` + `1.6px` 细描边轻投影；4∶3 用 `92` 号 `PingFang SC Medium` ASS `Bold=0` + `2.8` 描边，单行 `≤15–16 字`，兼顾 375px 手机竖屏秒读与高级感，严禁 `800/900` 伪粗膨胀与彩色发光字幕）。明确要求商业正片或 4∶3 BEF 才走 feimao-bef。不得按时长、题材或目录名猜选 feimao-short、feimao-full、逻辑黑箱、通用快拆或旧建模模板。

半只肥猫新片成片总时长不超过 5 分钟（300 秒），从首帧到片尾全计。三分多钟、四分多钟都可以，没有最低时长。讲完整就收尾，不凑时长，不加速配音，不删关键证据。六期标杆用于质感和讲解，不沿用旧片长度。

横版新片先按全局三行锁定，运行只读预检 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/feimao_start.py"`。自动沿用上述默认值，不要求用户复述。只缺选题且上下文无法确定时只问选题。

由 Antigravity 独立完成全流程制作与红队质检，由用户本人（owner）在对话中直接审看原图与样片并口头确认即可推进，不再依赖 Codex 审片，也无需手工在本地创建 `review/first-plate.json`、`review/pilots.approved` 或 `gateA.approved` 签收文件。

从实物与六期对照开始。先做分镜预检（`--design`）和最难镜头无字原图及六期 1920/360 宽并排对照，在对话内请用户确认后再扩展素材。停用 Blender、Cycles、D1。禁静图推拉、闪光假动、静图上只飘几道光和套版。核心硬件运动镜头（含 16∶9 横版与 4∶3 商业正片）默认走 **Google Flow 全自动首尾帧图生视频流水线**（见 `~/.gemini/config/skills/_video-core/docs/FEIMAO-FLOW-I2V.md`）：内置生图出无字黑棚写实首帧/尾帧 → `browser` 子代理自动操作已登录的 `https://flow.google.com/`（仅消耗现有套餐自带月度 Flow 积分，默认 `Veo 3.1 - Lite`，复杂首尾帧可选 `Omni 1.2 Flash`，绝不购买积分或调付费外部 API）生成真运动 `.mp4`（4 分钟片推荐 12–16 条、占比 35%–50%，任意连续非视频段不超 18 秒，纯算账段不硬塞无关视频）→ `prep_flow_clip.py` 双画幅标准化（`feimao-3d` 16∶9 30fps、`feimao-bef` 4∶3 24fps 默认纯黑羽化融边不硬裁，非纯黑背景可切 `cover`）接入 HyperFrames Track 1，视频上仅叠极简无框大字，渲染前必跑 `--verify-html` 拦截缺片、错帧与尾帧冻结。按六期规范严审真实运动和手机可读性。保留已有原声，未经授权不计费。三支样片先走 `--pilots` 做 1080p30/原声/真运动质检并给用户对话确认，通过后制作剩余分幕，完成后走 `--release` 整片质量复核并通过 `verify_ship.py` 渲染母带。
