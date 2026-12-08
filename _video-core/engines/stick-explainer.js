// _video-core/engines/stick-explainer.js (胖虎 · 物理火柴人传导链)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF;

  function drawBackdrop(ctx, L) {
    ctx.fillStyle = "#F3F0EA"; ctx.fillRect(0, 0, L.W, L.H);
  }

  function drawStickMan(ctx, x, y, opts = {}) {
    const sc = opts.scale || 1, col = opts.accent ? "#EB4A2A" : (opts.color || "#24242C");
    const wave = opts.wave || 0, lean = opts.lean || 0;
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
    ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 7; ctx.lineCap = "round"; ctx.lineJoin = "round";
    // Head
    ctx.beginPath(); ctx.arc(lean * 12, -92, 18, 0, Math.PI * 2); ctx.stroke();
    // Spine
    ctx.beginPath(); ctx.moveTo(lean * 10, -74); ctx.quadraticCurveTo(lean * 4, -44, 0, -14); ctx.stroke();
    // Arms
    ctx.beginPath();
    ctx.moveTo(-36, -48 + Math.sin(wave) * 14); ctx.quadraticCurveTo(-14, -58, lean * 6, -56);
    ctx.quadraticCurveTo(18, -58, 36, -48 - Math.sin(wave) * 14); ctx.stroke();
    // Legs
    ctx.beginPath();
    ctx.moveTo(-22, 34); ctx.quadraticCurveTo(-12, 10, 0, -14);
    ctx.quadraticCurveTo(12, 10, 22, 34); ctx.stroke();
    if (opts.label) {
      ctx.font = `900 32px ${SERIF}`; ctx.textAlign = "center"; ctx.fillText(opts.label, 0, 68);
    }
    ctx.restore();
  }

  function drawPulseChain(ctx, pts, pulsePos, color = "#EB4A2A") {
    if (pts.length < 2) return;
    ctx.save(); ctx.strokeStyle = "#24242C"; ctx.lineWidth = 6; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
    ctx.stroke();
    const f = V.clamp(pulsePos, 0, 1) * (pts.length - 1), idx = Math.min(pts.length - 2, Math.floor(f)), u = f - idx;
    const px = V.lerp(pts[idx][0], pts[idx + 1][0], u), py = V.lerp(pts[idx][1], pts[idx + 1][1], u);
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(px, py, 16, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = color + "55"; ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(px, py, 28, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, drawStickMan, drawPulseChain, drawChrome };
})();
