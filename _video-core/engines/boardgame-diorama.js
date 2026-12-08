// _video-core/engines/boardgame-diorama.js (S7 · 微缩桌游 / 黏土棋盘沙盘)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;

  const PAL = {
    cream: { top: "#FFFBF2", left: "#E8DFCE", right: "#D6CBB6" },
    sage:  { top: "#C7E8CA", left: "#95CE9B", right: "#74B57B" },
    coral: { top: "#F8967E", left: "#E85D3F", right: "#C9462B" },
    gold:  { top: "#FDE68A", left: "#F59E0B", right: "#D97706" },
    grey:  { top: "#E2E8F0", left: "#CBD5E1", right: "#94A3B8" }
  };

  function drawBackdrop(ctx, L) {
    const bg = ctx.createRadialGradient(L.cx, L.H * 0.45, 100, L.cx, L.H * 0.5, Math.max(L.W, L.H) * 0.72);
    bg.addColorStop(0, "#FAF4E8"); bg.addColorStop(0.65, "#EFE5D2"); bg.addColorStop(1, "#DFCFAE");
    ctx.fillStyle = bg; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save(); ctx.strokeStyle = "rgba(138,108,72,0.08)"; ctx.lineWidth = 2;
    for (let y = 120; y < L.H; y += 160) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(L.W, y); ctx.stroke(); }
    ctx.restore();
  }

  function boardIso(cx, cy, gx, gy, tileS = 96) {
    return { x: cx + (gx - gy) * tileS, y: cy + (gx + gy) * tileS * 0.54 };
  }

  function drawClayTile(ctx, cx, cy, gx, gy, tileS, thick, colors, liftY = 0, scale = 1) {
    if (scale <= 0.01) return;
    const s = tileS * 0.92 * scale, p = boardIso(cx, cy, gx, gy, tileS), x = p.x, y = p.y - liftY, hw = s, hd = s * 0.54;
    ctx.save();
    ctx.fillStyle = "rgba(86,62,36,0.14)";
    ctx.beginPath(); ctx.moveTo(x, y + thick + hd + 10); ctx.lineTo(x + hw + 6, y + thick + 10); ctx.lineTo(x, y + thick - hd + 10); ctx.lineTo(x - hw - 6, y + thick + 10); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x - hw, y); ctx.lineTo(x, y + hd); ctx.lineTo(x, y + hd + thick); ctx.lineTo(x - hw, y + thick); ctx.closePath(); ctx.fillStyle = colors.left; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + hw, y); ctx.lineTo(x, y + hd); ctx.lineTo(x, y + hd + thick); ctx.lineTo(x + hw, y + thick); ctx.closePath(); ctx.fillStyle = colors.right; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x, y - hd); ctx.lineTo(x + hw, y); ctx.lineTo(x, y + hd); ctx.lineTo(x - hw, y); ctx.closePath(); ctx.fillStyle = colors.top; ctx.fill();
    ctx.strokeStyle = "rgba(255,255,255,0.65)"; ctx.lineWidth = 2.5; ctx.stroke(); ctx.restore();
  }

  function drawBoard(ctx, cx, cy, tileS, getTileStyle) {
    const pT = boardIso(cx, cy, -0.65, -0.65, tileS), pR = boardIso(cx, cy, 3.65, -0.65, tileS);
    const pB = boardIso(cx, cy, 3.65, 3.65, tileS), pL = boardIso(cx, cy, -0.65, 3.65, tileS);
    ctx.save(); ctx.shadowColor = "rgba(80,55,28,0.22)"; ctx.shadowBlur = 38; ctx.shadowOffsetY = 22;
    ctx.fillStyle = "#B58454"; ctx.beginPath(); ctx.moveTo(pT.x, pT.y + 18); ctx.lineTo(pR.x, pR.y + 18); ctx.lineTo(pB.x, pB.y + 44); ctx.lineTo(pL.x, pL.y + 18); ctx.closePath(); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.fillStyle = "#D4A373"; ctx.beginPath(); ctx.moveTo(pT.x, pT.y); ctx.lineTo(pR.x, pR.y); ctx.lineTo(pB.x, pB.y); ctx.lineTo(pL.x, pL.y); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = "#F5E6D3"; ctx.lineWidth = 4; ctx.stroke(); ctx.restore();
    for (let sum = 0; sum <= 6; sum++) for (let gx = 0; gx < 4; gx++) {
      const gy = sum - gx; if (gy < 0 || gy >= 4) continue;
      const st = getTileStyle ? getTileStyle(gx, gy) : { colors: (gx + gy) % 2 === 0 ? PAL.sage : PAL.cream, thick: 20 };
      drawClayTile(ctx, cx, cy, gx, gy, tileS, st.thick || 20, st.colors, st.lift || 0, st.scale ?? 1);
    }
  }

  function drawClayPawn(ctx, x, y, scale, mainC, lightC, darkC, crowned = false) {
    if (scale <= 0.01) return;
    ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.fillStyle = "rgba(60,42,24,0.22)"; ctx.beginPath(); ctx.ellipse(0, 4, 24, 12, 0, 0, Math.PI * 2); ctx.fill();
    const bg = ctx.createLinearGradient(-18, -40, 18, 0); bg.addColorStop(0, lightC); bg.addColorStop(0.55, mainC); bg.addColorStop(1, darkC);
    ctx.fillStyle = bg; ctx.beginPath(); ctx.moveTo(-20, 0); ctx.quadraticCurveTo(-18, -36, 0, -44); ctx.quadraticCurveTo(18, -36, 20, 0); ctx.ellipse(0, 0, 20, 9, 0, 0, Math.PI); ctx.closePath(); ctx.fill();
    const hg = ctx.createRadialGradient(-6, -58, 3, 0, -52, 17); hg.addColorStop(0, lightC); hg.addColorStop(0.6, mainC); hg.addColorStop(1, darkC);
    ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(0, -52, 16, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.68)"; ctx.beginPath(); ctx.ellipse(-5, -58, 5, 3, -0.4, 0, Math.PI * 2); ctx.fill();
    if (crowned) {
      ctx.fillStyle = "#F59E0B"; ctx.beginPath();
      ctx.moveTo(-11, -67); ctx.lineTo(-14, -80); ctx.lineTo(-4, -73); ctx.lineTo(0, -83); ctx.lineTo(4, -73); ctx.lineTo(14, -80); ctx.lineTo(11, -67);
      ctx.closePath(); ctx.fill(); ctx.strokeStyle = "#FEF08A"; ctx.lineWidth = 2; ctx.stroke();
    }
    ctx.restore();
  }

  function drawClayCoin(ctx, x, y, rx = 38, ry = 16, thick = 10, isGold = true) {
    ctx.save();
    ctx.fillStyle = isGold ? "#D97706" : "#94A3B8";
    ctx.beginPath(); ctx.ellipse(x, y + thick, rx, ry, 0, 0, Math.PI); ctx.lineTo(x - rx, y); ctx.ellipse(x, y, rx, ry, 0, Math.PI, 0, true); ctx.closePath(); ctx.fill();
    const g = ctx.createLinearGradient(x - rx, y - ry, x + rx, y + ry);
    if (isGold) { g.addColorStop(0, "#FEF08A"); g.addColorStop(0.55, "#F59E0B"); g.addColorStop(1, "#D97706"); }
    else { g.addColorStop(0, "#F1F5F9"); g.addColorStop(0.6, "#CBD5E1"); g.addColorStop(1, "#94A3B8"); }
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = isGold ? "#FFFBEB" : "#FFFFFF"; ctx.lineWidth = 2.5; ctx.stroke(); ctx.restore();
  }

  function drawChanceCard(ctx, cx, cy, tag, headline, bigVal, p) {
    const sc = V.easeOutBack(V.clamp(p * 3.5, 0, 1));
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.04); ctx.scale(sc, sc);
    ctx.shadowColor = "rgba(62,44,28,0.22)"; ctx.shadowBlur = 32; ctx.shadowOffsetY = 14;
    ctx.fillStyle = "#FFFBF2"; V.roundRect(ctx, -260, -165, 520, 330, 26); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = "#F59E0B"; ctx.lineWidth = 6; ctx.stroke();
    ctx.fillStyle = "#F27457"; V.roundRect(ctx, -110, -140, 220, 48, 24); ctx.fill();
    ctx.fillStyle = "#FFFBF2"; ctx.font = `900 30px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(tag, 0, -115);
    ctx.fillStyle = "#3E2C1C"; ctx.font = `900 44px ${FONT}`; ctx.fillText(headline, 0, -24);
    ctx.fillStyle = "#D97706"; ctx.font = `900 84px ${FONT}`; ctx.fillText(bigVal, 0, 74);
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#F27457" }); }

  V.style = { PAL, drawBackdrop, boardIso, drawClayTile, drawBoard, drawClayPawn, drawClayCoin, drawChanceCard, drawChrome };
})();
