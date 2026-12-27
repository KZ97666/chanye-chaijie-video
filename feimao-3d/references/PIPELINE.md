# 半只肥猫 · 商业正片编导与验收流程（`feimao-bef`）

> 管线名：**商业正片**（预设 `feimao-bef`）。克隆自逻辑黑箱 [PIPELINE.md](/Users/leo/Movies/逻辑黑箱/制作工具/references/heixiang/PIPELINE.md)，完整保留编导、分镜编译、复核与防误读规范，**仅将账号与配音切换为半只肥猫 `feimao-bef`（豆包刘飞 3.0 · `rate=0`）**。

先读[禁做项](../../_video-core/docs/VIDEO-REDLINES.md)和[返工边界](/Users/leo/Movies/逻辑黑箱/制作工具/references/heixiang/DIRECTING.md)。本页用于半只肥猫 `4:3` 深度新片。已经认可的片子沿用原版和原声，局部修改走 [BEF 锁定与比对](BEF.md)。

## 新片开工

从制作仓库根目录 `/Users/leo/Movies/逻辑黑箱/制作工具` 运行。先用空目录初始化，完成本期台本、制作单和编导单。试排在新目录进行，已有底片和付费分段缓存不动。

```bash
cd /Users/leo/Movies/逻辑黑箱/制作工具
p="$HOME/Movies/半只肥猫/项目/本期"
python3 scripts/bef.py init "$p" --profile feimao-bef
python3 scripts/bef.py story "$p" --check
python3 scripts/bef.py story "$p" --mock
python3 scripts/bef.py story "$p" --verify
```

命令使用本地 Python 和 FFmpeg，静音生成词时、字幕及分幕骨架。预演不合成真实人声、实录拟音或成片。

## 填写 `director.json`

- 保留 `"profile": "feimao-bef"`（由 `init --profile feimao-bef` 自动写入）。
- 先写观众在追问的 `promise`、口播能给的 `answer`、不能推出什么 `boundary`。用 `object` 记录贯穿物件或动作。首尾说法有变可写 `"objectTerms"`，用 `keywords` 保护专名和型号。
- `route` 选 `return`（角色重现型）时用同一对象串起关系变化，选 `layers`（分层判断型）时逐个解释至少两个问题。不要为了符合路径虚构交易。核对每一段删掉后，下一段是否还成立。
- `claims` 为每条判断记录来源定位与日期 `source`、统计期与范围 `scope`、限制 `limit`、状态 `status`（`verified` / `reported` / `estimate` / `plan` / `example`）。
- `script.md` 用 `【1 标题】` 分段，文案写法、人格与反假情绪标准见 [COPYWRITING.md](COPYWRITING.md)（不要写成固定套路或公文报数）。每段一条 `beats`，填 `title`、`anchor`、`expect`、`change`、`visual`、`delivery`、`note`、`claim` 和 `scene`（`flow` / `compare` / `ticket` / `stack` / `custom`）。首段 `open` 包含 `main`，每个问题在后段 `pay` 填口播原句，`main` 与 `answer` 相同。
- 选填 `plate` 仅作辨识和证据素材，在 `assets/plates` 下登记本地 `file`、`source`、`license`、`credit`、`kind`（`实景资料` / `通用示意` / `AI 示意`）。严禁平移静图冒充视频。

## 从分镜到合成

1. 先核对 `director-notes.md` 中的问题、回答、重音、动作帧和证据边界。先试开头、最难比较、关键关系、结尾，再铺全片。人物有任务再上场，实物拆装走[六期流程](../../_video-core/docs/FEIMAO-SIX.md)。
2. 正式新配音固定使用 **豆包刘飞 3.0（原速 `rate=0`）**，仅在用户明确计费授权后执行 `vo_batch.py --profile feimao-bef --allow-paid-tts`。拿到本版 `feimao-bef` 词级时间轴后，先运行 `python3 scripts/bef.py story "$p"` 再装配。改词只处理受影响段，重编后复查切点和实录拟音。
3. 装配后 `assets/direction.js` 在分幕前加载。首帧至第 11 帧保留封面。用本期真实动作替换 `act*.js` 占位。检查 `assets/audio/director-events.json` 的时间和声源，另行配实录拟音。
4. `director.srt` 按答案起词分行，保留金额、单位和专名。经核听的手工 `captions.srt` 优先。
5. `review.json` 包含每段关键时点。完成 [BEF 合成和验证](BEF.md) 后执行复核抽查：

```bash
python3 scripts/review_cut.py "$p/final.mp4" "$p/final.srt" --review "$p/review.json" --out "$(mktemp -d)" --term "本期需复听的专名"
```

加 `--extract` 会导出检查帧和对应录音片段。局部修订沿用原锁定流程，保留区超范围问题单列，禁止借审片改动其他镜头。
