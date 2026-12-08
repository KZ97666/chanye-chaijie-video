// _video-core/engines/isometric-picture-book.js (胖虎 · 等距绘本微缩剧场)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF;

  function drawBackdrop(ctx, L) {
    const g = ctx.createRadialGradient(L.cx, L.cy, 80, L.cx, L.cy, Math.max(L.W, L.H) * 0.75);
    g.addColorStop(0, "#FAF4E8"); g.addColorStop(1, "#ECE0C8");
    ctx.fillStyle = g; ctx.fillRect(0, 0, L.W, L.H);
  }

  function iso(cx, cy, x, y, z = 0, sc = 1) {
    return { x: cx + (x - y) * 0.866 * sc, y: cy + (x + y) * 0.5 * sc - z * sc };
  }

  function drawIsoBlock(ctx, cx, cy, x, y, z, dx, dy, dz, colors, sc = 1, alpha = 1) {
    const p = (ax, ay, az) => iso(cx, cy, ax, ay, az, sc);
    const t0 = p(x, y, z + dz), t1 = p(x + dx, y, z + dz), t2 = p(x + dx, y + dy, z + dz), t3 = p(x, y + dy, z + dz);
    const b1 = p(x + dx, y, z), b2 = p(x + dx, y + dy, z), b3 = p(x, y + dy, z);
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.beginPath(); ctx.moveTo(t3.x, t3.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(b2.x, b2.y); ctx.lineTo(b3.x, b3.y); ctx.closePath();
    ctx.fillStyle = colors.left; ctx.fill();
    ctx.beginPath(); ctx.moveTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(b2.x, b2.y); ctx.lineTo(b1.x, b1.y); ctx.closePath();
    ctx.fillStyle = colors.right; ctx.fill();
    ctx.beginPath(); ctx.moveTo(t0.x, t0.y); ctx.lineTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(t3.x, t3.y); ctx.closePath();
    ctx.fillStyle = colors.top; ctx.fill();
    ctx.strokeStyle = "rgba(43,37,32,0.16)"; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
  }

  function drawMiniPerson(ctx, cx, cy, x, y, z, color = "#D95D39", sc = 1, bob = 0) {
    const pt = iso(cx, cy, x, y, z + Math.abs(Math.sin(bob)) * 6, sc);
    ctx.save();
    ctx.fillStyle = "rgba(43,37,32,0.20)"; ctx.beginPath(); ctx.ellipse(pt.x, pt.y + 4, 10 * sc, 5 * sc, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = color; V.roundRect(ctx, pt.x - 8 * sc, pt.y - 26 * sc, 16 * sc, 26 * sc, 7 * sc); ctx.fill();
    ctx.fillStyle = "#F5D0B5"; ctx.beginPath(); ctx.arc(pt.x, pt.y - 34 * sc, 8 * sc, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function drawGroundTitle(ctx, cx, cy, text, p, color = "#2B2520", size = 64) {
    const a = V.easeOutCubic(V.clamp(p * 3, 0, 1));
    ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, cy); ctx.transform(0.866, 0.42, -0.866, 0.42, 0, 0);
    ctx.fillStyle = color; ctx.font = `900 ${size}px ${SERIF}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(text, 0, 0); ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, iso, drawIsoBlock, drawMiniPerson, drawGroundTitle, drawChrome };
})();
