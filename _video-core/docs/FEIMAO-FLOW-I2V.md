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

## 二、每期镜头配额与防断层节奏（既不割裂、也不为动而动）

一条 3–5 分钟（≤300 秒）半只肥猫正片（同时覆盖 `16:9 · 30fps` 横版与 `4:3 · 24fps` 商业正片），按「节奏防断层 + 服务叙事」分层配比：

1. **核心硬件真运动镜头（推荐每期 12–16 条 Flow `.mp4`，覆盖约 35%–50% 全片时长）**：
   - **节奏防断层硬标**：正文任意连续「非真运动」段落**不超过 15–18 秒**，避免出现“前 5 秒电影、后 20 秒掉回静态图表”的割裂感与大量 `visual-qc` 静止告警。
   - 覆盖：开场黄金定场、托盘/晶圆抽出、机盖打开、芯片多层爆炸拆解、液冷/光路机械动作、中段转场换景、高潮收束。
   - **选 4s / 6s / 8s 原生长度**，严禁把一条 4 秒视频硬拉慢放成 12 秒，且 `data-duration` 绝不超过视频实际时长（杜绝尾帧定格冻结）。
2. **纯算账 / 因果对比段（占全片 50%–65%）**：
   - 当口播在讲关键数字账本、结构比例或商业逻辑对比时，**保持干净黑底动态数据图，绝不为了凑时长而在底下硬塞无关的旋转机械视频打架**；
   - 砍掉大块圆角红框与多行清单（如 4 行文字列表），用短而碎的 4–6 秒真运动特写把长解释打断，保持全片呼吸感。
   - 严禁在静态硬件图上只叠几道光束/呼吸光/飘点冒充视频。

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

### 第 4 步：双画幅一键标准化 + 抽帧排畸变 + HTML 渲染前硬门禁
运行本机标准化脚本（同时支持 `feimao-3d` 与 `feimao-bef` 双画幅；自动剥离杂音 `-an`、锁定恒定帧率、导出首/中/尾质检帧）：

```bash
# 16:9 横版正片（1920×1080 · 30fps · 默认 cover 满屏）
python3 "$HOME/.gemini/config/skills/_video-core/scripts/prep_flow_clip.py" \
  "<下载的原始mp4>" --profile feimao-3d \
  --out "$PROJECT/assets/clips/flow_01_tray.mp4" \
  --start 0.60 --thumbs "$PROJECT/review/flow_thumbs"

# 4:3 商业正片（1920×1440 · 24fps · 默认 pad 纯黑 56px 羽化融边，不硬裁左右机械臂/端口）
# 若该镜背景偏灰/非纯黑影棚，改传 --fit cover 铺满防黑边缝
python3 "$HOME/.gemini/config/skills/_video-core/scripts/prep_flow_clip.py" \
  "<下载的原始mp4>" --profile feimao-bef \
  --out "$PROJECT/assets/clips/flow_01_foup.mp4" \
  --start 0.50 --thumbs "$PROJECT/review/flow_thumbs"
```

- **抽帧排畸变**：必须 `read_file` 抽查 `$PROJECT/review/flow_thumbs/` 首/中/尾帧，确认**无畸变融化、无伪字、黑棚底未发灰**才入库；不合格立刻在 Flow 重生成该镜。
- **渲染前 HTML 硬门禁（每次渲染前必跑）**：
  ```bash
  python3 "$HOME/.gemini/config/skills/_video-core/scripts/prep_flow_clip.py" \
    --verify-html "$PROJECT/index.html" --profile feimao-3d   # 或 feimao-bef
  ```
  自动拦截：缺文件、视频实际时长短于 `data-duration`（尾帧冻结）、帧率错配（24 vs 30）、混用禁用旧工艺文件名；同时汇报全片 Flow 占比与最长非视频静停跨度。

### 第 5 步：接入 `visual-plan.json` 与 HyperFrames Track 1（极简无框叠字铁律）
1. **`visual-plan.json` 登记**：
   - 整段纯运动镜头设 `"route": "footage"`，`assets` 写入 `"assets/clips/flow_01_tray.mp4"`（若同时留底材校验可保留首帧 JPG 路径）；
   - 文件名与路径严禁含 `blender / cycles / d1`。
2. **`index.html` Track 1 挂载（置于 `z-index: 5`，`stage` 透明层在 `z-index: 15`）**：
   ```html
   <video id="v-flow-01" class="clip" src="assets/clips/flow_01_tray.mp4"
          data-start="0.60" data-duration="6.00" data-track-index="1"
          style="z-index:5; object-fit:cover;" muted></video>
   ```
3. **`actNN.js` 对应时间窗清屏透出视频 + 极简叠字铁律**：
   - **Flow 真运动镜头上只允许「柔和局部暗幕 + 最多 1 组极简无框大字/核心数字」**，严禁叠细圆环、装饰引线网、大块圆角红框、多行清单或多余光束扫光干扰硬件本体运动。
   ```js
   if (t >= 0.60 && t < 6.60) {
     g.clearRect(0, 0, S.W, S.H); // 必须 clearRect，严禁 clearBlack 盖住底层视频！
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
