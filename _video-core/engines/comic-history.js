// _video-core/engines/comic-history.js (胖虎 · 纸偶搞笑漫画)
(function () {
  const V = window.VFX;
  const SERIF = V.FONT_SERIF, SANS = V.FONT_SANS;

  let paperTex = null;
  function getPaper() {
    if (paperTex) return paperTex;
    paperTex = document.createElement("canvas"); paperTex.width = 540; paperTex.height = 960;
    const p = paperTex.getContext("2d"); p.fillStyle = "#F1E8D2"; p.fillRect(0, 0, 540, 960);
    for (let i = 0; i < 3200; i++) {
      p.fillStyle = V.hash(i * 7.1) > 0.5 ? "rgba(120,96,64,0.045)" : "rgba(255,252,240,0.06)";
      p.fillRect(V.hash(i * 3.3) * 540, V.hash(i * 9.7) * 960, 2.2, 1.5);
    }
    return paperTex;
  }

  function drawBackdrop(ctx, L) {
    ctx.drawImage(getPaper(), 0, 0, L.W, L.H);
    ctx.save(); ctx.strokeStyle = "#2A241E"; ctx.lineWidth = 6;
    ctx.strokeRect(L.safeL - 16, L.safeT - 24, L.stageW + 32, L.stageH + 10);
    ctx.restore();
  }

  function drawPanel(ctx, x, y, w, h, bg = "#FAF4E6", rot = 0) {
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(rot); ctx.translate(-w / 2, -h / 2);
    ctx.fillStyle = "rgba(31,27,24,0.18)"; ctx.fillRect(8, 10, w, h);
    ctx.fillStyle = bg; ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 6; ctx.strokeRect(0, 0, w, h);
    ctx.restore();
  }

  function drawBrad(ctx, x, y, r = 8) {
    ctx.save(); ctx.fillStyle = "#C88A2E"; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#5C3D12"; ctx.lineWidth = 2; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x - r * 0.55, y); ctx.lineTo(x + r * 0.55, y); ctx.stroke(); ctx.restore();
  }

  function drawPuppet(ctx, x, y, opts = {}) {
    const sc = opts.scale || 1, col = opts.color || "#D13B27", armL = opts.armL || -0.4, armR = opts.armR || 0.4;
    const mood = opts.mood || "smug", label = opts.label || "";
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
    ctx.shadowColor = "rgba(31,27,24,0.22)"; ctx.shadowBlur = 14; ctx.shadowOffsetY = 8;
    // Torso cutout
    ctx.fillStyle = col; V.roundRect(ctx, -56, -12, 112, 128, 22); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 6; ctx.stroke();
    // Articulated arms with brass brads
    [[-56, 16, armL, -1], [56, 16, armR, 1]].forEach(([ax, ay, ang, dir]) => {
      ctx.save(); ctx.translate(ax, ay); ctx.rotate(ang);
      ctx.fillStyle = "#FAF4E6"; V.roundRect(ctx, dir < 0 ? -74 : 0, -14, 74, 28, 14); ctx.fill();
      ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 5; ctx.stroke();
      ctx.restore(); drawBrad(ctx, ax, ay, 8);
    });
    // Oversized paper head
    ctx.fillStyle = "#FFF7E6"; ctx.beginPath(); ctx.arc(0, -64, 58, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 6; ctx.stroke(); drawBrad(ctx, 0, -10, 7);
    // Expressive face
    ctx.fillStyle = "#1F1B18"; ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 5; ctx.lineCap = "round";
    if (mood === "shock") {
      ctx.beginPath(); ctx.arc(-20, -72, 10, 0, Math.PI * 2); ctx.arc(20, -72, 10, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(0, -40, 14, 18, 0, 0, Math.PI * 2); ctx.fill();
    } else if (mood === "angry") {
      ctx.beginPath(); ctx.moveTo(-32, -84); ctx.lineTo(-10, -74); ctx.moveTo(32, -84); ctx.lineTo(10, -74); ctx.stroke();
      ctx.beginPath(); ctx.arc(-18, -68, 6, 0, Math.PI * 2); ctx.arc(18, -68, 6, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-18, -40); ctx.quadraticCurveTo(0, -52, 18, -40); ctx.stroke();
    } else {
      ctx.beginPath(); ctx.arc(-18, -72, 6, 0, Math.PI * 2); ctx.arc(18, -72, 6, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-18, -46); ctx.quadraticCurveTo(0, -30, 18, -46); ctx.stroke();
    }
    if (label) {
      ctx.fillStyle = "#FAF4E6"; ctx.font = `900 32px ${SERIF}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(label, 0, 56);
    }
    ctx.restore();
  }

  function drawBubble(ctx, cx, cy, text, p, opts = {}) {
    const sc = V.easeOutBack(V.clamp(p * 3, 0, 1)); if (sc <= 0.01) return;
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc);
    ctx.font = `900 ${opts.size || 40}px ${SANS}`;
    const bw = ctx.measureText(text).width + 64, bh = (opts.size || 40) + 42;
    ctx.fillStyle = opts.bg || "#FFFFFF"; V.roundRect(ctx, -bw / 2, -bh / 2, bw, bh, 24); ctx.fill();
    ctx.strokeStyle = "#1F1B18"; ctx.lineWidth = 6; ctx.stroke();
    ctx.fillStyle = opts.color || "#D13B27"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(text, 0, 2); ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, drawPanel, drawBrad, drawPuppet, drawBubble, drawStamp: V.drawStampSlam, drawChrome };
})();
