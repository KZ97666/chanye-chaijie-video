// _video-core/engines/sketchnote.js (胖虎 · 点阵纸速写海报)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF;

  function drawBackdrop(ctx, L) {
    ctx.fillStyle = "#FBFAF6"; ctx.fillRect(0, 0, L.W, L.H);
    ctx.fillStyle = "rgba(34,34,34,0.14)";
    for (let x = 48; x < L.W; x += 48) for (let y = 48; y < L.H; y += 48) {
      ctx.beginPath(); ctx.arc(x, y, 2, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawBoilBox(ctx, x, y, w, h, gt, accent = "#FDE047") {
    const f = Math.floor(gt * 12), j = (n) => (V.hash(f * 31 + n) - 0.5) * 3.5;
    ctx.save();
    ctx.fillStyle = accent + "55"; ctx.fillRect(x + 8, y + 10, w, h);
    ctx.strokeStyle = "#222222"; ctx.lineWidth = 4.5; ctx.lineCap = "round"; ctx.lineJoin = "round";
    ctx.beginPath();
    ctx.moveTo(x + j(1), y + j(2)); ctx.lineTo(x + w + j(3), y + j(4));
    ctx.lineTo(x + w + j(5), y + h + j(6)); ctx.lineTo(x + j(7), y + h + j(8)); ctx.closePath();
    ctx.stroke(); ctx.restore();
  }

  function drawHighlightWash(ctx, x, y, w, h, progress, color = "rgba(253,224,71,0.58)") {
    const pw = w * V.clamp(progress, 0, 1); if (pw <= 2) return;
    ctx.save(); ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = color;
    V.roundRect(ctx, x, y, pw, h, 8); ctx.fill(); ctx.restore();
  }

  function drawSketchNode(ctx, x, y, w, h, title, body, gt, p, washColor = "rgba(253,224,71,0.55)") {
    const a = V.easeOutCubic(V.clamp(p * 3, 0, 1)); if (a <= 0.01) return;
    ctx.save(); ctx.globalAlpha = a;
    drawBoilBox(ctx, x, y, w, h, gt, "#E5E7EB");
    drawHighlightWash(ctx, x + 22, y + 22, Math.min(w - 44, title.length * 42 + 24), 44, p * 2, washColor);
    ctx.fillStyle = "#222222"; ctx.font = `900 40px ${SERIF}`; ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText(title, x + 28, y + 24);
    ctx.font = `700 34px ${SERIF}`; ctx.fillStyle = "#3F3F46"; ctx.fillText(body, x + 28, y + 88);
    ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, drawBoilBox, drawHighlightWash, drawSketchNode, drawChrome };
})();
