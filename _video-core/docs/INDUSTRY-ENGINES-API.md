# 产业视频 7 大预置视觉引擎 · 极简 API 速查表（`window.VFX`）

> 所有引擎由 `scaffold_video.py` 自动拷贝为 `assets/core.js` + `assets/engine.js`，**禁止重抄底层代码**。模型只编写 `assets/act01.js`..`actNN.js`（每文件 **≤220 行**，不限总时长，短片 4 幕，长片自动按 ~18–24s 切分多幕）。

## 一、公共底座 `window.VFX` (`assets/core.js`)
- 数学/缓动：`clamp(v,a,b)` / `lerp(a,b,t)` / `invLerp(a,b,v)` / `easeOutCubic(t)` / `easeInOutCubic(t)` / `easeOutBack(t)` / `spring(t)` / `hash(n)` / `mulberry32(seed)`
- 画幅安全区：`const L = VFX.layout(ctx)` → `{ W, H, cx, cy, safeL, safeR, safeT, safeB, stageW, stageH, sc, isWide, isTall }`
- 通用 2.0 升级件：
  - `VFX.roundRect(ctx, x, y, w, h, r)`
  - `VFX.drawOdometer(ctx, x, y, "854亿", progress, { size: 116, color })`（机械里程表滚轮大数）
  - `VFX.drawStampSlam(ctx, cx, cy, "实证", progress, { color, rot, size })`（迪士尼物理砸章 + 冲击波环）
  - `VFX.drawWarmArchiveCard(ctx, x, y, w, h, title, lines, hlProgress, { rot, hlIndex })`（2.5D 倾斜暖纸档案卡 + 金色荧光笔）
  - `VFX.drawHalfCatBadge(ctx, cx, cy, scale, nodRad)`（极简铜金半只肥猫徽标）
- 多幕注册：`VFX.registerAct({ id, label, start, end, transition: "fade"|"cut", draw(ctx, lt, gt, p) {} })`

## 二、7 套引擎 `window.VFX.style` 速查

| 风格 ID | 推荐题材 | 核心 API（全部已适配 3:4 / 9:16 / 16:9） |
|---|---|---|
| **`news-blackgold`** (S1) | 财报硬账 / 重磅快讯 | `drawBackdrop(ctx,L,lt,gt)` · `drawHeroCard(ctx,x,y,w,h,title,bigVal,sub,p,{accent})` · `drawCompareBars(ctx,x,y,w,items,p)` · `drawFlowPipe(ctx,x1,y1,x2,y2,t,col)` · `drawLowerThird(ctx,L,tag,headline,a)` |
| **`factory-3d`** (S2) | 产能 / 产线 / 制造龙头 | `drawBackdrop(ctx,L,lt,gt,{coolShift})` · `makeCamera(L,pos,target,fov)` · `createScene3D(ctx,cam)` → `.addBox / .addCylinder / .addSawtoothFactory / .addRobotArm / .addChipStack / .render()` · `drawCalloutBadge(ctx,x,y,title,val,accent)` |
| **`editorial-collage`** (S3) | 公告掀底牌 / 隐形冠军 | `drawBackdrop(ctx,L,lt,gt,{panX})` · `drawTornPaper(ctx,x,y,w,h,fill,seed,rot)` · `drawTape(ctx,cx,cy,w,h,rot)` · `drawPushpin(ctx,x,y,col)` · `drawRedString(ctx,x1,y1,x2,y2,p)` · `drawHighlighter(ctx,x,y,w,h,p)` · `drawHandCircle(ctx,cx,cy,rx,ry,p)` · `drawHeadlineStrip(ctx,x,y,text)` |
| **`physics-sandbox`** (S4) | 行业洗牌 / 供需缺口 | `drawBackdrop(ctx,L)` · `getGalton({cx,topY,floorY,numBalls,winnerIndices})`（惰性缓存）· `drawGaltonBoard(ctx,sim,simT)` · `drawGear(ctx,cx,cy,r,teeth,ang,fill,rim,label)` · `drawSeesaw(ctx,cx,cy,w,tilt,leftLabel,rightLabel)` · `drawMarble(ctx,x,y,r,main,light,dark)` |
| **`exploded-hardware`** (S5) | 芯片/服务器/硬件拆解 | `drawBackdrop(ctx,L)` · `isoProj(cx,cy,x,y,z,yaw,pitch,sc)` · `drawIsoSlab(...)` · `drawLayerBase / drawLayerPCB / drawLayerCopperPlate / drawLayerLid` · `drawCallout(ctx,ax,ay,lx,ly,title,sub,accent,alignRight,a)` |
| **`geo-tactical-map`** (S6) | 全球供应链 / 出海版图 | `drawBackdrop(ctx,L,lt,gt,{cam})`（深海战术图+洋流粒子+等高线+扫描光）· `mapToScreen(L,mx,my,cam)` · `drawMapPillar(ctx,L,cam,mx,my,h,w,colors,label,val)` · `drawRouteArc(ctx,L,cam,a,b,p,{color,dashed,showDot})` · `drawVesselOnArc(ctx,L,cam,a,b,u,{kind:"ship"|"plane",color,lift})` · `drawGlassPanel(ctx,x,y,w,h,accent,a)` · `drawRadarPulse(ctx,L,cam,mx,my,t,col,label)` |
| **`boardgame-diorama`** (S7) | 巨头商战 / 格局抢地盘 | `drawBackdrop(ctx,L)` · `boardIso(cx,cy,gx,gy,tileS)` · `drawBoard(ctx,cx,cy,tileS,getTileStyle)` · `drawClayTile(...)` · `drawClayPawn(ctx,x,y,sc,main,light,dark,crowned)` · `drawClayCoin(ctx,x,y,rx,ry,thick,isGold)` · `drawChanceCard(ctx,cx,cy,tag,headline,bigVal,p)` · `PAL` |
