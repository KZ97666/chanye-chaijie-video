# 四账号短视频工业生产总控仓（`chanye-chaijie-video`）

**Antigravity 新对话**　[全局入口](references/00-feimao-video.md)识别「做一期半只肥猫的视频」。默认走 feimao-3d，横版使用六期流程。接入后可在任意目录运行 `python3 "$HOME/.gemini/config/skills/_video-core/scripts/feimao_start.py"`，只核对安装和素材，模型须另验。仅明确要求商业正片时走 feimao-bef。不要用 feimao-full 或 feimao-short。

**半只肥猫硬件片**　先读[六期标杆与逐镜验收](_video-core/docs/FEIMAO-SIX.md)，再进[分镜及样片检查](_video-core/scripts/feimao_review.py)。Antigravity 只用 Gemini Neon，思考强度 High。每次启动及续跑核对界面，不可用时报告，禁止自动代换。

> **单一真相源**：四账号隔离生产管线、共享 `_video-core` 引擎与质检守门、防漂移一键同步与自动化测试。
> - **守下限（禁做与执行审核层）**：[_video-core/docs/VIDEO-REDLINES.md](_video-core/docs/VIDEO-REDLINES.md) · [references/00-global-negative-list.md](references/00-global-negative-list.md)
> - **拉上限（传播力 × 深度 × 惊喜感）**：[_video-core/docs/CREATIVE-EXCELLENCE.md](_video-core/docs/CREATIVE-EXCELLENCE.md) · [_video-core/docs/DIRECTOR.md](_video-core/docs/DIRECTOR.md) · [_video-core/docs/SCRIPT-PLAYBOOK.md](_video-core/docs/SCRIPT-PLAYBOOK.md)

---

## 一、四账号 × 六条在役管线总控表（严禁跨号混署、混音色）

| 账号 | 管线名（预设 ID） | 画幅 / 帧率 | 封面 / 片尾 | 锁定音色（豆包） | 视觉与编导核心 | 手册入口 |
|---|---|---|---|---|---|---|
| **半只肥猫** | **黑棚科技大片** (`feimao-3d`) | `16:9` (`1920×1080`) · `30 fps` | 第 0 帧内置 16:9（居中 3:4 安全区）· **锁定 4s 硅晶圆片尾** | **刘飞 3.0** 原速 (`rate=0`) | `black-studio-cinema.js` v9.0 + `cinema-webgl.js` + [六期原图与运动审片](_video-core/docs/FEIMAO-SIX.md) | [feimao-3d/SKILL.md](feimao-3d/SKILL.md) |
| **半只肥猫** | **商业正片** (`feimao-bef`) | `4:3` (`1920×1440`) · `24 fps` | 首帧 12 帧内置封面（`0.5s` · 不强挂 4s 片尾） | **刘飞 3.0** 原速 (`rate=0`) | 禁套固定模板 · `return`/`layers` 双框架 + B＋E＋F 人物 + 写实实物与机制演算 | [feimao-3d/references/BEF.md](feimao-3d/references/BEF.md) |
| **逻辑黑箱** | **深度正片** (`heixiang-bef`) | `4:3` (`1920×1440`) · `24 fps` | 首帧 12 帧内置封面（`0.5s`） | **大壹 3.0** (`rate=2`) | 禁套固定模板 · `return`/`layers` 双框架 + B＋E＋F 人物 + Blender 4.5 真 3D | [references/heixiang/BEF.md](references/heixiang/BEF.md) |
| **逻辑黑箱** | **产业快拆** (`feimao-short`) | `3:4` (`1080×1440`) · `30 fps` | `0.55s` 内置公司名封面 · 尾帧 `0.5s` 干脆结束 | **大壹 3.0** (`rate=5`) | 7 大预置视觉引擎（S1–S7 日更防撞风） | [short-viral/SKILL.md](short-viral/SKILL.md) |
| **胖虎的花房** | **趣味手绘财经** (`panghu`) | `9:16` / `16:9` · `30 fps` | `0.60s` 内置封面 · 干脆收口 | **小何 2.0** (`rate=3`) | 8 套手绘引擎 + Q 版涂鸦日更路线 | [panghu-huafang/SKILL.md](panghu-huafang/SKILL.md) |
| **指标老掌柜** | **3D 指标科普** (`indicator-3d`) | 黑棚新片 9:16 · 24 fps，旧工程按原规格 | 黑棚 3:4 主页封面，片头 12 帧 | **大壹 3.0** 三情绪 | 黑棚真 3D 电影版 / 水晶图解版 + 无框小白细引线 HUD | [indicator-3d/SKILL.md](indicator-3d/SKILL.md) |

