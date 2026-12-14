const {createCanvas,GlobalFonts,Path2D}=require('@napi-rs/canvas'),fs=require('fs'),{once}=require('events')
if(fs.existsSync('pf.ttf'))GlobalFonts.registerFromPath('pf.ttf','PF');else if(fs.existsSync('/System/Library/Fonts/PingFang.ttc'))GlobalFonts.registerFromPath('/System/Library/Fonts/PingFang.ttc','PF');else GlobalFonts.registerFromPath('../字体/heavy.otf','PF')
const D=JSON.parse(fs.readFileSync('sync.json')),W=1920,H=1440,cv=createCanvas(W,H),PI=Math.PI,TAU=2*PI,cos=Math.cos,sin=Math.sin
let c=cv.getContext('2d'),a,t,T,i,u,J
const G='#edc47f',Y='#ffe4b1',F='#fffaf0',L='#c2baae',B='#a2d7fa',R='#fa9289',P='#c4b1f6',K='#100f10'
const clamp=x=>Math.min(1,Math.max(0,x)),sm=x=>clamp(x)**2*(3-2*clamp(x)),q=(n,d=.58,delay=0)=>sm((t-(a.ts[n]??0)-delay)/d),go=(st,d=.6)=>sm((t-st)/d),mix=(x,y,r)=>x+(y-x)*r
function save(fn){c.save();fn();c.restore()}
function alpha(v,fn){if(v>.001)save(()=>{c.globalAlpha*=Math.min(v,1);fn()})}
function at(x,y,z,fn,r=0){save(()=>{c.translate(x,y);if(r)c.rotate(r);c.scale(z,z);fn()})}
function enter(v,x,y,fn){alpha(v,()=>at(x,y+22*(1-v),.93+.07*v,fn))}
function ramp(x,y,X,Y,...colors){let gr=c.createLinearGradient(x,y,X,Y);colors.forEach((k,i)=>gr.addColorStop(i/(colors.length-1),k));return gr}
const grad=(y,h,...k)=>ramp(0,y,0,y+h,...k),metal=(y,h)=>grad(y,h,'#a8804a','#f2ce8d','#fff9df','#c9a366','#81572b','#ddb47e')
function paint(f,b,w=1){if(f){c.fillStyle=f;c.fill()}if(b){c.strokeStyle=b;c.lineWidth=w;c.stroke()}}
function rect(x,y,w,h,r,f,b,d=1){if(w<=0||h<=0)return;c.beginPath();c.roundRect(x-w/2,y-h/2,w,h,Math.min(r,w/2,h/2));paint(f,b,d)}
function poly(arr,f,b,w=1){c.beginPath();for(let j=0;j<arr.length;j+=2)c.lineTo(arr[j],arr[j+1]);c.closePath();paint(f,b,w)}
function line(x,y,X,Z,k,w=1){c.beginPath();c.moveTo(x,y);c.lineTo(X,Z);paint(null,k,w)}
function path(d,k,w=1,fill){let p=new Path2D(d);if(fill){c.fillStyle=fill;c.fill(p)}if(k){c.lineWidth=w;c.strokeStyle=k;c.stroke(p)}}
function oval(x,y,r,h,f,b,w){c.beginPath();c.ellipse(x,y,r,h,0,0,TAU);paint(f,b,w)}
function dot(x,y,r,k){oval(x,y,r,r,k)}
function arc(x,y,r,start,end,k,w){c.beginPath();c.arc(x,y,r,start,end);paint(null,k,w)}
function glow(x,y,r,col,op=.5){alpha(op,()=>{let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(.35,col+'66');g.addColorStop(1,col+'00');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)})}
GlobalFonts.registerFromPath('../字体/heavy.otf','Heavy')
const {loadImage}=require('@napi-rs/canvas'),logos={},pics=[],dict={}
const logoNames='豆包 doubao 千问 qwen DeepSeek deepseek 混元 hunyuan 文心 wenxin 智谱 zhipu MiniMax minimax Kimi kimi 火山引擎 volcengine 百度智能云 baiducloud 华为云 huaweicloud 腾讯云 tencentcloud 阿里云 alibabacloud 英伟达 nvidia 华为昇腾 huawei 华为 huawei Claude claude OpenAI openai Anthropic anthropic HuggingFace huggingface OpenRouter openrouter 字节跳动 bytedance 微软 microsoft Meta meta AWS aws Gemini gemini 谷歌云 googlecloud Azure azure xAI xai 阿里 alibaba 腾讯 tencent 百度 baidu 谷歌 google Seedance bytedance'.split(' ')
for(let j=0;j<logoNames.length;j+=2)dict[logoNames[j]]=logoNames[j+1]
async function preload(){
 for(let name of fs.readdirSync('icons'))if(name.endsWith('.svg'))logos[name.slice(0,-4)]=await loadImage(fs.readFileSync('icons/'+name))
}
const shadow=(fn,r=18,d=9,k='#00000080')=>save(()=>{c.shadowColor=k;c.shadowBlur=r*2;c.shadowOffsetY=d*2;fn()})
function text1(s,x,y,z=30,k=F,w=880,h=true,al='center',space=0){
 c.font=(h?'900 ':'600 ')+z+'px '+(h?'Heavy':'PF');c.textAlign=al;c.textBaseline='middle';c.fillStyle=k
 if(space)c.letterSpacing=space+'px'
 c.fillText(s,x,y-(h?.04:.0)*z,w)
 if(space)c.letterSpacing='0px'
}
function light(s,x,y,z=22,k=L,w=840,al='center'){text1(s,x,y,z,k,w,false,al)}
function gold(s,x,y,z=50,w=840,al='center'){text1(s,x,y,z,grad(y-z*.44,z*1.01,'#fff0ce','#f2d497','#dcaa56'),w,true,al)}
function title(s,y=111,z=49,k=F,w=848){shadow(()=>text1(s,480,y,z,k,w),9,4)}
function tag(s,x,y,k=Y,z=19,w=0){c.font='600 '+z+'px PF';w=w||c.measureText(s).width+37;rect(x,y,w,z+17,22,'#1e1914e6',k+'81',1);light(s,x,y,z,k,w-15)}
function cite(s,y=592){light(s,480,y,16,'#bbb2a5',829)}
function spr(v,x,y,fn){if(v<=0)return;alpha(Math.min(1,v*2),()=>at(x,y+(1-v)*20,.81+.19*v+.072*sin(v*PI),fn))}
function cap(v,fn){alpha(v,()=>at(480,326,.98+.02*v,()=>{c.translate(-480,-326);fn()}))}
const fade=(v,fn)=>alpha(1-sm(v*1.55),fn),turn=(v,fn)=>alpha(sm((v-.34)*1.52),fn)
function slide(v,fn,fy=350){at(0,-v*fy,1,fn)}
let cache={}
function bake(id,w,h,fn,scale=2){
 if(!cache[id]){let ref=c,can=createCanvas(Math.ceil(w*scale),Math.ceil(h*scale));c=can.getContext('2d');c.scale(scale,scale);c.lineJoin=c.lineCap='round';c.translate(w/2,h/2);fn();c=ref;cache[id]=can}
 c.drawImage(cache[id],-w/2,-h/2,w,h)
}
let seed=41,rand=()=> (seed=seed*16807%2147483647)/2147483647
function bg(){
 at(480,360,1,()=>bake('bg',960,720,()=>{
 rect(0,0,960,720,0,'#100e0d');glow(25,-133,677,'#493c28',.36);glow(-300,116,527,'#403834',.1)
 for(let j=0;j<75000;j++)dot(rand()*960-480,rand()*720-360,.47,'#eedfc00a')
 }))
}
function photo(j,amt=.36){
 if(!amt)return
 const img=pics[j>>2];if(!img)return
 const r=j%4,sw=img.width/2,sh=img.height/2,ww=sw*.966,hh=Math.min(sh*.964,ww*.75)
 alpha(amt,()=>c.drawImage(img,sw*(r%2+.5)-hh*2/3,sh*(Math.floor(r/2)+.5)-hh/2,hh*4/3,hh,0,0,960,720))
}
function edge(){
 at(480,360,1,()=>bake('vig',960,720,()=>{
 let v=c.createRadialGradient(0,-18,225,0,-18,642);v.addColorStop(0,'#08060900');v.addColorStop(1,'#080608ad');rect(0,0,960,720,0,v)
 rect(0,269,960,182,0,grad(178,182,'#0c0a0900','#0b09095c','#090808d1','#090808fa'))
 }))
}
function pane(x,y,w,h,hot=0,kind=0,r=21){
 let pad=46
 at(x,y,1,()=>bake('p'+[w,h,kind,r].join('/'),w+pad*2,h+pad*2,()=>{
 let box=(k,s,d)=>rect(0,0,w,h,r,k,s,d)
 const paint=kind===1?['#292725d9','#201e1dd9','#191716db']:kind===2?['#383128f7','#2b251ff7','#1c1816f9']:kind===3?['#302321f5','#211718f3','#1b1314f9']:['#302b23','#221f1a','#181511']
 if(kind!==1)shadow(()=>box('#120f0ee3'),12,9,'#0000009e')
 box(grad(-h/2,h,...paint),grad(-h/2,h,kind===1?'#ffffff34':'#ffffff55','#ffffff21','#ffffff1c'),1.2)
 box(ramp(-w*.47,-h*.5,w*.48,h*.5,'#fff1c90a','#ffffff00','#08060723'))
 if(kind!==1){rect(0,-h/2+3,w-2*r,1.2,.5,ramp(-w*.37,0,w*.39,0,'#fffbd400','#fffbd41d','#fffbd400'))}
 },1.7))
 alpha(hot,()=>{rect(x,y,w,h,r,'#e7ac3307',grad(y-h/2,h,'#fff3d0','#efce97','#f5d89f'),2.9);rect(x,y,w+5,h+5,r+2,null,'#ffda8c1c',4)})
}
function emblem(s,x,y,size,k=F){
 let m=logos[dict[s]||s];if(m){c.drawImage(m,x-size/2,y-size/2,size,size);return}
 if(['你和我','企业','投资人','大厂'].includes(s)){at(x,y,size/48,()=>{
 if(s==='你和我'){dot(0,-10,9,k);rect(0,11,34,16,8,k)}
 else if(s==='企业'){poly([-19,17,-19,-8,-7,-1,-7,-10,6,-1,10,-18,16,-18,19,17],k);for(let u=-1;u<=1;u++)rect(u*10,8,5,6,0,K)}
 else if(s==='投资人'){oval(0,0,20,20,null,k,2);text1('¥',0,1,29,k)}
 else{for(let n=-1;n<=1;n++){let h=n?26:38;rect(n*14,18-h/2,12,h,1,k);for(let m=0;m<3;m++)rect(n*14,12-m*7,6,2,0,K)}}
 });return}
}
function tile(x,y,w,h,s,hot=0,op=1,sub='',mark=s,sz=0){
 alpha(op,()=>{pane(x,y,w,h,hot,0,Math.min(22,h*.147));let e=Math.min(h*.36,w*.34),f=sz||Math.min(37,h*.245)
 if(mark){emblem(mark,x,y-h*(sub?.231:.162),e);text1(s,x,y+h*(sub?.059:.208),f,F,w*.89)}
 else text1(s,x,y-(sub?h*.12:0),f,F,w*.87)
 if(sub)light(sub,x,y+h*(mark?.318:.207),Math.min(20,h*.156),L,w*.91)
 })
}
function brand(s,x,y,z=30,k=F,mark=s,w=380){
 emblem(mark,x,y,z*1.12);text1(s,x+z*.86,y,z,k,w,true,'left')
}
function bank(y,h=168,w=914,x=480){pane(x,y,w,h,0,1,24)}
function flow(x,y,X,Z,p=1,w=6,col=G,broken=false,arrow=true){
 if(p<=0)return
 const dx=X-x,dy=Z-y,l=Math.hypot(dx,dy),n=l*clamp(p),head=arrow?Math.min(n*.37,Math.max(11,w*.77)):0
 if(l<2)return
 at(x,y,1,()=>{
 if(broken)c.setLineDash([7,9])
 c.lineCap='butt';let h=n-head
 line(0,0,h+.8,0,broken?col+'88':ramp(0,-w/2,0,w/2,col+'a0',col,col+'ba'),w)
 if(!broken)for(let j=(T*115)%45;j<h;j+=45){glow(j,0,Math.min(21,w*1.1+5),col,.68);dot(j,0,Math.min(w*.26+1,3.3),F)}
 if(arrow){let b=Math.max(7,w*.8);poly([n,0,h,-b,h,b],broken?col+'99':col)}
 if(!broken)glow(n,0,15,col,.65)
 },Math.atan2(dy,dx))
}
function route(x,y,X,Y,p=1,w=3,col=G,bend=.5){
 let m=mix(y,Y,bend),d=Math.sign(X-x),b=Math.sign(Y-y),r=Math.min(15,Math.abs(m-y),Math.abs(Y-m),Math.abs(X-x)*.5)
 if(!r)return flow(x,y,X,Y,p,w,col)
 let v=[ [x,y],[x,m-b*r] ]
 for(let l=1;l<=9;l++){let a=l*PI/18;v.push([x+d*r*(1-cos(a)),m+b*r*(sin(a)-1)])}
 v.push([X-d*r,m]);for(let l=1;l<=9;l++){let a=l*PI/18;v.push([X+d*r*(sin(a)-1),m+b*r*(1-cos(a))])}
 v.push([X,Y]);let length=0,ls=[0]
 for(let j=1;j<v.length;j++){length+=Math.hypot(v[j][0]-v[j-1][0],v[j][1]-v[j-1][1]);ls.push(length)}
 function sample(h){let j=ls.findIndex(n=>n>=h);if(j<=0)return j===0?v[0]:v.at(-1);return v[j].map((n,k)=>mix(v[j-1][k],n,(h-ls[j-1])/(ls[j]-ls[j-1])))}
 let h=length*p
 c.beginPath();c.moveTo(x,y);for(let j=1;j<v.length&&ls[j]<h;j++)c.lineTo(...v[j]);c.lineTo(...sample(h));paint(null,col,w)
 for(let l=(T*133)%50;l<h;l+=50){let xy=sample(l);glow(...xy,9,col,.75);dot(...xy,2.1,F)}
 if(p>=.99)poly([X,Y,X-7,Y-b*11,X+7,Y-b*11],col);else glow(...sample(h),13,col)
}
const capcache=new Map()
function caption(s){
 if(capcache.has(s))return capcache.get(s)
 const tile=createCanvas(1920,192),g=tile.getContext('2d')
 g.scale(2,2);g.textAlign='center';g.textBaseline='middle'
 g.font='900 32px Heavy';g.letterSpacing='1.0px'
 const w=g.measureText(s).width
 if(w>923)throw Error('字幕超宽 '+s+' '+w)
 g.fillStyle='#fffdf8'
 g.shadowColor='rgba(0,0,0,.86)';g.shadowBlur=8;g.shadowOffsetY=3
 const match=/(?:[\d,]+(?:\.\d+)? *(?:亿多|亿美元|亿元|万|亿|倍|周|纳米|%|℃)|高带宽内存|多重图形化|光模块|液冷|谁在买单|免费|东数西算|卡脖子|训练|推理|光刻机|先花钱|后赚钱)/.exec(s)
 if(match){
  let l=480-w/2+g.measureText(s.slice(0,match.index)).width,r=l+g.measureText(match[0]).width
  let ink=g.createLinearGradient(l-1,0,r+1,0)
  ink.addColorStop(0,'#fffdf8');ink.addColorStop(.014,'#ffdc94');ink.addColorStop(.986,'#ffdc94');ink.addColorStop(1,'#fffdf8')
  g.fillStyle=ink
 }
 g.transform(1,0,-.085,1,4,0);g.fillText(s,480,47)
 capcache.set(s,tile)
 return tile
}
function subtitle(){
 if(J<0||t>a.end)return
 c.drawImage(caption(a.ss[J]),0,612,960,96)
}
let v,m,nm,src,cover=false
const art={},A='#89d3dc',ink='#080f15',cream='#fff4de',cx='#acbbc1'
const show=(d=0,w=.46)=>sm((v-d)/w)
function label(s,x,y,z=23,col=cx,w=790){light(s,x,y,z,col,w,'left')}
function big(s,x,y,z=55,col=F,w=824){text1(s,x,y,z,col,w,true,'left')}
function pop(s,x,y,z,k,width,d=0){let p=show(d,.44);alpha(p,()=>big(s,x,y+(1-p)*14,z,k,width))}
function mark(s,x=70,y=100){line(x,y,x+38,y,G,3);label(s,x+53,y,20,Y,756)}
function lit(k,pan=0,sc=1,ax=550,ay=350,amount=.74){
 let im=art[k],f=Math.max(960/im.width,720/im.height)*sc
 c.drawImage(im,(960-im.width*f)*ax/960+pan,(720-im.height*f)*ay/720,im.width*f,im.height*f)
 alpha(amount,edge)
}
function night(w=610,opacity=.92){alpha(opacity,()=>rect(w/2,360,w,720,0,ramp(0,0,w,0,'#03090cf9','#061019c9','#03060900')))}
function ai(){shadow(()=>light('AI 生成画面',869,41,16,'#ffffffed',130),4,1)}
function bed(){
 rect(480,360,960,720,0,grad(0,720,'#0f1a22','#090e14','#070a0f'));glow(720+50*m,260,490,'#224251',.39);glow(28,490,388,'#674829',.18)
 for(let j=0;j<60;j++){let x=(j*111.71+v*(j%7+1))%960,y=(j*j*13.37-4*v+1440)%720;dot(x,y,.6+j%4*.23,'#eedbab30')}
}
const setup=require('./setup.cjs'),sets=require('./cues.cjs'),PANEL=createCanvas(512,512),g=PANEL.getContext('2d'),anim={},sel=process.argv[2],clean=process.argv[3]==='clean'
const shots={metro:[240,98],aisle:[3464,76],toy:[4871,129],hardware:[5000,106]}
function covers(){
 c.drawImage(art.portrait,0,0,960,720)
 night(450,.4)
 big('中国 AI',51,227,102,cream,349)
 gold('产业链',49,351,119,366,'left')
 line(60,441,377,441,ramp(60,0,377,0,G,'#efc27b00'),1.4)
 big('免费聊天，',58,494,42,F,275);big('谁在买单？',58,550,46,Y,280)
 shadow(()=>light('AI 生成画面',99,43,16,'#ffffffed',130),4,1)
}
function vertical(h){
 const card=createCanvas(1440,h*2);let old=c;c=card.getContext('2d');c.scale(2,2)
 c.fillStyle='#040607';c.fillRect(0,0,720,h)
 let width=h===720?880:1078
 c.drawImage(art.portrait,720-width,0,width,width*.75)
 let fadeH=h===720?340:430;rect(360,h-fadeH/2,720,fadeH,0,grad(h-fadeH,fadeH,'#04050700','#040507dc','#040507','#040507'))
 shadow(()=>text1('AI 生成画面',93,39,16,F,150,false),5,1)
 let baseline=h-(h===720?167:195)
 text1('中国 AI 产业链',360,baseline,91,grad(baseline-46,95,'#fff3d7','#f4c064'),645)
 text1('免费聊天，谁在买单？',360,baseline+104,46,F,625)
 fs.writeFileSync('out/封面-'+(h===720?'1x1':'3x4')+'.jpg',card.toBuffer('image/jpeg',97));c=old
}
function skin(f){
 const [x,y,w]=setup[nm][1],keys=sets[nm],j=keys.findLastIndex(r=>r[0]<=f),l=keys[j][0],r=keys[j+1]?.[0]??l
 g.globalCompositeOperation='source-over';g.globalAlpha=1;g.drawImage(anim[l],0,0)
 if(r>l&&f>l){g.globalAlpha=(f-l)/(r-l);g.drawImage(anim[r],0,0)}
 g.globalAlpha=1;g.globalCompositeOperation='destination-in'
 const mask=g.createRadialGradient(256,246,144,256,246,250)
 mask.addColorStop(0,'#ffffffff');mask.addColorStop(.45,'#ffffffcc');mask.addColorStop(1,'#ffffff00')
 g.fillStyle=mask;g.fillRect(0,0,512,512)
 let top=-y*512/w,up=g.createLinearGradient(0,top+10,0,top+76)
 up.addColorStop(0,'#ffffff00');up.addColorStop(1,'#ffffffff');g.fillStyle=up;g.fillRect(0,0,512,512)
 c.drawImage(PANEL,x,y,w,w)
}
function beam(points,p,w=3){
 if(p<0||p>1.45)return
 const a=points.slice(1).map(([x,y],j)=>Math.hypot(x-points[j][0],y-points[j][1])),total=a.reduce((x,y)=>x+y)
 let offset=0
 for(let j=0;j<a.length;j++){
 let [x,y]=points[j],[xx,yy]=points[j+1],k=a[j],end=clamp((p*total-offset)/k),start=clamp(((p-.41)*total-offset)/k)
 if(end>start){
 let X=mix(x,xx,end),Z=mix(y,yy,end)
 line(mix(x,xx,start),mix(y,yy,start),X,Z,ramp(x,y,xx,yy,...[offset,offset+k].map(l=>'rgba(255,215,133,'+clamp(1-(p-l/total)/.41)+')')),w)
 if(end<1){glow(X,Z,37,'#ffac39',.82);glow(X,Z,14,'#fff0ad',.94);dot(X,Z,w*1.26,'#ffffec')}
 }
 offset+=k
 }
}
function silicon(){
 let p=v-3.02,b=Math.exp(-(((p-.18)*5)**2)),lit=show(3.04,.4)
 glow(766,761,87+59*b,'#ffb440',.24+.65*b)
 glow(766,761,33+27*b,'#ffeead',.27+.68*b)
 glow(765,758,12+11*b,'#ffffff',.93)
 alpha(b,()=>{oval(765,759,98,1.6,ramp(667,0,863,0,'#fff5c600','#fffcde','#fff5c600'));glow(952,430,221,'#ffad4a',.21)})
 for(let [x,y] of [[907,361],[1010,389]])glow(x,y,30,'#ffb24b',.25*b+.08*lit)
 beam([[765,758],[344,683],[9,809],[588,951]],(p-.12)/1.26,4)
 beam([[766,763],[612,943],[12,824],[336,696]],(p-.12)/1.26,4)
 beam([[708,753],[545,891],[155,812],[374,712],[711,754]],(p-.27)/1.09,2.3)
 for(let j=0;j<6;j++)beam([[790-j*6,858+j*10],[870-j*8,866+j*10],[952-j*10,920+j*9],[1109-j*10,930+j*10],[1350-j*23,1092]],(p-.42-.075*j)/.91,2.3)
 for(let j=0;j<7;j++)beam([[74+j*69,910+j*14],[55+j*67,969+j*12],[-126+j*60,1120]],(p-.92+j*.043)/.66,2.5)
 glow(421,807,235,'#4dbeff',(.22+.08*sin(p*7))*lit);alpha(lit,()=>{glow(597,842,75,'#ffbb44',.35);glow(349,715,61,'#ffc14d',.3);poly([367,710,719,757,538,898,136,814],null,'#ffdb94c7',2.6)})
}
function lighting(){
 if(nm==='toy')silicon()
 if(nm==='metro'){
 for(let k=0;k<2;k++){let x=737-((v*736+k*670)%1390)
 alpha(1-sm((x-359)/182),()=>at(x,339+k*81,1,()=>{glow(7,0,180,'#ffb340',.14);c.scale(1,.14);glow(7,0,182,'#ffb340',.51)},.14))}
 glow(823,322,546,'#ffb260',.11*(.5+.5*sin(v*4.6)))
 glow(908,512,293,'#92daff',.14*show(1.7,.18)*(1-show(2,.76)))
 }
 if(nm==='aisle'||nm==='hardware'){
 const entries=nm==='aisle'?[[166,349],[167,616],[425,285],[415,585],[139,35],[201,610],[142,771],[540,410],[539,611],[713,57],[1432,392]]:[[104,182],[139,197],[381,333],[397,432],[439,490],[405,100],[442,608]]
 entries.forEach(([x,y],j)=>{let z=Math.max(0,sin(v*(4+j%4)+j*7.43))**4;glow(x,y,23,'#ffc057',z*.45);alpha(z,()=>dot(x,y,2.4,'#ffe698'))})
 }
}
function phone(){
 night(450,.67)
 const p=show(.51,.31),send=show(1.72,.29)
 alpha(p,()=>at(56,386+(1-p)*24-send*17,1,()=>{
 rect(148,0,296,70,35,'#fff6e6f7')
 let s='帮我总结这份报告',count=Math.floor(show(.59,1)*s.length)
 label(s.slice(0,count),22,0,25,'#14212d',221)
 if(count<s.length)rect(23+count*25,0,2,26,1,K)
 else{dot(259,0,22,'#16272d');path(send<.5?'M259 10V-10M251 -2L259 -10L267 -2':'M249 0L257 7L270 -7',send<.5?F:Y,2.8)}
 }))
 alpha(send,()=>{label('已发送',71,437,20,cream);for(let j=0;j<3;j++)dot(151+13*j,437+2*sin(v*7-j),2.6,A)})
 pop('基础聊天',60,143,28,cream,280,1.48);pop('¥0',50,242,121,Y,268,1.67)
}
function draw(f){
 c.setTransform(2,0,0,2,0,0);c.lineCap=c.lineJoin='round';c.clearRect(0,0,960,720)
 if(nm==='metro'&&f<12){covers();return}
 let [zoom,x,y]=({metro:[1.008+.064*m,833,452],toy:[1+.042*m+.038*show(3.05,2.42),697,269],aisle:[1.088-.08*m,798,451],hardware:[1.015+.065*m,798,442]})[nm]
 at(0,0,960/1448,()=>at(x,y,zoom,()=>{c.translate(-x,-y);c.drawImage(art[nm],0,0);skin(f);lighting()}))
 if(clean)return
 edge();if(nm==='metro')phone()
 if(nm==='toy'){night(475,.38);mark('数据中心',57,151);big('AI 芯片',52,237,74,cream,372);let h=show(3.04,.48);alpha(h,()=>{line(60,304,60+236*h,304,ramp(60,0,298,0,G,'#f6af4200'),1.6);big('算力瓶颈',57,353+10*(1-h),37,Y,317)})}
 if(nm==='hardware'){night(455,.52);mark('整机交付',58,157);big('AI 服务器',56,238,49,cream,362)}
 ai();if(nm==='metro')a.ss[5]='你平时用的国产 AI';subtitle()
}
async function render(){
 for(let dir of ['qa','out'])fs.mkdirSync(dir,{recursive:true})
 art.portrait=await loadImage(setup.portrait[0])
 for(nm of Object.keys(shots)){
 if(sel!=='proof'&&sel!==nm)continue
 const [s,N]=shots[nm];art[nm]=await loadImage(setup[nm][0])
 for(let [k] of sets[nm])anim[k]=await loadImage('motion/'+nm+k+'.png')
 for(let f=clean&&nm==='metro'?12:0;f<N;f++){
 if(sel==='proof'&&!( {metro:[0,12,37,62,96],aisle:[0,22,56],toy:[0,57,80,91,110],hardware:[46,70]}[nm].includes(f)))continue
 v=f/24;m=f/(N-1);T=(s+f)/24;i=D.findLastIndex(r=>r.start<=T+.00001);a=D[i];t=T-a.start;J=a.ts.findLastIndex(b=>b<=t+.00001);u=t/a.d
 draw(f)
 if(sel==='proof'){
 if(nm==='metro'&&f===0){fs.writeFileSync('out/封面-4x3.jpg',cv.toBuffer('image/jpeg',97));vertical(960);vertical(720)}
 let z=createCanvas(640,480);z.getContext('2d').drawImage(cv,0,0,640,480)
 fs.writeFileSync('qa/'+nm+f+'.jpg',z.toBuffer('image/jpeg',94))
 }else if(!process.stdout.write(cv.data()))await once(process.stdout,'drain')
 }
 }
}
render().catch(e=>{console.error(e);process.exit(1)})
