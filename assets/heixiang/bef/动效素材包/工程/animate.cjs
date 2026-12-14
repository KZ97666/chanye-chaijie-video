const {setup,init}=require('./rev.cjs'),fs=require('fs'),sets=require('./cues.cjs')
;(async()=>{let actor=await init()
for(let key of Object.keys(sets)){
 const go=await actor(...setup[key])
 for(let [j,p,y,r,blink=0] of sets[key]){
 let f='motion/'+key+j+'.png'
 if(fs.existsSync(f))continue
 let im=await go(p,y,r,blink);fs.writeFileSync(f,im.toBuffer('image/png'));console.log(key,j)
 }
}
})().catch(e=>{console.error(e);process.exit(1)})
