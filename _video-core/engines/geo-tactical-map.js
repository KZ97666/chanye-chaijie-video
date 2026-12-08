// _video-core/engines/geo-tactical-map.js (S6 · 电影级 3D 地图与航线推演)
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
    const og = ctx.createLinearGradient(0, 0, 0, L.H);
    og.addColorStop(0, "#CBDCEB"); og.addColorStop(0.5, "#DAE6F0"); og.addColorStop(1, "#C5D7E6");
    ctx.fillStyle = og; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save(); ctx.strokeStyle = "rgba(71,85,105,0.14)"; ctx.lineWidth = 1.5;
    for (let mx = 0; mx <= 1600; mx += 120) { const a = mapToScreen(L, mx, 0, cam), b = mapToScreen(L, mx, 1200, cam); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
    for (let my = 0; my <= 1200; my += 120) { const a = mapToScreen(L, 0, my, cam), b = mapToScreen(L, 1600, my, cam); ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
    for (const poly of LANDMASSES) {
      ctx.beginPath(); poly.forEach((pt, i) => { const s = mapToScreen(L, pt[0], pt[1], cam); if (i === 0) ctx.moveTo(s.x, s.y + 8); else ctx.lineTo(s.x, s.y + 8); }); ctx.closePath();
      ctx.fillStyle = "rgba(51,65,85,0.12)"; ctx.fill();
      ctx.beginPath(); poly.forEach((pt, i) => { const s = mapToScreen(L, pt[0], pt[1], cam); if (i === 0) ctx.moveTo(s.x, s.y); else ctx.lineTo(s.x, s.y); }); ctx.closePath();
      ctx.fillStyle = "#F2EFE6"; ctx.fill(); ctx.strokeStyle = "#8C98A8"; ctx.lineWidth = 2.5; ctx.stroke();
    }
    ctx.restore();
  }

  function drawMapPillar(ctx, L, cam, mx, my, heightPx, widthPx, colors, label = "", valText = "") {
    const base = mapToScreen(L, mx, my, cam), hw = widthPx * 0.5, hd = widthPx * 0.28, topY = base.y - heightPx;
    ctx.save();
    ctx.fillStyle = "rgba(15,23,42,0.18)"; ctx.beginPath(); ctx.ellipse(base.x + 8, base.y + 4, hw * 1.15, hd * 1.25, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x - hw, base.y); ctx.lineTo(base.x, base.y + hd); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x - hw, topY); ctx.closePath(); ctx.fillStyle = colors.left; ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x + hw, base.y); ctx.lineTo(base.x, base.y + hd); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x + hw, topY); ctx.closePath(); ctx.fillStyle = colors.right; ctx.fill();
    ctx.beginPath(); ctx.moveTo(base.x, topY - hd); ctx.lineTo(base.x + hw, topY); ctx.lineTo(base.x, topY + hd); ctx.lineTo(base.x - hw, topY); ctx.closePath(); ctx.fillStyle = colors.top; ctx.fill();
    if (valText && heightPx > 12) { ctx.fillStyle = colors.text || "#0F172A"; ctx.font = `900 50px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "bottom"; ctx.fillText(valText, base.x, topY - hd - 14); }
    if (label) { ctx.fillStyle = "#1E293B"; ctx.font = `800 32px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "top"; ctx.fillText(label, base.x, base.y + hd + 14); }
    ctx.restore();
  }

  function drawRouteArc(ctx, L, cam, a, b, progress, opts = {}) {
    const p = V.clamp(progress, 0, 1); if (p <= 0.01) return;
    const sA = mapToScreen(L, a.x, a.y, cam), sB = mapToScreen(L, b.x, b.y, cam), cx = (sA.x + sB.x) * 0.5, cy = Math.min(sA.y, sB.y) - (opts.lift ?? 150);
    ctx.save(); ctx.strokeStyle = opts.color || "#059669"; ctx.lineWidth = opts.width || 6; ctx.globalAlpha = opts.alpha ?? 1;
    if (opts.dashed) ctx.setLineDash([10, 10]); ctx.lineCap = "round";
    const steps = 40, maxS = Math.floor(steps * p); let lx = sA.x, ly = sA.y;
    ctx.beginPath();
    for (let i = 0; i <= maxS; i++) {
      const u = i / steps, x = (1 - u) * (1 - u) * sA.x + 2 * (1 - u) * u * cx + u * u * sB.x, y = (1 - u) * (1 - u) * sA.y + 2 * (1 - u) * u * cy + u * u * sB.y;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); lx = x; ly = y;
    }
    ctx.stroke();
    if (opts.showDot) { ctx.setLineDash([]); ctx.fillStyle = "#FFFFFF"; ctx.beginPath(); ctx.arc(lx, ly, 8, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = opts.color || "#059669"; ctx.lineWidth = 4; ctx.stroke(); }
    ctx.restore();
  }

  function drawRadarPulse(ctx, L, cam, mx, my, t, color = "#E85D3F", label = "") {
    const s = mapToScreen(L, mx, my, cam);
    ctx.save();
    for (let k = 0; k < 2; k++) {
      const rp = (t * 0.8 + k * 0.5) % 1;
      ctx.strokeStyle = color; ctx.globalAlpha = (1 - rp) * 0.7; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(s.x, s.y, 14 + rp * 64, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.globalAlpha = 1; ctx.fillStyle = color; ctx.beginPath(); ctx.arc(s.x, s.y, 11, 0, Math.PI * 2); ctx.fill();
    if (label) { ctx.fillStyle = "#181C24"; ctx.font = `900 32px ${FONT}`; ctx.textAlign = "center"; ctx.fillText(label, s.x, s.y - 24); }
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#E85D3F" }); }

  V.style = { mapToScreen, drawBackdrop, drawMapPillar, drawRouteArc, drawRadarPulse, drawChrome };
})();
