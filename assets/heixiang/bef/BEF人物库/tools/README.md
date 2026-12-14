# 逻辑黑箱 · 可选人物图层

用于 Canvas 2D。与 _video-core/engines/mix.js 的镜头函数共用全片配音时间 t（秒）。不更改其他账号配置、引擎、音色或字幕。项目只需 Node.js 18 或更新版本即可做本地校验，渲染由原工程完成。

## 从素材库接入

从仓库根目录运行以下可选的静态图层检查。Node 工具的目录参数指向 BEF人物库，Python 合成入口的 BEF_HOME 指向它的上一级。

    node assets/heixiang/bef/BEF人物库/tools/check.cjs assets/heixiang/bef/BEF人物库

先在工程复制并修改出镜表。start、end 是全片旁白的绝对秒数，左闭右开。center 是中心横坐标占画宽比例，height 和 bottom 分别是图高、下沿距顶部占画高比例。cut 为 true 直接切入，其余透明素材淡入淡出。B 默认靠底，字幕后画。E 静图只用于预演构图。交付改用动作匹配的场景视频。B 和 F 静态图层只作辅助，底片要有独立动作。F 默认在字幕上方带台座。现有参数按 4∶3 设计，其他比例先预览裁切。镜头中只挂有用的对象。相邻帧无状态依赖。

在浏览器项目中先加载 presenter.js。将用到的 PNG 复制到本地渲染工程的私有 assets 目录，manifest 和 shots 由构建脚本注入。把下列初始化纳入工程现有的素材加载阶段，避免第一帧还没解码。若已有 VFX.shots 函数，只在对应的绘制位置调用 layer。

```js
async function prepare(manifest, shots, W, H) {
  const items = BEF.check(manifest.items, shots, W, H)
  const pictures = new Map()
  for (const id of new Set(shots.map(s => s.id))) {
    const im = new Image()
    im.src = 'assets/' + items.get(id).file
    await im.decode()
    pictures.set(id, im)
  }
  return function layer(ctx, t, background) {
    const s = shots.find(v => t >= v.start && t < v.end)
    if (!s || (s.id[0] === 'E') !== background) return
    BEF.draw(ctx, pictures.get(s.id), items.get(s.id), s, t, W, H)
  }
}
// prepare 的结果赋给 layer 后，在 VFX.shots 的绘制函数内使用
// 先画底片，再 layer(ctx, t, true)，再画图表与标题，
// 然后 layer(ctx, t, false)，最后画 AI 生成标识、出处与字幕。
```

Node 版本可通过 require('./presenter.js') 调用同一套方法，自行传入已解码的图像。W 与 H 使用当前 Canvas 变换后的逻辑宽高。校验器检查文件与图层边界，文字、视线和手势要结合实际底片看。根据旁白重排时码，不沿用示例秒数。
