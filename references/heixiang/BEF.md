# 逻辑黑箱 · B＋E＋F 制作手册

对话中可说「按逻辑黑箱 B＋E＋F 做《选题》，沿用刘飞，先查本地素材，按本期旁白排镜，交付完整验证版」。适用于逻辑黑箱深度片。旧片改版按用户指定的原画幅与原音轨处理。新工程使用 `heixiang-bef`，独立于快拆、半只肥猫及胖虎。

## 人物与动作

| 角色 | 默认用法 | 退出条件 |
|---|---|---|
| B 写实人物 | 封面露脸，视线落在本期物件上。B05 手持芯片适合算力选题。B01–04 仅在需要补充手势时短暂出现 | 进入双栏对照、证据和密集数据前退出 |
| E 场景人物 | 从观众熟悉的动作出发。E01-motion 在地铁发消息，E02-motion 观察机柜，E04 查看服务器 | 动作完成就切向对应机制。没有适合的环境时另做场景 |
| F 立体手办 | 只在能解释尺度、部件或因果关系时出现。F07 的指尖在约第 3 秒点亮线路，安排在关键名词附近 | 解释清楚就回到实物、结构图或来源，避免反复抢画面 |

保持短发、细圆眼镜、深色夹克与人物比例。换题时重做相应道具、视线和照明。使用自然闭口、眨眼和轻微转头，旁白继续用豆包刘飞 3.0，不要求本人每日拍摄或配音。优先场景式镜头，避免角落常驻头像、直接抠自拍、循环假口播及单图平移充当表演。F 是三维风格手办图和局部动效，手臂未做骨骼绑定。角色不必每段都出场。

### 生成补图

有合适编号先复用。缺图时使用素材库中的已确认生成形象作参照，同一场景先做试帧，经确认再扩展。新生成涉及额外费用时先停在已可用的本地素材方案。

- B 以本期物件为焦点，人物在右，左留四成低对比暗部，手指自然，轮廓暖光。道具与头部都要在手机缩略图上看清。
- E 把动作、眼神落点、场景灯光和实际设备尺度写进提示词。先确认静态结构，再做关键帧，保留背景和镜框稳定。参考帧 E01–03 仅供生成。
- F 用同一人物的夹克、胸针、圆框眼镜和短发，缩小人物或放大物件。接触点、阴影和光的传播方向相符。讲其他行业时重做互动，避免生搬芯片。

## 从选题到交付

1. 用具体动作或真实问题起笔。把已知事实、数据口径、日期、来源与尚不能确认的部分写入制作单。区分估算、计划和已发生事实。删掉导读、幕后引用和未经核实的亲历。收尾回答开头的问题。
2. 先确定声音再确定动作帧。改画面优先复用原 AAC。新旁白先离线试排，确认费用和音色后才能实际合成。核听公司名、缩写、金额、停顿和切口，更新字幕。
3. 按本期实际口播重排分镜。结构和流程用动态拆解，数据对比注明同口径及时间，资料片保留出处和许可。生成场景只作示意。标题、AI 标识、手势、字幕分别留空间。
4. 先做横版首帧和开头三秒，随后检查最密的一段与手办互动。封面在第 0–11 帧完整可读，第 12 帧进正文。新配音默认为第 0.10 秒起声，视频总长不增加。另存 3∶4、1∶1 以便发布时手动选图。平台抽帧结果以实际上传预览为准。
5. 完成底片、声音和来源表后合成人物。检查每个切点前后、每次眨眼和接触动作、字幕换行、画面边缘与平台缩略图。整片复听，导出成片、三版封面、SRT、审片记录和带署名的发布文案。记录数据截止日，保留上版可回退。发布需另行授权。

## 首次安装与日常复用

从仓库根目录运行。Python 3.9+ 和 FFmpeg、ffprobe 需可用，合成需 libx264、subtitles、drawtext 及 ebur128。制作底片使用 HyperFrames。工具不读取自拍、婚纱照或账户凭证。[随仓人物与动效素材](../../assets/heixiang/bef/README.md)克隆即可用。另行新增的个人素材按需迁移。

```bash
python3 scripts/bef.py list
python3 scripts/bef.py check
p="$HOME/Movies/逻辑黑箱/项目/本期"
python3 scripts/bef.py init "$p"
```

