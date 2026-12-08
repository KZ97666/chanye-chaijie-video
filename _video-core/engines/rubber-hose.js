// _video-core/engines/rubber-hose.js (胖虎 · 1930s 橡皮管魔性动画)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF;

  function drawBackdrop(ctx, L, lt, gt) {
    ctx.fillStyle = "#EAE5D9"; ctx.fillRect(0, 0, L.W, L.H);
    const vg = ctx.createRadialGradient(L.cx, L.cy, 120, L.cx, L.cy, Math.max(L.W, L.H) * 0.72);
    vg.addColorStop(0, "rgba(255,252,244,0.25)"); vg.addColorStop(1, "rgba(24,22,18,0.28)");
    ctx.fillStyle = vg; ctx.fillRect(0, 0, L.W, L.H);
    // 12fps film flicker scratches (deterministic)
    const f = Math.floor(gt * 12);
    ctx.save(); ctx.strokeStyle = "rgba(26,26,26,0.14)"; ctx.lineWidth = 2;
    for (let i = 0; i < 3; i++) {
      const sx = V.hash(f * 17 + i * 31) * L.W;
      ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx + (V.hash(f + i) - 0.5) * 12, L.H); ctx.stroke();
    }
    ctx.strokeStyle = "#1A1A1A"; ctx.lineWidth = 10;
    V.roundRect(ctx, 28, 28, L.W - 56, L.H - 56, 36); ctx.stroke();
    ctx.restore();
  }

  function beatBounce(t, bpm = 128) {
    const ph = (t * bpm / 60) * Math.PI;
    return { sy: 1 + Math.abs(Math.sin(ph)) * 0.08, sx: 1 - Math.abs(Math.sin(ph)) * 0.05, y: -Math.abs(Math.sin(ph)) * 14 };
  }

  function drawHoseLimb(ctx, x1, y1, x2, y2, bend = 40, lw = 16) {
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 + bend;
    ctx.save(); ctx.strokeStyle = "#1A1A1A"; ctx.lineWidth = lw; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(mx, my, x2, y2); ctx.stroke();
    // White glove at end
    ctx.fillStyle = "#FFFDF7"; ctx.beginPath(); ctx.arc(x2, y2, lw * 1.15, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
  }

  function drawPieEyes(ctx, cx, cy, gap = 22, r = 16, lookX = 0) {
    [-gap, gap].forEach((dx) => {
      ctx.save(); ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#1A1A1A"; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(cx + dx, cy, r * 0.85, r * 1.25, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = "#1A1A1A"; ctx.beginPath();
      ctx.moveTo(cx + dx + lookX, cy);
      ctx.arc(cx + dx + lookX, cy, r * 0.62, 0.35, Math.PI * 2 - 0.35); ctx.closePath(); ctx.fill();
      ctx.restore();
    });
  }

  function drawToonProp(ctx, cx, cy, w, h, t, label = "", opts = {}) {
    const b = beatBounce(t, opts.bpm || 128);
    ctx.save(); ctx.translate(cx, cy + b.y); ctx.scale(b.sx, b.sy);
    drawHoseLimb(ctx, -w * 0.45, 0, -w * 0.85, -26 + Math.sin(t * 8) * 18, 30, 14);
    drawHoseLimb(ctx, w * 0.45, 0, w * 0.85, -26 - Math.sin(t * 8) * 18, 30, 14);
    drawHoseLimb(ctx, -w * 0.22, h * 0.48, -w * 0.30, h * 0.92, -12, 14);
    drawHoseLimb(ctx, w * 0.22, h * 0.48, w * 0.30, h * 0.92, 12, 14);
    ctx.fillStyle = opts.fill || "#FFFDF7"; ctx.strokeStyle = "#1A1A1A"; ctx.lineWidth = 8;
    V.roundRect(ctx, -w / 2, -h / 2, w, h, 34); ctx.fill(); ctx.stroke();
    drawPieEyes(ctx, 0, -h * 0.14, w * 0.14, 17, Math.sin(t * 3) * 4);
    ctx.beginPath(); ctx.arc(0, h * 0.08, 22, 0.1 * Math.PI, 0.9 * Math.PI); ctx.lineWidth = 6; ctx.stroke();
    if (label) {
      ctx.fillStyle = opts.accent || "#D93829"; ctx.font = `900 38px ${SERIF}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(label, 0, h * 0.32);
    }
    ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, beatBounce, drawHoseLimb, drawPieEyes, drawToonProp, drawChrome };
})();
