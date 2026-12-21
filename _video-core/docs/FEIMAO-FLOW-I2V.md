# 半只肥猫｜Google Flow 首尾帧真运动流水线（0 额外费用 · 全自动）

> **目标**：彻底终结「黑棚写实 3D 图锁死不动、只靠上层几道光/粒子假动」与「Blender / Three.js 代码捏硬件回退塑料味」两大痛点。  
> **核心链路**：`内置生图（Nano Banana）出无字黑棚写实首帧/尾帧` → `Antigravity 内置 browser 子代理自动操作 Google Flow（消耗现有 Google AI Ultra/Pro 自带月度积分，0 额外花费）生成真运动 .mp4` → `prep_flow_clip.py 标准化为 1080p 30fps 静音底片` → `HyperFrames Track 1 挂载 + 透明 Canvas 叠极简大字/字幕/配音`。

---

## 一、零额外费用前提与账号核实（2026-12-21 已实测）

- **平台入口**：`https://flow.google.com/`（旧入口 `https://labs.google/fx/tools/flow` 自动跳转至此）
- **实测账号状态**：内置浏览器已登录用户 Google AI **ULTRA** 账号，自带月度 **Google Flow 点数**（实测余额 `10,050` 点，按月自动重置），**不调用外部付费 API，不额外扣费**。
- **支持模式与模型（模式 → 影片 → 影格）**：
  - **影格（Frames）**：支持 `開始`（单首帧起动）或 `開始 ⇄ 結束`（首尾帧精确形态过渡）。
  - **默认主力模型**：**`Veo 3.1 - Lite`**（`16:9`，可选 `4s / 6s / 8s`；实测每次出 2 条仅耗 `10` 点 ≈ **单条 5 点**，性价比最高，适合 90% 的镜头推轨、机械抽拉、开盖、环绕）。
  - **高难首尾帧升级模型**：**`Omni 1.2 Flash`**（`16:9`，`720p 8s` 出 2 条耗 `48` 点 ≈ **单条 24 点**，适合复杂首尾帧结构拆解/组装）。
- **硬性红线**：
  - **绝不点击任何购买积分/升级套餐/支付按钮**；若 Flow 积分耗尽或页面要求重新登录，立刻暂停并通知用户处理。
  - **绝不把带字幕、带数字、带 UI 框的图送进 Flow**——送进 Flow 的首帧/尾帧必须 100% 是**纯黑棚无字写实硬件原图**。

---

## 二、每期镜头配额与分工（避免铺张浪费与节奏失衡）

一条 3–5 分钟（≤300 秒）半只肥猫横版正片，按镜头职责分层生产：

1. **核心硬件真运动镜头（每期 8–14 条 Flow `.mp4`，占全片 50%–70% 视觉时长）**：
   - 覆盖：开场黄金定场、托盘/晶圆抽出、机盖打开、芯片多层爆炸拆解、液冷/光路机械动作、高潮收束。
   - **选 4s / 6s / 8s 原生长度**，严禁把一条 4 秒视频硬拉慢放成 12 秒（杜绝插帧鬼影与机械迟钝）。
2. **中短程多状态写实切镜 + 光学放大镜 / 机理图（占全片 30%–50%）**：
   - 仅用于需要读精确大数字、结构对比、数据账本的段落；底材仍为无字黑棚写实图，配合 `drawLoupe` 放大镜、多状态快速切换或纯黑极简大字，**严禁在静态硬件图上只叠几道光束/呼吸光/飘点冒充视频**。

---

## 三、全自动 5 步执行 SOP（全部由 Antigravity + `browser` 子代理完成）

### 第 1 步：产出并通过「无字黑棚写实首帧（及可选尾帧）」
- 保持六期实物查证标准，用内置生图（Nano Banana）生成 16:9 无字黑棚写实原图，存入 `$PROJECT/assets/img/flow_<id>_start.jpg`（需要首尾帧控制时，用同机位编辑生成 `flow_<id>_end.jpg`）。
- 最难镜头原图照常先过 `feimao_review.py --plate ...` 与 `review/first-plate.json` 质感对照，确认金属/铜/硅片质感无塑料感、无伪字后再送 Flow。

### 第 2 步：暂存首尾帧到 `browser_sandbox/uploads/`
- 按浏览器沙箱规则，把当批要生成的首帧/尾帧拷贝为**单段文件名**放入当前会话的：
  `<Artifact Directory>/browser_sandbox/uploads/<filename>.jpg`
- 每次传给 `browser` 子代理只传裸文件名 `<filename>.jpg`。

