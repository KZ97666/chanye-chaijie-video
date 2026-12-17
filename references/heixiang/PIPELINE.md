# 逻辑黑箱深度片 · 从《AI 会员费去了哪里》到下一期

先读[禁做项](../../_video-core/docs/VIDEO-REDLINES.md)和[返工边界](DIRECTING.md)。本页用于新片。已经认可的片子沿用原版和原声，局部修改走 [BEF 锁定与比对](BEF.md)。快拆仅借用选题与证据方法，保持自己的画幅和语速。新片选题无需再次指定《海外 AI》。

## 一个选题怎样变成镜头

在《海外 AI》里，一次续费把观众带到机房和电站。观众能追的是企业之间的合同关系，不能逐笔追踪某个人的付款。把这个区别提前讲清，后面每次换场都能回答一个具体问题。

| 定稿中的位置 | 下一期怎样用 | 试镜时的误读检查 |
|---|---|---|
| 开头扣款，约 4 秒出现电站 | 选一个观众做过的动作，展示它可能牵动的远端结果。找出第一份能证实关系的材料 | 关掉声音能否知道谁做了什么？首句有没有带来新信息？ |
| 01:15 出资方入场，约 06:29 身份重现 | 第一次出现保留辨认线索，身份改变时保留对象位置，改变动作和关系。长间隔中间提醒一次 | 分别说出谁出资、谁下单、谁提供服务。证据不足时不画资金回流 |
| 02:14 机房散热，03:18 回到站址 | 从发热追到散热、用电，再回到开头地点。实景定位，真实三维解释结构，数据关系随动作展开 | 同一地点不同机组，计划与运行分清。不要为了丰富画面生造工序 |
| 04:09.6 利润率动画 | 统一分母，图形可以增长，标注直接给正确终值，限定和单位同屏 | 在口播报数前、报数时、稳定后暂停。避免字幕已报 3.91% 时画面仍挂着 1.71% |
| 07:14 面包店，08:03 回到续费 | 用可以亲手演示的例子测试推理，再回到观众的行为。烤箱售出证明设备订单，面包销量需另查 | 类比结束后能讲清还缺哪份证据吗？结尾条件有无被动效或音乐盖掉？ |

[逐段复盘](FOUR-FILMS.md)中的 C 是本片，A、B 是参考样本。观看心理为假设。其余版本、试剪建议和历史参数不替代定稿。详见[换题方法](PLAYBOOK.md)。不复贴旧片的金币、地球、镜位、专属人物、颜色、秒表或实景素材。一个物件可以在同一片里多次出现，但每次都要使观众多知道一件事。

## 新片开工

开工前先用 60 秒填完 [传播力×深度×惊喜感 6 格蓝图](../../_video-core/docs/CREATIVE-EXCELLENCE.md)（锁死：0–3s 反直觉钩子、贯穿物件、认知两连翻与成立边界、1–2 个标志性「哇塞镜」Hero Wow Shot、真空静音呼吸点、≤20 字饭桌复述句），并把最难/最惊艳的 Hero Wow Shot 放到样镜阶段优先验证。

从制作仓库根目录运行。先用空目录初始化，完成本期台本、制作单和编导单。已有项目不会自动补入编导单。试排在新目录进行，已有底片和付费分段缓存不动。

```bash
p="$(mktemp -d)"
python3 scripts/bef.py init "$p"
# 离线自测用下面一行。正式选题由编导填本期文件，跳过这行。
cp examples/heixiang/oven/{script.md,director.json} "$p/"
python3 scripts/bef.py story "$p" --check
python3 scripts/bef.py story "$p" --mock
python3 scripts/bef.py story "$p" --verify
```

[烤箱订单](../../examples/heixiang/oven/director.json)示范同一角色换身份。[消息排队](../../examples/heixiang/chat/director.json)示范先厘清付费方，再寻找瓶颈。均为假设，切换示例另开目录。命令使用本地 Python 和 FFmpeg，静音生成词时、字幕及分幕骨架。预演不合成真实人声、实录拟音或成片。

### 填写 director.json

