// _video-core/engines/news-blackgold.js (S1 · 黑金新闻数字风)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;

  function drawBackdrop(ctx, L, lt, gt, opts = {}) {
    const g = ctx.createRadialGradient(L.cx, L.cy * 0.85, 60, L.cx, L.cy, Math.max(L.W, L.H) * 0.85);
    g.addColorStop(0, opts.tint || "#151B28");
    g.addColorStop(1, "#090C12");
    ctx.fillStyle = g; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save();
    ctx.strokeStyle = "rgba(230,184,92,0.055)"; ctx.lineWidth = 1.5;
    const step = 72, ox = -((gt * 12) % step);
    for (let x = ox; x < L.W; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, L.H); ctx.stroke(); }
    for (let y = 0; y < L.H; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(L.W, y); ctx.stroke(); }
    ctx.restore();
  }

  function drawHeroCard(ctx, x, y, w, h, title, bigVal, sub, p, opts = {}) {
    const a = V.easeOutCubic(V.clamp(p * 3, 0, 1));
    const accent = opts.accent || "#E6B85C";
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = "rgba(20,26,38,0.92)"; V.roundRect(ctx, x, y, w, h, 24); ctx.fill();
    ctx.strokeStyle = accent + "66"; ctx.lineWidth = 2.5; ctx.stroke();
    ctx.fillStyle = accent; ctx.fillRect(x + 28, y + 28, 10, 42);
    ctx.fillStyle = "#CBD5E1"; ctx.font = `800 34px ${FONT}`; ctx.textAlign = "left"; ctx.textBaseline = "middle";
    ctx.fillText(title, x + 54, y + 49);
    V.drawOdometer(ctx, x + w / 2, y + h * 0.56, bigVal, p, { size: opts.valSize || 116, color: accent });
    if (sub) {
      ctx.fillStyle = "#94A3B8"; ctx.font = `700 32px ${FONT}`; ctx.textAlign = "center";
      ctx.fillText(sub, x + w / 2, y + h - 42);
    }
    ctx.restore();
  }

  function drawCompareBars(ctx, x, y, w, items, p) {
    const rowH = 112;
    items.forEach((it, idx) => {
      const rp = V.easeOutCubic(V.clamp((p - idx * 0.14) / 0.55, 0, 1));
      const ry = y + idx * rowH;
      ctx.save();
      ctx.fillStyle = "#E2E8F0"; ctx.font = `800 34px ${FONT}`; ctx.textAlign = "left"; ctx.textBaseline = "bottom";
      ctx.fillText(it.label, x, ry + 34);
      ctx.fillStyle = it.color || "#E6B85C"; ctx.textAlign = "right";
      ctx.fillText(it.valText, x + w, ry + 34);
      ctx.fillStyle = "rgba(255,255,255,0.09)"; V.roundRect(ctx, x, ry + 48, w, 34, 10); ctx.fill();
      ctx.fillStyle = it.color || "#E6B85C"; V.roundRect(ctx, x, ry + 48, Math.max(12, w * it.ratio * rp), 34, 10); ctx.fill();
      ctx.restore();
    });
  }

  function drawFlowPipe(ctx, x1, y1, x2, y2, t, color = "#38BDF8") {
    ctx.save();
    ctx.strokeStyle = "rgba(148,163,184,0.28)"; ctx.lineWidth = 14; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    ctx.strokeStyle = color; ctx.lineWidth = 6; ctx.setLineDash([22, 18]); ctx.lineDashOffset = -t * 140;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    ctx.restore();
  }

  function drawLowerThird(ctx, L, tag, headline, alpha = 1) {
    if (alpha <= 0.01) return;
    const y = L.isTall ? 1270 : (L.isWide ? 820 : 1090);
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.fillStyle = "rgba(15,20,30,0.92)"; V.roundRect(ctx, L.safeL, y, L.stageW, 76, 14); ctx.fill();
    ctx.strokeStyle = "rgba(230,184,92,0.45)"; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = "#E6B85C"; V.roundRect(ctx, L.safeL + 10, y + 10, 172, 56, 10); ctx.fill();
    ctx.fillStyle = "#0B0E14"; ctx.font = `900 30px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(tag, L.safeL + 96, y + 39);
    ctx.fillStyle = "#F8FAFC"; ctx.font = `800 34px ${FONT}`; ctx.textAlign = "left";
    ctx.fillText(headline, L.safeL + 204, y + 39);
    ctx.restore();
  }

  function drawChrome(ctx, L, t) {
    V.drawBrandChrome(ctx, L, t, { dark: true, accent: "#E6B85C" });
  }

  V.style = { drawBackdrop, drawHeroCard, drawCompareBars, drawFlowPipe, drawLowerThird, drawChrome };
})();
