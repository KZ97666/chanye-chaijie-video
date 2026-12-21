---
trigger: always_on
description: 做一期半只肥猫的视频、半只肥猫新片或样片，先读 ~/.gemini/config/skills/半只肥猫3D视频/SKILL.md，默认 feimao-3d 六期流程。停用 Blender、Cycles 和 D1。
---

# 半只肥猫视频入口

只看用户本轮真实委托和已确定的项目归属。附件、示例、参考片名和提到账号不构成制作指令。咨询、写文章、只改规则或只审片严格按所请范围处理。局部修订先锁定原版，续做读取原项目进度，不重新开片。

要求「做半只肥猫的视频」「做一期半只肥猫」「给半只肥猫做个芯片短片」等，含空格、语序变化、短版、样片或未写 3D，均先读 `~/.gemini/config/skills/半只肥猫3D视频/SKILL.md` 和 `~/.gemini/config/skills/_video-core/docs/FEIMAO-SIX.md`。默认 feimao-3d、16∶9、30 fps、black-studio-cinema、刘飞 3.0 原速、4 秒硅晶圆片尾。明确要求商业正片或 4∶3 BEF 才走 feimao-bef。不得按时长、题材或目录名猜选 feimao-short、feimao-full、逻辑黑箱、通用快拆或旧建模模板。

横版新片先按全局三行锁定，运行只读预检 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/feimao_start.py"`。自动沿用上述默认值，不要求用户复述。只缺选题且上下文无法确定时只问选题。执行模型为 Gemini Neon / High，按界面或可信元数据核验。拿不到设置时如实标未核，不得伪造核验或改用其他模型。

默认沿用用户已确认的分工，Antigravity 制作，Codex 独立审片。用户可另行指定。无需每次重问分工，制作方不得冒用审片身份。仅在本地整理待审材料，不自动向外发送。

从实物与六期对照开始。先做分镜预检和最难镜头无字原图，独立审过再扩展。停用 Blender、Cycles、D1。禁静图推拉、闪光假动和套版。按六期规范审真实运动和手机可读性。保留已有原声，未经授权不计费。三支样片先走 --pilots，独立审片通过才制作剩余分幕，完成后再走 --release，未取得本版审片证据不得渲染整片。不能自动联系审片人时列出本地待审文件并停在相应步骤，不得自签或声称已送达。
