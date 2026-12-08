// _video-core/engines/physics-sandbox.js (S4 · 物理机关 / 弹珠沙盒)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;
  const simCache = {};

  function getGalton(opts = {}) {
    const key = JSON.stringify(opts);
    if (simCache[key]) return simCache[key];
    const numBalls = opts.numBalls || 96, dur = opts.dur || 4.6, seed = opts.seed || 20261208;
    const winners = opts.winnerIndices || [14, 31, 46, 60, 74, 86];
    const cx = opts.cx || 540, topY = opts.topY || 350, floorY = opts.floorY || 1080, binTop = floorY - 245;
    const left = cx - 420, right = cx + 420, winL = cx - 78, winR = cx + 78;
    const fps = 60, steps = Math.ceil(fps * dur), ballR = 13.5, pegR = 9.5;
    const pegs = [];
    for (let row = 0; row < 6; row++) {
      const count = 4 + row, spacing = 104, startX = cx - ((count - 1) * spacing) / 2, py = topY + 95 + row * 62;
      for (let c = 0; c < count; c++) pegs.push({ x: startX + c * spacing, y: py });
    }
    const winSet = new Set(winners), rng = V.mulberry32(seed);
    const balls = Array.from({ length: numBalls }, (_, i) => ({
      x: cx + (rng() - 0.5) * 26, y: topY, vx: (rng() - 0.5) * 35, vy: 30 + rng() * 35,
      spawnTime: 0.08 + (i / numBalls) * (dur * 0.56), active: false,
      isWin: winSet.has(i), sideBias: (i % 2 === 0 ? -1 : 1) * (120 + rng() * 110)
    }));
    const frames = [], dt = 1 / fps, sdt = dt / 2;
    for (let step = 0; step <= steps; step++) {
      const st = step * dt;
      for (let ss = 0; ss < 2; ss++) {
        for (const b of balls) {
          if (st < b.spawnTime) continue;
          b.active = true; b.vy += 1280 * sdt;
          if (b.y > topY + 70 && b.y < binTop + 20) {
            if (b.isWin) { b.vx += (cx - b.x) * 6.5 * sdt; b.vx *= 0.985; }
            else if (b.y > binTop - 140 && Math.abs(b.x - cx) < 105) b.vx += (b.x >= cx ? 1 : -1) * 1450 * sdt;
            else b.vx += b.sideBias * 0.75 * sdt;
          }
          b.x += b.vx * sdt; b.y += b.vy * sdt;
          for (const peg of pegs) {
            const dx = b.x - peg.x, dy = b.y - peg.y, d = Math.hypot(dx, dy), minD = ballR + pegR;
            if (d < minD && d > 0.001) {
              const nx = dx / d, ny = dy / d;
              b.x = peg.x + nx * minD; b.y = peg.y + ny * minD;
              const vn = b.vx * nx + b.vy * ny;
              if (vn < 0) { b.vx -= 1.52 * vn * nx; b.vy -= 1.52 * vn * ny; b.vx += (b.isWin ? (cx - b.x) * 0.5 : (rng() - 0.5) * 85); }
            }
          }
          if (b.x < left + ballR) { b.x = left + ballR; b.vx = Math.abs(b.vx) * 0.55; }
          if (b.x > right - ballR) { b.x = right - ballR; b.vx = -Math.abs(b.vx) * 0.55; }
          if (b.y > binTop) {
            for (const wx of [winL, winR]) {
              const dx = b.x - wx;
              if (Math.abs(dx) < ballR + 5) {
                if (b.isWin) { b.x = V.clamp(b.x, winL + ballR + 5, winR - ballR - 5); b.vx *= -0.4; }
                else { b.x = dx < 0 ? wx - ballR - 5 : wx + ballR + 5; b.vx = (dx < 0 ? -1 : 1) * Math.abs(b.vx) * 0.5; }
              }
            }
          }
          if (b.y > floorY - ballR) { b.y = floorY - ballR; b.vy = -Math.abs(b.vy) * 0.25; b.vx *= 0.86; }
        }
      }
      const snap = []; let winCount = 0;
      for (const b of balls) { if (!b.active) continue; if (b.isWin && b.y > binTop + 25) winCount++; snap.push({ x: b.x, y: b.y, isWin: b.isWin }); }
      frames.push({ balls: snap, winCount });
    }
    return (simCache[key] = { pegs, frames, fps, ballR, pegR, left, right, floorY, binTop, winL, winR });
  }

  function drawBackdrop(ctx, L) {
    const bg = ctx.createLinearGradient(0, 0, 0, L.H);
    bg.addColorStop(0, "#FAF7F0"); bg.addColorStop(1, "#EFE8DA");
    ctx.fillStyle = bg; ctx.fillRect(0, 0, L.W, L.H);
    ctx.fillStyle = "rgba(120,108,88,0.11)";
    for (let x = 54; x < L.W; x += 54) for (let y = 54; y < L.H; y += 54) {
      ctx.beginPath(); ctx.arc(x, y, 2.2, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawMarble(ctx, x, y, r, mainC, lightC, darkC) {
    ctx.save();
    ctx.fillStyle = "rgba(30,24,18,0.16)"; ctx.beginPath(); ctx.ellipse(x + 3, y + 5, r * 0.96, r * 0.88, 0, 0, Math.PI * 2); ctx.fill();
    const g = ctx.createRadialGradient(x - r * 0.34, y - r * 0.36, r * 0.12, x, y, r);
    g.addColorStop(0, lightC); g.addColorStop(0.55, mainC); g.addColorStop(1, darkC);
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.68)"; ctx.beginPath(); ctx.ellipse(x - r * 0.32, y - r * 0.35, r * 0.28, r * 0.17, -0.5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }

  function drawGaltonBoard(ctx, sim, simT) {
    const fi = V.clamp(Math.floor(simT * sim.fps), 0, sim.frames.length - 1);
    const fr = sim.frames[fi];
    ctx.save();
    ctx.strokeStyle = "#CBD5E1"; ctx.lineWidth = 6;
    ctx.strokeRect(sim.left, sim.binTop, sim.right - sim.left, sim.floorY - sim.binTop);
    ctx.fillStyle = "rgba(16,185,129,0.14)"; ctx.fillRect(sim.winL, sim.binTop, sim.winR - sim.winL, sim.floorY - sim.binTop);
    ctx.strokeStyle = "#10B981"; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(sim.winL, sim.binTop); ctx.lineTo(sim.winL, sim.floorY); ctx.moveTo(sim.winR, sim.binTop); ctx.lineTo(sim.winR, sim.floorY); ctx.stroke();
    for (const p of sim.pegs) {
      ctx.fillStyle = "#94A3B8"; ctx.beginPath(); ctx.arc(p.x, p.y, sim.pegR, 0, Math.PI * 2); ctx.fill();
    }
    for (const b of fr.balls) {
      if (b.isWin) drawMarble(ctx, b.x, b.y, sim.ballR, "#10B981", "#A7F3D0", "#047857");
      else drawMarble(ctx, b.x, b.y, sim.ballR, "#94A3B8", "#E2E8F0", "#475569");
    }
    ctx.restore();
    return fr.winCount;
  }

  function drawGear(ctx, cx, cy, outerR, teeth, angle, fillC, rimC, label = "") {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(angle);
    ctx.shadowColor = "rgba(30,24,18,0.16)"; ctx.shadowBlur = 18; ctx.shadowOffsetY = 9;
    const innerR = outerR - 22;
    ctx.beginPath();
    for (let i = 0; i < teeth; i++) {
      const a0 = (i / teeth) * Math.PI * 2, a1 = a0 + (0.22 / teeth) * Math.PI * 2, a2 = a0 + (0.48 / teeth) * Math.PI * 2, a3 = a0 + (0.72 / teeth) * Math.PI * 2;
      if (i === 0) ctx.moveTo(Math.cos(a0) * innerR, Math.sin(a0) * innerR); else ctx.lineTo(Math.cos(a0) * innerR, Math.sin(a0) * innerR);
      ctx.lineTo(Math.cos(a1) * outerR, Math.sin(a1) * outerR); ctx.lineTo(Math.cos(a2) * outerR, Math.sin(a2) * outerR); ctx.lineTo(Math.cos(a3) * innerR, Math.sin(a3) * innerR);
    }
    ctx.closePath(); ctx.fillStyle = fillC; ctx.fill(); ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
    ctx.strokeStyle = rimC; ctx.lineWidth = 4; ctx.stroke();
    ctx.fillStyle = "#FAF7F0"; ctx.beginPath(); ctx.arc(0, 0, innerR * 0.28, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = rimC; ctx.lineWidth = 5; ctx.stroke(); ctx.restore();
    if (label) {
      ctx.save(); ctx.fillStyle = "#1E293B"; ctx.font = `900 32px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(label, cx, cy + outerR + 36); ctx.restore();
    }
  }

  function drawSeesaw(ctx, cx, cy, width, tiltRad, leftLabel, rightLabel) {
    ctx.save();
    ctx.fillStyle = "#64748B"; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx - 48, cy + 88); ctx.lineTo(cx + 48, cy + 88); ctx.closePath(); ctx.fill();
    ctx.translate(cx, cy); ctx.rotate(tiltRad);
    ctx.fillStyle = "#1E293B"; V.roundRect(ctx, -width / 2, -14, width, 28, 12); ctx.fill();
    ctx.fillStyle = "#E85D3F"; V.roundRect(ctx, -width / 2 + 24, -108, 172, 92, 16); ctx.fill();
    ctx.fillStyle = "#FFFFFF"; ctx.font = `900 32px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(leftLabel, -width / 2 + 110, -62);
    ctx.fillStyle = "#10B981"; V.roundRect(ctx, width / 2 - 196, -138, 172, 122, 16); ctx.fill();
    ctx.fillStyle = "#FFFFFF"; ctx.fillText(rightLabel, width / 2 - 110, -77);
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#10B981" }); }

  V.style = { getGalton, drawBackdrop, drawMarble, drawGaltonBoard, drawGear, drawSeesaw, drawChrome };
})();
