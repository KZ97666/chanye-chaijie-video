// _video-core/engines/editorial-collage.js (S3 · Vox 纪实桌面拼贴)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;

  let paperTex = null;
  function getPaperTex() {
    if (paperTex) return paperTex;
    paperTex = document.createElement("canvas");
    paperTex.width = 540; paperTex.height = 720;
    const p = paperTex.getContext("2d");
    p.fillStyle = "#F3EDE1"; p.fillRect(0, 0, 540, 720);
    for (let i = 0; i < 3600; i++) {
      const x = V.hash(i * 3.1) * 540, y = V.hash(i * 7.3) * 720, a = 0.02 + V.hash(i * 5.7) * 0.04;
      p.fillStyle = V.hash(i * 11.1) > 0.5 ? `rgba(110,92,66,${a})` : `rgba(255,252,245,${a * 1.4})`;
      p.fillRect(x, y, 1.5 + V.hash(i) * 2.5, 1.2);
    }
    return paperTex;
  }

  function drawBackdrop(ctx, L, lt, gt, opts = {}) {
    const panX = opts.panX ?? gt * 18, panY = opts.panY ?? 0;
    ctx.save(); ctx.drawImage(getPaperTex(), 0, 0, L.W, L.H);
    ctx.strokeStyle = "rgba(130,115,92,0.11)"; ctx.lineWidth = 2;
    const gx = ((-panX) % 72 + 72) % 72, gy = ((-panY) % 72 + 72) % 72;
    for (let x = gx; x < L.W; x += 72) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, L.H); ctx.stroke(); }
    for (let y = gy; y < L.H; y += 72) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(L.W, y); ctx.stroke(); }
    const vg = ctx.createRadialGradient(L.W / 2, L.H / 2, 240, L.W / 2, L.H / 2, Math.max(L.W, L.H) * 0.72);
    vg.addColorStop(0, "rgba(255,252,244,0)"); vg.addColorStop(1, "rgba(92,74,50,0.14)");
    ctx.fillStyle = vg; ctx.fillRect(0, 0, L.W, L.H); ctx.restore();
  }

  function drawTornPaper(ctx, x, y, w, h, fill = "#FAF6EE", seed = 1, rot = 0, tearBot = true, tearTop = false) {
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(rot); ctx.translate(-w / 2, -h / 2);
    ctx.shadowColor = "rgba(38,28,16,0.18)"; ctx.shadowBlur = 24; ctx.shadowOffsetX = 6; ctx.shadowOffsetY = 12;
    ctx.beginPath(); ctx.moveTo(0, 0);
    if (tearTop) { for (let px = 0; px <= w; px += 14) ctx.lineTo(px, (V.hash(seed * 19 + px) - 0.5) * 11); } else ctx.lineTo(w, 0);
    ctx.lineTo(w, h);
    if (tearBot) { for (let px = w; px >= 0; px -= 14) ctx.lineTo(px, h + (V.hash(seed * 31 + px) - 0.5) * 13); } else ctx.lineTo(0, h);
    ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
    ctx.strokeStyle = "rgba(30,24,18,0.10)"; ctx.lineWidth = 1.5; ctx.stroke(); ctx.restore();
  }

  function drawTape(ctx, cx, cy, w = 148, h = 42, rot = -0.18) {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot);
    ctx.fillStyle = "rgba(232,216,172,0.75)"; ctx.fillRect(-w / 2, -h / 2, w, h);
    ctx.strokeStyle = "rgba(255,255,255,0.45)"; ctx.lineWidth = 1.5; ctx.strokeRect(-w / 2, -h / 2, w, h);
    ctx.restore();
  }

  function drawPushpin(ctx, x, y, color = "#DC2626") {
    ctx.save();
    ctx.fillStyle = "rgba(30,20,10,0.28)"; ctx.beginPath(); ctx.ellipse(x + 7, y + 9, 13, 10, 0.3, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, 13, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.45)"; ctx.beginPath(); ctx.arc(x - 4, y - 4, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function drawRedString(ctx, x1, y1, x2, y2, progress, sag = 36) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    const cx = (x1 + x2) / 2, cy = (y1 + y2) / 2 + sag;
    ctx.save(); ctx.strokeStyle = "#DC2626"; ctx.lineWidth = 5; ctx.lineCap = "round";
    ctx.beginPath();
    const steps = 32, maxS = Math.floor(steps * p);
    for (let i = 0; i <= maxS; i++) {
      const u = i / steps;
      const x = (1 - u) * (1 - u) * x1 + 2 * (1 - u) * u * cx + u * u * x2;
      const y = (1 - u) * (1 - u) * y1 + 2 * (1 - u) * u * cy + u * u * y2;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke(); ctx.restore();
  }

  function drawHighlighter(ctx, x, y, w, h, progress, color = "rgba(253,224,71,0.78)") {
    const pw = w * V.clamp(progress, 0, 1); if (pw <= 2) return;
    ctx.save(); ctx.fillStyle = color; ctx.beginPath();
    ctx.moveTo(x - 6, y + 4); ctx.lineTo(x + pw + 4, y - 3); ctx.lineTo(x + pw - 2, y + h + 3); ctx.lineTo(x - 10, y + h - 2);
    ctx.closePath(); ctx.fill(); ctx.restore();
  }

  function drawHandCircle(ctx, cx, cy, rx, ry, progress, color = "#DC2626", lw = 9) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.lineCap = "round"; ctx.beginPath();
    const steps = 60, maxS = Math.floor(steps * p);
    for (let i = 0; i <= maxS; i++) {
      const a = -Math.PI * 0.65 + (i / steps) * Math.PI * 2.18, wob = 1 + Math.sin(i * 0.7) * 0.035;
      const px = cx + Math.cos(a) * rx * wob, py = cy + Math.sin(a) * ry * wob;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke(); ctx.restore();
  }

  function drawHeadlineStrip(ctx, x, y, text, opts = {}) {
    ctx.save(); ctx.font = `900 ${opts.size || 52}px ${FONT}`;
    const tw = ctx.measureText(text).width + 44, th = (opts.size || 52) + 28;
    ctx.fillStyle = opts.bg || "#1A1917"; ctx.fillRect(x, y, tw, th);
    ctx.fillStyle = opts.fg || "#FAF7F0"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
    ctx.fillText(text, x + 22, y + th / 2 + 2);
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#DC2626" }); }

  V.style = {
    drawBackdrop, drawTornPaper, drawTape, drawPushpin, drawRedString,
    drawHighlighter, drawHandCircle, drawHeadlineStrip, drawStamp: V.drawStampSlam, drawChrome
  };
})();
