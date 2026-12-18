import AppKit
import CoreText
let cs = CGColorSpace(name:CGColorSpace.sRGB)!
func ink(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat,_ a:CGFloat=1)->CGColor{CGColor(colorSpace:cs,components:[r/255,g/255,b/255,a])!}
let c=CGContext(data:nil,width:2160,height:2880,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.scaleBy(x:2,y:2)
let box = CGRect(x:0,y:0,width:1080,height:1440)
c.setFillColor(ink(3,6,12));c.fill(box)
func pool(_ x:CGFloat,_ y:CGFloat,_ rx:CGFloat,_ ry:CGFloat,_ col:CGColor) {
 c.saveGState();c.translateBy(x:x,y:1440-y);c.scaleBy(x:rx,y:ry)
 let grad=CGGradient(colorsSpace:cs,colors:[col,col.copy(alpha:col.alpha*0.52)!,col.copy(alpha:0)!] as CFArray, locations:[0,0.5,1])!
 c.drawRadialGradient(grad,startCenter:.zero,startRadius:0,endCenter:.zero,endRadius:1,options:[]);c.restoreGState()
}
pool(471,423,977,1178,ink(20,41,67,0.94))
pool(700,173,542,630,ink(31,59,86,0.37))
pool(410,964,321,496,ink(195,12,41,0.16))
pool(727,1021,256,387,ink(0,177,116,0.15))
let art=NSImage(contentsOfFile:"duo.png")!.cgImage(forProposedRect:nil,context:nil,hints:nil)!
c.saveGState();c.setShadow(offset:CGSize(width:13,height:-18),blur:47,color:ink(0,0,0,0.75));c.draw(art,in:box);c.restoreGState()
let white=ink(246,249,255),gold=ink(255,199,89)
func label(_ str:String,_ face:String,_ left:CGFloat,_ top:CGFloat,_ height:CGFloat,_ width:CGFloat,_ tracking:CGFloat,_ bold:CGFloat,_ col:CGColor) {
 let f=CTFontCreateWithName(face as CFString,1000,nil)
 let s=Array(str.utf16)
 var glyphs=[CGGlyph](repeating:0,count:s.count)
 precondition(CTFontGetGlyphsForCharacters(f,s,&glyphs,s.count))
 let whole=CGMutablePath();var x:CGFloat=0
 for g in glyphs {
  let a=CTFontCreatePathForGlyph(f,g,nil)!
  whole.addPath(a,transform:CGAffineTransform(translationX:x-a.boundingBoxOfPath.minX,y:0))
  x+=a.boundingBoxOfPath.width+tracking
 }
 let b=whole.boundingBoxOfPath
 var t=CGAffineTransform(translationX:left,y:1440-top-height).scaledBy(x:width/b.width,y:height/b.height).translatedBy(x:-b.minX,y:-b.minY)
 let p=whole.copy(using:&t)!
 c.saveGState();c.setShadow(offset:CGSize(width:0,height:-1),blur:height*0.1,color:col.copy(alpha:0.14));c.addPath(p);c.setFillColor(col);c.setStrokeColor(col);c.setLineJoin(.round);c.setLineWidth(bold);c.drawPath(using:.fillStroke);c.restoreGState()
}
let cn="PingFangSC-Semibold"
label("指标老掌柜",cn,100,92,59,352,199,1,gold)
label("01","DINAlternate-Bold",103,185,112,119,98,1.5,gold)
label("K","HelveticaNeue-Bold",104,371,227,202,0,3,white)
label("线",cn,340,353,260,261,0,7,white)
let render=c.makeImage()!
for w in [1080,180,405] {
 let b=CGContext(data:nil,width:w,height:w*4/3,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
 b.interpolationQuality = .high
 b.draw(render,in:CGRect(x:0,y:0,width:w,height:w*4/3))
 let data=NSBitmapImageRep(cgImage:b.makeImage()!).representation(using:.png,properties:[:])!
 try! data.write(to:URL(fileURLWithPath:"cover\(w).png"))
}
