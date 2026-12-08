# 胖虎的花房 · 8 套全代码引擎极简 API 速查（`window.VFX`）

> 制作常规胖虎视频时**禁止读取 60–97 KB 的 `engine-ref.html` 原版大文件**。直接由 `scaffold_video.py --profile panghu --style <风格>` 自动拷贝 `core.js` + 对应 `engine.js`，模型只需编写 `assets/act01.js`..`actNN.js`（每文件 **≤220 行**）。

## 通用底座 `window.VFX`
- `L = VFX.layout(ctx)`（自动适配 `9:16` / `16:9` 安全区）、`clamp / lerp / invLerp / easeOutCubic / easeOutBack / spring / hash / mulberry32 / roundRect / drawOdometer / drawStampSlam / registerAct`

## 8 套胖虎风格 `window.VFX.style`

| 风格 ID | 定位 | 拿手 API（零黑金、零代码字、100% 隔离主号） |
|---|---|---|
| **`comic-history`** | 商战脱口秀纸偶漫画 | `drawBackdrop(ctx,L)` · `drawPanel(ctx,x,y,w,h,bg,rot)` · `drawPuppet(ctx,x,y,{scale,color,armL,armR,mood:"smug"\|"shock"\|"angry",label})` · `drawBubble(ctx,cx,cy,text,p,{color})` · `drawStamp(...)` |
| **`rubber-hose`** | 1930s 魔性吐槽动画 | `drawBackdrop(ctx,L,lt,gt)` · `beatBounce(t,bpm)` · `drawHoseLimb(ctx,x1,y1,x2,y2,bend,lw)` · `drawPieEyes(ctx,cx,cy,gap,r,lookX)` · `drawToonProp(ctx,cx,cy,w,h,t,label,{fill,accent})` |
| **`pixel-rpg`** | 16位像素打怪财经 | `drawBackdrop(ctx,L,lt,gt)` · `drawRpgBox(ctx,x,y,w,h)` · `drawHpBar(ctx,x,y,w,h,ratio,label,valText,col)` · `drawPixelSprite(ctx,cx,cy,grid,palette,px)` · `drawDamagePop(ctx,x,y,text,p,col)` |
| **`isometric-picture-book`** | 等距绘本微缩剧场 | `drawBackdrop(ctx,L)` · `iso(cx,cy,x,y,z,sc)` · `drawIsoBlock(ctx,cx,cy,x,y,z,dx,dy,dz,colors,sc,a)` · `drawMiniPerson(ctx,cx,cy,x,y,z,col,sc,bob)` · `drawGroundTitle(ctx,cx,cy,text,p,col,sz)` |
| **`ipad-sketch`** | 旗舰奶油纸平板速写 | `drawBackdrop(ctx,L)` · `drawRisoCard(ctx,x,y,w,h,pastel,p,rot)` · `drawPencilPath(ctx,pts,p,col,lw)` · `drawStylus(ctx,x,y,ang)` · `drawHandLabel(ctx,x,y,text,sz,col,align)` |
| **`stick-explainer`** | 物理火柴人传导链 | `drawBackdrop(ctx,L)` · `drawStickMan(ctx,x,y,{scale,accent,wave,lean,label})` · `drawPulseChain(ctx,pts,pulsePos,col)` |
| **`marker-paper`** | 三色马克笔撕纸算账 | `INK` (`black/blue/red`) · `drawBackdrop(ctx,L)` · `drawMarkerLine(ctx,x1,y1,x2,y2,p,col,lw)` · `drawEquationRow(ctx,x,y,left,right,p,{leftColor,rightColor})` · `drawPeelCorner(ctx,L,p)` |
| **`sketchnote`** | 点阵纸速写海报 | `drawBackdrop(ctx,L)` · `drawBoilBox(ctx,x,y,w,h,gt,accent)` · `drawHighlightWash(ctx,x,y,w,h,p,col)` · `drawSketchNode(ctx,x,y,w,h,title,body,gt,p,washCol)` |

> 若单幕需做更复杂的定制角色或场景，可在对应 `actXX.js` 内局部扩展（严守单文件 **≤220 行**）。
