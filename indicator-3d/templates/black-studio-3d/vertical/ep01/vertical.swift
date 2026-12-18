import AppKit
import CoreText
let cs = CGColorSpace(name:CGColorSpace.sRGB)!
func ink(_ r:CGFloat,_ g:CGFloat,_ b:CGFloat,_ a:CGFloat=1)->CGColor{CGColor(colorSpace:cs,components:[r/255,g/255,b/255,a])!}
let c=CGContext(data:nil,width:2160,height:3840,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.scaleBy(x:2,y:2);c.translateBy(x:0,y:240)
let box = CGRect(x:0,y:0,width:1080,height:1440)
c.setFillColor(ink(3,6,12));c.fill(CGRect(x:0,y:-240,width:1080,height:1920))
func pool(_ x:CGFloat,_ y:CGFloat,_ rx:CGFloat,_ ry:CGFloat,_ col:CGColor) {
 c.saveGState();c.translateBy(x:x,y:1440-y);c.scaleBy(x:rx,y:ry)
 let grad=CGGradient(colorsSpace:cs,colors:[col,col.copy(alpha:col.alpha*0.52)!,col.copy(alpha:0)!] as CFArray, locations:[0,0.5,1])!
 c.drawRadialGradient(grad,startCenter:.zero,startRadius:0,endCenter:.zero,endRadius:1,options:[]);c.restoreGState()
}
pool(471,423,977,1178,ink(20,41,67,0.94))
pool(700,173,542,630,ink(31,59,86,0.37))
pool(410,964,321,496,ink(195,12,41,0.16))
pool(727,1021,256,387,ink(0,177,116,0.15))
let render=c.makeImage()!
let b=CGContext(data:nil,width:1080,height:1920,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.noneSkipLast.rawValue)!
b.interpolationQuality = .high
b.draw(render,in:CGRect(x:0,y:0,width:1080,height:1920))
b.draw(NSImage(contentsOfFile:"cover.png")!.cgImage(forProposedRect:nil,context:nil,hints:nil)!,in:CGRect(x:0,y:240,width:1080,height:1440))
let data=NSBitmapImageRep(cgImage:b.makeImage()!).representation(using:.png,properties:[:])!
try! data.write(to:URL(fileURLWithPath:"vertical.png"))
