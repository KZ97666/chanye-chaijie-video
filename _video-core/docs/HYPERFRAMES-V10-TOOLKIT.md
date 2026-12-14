# HyperFrames v0.10.43 底座升级与三号工具箱速查

本机已于 2026-12-14 完成 HyperFrames CLI (`0.8.226 → 0.10.43`) 与 9 个官方 Skills 同步升级，并将 P0/P1 核心能力无缝集成进 `_video-core`。

## 一、Apple M4 (16 GB RAM) 实测渲染最优并发
- **16:9 黑棚 WebGL / 3D（「半只肥猫」）**：`--workers 2` 实测 `8s` 成片从 `57.78s` 降至 **`15.68s`（提速 3.68×）**，`workers=3`（`15.66s`）无额外收益且增内存，故默认锁定 **`--workers 2`**。
- **3:4 / 9:16 Canvas 2D（「逻辑黑箱」「胖虎的花房」）**：`--workers 3` 实测 `6s` 成片从 `7.11s` 降至 **`5.61s`（提速 21%）**，默认锁定 **`--workers 3`**。
- `verify_ship.py --render` 在 `--workers 0`（默认）时自动按上述基准选优；`font_face_local_only`（本机 PingFang/Songti 离线字体告警）已在 `verify_ship.py` 中设为本地白名单，其余 lint 项仍严格 0 容忍。

## 二、内置音乐节拍同步（全账号通用）
- 6 首内置 BGM 的确定性节拍 JSON 已预缓存于 `_video-core/assets/bgm/beats/*.json`；`scaffold_video.py` 会自动注入 `assets/bgm_beats.js`（暴露 `window.__BGM_BEATS`）。
- 混音完成后若需对定制 `bgm_ducked.mp3` 重算节拍：
  ```bash
  python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py beats <proj>
  ```
- 分幕 JS 直接调用（O(log N) 二分，100% 确定性）：
  - `VFX.nearestBeat(t, tol=0.25, downbeatsOnly=false)` / `STUDIO.nearestBeat(...)`：将炫光切镜、印章砸落吸附到最近音乐重拍；
  - `VFX.beatPulse(t, decay=0.22, downbeatsOnly=false)` / `STUDIO.beatPulse(...)`：输出 `1→0` 节拍脉冲驱动光晕呼吸、RPG 弹跳、网格脉动。

## 三、`hf_toolkit.py` 一键工具箱（按账号精准选用）

| 能力 | 命令 | 适用账号 |
|---|---|---|
| **爆款原片节奏量化（关 0）** | `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py measure <ref.mp4> --out <proj>/ref_measure` | 逻辑黑箱（提取切镜频率/单镜中位时长，只学节奏不抄构图） |
| **Registry 积木外挂槽位** | `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py add-overlay <proj> <block> --start 12 --duration 8 --vars '{...}'`（再重跑 `scaffold_video.py` 挂载到 `z-index:25`） | 半只肥猫（图表竞赛/WebGPU 光流/代码对比）、逻辑黑箱（UI/地图积木）；**严禁给胖虎硬塞欧美暗黑 SaaS 积木** |
| **dotLottie 确定性角色层** | `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py lottie-slot <proj> <anim.lottie> --start 2 --duration 12` | 胖虎的花房（`window.__hfLottie` 逐帧同步，合规零静图位移） |
| **本地私有主理人抠像** | `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py host-cutout <in.mp4|jpg> -o <out.webm|png>` | 半只肥猫（本机 CoreML 离线运行，零上传隐私隔离） |
| **封面/前 3 秒多版横评** | `python3 ~/.gemini/config/skills/_video-core/scripts/hf_toolkit.py compare <dirA> <dirB> --at 0.2 --labels A,B --out compare.png` | 全账号（反模板化封面/钩子 A/B 选版） |
| **Canvas/WebGL 洋葱皮轨迹图** | `verify_ship.py <proj> --snapshot --keyframes` 或 `hf_toolkit.py keyframes <proj> --from 2 --to 7` | 全账号（`--ghost` 真渲染残影，配合 `shot_motion.py` 验证真动效） |
| **Studio 实时拖动预览** | `hyperframes preview <proj>` | 全账号（终渲染前实时拖时间轴验高潮卡点） |
