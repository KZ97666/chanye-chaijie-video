'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const BEF=require('./presenter.js')
const home=path.resolve(process.argv[2]||process.env.BEF_HOME||path.join(__dirname,'..'))
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'))
const {items}=read(path.join(home,'manifest.json'))
const timeline=read(process.argv[3]||path.join(home,'examples','ai.json'))
const seen=new Set()
for(const x of items){
 if(!/^[BEF]\d\d$/.test(x.id)||seen.has(x.id)||x.file!==x.id[0]+'/'+x.id+'.png')throw Error('编号、文件名或重复条目 '+x.id)
 seen.add(x.id)
 const b=fs.readFileSync(path.join(home,x.file))
 if(crypto.createHash('sha256').update(b).digest('hex')!==x.sha256||
   b.readUInt32BE(16)!==x.width||b.readUInt32BE(20)!==x.height||b.readUInt32BE(0)!==0x89504e47)throw Error('素材损坏或尺寸变化 '+x.file)
 if(!x.id.startsWith('E')&&b[25]!==6)throw Error('此 PNG 缺少 RGBA 通道 '+x.id)
 if(!x.label||!x.when||!['左侧','右侧','全屏'].includes(x.side))throw Error('缺少用途或站位 '+x.id)
}
BEF.check(items,timeline,1920,1440)
console.log(items.length+' 份素材通过编号、尺寸、格式和 SHA-256 校验。'+timeline.length+' 个出镜区间通过时序与构图检查。')
