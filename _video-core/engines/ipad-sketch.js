// _video-core/engines/ipad-sketch.js (胖虎 · 平板速写讲解)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF;

  function drawBackdrop(ctx, L) {
    ctx.fillStyle = "#F3EADB"; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save(); ctx.strokeStyle = "rgba(67,54,46,0.06)"; ctx.lineWidth = 1.5;
    for (let y = 120; y < L.H; y += 64) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(L.W, y); ctx.stroke(); }
    ctx.restore();
  }

  function drawRisoCard(ctx, x, y, w, h, pastel = "#F5C6A5", progress = 1, rot = 0) {
    const p = V.easeOutCubic(V.clamp(progress, 0, 1)); if (p <= 0.01) return;
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(rot); ctx.scale(p, p); ctx.translate(-w / 2, -h / 2);
    ctx.fillStyle = pastel; V.roundRect(ctx, 10, 12, w, h, 26); ctx.fill();
    ctx.strokeStyle = "#43362E"; ctx.lineWidth = 5; ctx.lineCap = "round"; ctx.lineJoin = "round";
    V.roundRect(ctx, 0, 0, w, h, 26); ctx.stroke(); ctx.restore();
  }

  function drawPencilPath(ctx, pts, progress, color = "#43362E", lw = 5) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01 || pts.length < 2) return;
    const total = pts.length - 1, f = p * total, idx = Math.floor(f), frac = f - idx;
    ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i <= idx && i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    if (idx < total) ctx.lineTo(V.lerp(pts[idx][0], pts[idx + 1][0], frac), V.lerp(pts[idx][1], pts[idx + 1][1], frac));
    ctx.stroke(); ctx.restore();
  }

  function drawStylus(ctx, x, y, angle = -0.65) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle);
    ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#43362E"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(28, -9); ctx.lineTo(150, -9); ctx.lineTo(150, 9); ctx.lineTo(28, 9); ctx.closePath();
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#43362E"; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(14, -4); ctx.lineTo(14, 4); ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  function drawHandLabel(ctx, x, y, text, size = 44, color = "#43362E", align = "center") {
    ctx.save(); ctx.fillStyle = color; ctx.font = `900 ${size}px ${SERIF}`; ctx.textAlign = align; ctx.textBaseline = "middle";
    ctx.fillText(text, x, y); ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, drawRisoCard, drawPencilPath, drawStylus, drawHandLabel, drawChrome };
})();