读取顺序为 `--home 路径`、环境变量 `BEF_HOME`、已有的 `~/Movies/逻辑黑箱/BEF`、仓库内 `assets/heixiang/bef`。若需要独立工作副本，可执行 `python3 scripts/bef.py install assets/heixiang/bef/BEF人物库 assets/heixiang/bef/动效素材包`。检查内容包括两个 manifest、图片尺寸和透明度、视频帧数及 SHA-256。已有库和已有稿件不会被覆盖。打开库内「动效素材包/封面工作台.html」改字换图，横图另存为工程根的 `cover.jpg`。仓库提供[空白封面模板](../../examples/heixiang/bef/cover.html)，可选择本地底图，旁边放有权使用的 heavy.otf。

[编号表](../../examples/heixiang/bef/catalog.json)有 13 张历史素材、4 条净画面和 1 张封面底图。扩展素材放私有库的 extra 目录，私有库根目录的 `extra.json` 写同结构数组，使用新编号、相对路径和 sha256。scene 须填写 frames，overlay 须填 width、height、side 并使用透明 PNG。新镜头先测长度、构图和实物对应，再加入排镜。随仓动效包内另有生成源图、动作参数、74 张面部关键帧、合成工程及说明。原始照片、模型权重、密钥和完整成片不随仓分发。

## 新做底片

填写 `script.md` 和 `分镜与来源.md`。先在独立目录离线试排。已备好合格底片时直接进入合成。

```bash
core=_video-core/scripts
python3 "$core/vo_batch.py" "$p/script.md" --profile heixiang-bef --out "$p" --mock
python3 "$core/scaffold_video.py" --profile heixiang-bef --style news-blackgold --proj "$p" --company "本期主体"
```

预演的静音轨禁止用于成片。正式制作应使用已批准的配音或原声。去掉 `--mock` 会调用豆包并可能计费。若获准新配音，按正式时间轴重新装配并逐幕调整。保留已有 act 文件，另查旧分幕是否过期。按内容完成 assets/act*.js，替换所有占位文字，标题与证据直接写成可核对的陈述。需要的音效和已授权配乐分别放 assets/audio/sfx.wav 与 bgm_ducked.mp3，重新装配。缺音乐时不自动下载。

```bash
python3 "$core/verify_ship.py" "$p" --profile heixiang-bef --snapshot
python3 "$core/verify_ship.py" "$p" --profile heixiang-bef --fps 24 --render "$p/base.mp4" --auto-master
```

底片为 1920×1440、24 fps、AAC，画面中不要预烧字幕或加片头。底片检查导出的 cover.png 仅供审片。自备底片配同名工程目录下的 `captions.srt`。该文件优先于脚手架的 assets/captions.js，换音轨后同步清理旧字幕。带硬字幕的成片应回到分层工程改镜，避免重叠。

## 合成和复核

把出镜表写入工程 `bef.json`。空表可仅合成封面和字幕。下例的数值单位是帧，起点包含、终点不含，所有时间从视频第 0 帧算起。scene 替换整幅画面，label 仅适合短标题。overlay 叠加到现有动作上，side 可选左侧或右侧。F07 使用完整场景。参考[本期四段时点](../../examples/heixiang/bef/ai.json)，新稿逐句重排。示例仅标明出镜窗口，消息发送、数据动画等定制镜头可参考随仓动效包的工程代码。

```json
{"shots":[
  {"id":"E01-motion","start":12,"end":98,"cue":"地铁里发消息","label":"基础聊天"},
  {"id":"F07","start":132,"end":261,"cue":"芯片","label":"AI 芯片"}
]}
```

```bash
python3 scripts/bef.py plan "$p"
python3 scripts/bef.py render "$p" --preview
python3 scripts/bef.py render "$p"
python3 scripts/bef.py verify "$p/final.mp4" --baseline "$p/base.mp4"
python3 -m unittest discover -s tests
```

预览允许静音模拟和占位稿，正式合成会拦截。输出 preview 或 final 对应的 MP4、SRT 和 qc.json。保留已有视频，返工另存版本。程序检查时间、素材、解码帧数、AAC 内容、附件封面、响度、黑场及长静音。目标 −15 LUFS，接受 −16.5 至 −14.5 LUFS，真峰值不高于 −1 dBTP。异常按报告复核。自动检查不能取代逐段核听、字形检查、资料核实或平台预览。
