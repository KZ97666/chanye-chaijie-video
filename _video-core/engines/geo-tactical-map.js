// _video-core/engines/geo-tactical-map.js (S6 · 电影级深海战术海图与动态航线引擎)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;

  const LANDMASSES = [
    [[-40,220],[320,210],[400,260],[445,355],[415,435],[455,515],[428,605],[370,685],[315,745],[255,755],[215,825],[155,830],[110,775],[-40,780]],
    [[455,405],[495,415],[508,478],[474,492],[452,455]],
    [[542,375],[586,392],[598,465],[562,518],[528,505],[545,442]],
    [[440,638],[462,642],[456,690],[434,682]],
    [[455,738],[496,765],[505,835],[468,848],[446,790]],
    [[960,180],[1620,180],[1620,860],[1310,855],[1245,785],[1185,745],[1142,670],[1088,588],[1052,505],[1040,425],[1015,340],[978,265]],
    [[1142,670],[1188,750],[1212,830],[1178,845],[1128,742]]
  ];

  function mapToScreen(L, mx, my, cam) {
    return { x: L.cx + (mx - cam.x) * cam.zoom, y: L.cy + (my - cam.y) * cam.zoom * 0.86 };
  }

  function drawBackdrop(ctx, L, lt, gt, opts = {}) {
    const cam = opts.cam || { x: 820, y: 550, zoom: L.isWide ? 1.05 : 0.92 };
    const og = ctx.createRadialGradient(L.cx, L.cy * 0.82, 80, L.cx, L.cy, L.H * 0.82);
    og.addColorStop(0, "#132E4D");
    og.addColorStop(0.55, "#0B1E36");
    og.addColorStop(1, "#061120");
    ctx.fillStyle = og;
    ctx.fillRect(0, 0, L.W, L.H);

    ctx.save();
    ctx.strokeStyle = "rgba(56,189,248,0.11)";
    ctx.lineWidth = 1.4;
    for (let mx = 0; mx <= 1600; mx += 120) {
      const a = mapToScreen(L, mx, 0, cam), b = mapToScreen(L, mx, 1200, cam);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    for (let my = 0; my <= 1200; my += 120) {
      const a = mapToScreen(L, 0, my, cam), b = mapToScreen(L, 1600, my, cam);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }

    ctx.strokeStyle = "rgba(56,189,248,0.18)";
    ctx.lineWidth = 2.2;
    ctx.lineCap = "round";
    for (let i = 0; i < 18; i++) {
      const row = 240 + (i % 6) * 115 + Math.sin(i * 1.7) * 28;
      const baseX = ((i * 197 + gt * (28 + (i % 4) * 10)) % 1450) + 60;
      const p1 = mapToScreen(L, baseX, row + Math.sin(baseX * 0.01 + i) * 14, cam);
      const p2 = mapToScreen(L, baseX + 58, row + Math.sin((baseX + 58) * 0.01 + i) * 14, cam);
      ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
    }

    for (const poly of LANDMASSES) {
      ctx.beginPath();
      poly.forEach((pt, i) => { const s = mapToScreen(L, pt[0], pt[1], cam); if (i === 0) ctx.moveTo(s.x + 4, s.y + 12); else ctx.lineTo(s.x + 4, s.y + 12); });
      ctx.closePath();
      ctx.fillStyle = "rgba(2,8,18,0.55)"; ctx.fill();

      ctx.beginPath();
      poly.forEach((pt, i) => { const s = mapToScreen(L, pt[0], pt[1], cam); if (i === 0) ctx.moveTo(s.x, s.y); else ctx.lineTo(s.x, s.y); });
      ctx.closePath();
      ctx.fillStyle = "#162B44"; ctx.fill();
      ctx.strokeStyle = "rgba(56,189,248,0.52)"; ctx.lineWidth = 2.5; ctx.stroke();

      ctx.save(); ctx.clip();
      ctx.strokeStyle = "rgba(148,163,184,0.09)"; ctx.lineWidth = 1.6;
      for (let d = 18; d <= 54; d += 18) {
        ctx.beginPath();
        poly.forEach((pt, i) => { const s = mapToScreen(L, pt[0], pt[1], cam); if (i === 0) ctx.moveTo(s.x, s.y - d); else ctx.lineTo(s.x, s.y - d); });
        ctx.closePath(); ctx.stroke();
      }
      ctx.restore();
    }

    const scanY = ((gt * 75) % (L.H + 180)) - 90;
    const sg = ctx.createLinearGradient(0, scanY - 40, 0, scanY + 40);
    sg.addColorStop(0, "rgba(56,189,248,0)");
    sg.addColorStop(0.5, "rgba(56,189,248,0.07)");
    sg.addColorStop(1, "rgba(56,189,248,0)");
    ctx.fillStyle = sg;
    ctx.fillRect(0, scanY - 40, L.W, 80);

    const vg = ctx.createRadialGradient(L.cx, L.cy, L.W * 0.36, L.cx, L.cy, L.H * 0.78);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(2,6,14,0.55)");
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, L.W, L.H);
    ctx.restore();
  }

  function drawMapPillar(ctx, L, cam, mx, my, heightPx, widthPx, colors, label = "", valText = "") {
    const base = mapToScreen(L, mx, my, cam), hw = widthPx * 0.5, hd = widthPx * 0.28, topY = base.y - heightPx;
    ctx.save();
    ctx.strokeStyle = colors.top || "#38BDF8"; ctx.globalAlpha = 0.45; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.ellipse(base.x, base.y + 4, hw * 1.25, hd * 1.35, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 1;
    ctx.fillStyle = "rgba(0,0,0,0.45)"; ctx.beginPath(); ctx.ellipse(base.x + 8, base.y + 6, hw * 1.15, hd * 1.25, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x - hw, base.y); ctx.lineTo(base.x, base.y + hd); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x - hw, topY); ctx.closePath(); ctx.fillStyle = colors.left; ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x + hw, base.y); ctx.lineTo(base.x, base.y + hd); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x + hw, topY); ctx.closePath(); ctx.fillStyle = colors.right; ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x, topY - hd); ctx.lineTo(base.x + hw, topY); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x - hw, topY); ctx.closePath(); ctx.fillStyle = colors.top; ctx.fill();
    if (valText && heightPx > 12) {
      ctx.shadowColor = "rgba(0,0,0,0.65)"; ctx.shadowBlur = 12;
      ctx.fillStyle = colors.text || "#FFFFFF"; ctx.font = `900 52px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "bottom";
      ctx.fillText(valText, base.x, topY - hd - 14);
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
    }
    if (label) {
      ctx.fillStyle = "#E2E8F0"; ctx.font = `800 32px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "top";
      ctx.fillText(label, base.x, base.y + hd + 14);
    }
    ctx.restore();
  }

  function evalArc(L, cam, a, b, u, lift) {
    const sA = mapToScreen(L, a.x, a.y, cam), sB = mapToScreen(L, b.x, b.y, cam);
    const cx = (sA.x + sB.x) * 0.5, cy = Math.min(sA.y, sB.y) - lift;
    const x = (1 - u) * (1 - u) * sA.x + 2 * (1 - u) * u * cx + u * u * sB.x;
    const y = (1 - u) * (1 - u) * sA.y + 2 * (1 - u) * u * cy + u * u * sB.y;
    const dx = 2 * (1 - u) * (cx - sA.x) + 2 * u * (sB.x - cx);
    const dy = 2 * (1 - u) * (cy - sA.y) + 2 * u * (sB.y - cy);
    return { x, y, ang: Math.atan2(dy, dx), sA, sB, cx, cy };
  }

  function drawRouteArc(ctx, L, cam, a, b, progress, opts = {}) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    const lift = opts.lift ?? 150, col = opts.color || "#34D399";
    ctx.save();
    ctx.globalAlpha = opts.alpha ?? 1;
    ctx.strokeStyle = col; ctx.shadowColor = col; ctx.shadowBlur = 16;
    ctx.lineWidth = (opts.width || 6) + 2; ctx.lineCap = "round";
    if (opts.dashed) ctx.setLineDash([12, 10]);
    const steps = 40, maxS = Math.floor(steps * p);
    let last = evalArc(L, cam, a, b, 0, lift);
    ctx.beginPath();
    for (let i = 0; i <= maxS; i++) {
      last = evalArc(L, cam, a, b, i / steps, lift);
      if (i === 0) ctx.moveTo(last.x, last.y); else ctx.lineTo(last.x, last.y);
    }
    ctx.stroke();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = "#FFFFFF"; ctx.globalAlpha = (opts.alpha ?? 1) * 0.45;
    ctx.lineWidth = Math.max(2, (opts.width || 6) * 0.32); ctx.stroke();
    if (opts.showDot) {
      ctx.globalAlpha = opts.alpha ?? 1; ctx.setLineDash([]);
      ctx.fillStyle = "#FFFFFF"; ctx.shadowColor = col; ctx.shadowBlur = 14;
      ctx.beginPath(); ctx.arc(last.x, last.y, 9, 0, Math.PI * 2); ctx.fill();
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = col; ctx.lineWidth = 4; ctx.stroke();
    }
    ctx.restore();
  }

  function drawVesselOnArc(ctx, L, cam, a, b, u, opts = {}) {
    if (u <= 0.02 || u >= 0.99) return;
    const pt = evalArc(L, cam, a, b, V.clamp(u, 0, 1), opts.lift ?? 150);
    const col = opts.color || "#FBBF24", kind = opts.kind || "plane";
    ctx.save(); ctx.translate(pt.x, pt.y); ctx.rotate(pt.ang);
    ctx.shadowColor = col; ctx.shadowBlur = 16; ctx.fillStyle = "#FFFFFF";
    if (kind === "plane") {
      ctx.beginPath();
      ctx.moveTo(22, 0); ctx.lineTo(-4, -18); ctx.lineTo(-10, -16); ctx.lineTo(-2, -4);
      ctx.lineTo(-18, -5); ctx.lineTo(-22, -11); ctx.lineTo(-24, -11); ctx.lineTo(-20, 0);
      ctx.lineTo(-24, 11); ctx.lineTo(-22, 11); ctx.lineTo(-18, 5); ctx.lineTo(-2, 4);
      ctx.lineTo(-10, 16); ctx.lineTo(-4, 18); ctx.closePath(); ctx.fill();
    } else {
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.moveTo(24, 0); ctx.lineTo(12, -10); ctx.lineTo(-22, -10); ctx.lineTo(-22, 10); ctx.lineTo(12, 10); ctx.closePath(); ctx.fill();
      ctx.fillStyle = "#FFFFFF"; ctx.fillRect(-14, -6, 12, 12);
      ctx.fillStyle = "#38BDF8"; ctx.fillRect(0, -6, 9, 12);
    }
    ctx.restore();
  }

  function drawGlassPanel(ctx, x, y, w, h, accent = "#38BDF8", alpha = 1) {
    if (alpha <= 0.01) return;
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.fillStyle = "rgba(10, 23, 40, 0.86)";
    ctx.shadowColor = "rgba(0,0,0,0.45)"; ctx.shadowBlur = 28; ctx.shadowOffsetY = 10;
    V.roundRect(ctx, x, y, w, h, 20); ctx.fill(); ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
    ctx.strokeStyle = "rgba(148,163,184,0.24)"; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = accent; V.roundRect(ctx, x + 24, y, w - 48, 5, 3); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 3.5;
    const m = 18;
    ctx.beginPath();
    ctx.moveTo(x, y + m); ctx.lineTo(x, y); ctx.lineTo(x + m, y);
    ctx.moveTo(x + w - m, y); ctx.lineTo(x + w, y); ctx.lineTo(x + w, y + m);
    ctx.moveTo(x, y + h - m); ctx.lineTo(x, y + h); ctx.lineTo(x + m, y + h);
    ctx.moveTo(x + w - m, y + h); ctx.lineTo(x + w, y + h); ctx.lineTo(x + w, y + h - m);
    ctx.stroke();
    ctx.restore();
  }

  function drawRadarPulse(ctx, L, cam, mx, my, t, color = "#F97316", label = "") {
    const s = mapToScreen(L, mx, my, cam);
    ctx.save();
    for (let k = 0; k < 2; k++) {
      const rp = (t * 0.85 + k * 0.5) % 1;
      ctx.strokeStyle = color; ctx.globalAlpha = (1 - rp) * 0.8; ctx.lineWidth = 3.5;
      ctx.beginPath(); ctx.arc(s.x, s.y, 14 + rp * 68, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.globalAlpha = 1; ctx.shadowColor = color; ctx.shadowBlur = 16;
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(s.x, s.y, 11, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(s.x, s.y, 4.5, 0, Math.PI * 2); ctx.fill();
    if (label) {
      ctx.font = `900 30px ${FONT}`;
      const tw = ctx.measureText(label).width + 28;
      ctx.fillStyle = "rgba(8,18,32,0.84)";
      V.roundRect(ctx, s.x - tw / 2, s.y - 60, tw, 42, 10); ctx.fill();
      ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke();
      ctx.fillStyle = "#F8FAFC"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(label, s.x, s.y - 38);
    }
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: true, accent: "#F97316" }); }

  V.style = { mapToScreen, drawBackdrop, drawMapPillar, drawRouteArc, drawVesselOnArc, drawGlassPanel, drawRadarPulse, drawChrome };
})();
