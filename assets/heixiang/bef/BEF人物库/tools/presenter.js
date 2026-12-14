// Canvas 2D. Time is absolute in seconds. All anchors are normalized to the output.
(function(root){
'use strict'
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
function layout(item,shot,W,H){
 const k=item.id[0],full=k==='E'
 const side=shot.side||item.side
 if(full){
  const scale=Math.max(W/item.width,H/item.height)
  return [(W-item.width*scale)*.7,(H-item.height*scale)*.4,item.width*scale,item.height*scale]
 }
 const h=Math.min((shot.height??(k==='F'?.52:.82))*H,(k==='F'?.39:.49)*W*item.height/item.width)
 const w=h*item.width/item.height
 const x=shot.center??(side==='左侧'?.26:.74)
 const bottom=shot.bottom??(k==='F'?.794:1)
 const box=[x*W-w/2,bottom*H-h,w,h]
 if(!box.every(Number.isFinite)||w<=0||h<=0||box[0]<-1||box[1]<-1||box[0]+w>W+1||bottom>1||(k==='F'&&bottom>.825))throw Error(item.id+' 超过画面或手办字幕安全区')
 return box
}
function check(items,shots,W,H){
 const index=new Map(items.map(x=>[x.id,x]))
 let end=0
 for(const s of shots){
  if(!index.has(s.id)||!Number.isFinite(s.start)||!Number.isFinite(s.end)||s.start<end||s.end<=s.start)throw Error('素材编号或时间段错误 '+s.id)
  end=s.end
  layout(index.get(s.id),s,W,H)
 }
 return index
}
function draw(g,im,item,s,t,W,H){
 if(t<s.start||t>=s.end)return
 const [x,y,w,h]=layout(item,s,W,H),k=item.id[0],dt=t-s.start,p=dt/(s.end-s.start)
 g.save()
 try{
  if(k==='E'){
   const z=1+.04*p
   g.drawImage(im,x*z+.7*W*(1-z),y*z+.38*H*(1-z),w*z,h*z)
   return
  }
  const v=ease(dt/.22),out=ease((s.end-t)/.18)
  g.globalAlpha*=s.cut?1:v*out
  const d=s.cut?0:(1-v)*.022*H
  if(k==='F'){
   const cx=x+w*.5,cy=y+h+d,rx=Math.max(.096*W,w*.63)
   g.save();g.translate(cx,cy)
   for(const [offset,color] of [[.016,'#100e0d'],[.012,'#c49759'],[.009,'#201f20'],[0,'#38332c']]){
    g.beginPath();g.ellipse(0,offset*H,rx,.021*H,0,0,Math.PI*2);g.fillStyle=color;g.fill()
   }
   g.lineWidth=.0014*H;g.strokeStyle='#e9c183';g.stroke()
   g.beginPath();g.ellipse(0,0,rx*.75,.013*H,0,0,Math.PI*2);g.fillStyle='#0b0908ca';g.fill()
   g.restore()
  }
  g.drawImage(im,x,y+d,w,h)
 }finally{g.restore()}
}
const api={layout,draw,check}
if(typeof module==='object'&&module.exports)module.exports=api
else root.BEF=api
})(globalThis)