[指标老掌柜 · 开工必看标杆](indicator-3d/references/制作流程.md) · [六部原片](indicator-3d/references/标杆片/) · [放映室（下载仓库后本地打开）](indicator-3d/references/标杆放映室.html) · [黑棚竖屏全流程](indicator-3d/templates/black-studio-3d/vertical/README.md) · [《K 线》定稿与复盘](indicator-3d/templates/black-studio-3d/vertical/EP01.md)

---

## 二、极简五步执行流（所有新片通用）

1. **定界与蓝图**：先 3 行锁定边界（禁做 / 保留 / 唯一范围），再填完 [CREATIVE-EXCELLENCE.md](_video-core/docs/CREATIVE-EXCELLENCE.md) 的「惊喜与深度 6 格蓝图」。
2. **台本与语音先行**：写 `script.md` → 跑 `qc.py` + `director.py` → 跑 `vo_batch.py`（默认 `--mock` 离线试排，授权后加 `--allow-paid-tts`）→ 实听专名读音切片，锁定词级时间轴。
3. **样镜先行（Pilot Shot Gate）**：先做出全片最难/最惊艳的 1–2 个「哇塞镜」并看原尺寸 PNG，通过「零工程感 / 构图重心 / 镜头调度 / 惊喜感」四关后再铺全片分幕（单文件 `≤220 行`）。
4. **合成与机器守门**：
   - `heixiang-bef` / `feimao-bef`（逻辑黑箱深度片 / 半只肥猫商业正片）：`python3 scripts/bef.py init "$p" [--profile feimao-bef]` → `story --check / --mock / --verify` → `plan` → `render` → `verify`（同片修订先 `bef.py lock` 再 `compare`）。
   - `feimao-3d` / `feimao-short` / `panghu`：`scaffold_video.py` → `mix_sfx.py` → `verify_ship.py --snapshot --keyframes` → `--render --auto-master`。
   - 半只肥猫执行[六期流程](_video-core/docs/FEIMAO-SIX.md)，只参考下列手册的拟音章节。其他账号按原有规则选用 `scripts/blender_studio_lib.py` + `scripts/fetch_cc0_foley.py` + `scripts/remaster_cinema_audio.py`（手册见 [BLENDER-3D-AND-AUDIO-PLAYBOOK.md](_video-core/docs/BLENDER-3D-AND-AUDIO-PLAYBOOK.md)）。
5. **号主发布一票否决终审（Owner Ship Gate）**：自动质检全绿只算工程下限；对照原尺寸帧与完整成片，站在号主视角裁决 `SHIP / REWORK / HOLD`，自己不敢点发布绝不硬交。

---

## 三、核心目录与防漂移同步

- **`_video-core/`**：共享自动化底座（`vo_batch.py` / `scaffold_video.py` / `mix_sfx.py` / `verify_ship.py` / `visual_check.py` / `director.py`）、19 个在役引擎（7 套产业 + 8 套胖虎 + `black-studio-cinema` / `cinema-webgl` / `cinema-v8` / `core`）与规范手册。
- **`scripts/`**：BEF 编导/锁定/合成工具（`bef.py` / `hx_story.py` / `bef_media.py` / `bef_revision.py`）、Blender 真 3D 与电影声效库、以及**一键防漂移同步工具 `sync_workspace.py`**。
- **防漂移一键体检与同步（消除仓库与本机 `~/.gemini/config/skills/` 漂移）**：
  ```bash
  python3 scripts/sync_workspace.py --check   # 检查仓库与本机 skills/rules 是否一致
  python3 scripts/sync_workspace.py --to-skills  # 仓库 → 本机 skills/rules 单向同步（保留本地私有目录与路径差异）
  python3 -m unittest discover -s tests       # 跑全套离线单元测试
  ```

---

## 四、本地凭证配置（严禁入库）

将豆包语音大模型 API Key 写入 `~/.config/vo/doubao.env`（`chmod 600`）：
```bash
DOUBAO_API_KEY=你的API_Key
```
个人肖像私有库保留在本机 `~/.gemini/private-ip/`，严禁提交到任何 Git 仓库。