- 先写观众在追问的 `promise`、口播能给的 `answer`、不能推出什么 `boundary`。用 `object` 记录贯穿物件或动作。首尾说法有变可写 `"objectTerms":["续个费","续费"]`，由编导核对是否同义。用 `keywords` 保护专名和型号。
- `route` 选 `return` 时用同一对象串起关系变化，选 `layers` 时逐个解释至少两个问题。不要为了符合路径虚构交易。核对每一段删掉后，下一段是否还成立。
- `claims` 为每条判断记录来源定位与日期 `source`、统计期与范围 `scope`、限制 `limit`、状态 `status`。已核、转述、估算、计划、假设示例分别为 verified、reported、estimate、plan、example。真实事实由编导查验。
- `script.md` 用【1 标题】分段。每段一条 `beats`，随稿增减。填标题 title、原先猜测 expect、认知变化 change、主体起止状态及动作 visual、语气与停顿 delivery、同屏条件 note、证据编号 claim 和类型 scene。首段 open 包含 main。每个问题在后段 pay 填口播原句，main 与 answer 相同。拆段按信息变化决定，不按示例数量。
- `anchor` 是本段唯一口播词。语音返回异写可用 spoken、paySpoken 按实际读词定位。它们不修改发音。fx 填对应的物理声源，只有实录、授权和时点都核实后才入混音。
- 关系用 flow，证据 relations 逐行填 [主语,动词,宾语,类别]，与 left、verb、right、edge 一致。payment 支付或采购、capital 投资、service 服务、dependency 依赖、hypothesis 情景。假设必须标明。比较用 compare，values 每项填 [名称,数值,证据编号]，与证据的 value、unit、basis 逐一对应。不可比的数字拆开讲。ticket、stack 补 hero 和 detail。实拍、三维、程序化运动或其他定制镜头用 custom。
- 选填 plate 仅作辨识和证据素材，在 assets/plates 下登记本地 file、source、license、credit、kind（实景资料、通用示意、AI 示意）。动态实拍另填制作单。严禁平移静图冒充视频。

## 从分镜到合成

1. 先核对 `director-notes.md` 中的问题、回答、重音、动作帧和证据边界。先试开头、最难比较、关键关系、结尾，再铺全片。人物有任务再上场，实物拆装走[黑棚三维手册](../../_video-core/docs/BLENDER-3D-AND-AUDIO-PLAYBOOK.md)。
2. 正式新配音沿用 [BEF](BEF.md) 的大壹 3.0、rate 2 和计费授权。拿到本版 heixiang-bef 词级时间轴后，先运行 `python3 scripts/bef.py story "$p"` 再装配。此命令仅更新派生文件。改词只处理受影响段，重编后复查切点和实录拟音。旧片保留原声，不导入新配音配置。
3. 装配后 `assets/direction.js` 在分幕前加载。定制动作读取 `window.HEIXIANG.shots` 的 start、cue、end、answers 和关系方向。spokenCue 是实际词时，cue 最早为第 12 帧。首帧至第 11 帧保留封面。用本期真实动作替换 act 文件占位。检查 `assets/audio/director-events.json` 的时间和声源，另行配实录，禁止把提示清单当成已混音的声轨。
4. `director.srt` 按答案起词分行，保留金额、单位和专名。经核听的手工 captions.srt 优先。若改过稿件、时间轴、素材或编导单，先复核变化，再重编。合成前检查输入是否仍匹配。自动检查无法判断图像数字、同义改写或实际发音是否正确。
5. `review.json` 包含每段关键时点。完成 [BEF 合成和验证](BEF.md) 后再执行下方命令。抽查包括前后转折、证据变化和片尾。完整看听、手机缩略图与平台预览要分别记录，未核实项目如实标明。只在用户授权后发布。

```bash
python3 scripts/review_cut.py "$p/final.mp4" "$p/final.srt" --review "$p/review.json" --out "$(mktemp -d)" --term "本期需复听的专名"
```

加 `--extract` 会导出检查帧和对应录音片段。只做局部修订时沿用原锁定流程，保留区超范围问题单列，禁止借审片改动其他镜头。
