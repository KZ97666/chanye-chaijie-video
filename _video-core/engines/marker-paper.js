// _video-core/engines/marker-paper.js (胖虎 · 三色马克笔撕纸算账)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF, SANS = V.FONT_SANS;
  const INK = { black: "#1C1C1C", blue: "#1D4ED8", red: "#D62828" };

  function drawBackdrop(ctx, L) {
    ctx.fillStyle = "#FAF9F5"; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save(); ctx.fillStyle = "rgba(28,28,28,0.08)";
    for (let x = 90; x < L.W - 60; x += 64) { ctx.beginPath(); ctx.arc(x, 62, 10, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }

  function drawMarkerLine(ctx, x1, y1, x2, y2, progress, color = INK.black, lw = 11) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    ctx.save(); ctx.globalCompositeOperation = "multiply"; ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(V.lerp(x1, x2, p), V.lerp(y1, y2, p)); ctx.stroke(); ctx.restore();
  }

  function drawEquationRow(ctx, x, y, left, right, progress, opts = {}) {
    const p = V.easeOutCubic(V.clamp(progress, 0, 1)); if (p <= 0.01) return;
    ctx.save(); ctx.globalAlpha = p;
    ctx.fillStyle = opts.leftColor || INK.black; ctx.font = `900 ${opts.size || 46}px ${SERIF}`; ctx.textAlign = "left"; ctx.textBaseline = "middle";
    ctx.fillText(left, x, y);
    ctx.fillStyle = opts.rightColor || INK.blue; ctx.font = `900 ${(opts.size || 46) + 12}px ${SANS}`; ctx.textAlign = "right";
    ctx.fillText(right, x + (opts.width || 780), y);
    ctx.restore();
  }

  function drawPeelCorner(ctx, L, progress) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    const sz = p * Math.min(L.W, L.H) * 0.85;
    ctx.save();
    ctx.fillStyle = "#E5E0D5"; ctx.beginPath(); ctx.moveTo(L.W, L.H); ctx.lineTo(L.W - sz, L.H); ctx.lineTo(L.W, L.H - sz); ctx.closePath(); ctx.fill();
    ctx.fillStyle = "#FFFFFF"; ctx.shadowColor = "rgba(0,0,0,0.22)"; ctx.shadowBlur = 24;
    ctx.beginPath(); ctx.moveTo(L.W - sz, L.H); ctx.lineTo(L.W - sz * 0.52, L.H - sz * 0.52); ctx.lineTo(L.W, L.H - sz); ctx.closePath(); ctx.fill();
    ctx.restore();
  }

  function drawChrome() {}
  V.style = { INK, drawBackdrop, drawMarkerLine, drawEquationRow, drawPeelCorner, drawChrome };
})();