### 第 3 步：派 `browser` 子代理自动操作 Google Flow 生成并下载 `.mp4`
给 `browser` 子代理的明确操作清单（默认 `Model: "flash"`）：
1. 打开 `https://flow.google.com/`，新建或进入本期专属项目（如 `Feimao-<选题>`）；
2. 切换 **`模式 → 影片`**，**`影片類型 → 影格`**；
3. 上传首帧到 **`開始`** 槽位（若有尾帧则上传到 **`結束`** 槽位）；
4. 打开设置面板：比例选 **`16:9`**、时长按口播窗口选 **`4s / 6s / 8s`**、模型默认选 **`Veo 3.1 - Lite`**（仅复杂首尾帧变形切 **`Omni 1.2 Flash`**）；
5. 输入英文/简洁物理运动提示词（遵循下方第四节写法），点击生成并等待完成；
6. 对生成的 2 个候选结果逐一预览检查（剔除明显形变/融化/穿模/伪字版本），下载最优版本原始 `.mp4`。

### 第 4 步：一键标准化成 HyperFrames 原生 1080p 30fps 静音底片
运行本机标准化脚本（自动升采至 `1920×1080`、锁定原生 `30 fps`、`yuv420p`、剥离模型自带杂音 `-an`、自动按口播窗口裁剪并输出核验抽帧）：

```bash
python3 "$HOME/.gemini/config/skills/_video-core/scripts/prep_flow_clip.py" \
  "<下载的原始mp4>" \
  --out "$PROJECT/assets/clips/flow_01_tray.mp4" \
  --start 0.60 \
  --trim-end 6.0 \
  --thumbs "$PROJECT/review/flow_thumbs"
```

- 抽查 `$PROJECT/review/flow_thumbs/` 里的首/中/尾原图帧，确认**无畸变、无融化、无伪字、黑棚纯黑底未发灰**才入库；不合格立刻在 Flow 重生成该镜，不带病入片。

### 第 5 步：接入 `visual-plan.json` 与 HyperFrames Track 1
1. **`visual-plan.json` 登记**：
   - 整段纯运动镜头设 `"route": "footage"`，`assets` 写入 `"assets/clips/flow_01_tray.mp4"`（若同时留底材校验可保留首帧 JPG 路径）；
   - 文件名与路径严禁含 `blender / cycles / d1`。
2. **`index.html` Track 1 挂载（置于 `z-index: 5`，`stage` 透明层在 `z-index: 15`）**：
   ```html
   <video id="v-flow-01" class="clip" src="assets/clips/flow_01_tray.mp4"
          data-start="0.60" data-duration="6.00" data-track-index="1"
          style="z-index:5; object-fit:cover;" muted></video>
   ```
3. **`actNN.js` 对应时间窗清屏透出视频**：
   ```js
   if (t >= 0.60 && t < 6.60) {
     g.clearRect(0, 0, S.W, S.H); // 必须 clearRect，严禁 clearBlack 盖住底层视频！
     // 只在暗部安全区叠极简无框大字或核心数，绝不加光束/扫光干扰真实运动
     S.drawSideScrim(g, "left", 0.55);
     S.drawText(g, "72 颗 GPU", 160, 320, { size: 96, weight: 900, align: "left", shadow: true });
     return;
   }
   ```

---

## 四、Google Flow 工业硬件提示词铁律（防形变 / 防塑料 / 防伪字）

1. **只描述真实物理运动与机位，绝不重写物体外观**（外观已由首帧锁定）：
   - 好写法：`Locked dark studio lighting. The brushed aluminum server compute tray smoothly slides forward out of the rack along precision steel rails, stopping firmly at full extension. Subtle slow dolly-in camera movement. Physically accurate metallic reflections, deep pure black studio void background. No text, no HUD, no glowing neon lines, no morphing.`
   - 坏写法：不要写 `cyberpunk glowing blue energy beams, floating holographic charts, dramatic explosions`（会把写实硬件毁成廉价科幻特效）。
2. **单镜头只做一个清晰物理动作**：一次只做「滑出 / 开盖 / 向上分层展开 / 缓慢绕拍推近」中的一个，动作干净利落，止挡清晰。
3. **强制封口尾缀（每条必带）**：
   `Pure black studio background, consistent brushed metal and matte dark hardware materials, physically plausible rigid-body mechanical motion, no text, no labels, no neon glow, no morphing artifacts.`

---

## 五、异常回退与红线

- **Flow 积分不足或登录过期**：立刻停止并如实报告用户，严禁自行充值/购买积分，也严禁偷偷切回 Blender/Three.js 塑料素模或“静图飘光”敷衍。
- **单镜多次生成仍有物理畸变**：可拆成更短的 `4s` 单动作，或用同机位「闭态/开态」两张写实图配合分件透明层轨道位移承接，绝不把融化畸变的 AI 视频混进成片。
