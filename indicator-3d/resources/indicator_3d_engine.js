/* resources/indicator_3d_engine.js — Master 3:4 (1080x1440) 3D Luminous Crystal Indicator Cinema Engine
 * Shared by the「指标」skill across all episodes (01 K线 / 02 成交量 / 03 均线 / 04 KDJ / 05 MACD / 06 BBI / 07 组合框架 / custom).
 * Exposes window.IND (plus aliases window.VL / window.KL for backward compatibility).
 */
(function () {
  const W = 1080, H = 1440, STAGE_B = 1192;
  const FONT = '"CJKDisplay", "PingFang SC", "Hiragino Sans GB", sans-serif';
  const NUM_FONT = '"DIN Alternate", "Helvetica Neue", "CJKDisplay", sans-serif';

  // Brand name hook: set window.__BRAND_NAME = "你的号名" anytime to brand cover/roadmap/ending in 1 second!
  window.__BRAND_NAME = window.__BRAND_NAME || "";

  const C = {
    bg: "#050914",
    bgDeep: "#03060D",
    red: "#F6456D",
    redHi: "#FF92B0",
    redSide: "#9B1539",
    green: "#2BE8A7",
    greenHi: "#84FFD6",
    greenSide: "#0C7B56",
    gold: "#F7C548",
    cyan: "#38E0FF",
    cyanHi: "#A6F3FF",
    cyanSide: "#106F94",
    blue: "#5BC8FF",
    purple: "#B77DFF",
    amber: "#FF9F43",
    white: "#F5F8FF",
    ink: "#D6E2FA",
    muted: "#7D8FB2",
  };

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function inv(v, a, b) { return clamp((v - a) / (b - a || 1e-6), 0, 1); }
  function easeOut(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
  function easeInOut(t) { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeBack(t) { t = clamp(t, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); }

  function rrect(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.beginPath();
    g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r);
    g.closePath();
  }

  function drawBackdrop(g, t, opts) {
    opts = opts || {};
    g.save();
    g.fillStyle = C.bg;
    g.fillRect(0, 0, W, H);

    const sx = opts.spotX != null ? opts.spotX : W * 0.5 + Math.sin(t * 0.42) * 40;
    const sy = opts.spotY != null ? opts.spotY : 500 + Math.cos(t * 0.34) * 28;
    const rad = g.createRadialGradient(sx, sy, 20, sx, sy, opts.spotR || 680);
    if (opts.warmSpot) {
      rad.addColorStop(0, "rgba(210, 52, 86, 0.24)");
      rad.addColorStop(0.55, "rgba(32, 18, 52, 0.16)");
    } else if (opts.cyanSpot) {
      rad.addColorStop(0, "rgba(24, 128, 175, 0.28)");
      rad.addColorStop(0.55, "rgba(10, 36, 68, 0.16)");
    } else if (opts.purpleSpot) {
      rad.addColorStop(0, "rgba(116, 62, 196, 0.28)");
      rad.addColorStop(0.55, "rgba(24, 16, 56, 0.16)");
    } else {
      rad.addColorStop(0, "rgba(28, 72, 146, 0.34)");
      rad.addColorStop(0.55, "rgba(12, 26, 58, 0.16)");
    }
    rad.addColorStop(1, "rgba(5, 9, 20, 0)");
    g.fillStyle = rad;
    g.fillRect(0, 0, W, STAGE_B);

    if (!opts.noGrid) {
      g.strokeStyle = "rgba(92, 180, 255, 0.045)";
      g.lineWidth = 1;
      g.beginPath();
      for (let x = 36; x < W; x += 36) { g.moveTo(x, 0); g.lineTo(x, STAGE_B); }
      for (let y = 36; y < STAGE_B; y += 36) { g.moveTo(0, y); g.lineTo(W, y); }
      g.stroke();
    }

    // Bottom pure obsidian subtitle dock
    g.fillStyle = C.bgDeep;
    g.fillRect(0, STAGE_B, W, H - STAGE_B);
    const sep = g.createLinearGradient(0, STAGE_B, W, STAGE_B);
    sep.addColorStop(0, "rgba(56, 224, 255, 0.02)");
    sep.addColorStop(0.5, "rgba(56, 224, 255, 0.22)");
    sep.addColorStop(1, "rgba(56, 224, 255, 0.02)");
    g.strokeStyle = sep; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(0, STAGE_B); g.lineTo(W, STAGE_B); g.stroke();

    // Persistent top-left compliance disclaimer (>=28px mobile floor)
    g.font = `400 28px ${FONT}`;
    g.fillStyle = "rgba(148, 166, 198, 0.62)";
    g.textAlign = "left"; g.textBaseline = "middle";
    g.fillText("本视频仅为知识科普，不构成任何投资建议", 52, 44);
    g.restore();
  }

  function drawObsidianFloor(g, yFloor, accent) {
    g.save();
    const fl = g.createLinearGradient(0, yFloor, 0, yFloor + 185);
    fl.addColorStop(0, accent === "gold" ? "rgba(247, 197, 72, 0.14)" : "rgba(56, 224, 255, 0.15)");
    fl.addColorStop(0.5, "rgba(20, 46, 92, 0.08)");
    fl.addColorStop(1, "rgba(5, 9, 20, 0)");
    g.fillStyle = fl;
    g.fillRect(0, yFloor, W, 185);

    g.strokeStyle = "rgba(105, 185, 255, 0.14)";
    g.lineWidth = 1.2;
    for (let k = 0; k <= 5; k++) {
      const yy = yFloor + k * k * 7;
      g.beginPath(); g.moveTo(28, yy); g.lineTo(W - 28, yy); g.stroke();
    }
    for (let k = -6; k <= 6; k++) {
      g.beginPath(); g.moveTo(W / 2 + k * 56, yFloor); g.lineTo(W / 2 + k * 145, yFloor + 175); g.stroke();
    }
    g.strokeStyle = accent === "gold" ? "rgba(247, 197, 72, 0.50)" : "rgba(56, 224, 255, 0.45)";
    g.lineWidth = 2;
    g.beginPath(); g.moveTo(52, yFloor); g.lineTo(W - 52, yFloor); g.stroke();
    g.restore();
  }

  function drawFrostedCard(g, x, y, w, h, opts) {
    opts = opts || {};
    const r = opts.r || 26;
    g.save();
    rrect(g, x, y, w, h, r);
    const bg = g.createLinearGradient(x, y, x, y + h);
    bg.addColorStop(0, opts.bgTop || "rgba(20, 34, 62, 0.92)");
    bg.addColorStop(1, opts.bgBot || "rgba(8, 15, 30, 0.95)");
    g.fillStyle = bg; g.fill();
    g.strokeStyle = opts.border || "rgba(120, 185, 250, 0.28)";
    g.lineWidth = opts.lw || 2.2; g.stroke();
    const hi = g.createLinearGradient(x + r, y, x + w - r, y);
    hi.addColorStop(0, "rgba(255,255,255,0)");
    hi.addColorStop(0.5, "rgba(255,255,255,0.28)");
    hi.addColorStop(1, "rgba(255,255,255,0)");
    g.strokeStyle = hi; g.lineWidth = 2;
    g.beginPath(); g.moveTo(x + r, y + 1); g.lineTo(x + w - r, y + 1); g.stroke();
    g.restore();
  }

  function drawPill(g, cx, cy, text, opts) {
    opts = opts || {};
    const fs = opts.fs || 30, padX = opts.padX || 26, padY = opts.padY || 12;
    const border = opts.border || C.gold, fg = opts.fg || C.white;
    const bg = opts.bg || "rgba(9, 15, 29, 0.92)";
    const alpha = opts.alpha != null ? opts.alpha : 1;
    if (alpha <= 0.01) return;
    g.save();
    g.globalAlpha = alpha;
    g.font = `${opts.weight || 700} ${fs}px ${FONT}`;
    const tw = g.measureText(text).width;
    const pw = tw + padX * 2, ph = fs + padY * 2;
    rrect(g, cx - pw / 2, cy - ph / 2, pw, ph, opts.radius != null ? opts.radius : ph / 2);
    g.fillStyle = bg; g.fill();
    if (opts.glow) { g.shadowColor = border; g.shadowBlur = 18; }
    g.strokeStyle = border; g.lineWidth = opts.lw || 2.5; g.stroke();
    g.restore();

    g.save();
    g.globalAlpha = alpha;
    g.font = `${opts.weight || 700} ${fs}px ${FONT}`;
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(text, cx, cy + 1);
    g.restore();
  }

  function drawCalloutCircle(g, x, y, r, color, t, alpha) {
    if (alpha != null && alpha <= 0.01) return;
    const pulse = 1 + Math.sin((t || 0) * 5.2) * 0.08;
    g.save();
    g.globalAlpha = alpha != null ? alpha : 1;
    g.shadowColor = color; g.shadowBlur = 22;
    g.strokeStyle = color; g.lineWidth = 4;
    g.beginPath(); g.arc(x, y, r * pulse, 0, Math.PI * 2); g.stroke();
    g.globalAlpha = (alpha != null ? alpha : 1) * 0.28;
    g.lineWidth = 2;
    g.beginPath(); g.arc(x, y, r * pulse * 1.35, 0, Math.PI * 2); g.stroke();
    g.restore();
  }

  /* ─── 3D EXTRUDED LUMINOUS CRYSTAL PRISM (Volume / Histogram / Weight Block) ─── */
  function draw3DVolPrism(g, cx, yBase, height, bw, depth, style, opts) {
    opts = opts || {};
    const bh = Math.max(4, height);
    const top = yBase - bh;
    const xL = cx - bw / 2, xR = cx + bw / 2;
    const dx = depth, dy = -depth * 0.50;
    const alpha = opts.alpha != null ? opts.alpha : 1;

    let c0, c1, c2, hi, side, glow, refl;
    if (style === "red") {
      c0 = opts.hot ? "#FFA1BA" : "#FF6288"; c1 = "#F23562"; c2 = "#9B1237";
      hi = "#FFB4C9"; side = "#851030"; glow = "#F6456D"; refl = "rgba(246, 69, 109, 0.28)";
    } else if (style === "green") {
      c0 = opts.hot ? "#A3FFE0" : "#5BFFC7"; c1 = "#26DE9E"; c2 = "#0C7B56";
      hi = "#B2FFE6"; side = "#0A6445"; glow = "#2BE8A7"; refl = "rgba(43, 232, 167, 0.24)";
    } else if (style === "gold") {
      c0 = "#FFE694"; c1 = "#F7C548"; c2 = "#A87412";
      hi = "#FFF0BA"; side = "#8F600B"; glow = "#F7C548"; refl = "rgba(247, 197, 72, 0.28)";
    } else if (style === "cyan") {
      c0 = "#A6F3FF"; c1 = "#38E0FF"; c2 = "#0E7299";
      hi = "#CCF8FF"; side = "#0B587A"; glow = "#38E0FF"; refl = "rgba(56, 224, 255, 0.26)";
    } else if (style === "purple") {
      c0 = "#DEC2FF"; c1 = "#B77DFF"; c2 = "#5E2B9E";
      hi = "#EBD9FF"; side = "#491F80"; glow = "#B77DFF"; refl = "rgba(183, 125, 255, 0.26)";
    } else {
      c0 = "#8FA2C2"; c1 = "#5A6E91"; c2 = "#2F3D57";
      hi = "#B4C4DF"; side = "#26324A"; glow = "#8FA2C2"; refl = "rgba(140, 165, 205, 0.16)";
    }

    g.save();
    g.globalAlpha = alpha;
    if (opts.reflect !== false) {
      const refH = Math.min(bh * 0.36, opts.maxRefl || 90);
      const rg = g.createLinearGradient(0, yBase + 4, 0, yBase + 4 + refH);
      rg.addColorStop(0, refl); rg.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = rg; g.fillRect(xL, yBase + 4, bw, refH);
    }

    g.fillStyle = side;
    g.beginPath();
    g.moveTo(xR, top); g.lineTo(xR + dx, top + dy);
    g.lineTo(xR + dx, yBase + dy); g.lineTo(xR, yBase);
    g.closePath(); g.fill();

    const fg = g.createLinearGradient(xL, top, xL, yBase);
    fg.addColorStop(0, c0); fg.addColorStop(0.55, c1); fg.addColorStop(1, c2);
    if (opts.hot) { g.shadowColor = glow; g.shadowBlur = opts.blur || 28; }
    g.fillStyle = fg; g.fillRect(xL, top, bw, bh);
    g.shadowBlur = 0;

    g.fillStyle = "rgba(255, 255, 255, 0.26)";
    g.fillRect(xL + 3, top + 2, Math.max(3, bw * 0.14), Math.max(1, bh - 4));

    if (opts.scanT != null && bh > 40) {
      const sy = yBase - ((opts.scanT % 1) * bh);
      const sg = g.createLinearGradient(xL, sy - 14, xL, sy + 14);
      sg.addColorStop(0, "rgba(255,255,255,0)");
      sg.addColorStop(0.5, "rgba(255,255,255,0.45)");
      sg.addColorStop(1, "rgba(255,255,255,0)");
      g.fillStyle = sg;
      g.fillRect(xL, Math.max(top, sy - 14), bw, Math.min(28, yBase - Math.max(top, sy - 14)));
    }

    g.fillStyle = hi;
    g.beginPath();
    g.moveTo(xL, top); g.lineTo(xL + dx, top + dy);
    g.lineTo(xR + dx, top + dy); g.lineTo(xR, top);
    g.closePath(); g.fill();

    if (opts.hot) {
      g.strokeStyle = "rgba(255, 248, 232, 0.78)";
      g.lineWidth = 2; g.strokeRect(xL, top, bw, bh);
    }
    g.restore();
  }

  /* ─── 3D EXTRUDED CRYSTAL CANDLESTICK ─── */
  function draw3DCandleHero(g, cx, yO, yC, yH, yL, bw, depth, isRed, opts) {
    opts = opts || {};
    const top = Math.min(yO, yC), bot = Math.max(yO, yC);
    const bh = Math.max(6, bot - top);
    const xL = cx - bw / 2, xR = cx + bw / 2;
    const dx = depth, dy = -depth * 0.50;
    const col = isRed ? C.red : C.green;
    const hiCol = isRed ? C.redHi : C.greenHi;
    const sideCol = isRed ? C.redSide : C.greenSide;
    const alpha = opts.alpha != null ? opts.alpha : 1;

    g.save();
    g.globalAlpha = alpha;
    g.save();
    g.strokeStyle = col; g.lineWidth = Math.max(3, bw * 0.13); g.lineCap = "round";
    if (yH < top - 1) { g.beginPath(); g.moveTo(cx + dx * 0.4, yH); g.lineTo(cx + dx * 0.4, top + dy * 0.4); g.stroke(); }
    if (yL > bot + 1) { g.beginPath(); g.moveTo(cx, bot); g.lineTo(cx, yL); g.stroke(); }
    g.restore();

    g.fillStyle = sideCol;
    g.beginPath();
    g.moveTo(xR, top); g.lineTo(xR + dx, top + dy);
    g.lineTo(xR + dx, bot + dy); g.lineTo(xR, bot);
    g.closePath(); g.fill();

    const fg = g.createLinearGradient(xL, top, xL, bot);
    if (isRed) {
      fg.addColorStop(0, opts.hot ? "#FFA1BA" : "#FF6288");
      fg.addColorStop(0.55, "#F23562"); fg.addColorStop(1, "#A8163D");
    } else {
      fg.addColorStop(0, opts.hot ? "#A3FFE0" : "#5BFFC7");
      fg.addColorStop(0.55, "#26DE9E"); fg.addColorStop(1, "#0E8B60");
    }
    if (opts.hot) { g.shadowColor = col; g.shadowBlur = 22; }
    g.fillStyle = fg; g.fillRect(xL, top, bw, bh);
    g.shadowBlur = 0;

    g.fillStyle = "rgba(255,255,255,0.24)";
    g.fillRect(xL + 2, top + 2, Math.max(2, bw * 0.15), Math.max(1, bh - 4));

    g.fillStyle = hiCol;
    g.beginPath();
    g.moveTo(xL, top); g.lineTo(xL + dx, top + dy);
    g.lineTo(xR + dx, top + dy); g.lineTo(xR, top);
    g.closePath(); g.fill();
    g.restore();
  }

  /* ─── 3D LUMINOUS CURVE WITH ANIMATED HEAD BEAD (MA / KDJ / DIF / DEA / BBI / BOLL) ─── */
  function drawLuminousCurve(g, pts, progress, color, opts) {
    opts = opts || {};
    if (!pts || pts.length < 2) return;
    const p = clamp(progress, 0, 1);
    const maxSeg = p * (pts.length - 1);
    if (maxSeg <= 0.001) return;

    g.save();
    if (opts.dash) g.setLineDash(opts.dash);
    g.shadowColor = color; g.shadowBlur = opts.blur != null ? opts.blur : 18;
    g.strokeStyle = color; g.lineWidth = opts.lw || 6; g.lineCap = "round"; g.lineJoin = "round";
    g.beginPath();
    for (let i = 0; i < pts.length; i++) {
      if (i <= maxSeg) {
        if (i === 0) g.moveTo(pts[i].x, pts[i].y);
        else g.lineTo(pts[i].x, pts[i].y);
      } else if (i - 1 < maxSeg) {
        const frac = maxSeg - (i - 1);
        g.lineTo(lerp(pts[i - 1].x, pts[i].x, frac), lerp(pts[i - 1].y, pts[i].y, frac));
      }
    }
    g.stroke();
    g.setLineDash([]);

    if (opts.headBead !== false) {
      const idx = Math.min(pts.length - 2, Math.floor(maxSeg));
      const frac = maxSeg - idx;
      const hx = lerp(pts[idx].x, pts[idx + 1].x, frac);
      const hy = lerp(pts[idx].y, pts[idx + 1].y, frac);
      g.fillStyle = C.white; g.shadowColor = color; g.shadowBlur = 20;
      g.beginPath(); g.arc(hx, hy, opts.beadR || 9, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }

  /* ─── SCULPTURAL 3D METALLIC BALANCE SCALE (with 3D Crystal Weights) ─── */
  function drawBalanceScale(g, cx, cy, w, tiltRad, t, opts) {
    opts = opts || {};
    g.save();
    g.translate(cx, cy);

    const beamY = -102, baseY = 268, halfW = w / 2;
    g.save();
    const glowBase = g.createRadialGradient(0, baseY + 12, 10, 0, baseY + 12, 140);
    glowBase.addColorStop(0, "rgba(56, 224, 255, 0.24)");
    glowBase.addColorStop(1, "rgba(56, 224, 255, 0)");
    g.fillStyle = glowBase;
    g.beginPath(); g.ellipse(0, baseY + 16, 130, 26, 0, 0, Math.PI * 2); g.fill();

    const bGrad = g.createLinearGradient(-96, baseY, 96, baseY + 28);
    bGrad.addColorStop(0, "#1E3054"); bGrad.addColorStop(0.5, "#36568A"); bGrad.addColorStop(1, "#14223D");
    rrect(g, -96, baseY, 192, 26, 13);
    g.fillStyle = bGrad; g.fill();
    g.strokeStyle = "rgba(56, 224, 255, 0.55)"; g.lineWidth = 2; g.stroke();

    const colGrad = g.createLinearGradient(-56, baseY - 18, 56, baseY);
    colGrad.addColorStop(0, "#A37218"); colGrad.addColorStop(0.5, "#FFE38A"); colGrad.addColorStop(1, "#946512");
    rrect(g, -54, baseY - 16, 108, 18, 8);
    g.fillStyle = colGrad; g.fill();

    const pilGrad = g.createLinearGradient(-14, 0, 14, 0);
    pilGrad.addColorStop(0, "#8C5D0E"); pilGrad.addColorStop(0.35, "#FFE596");
    pilGrad.addColorStop(0.65, "#F7C548"); pilGrad.addColorStop(1, "#7A4F0A");
    g.fillStyle = pilGrad;
    g.beginPath();
    g.moveTo(-14, baseY - 16); g.lineTo(-7, beamY); g.lineTo(7, beamY); g.lineTo(14, baseY - 16);
    g.closePath(); g.fill();
    g.restore();

    g.save();
    g.translate(0, beamY);
    g.rotate(tiltRad);
    const bmGrad = g.createLinearGradient(0, -8, 0, 8);
    bmGrad.addColorStop(0, "#FFF0B8"); bmGrad.addColorStop(0.45, "#F7C548"); bmGrad.addColorStop(1, "#9B6810");
    g.save();
    g.shadowColor = "rgba(247, 197, 72, 0.55)"; g.shadowBlur = 18;
    g.fillStyle = bmGrad;
    g.beginPath();
    g.moveTo(-halfW, -4); g.lineTo(0, -10); g.lineTo(halfW, -4);
    g.lineTo(halfW, 4); g.lineTo(0, 10); g.lineTo(-halfW, 4);
    g.closePath(); g.fill();
    g.restore();

    [-halfW, halfW].forEach((ex) => {
      g.fillStyle = "#FFE89E";
      g.beginPath(); g.arc(ex, 0, 9, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "#9B6810"; g.lineWidth = 2; g.stroke();
    });

    g.save();
    g.fillStyle = "#0B162C"; g.beginPath(); g.arc(0, 0, 20, 0, Math.PI * 2); g.fill();
    g.strokeStyle = C.gold; g.lineWidth = 5; g.stroke();
    g.fillStyle = C.cyan; g.shadowColor = C.cyan; g.shadowBlur = 14;
    g.beginPath(); g.arc(0, 0, 8, 0, Math.PI * 2); g.fill();
    g.restore();

    const sides = [
      { x: -halfW, col: C.red, hi: C.redHi, style: "red", label: opts.leftLabel || "左盘", val: opts.leftVal || "100" },
      { x: halfW, col: C.green, hi: C.greenHi, style: "green", label: opts.rightLabel || "右盘", val: opts.rightVal || "100" },
    ];
    const trayY = 152;
    sides.forEach((s) => {
      g.save();
      g.translate(s.x, 0);
      g.rotate(-tiltRad);
      g.strokeStyle = "rgba(247, 197, 72, 0.62)"; g.lineWidth = 2.4;
      g.beginPath(); g.moveTo(0, 6); g.lineTo(-96, trayY); g.moveTo(0, 6); g.lineTo(96, trayY); g.stroke();
      draw3DVolPrism(g, -6, trayY, 82, 92, 18, s.style, { hot: true, blur: 24, scanT: t * 0.65, reflect: false });

      const dishGrad = g.createLinearGradient(-108, trayY, 108, trayY + 26);
      dishGrad.addColorStop(0, "#8B6012"); dishGrad.addColorStop(0.5, "#FFE596"); dishGrad.addColorStop(1, "#78500B");
      g.fillStyle = dishGrad;
      g.beginPath();
      g.moveTo(-108, trayY); g.lineTo(108, trayY);
      g.quadraticCurveTo(86, trayY + 26, 0, trayY + 28);
      g.quadraticCurveTo(-86, trayY + 26, -108, trayY);
      g.closePath(); g.fill();

      const cardY = trayY + 46;
      drawFrostedCard(g, -132, cardY, 264, 116, { r: 20, border: s.col, lw: 2.8 });
      g.font = `700 30px ${FONT}`; g.fillStyle = s.hi;
      g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(s.label, 0, cardY + 36);
      g.font = `900 40px ${NUM_FONT}`; g.fillStyle = C.white;
      g.fillText(s.val, 0, cardY + 82);
      g.restore();
    });
    g.restore();

    g.save();
    const eqPulse = 1 + Math.sin(t * 5.5) * 0.05;
    g.translate(0, beamY - 76); g.scale(eqPulse, eqPulse);
    g.fillStyle = "rgba(8, 30, 54, 0.95)";
    g.beginPath(); g.arc(0, 0, 36, 0, Math.PI * 2); g.fill();
    g.shadowColor = C.cyan; g.shadowBlur = 22;
    g.strokeStyle = C.cyan; g.lineWidth = 3; g.stroke();
    g.font = `900 50px ${NUM_FONT}`; g.fillStyle = C.cyan;
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(opts.centerSym || "=", 0, 2);
    g.restore();
    g.restore();
  }

  /* ─── EXPRESSIVE STICKMAN ACTOR ─── */
  function drawStickmanActor(g, x, yFeet, dir, col, opts) {
    opts = opts || {};
    const sc = opts.scale || 1, t = opts.t || 0, phase = opts.phase || 0;
    const urgent = opts.urgent || false, reach = opts.reach || 0, ghost = opts.ghost || false;
    const bounce = urgent ? Math.abs(Math.sin(t * 14 + phase)) * 10 : Math.sin(t * 4 + phase) * 2.5;
    const stampL = urgent ? Math.max(0, Math.sin(t * 14 + phase)) * 14 : 0;
    const stampR = urgent ? Math.max(0, -Math.sin(t * 14 + phase)) * 14 : 0;

    g.save();
    g.translate(x, yFeet); g.scale(sc, sc);
    g.globalAlpha = opts.alpha != null ? opts.alpha : (ghost ? 0.36 : 1);
    g.fillStyle = "rgba(0,0,0,0.45)";
    g.beginPath(); g.ellipse(0, 2, 22, 6, 0, 0, Math.PI * 2); g.fill();

    const hipY = -38 - bounce, shY = -82 - bounce, lean = urgent ? dir * 8 : dir * 2;
    g.strokeStyle = col; g.lineWidth = 6; g.lineCap = "round"; g.lineJoin = "round";
    if (urgent) { g.shadowColor = col; g.shadowBlur = 14; }
    g.beginPath();
    g.moveTo(0, hipY); g.lineTo(-12, -16 - stampL); g.lineTo(-14, -stampL);
    g.moveTo(0, hipY); g.lineTo(12, -16 - stampR); g.lineTo(14, -stampR);
    g.moveTo(0, hipY); g.lineTo(lean, shY);
    g.stroke();

    const wave = urgent ? Math.sin(t * 16 + phase) * 14 : 0;
    const handX = lean + dir * lerp(24, 54, reach), handY = shY + lerp(16, 4, reach);
    g.beginPath();
    g.moveTo(lean, shY + 6); g.lineTo(lean - dir * 18, shY + 24 + wave * 0.4); g.lineTo(lean - dir * 26, shY + 8 - wave * 0.6);
    g.moveTo(lean, shY + 6); g.lineTo(lean + dir * lerp(14, 30, reach), shY + 18); g.lineTo(handX, handY);
    g.stroke();

    g.shadowBlur = 0;
    g.fillStyle = "#081022";
    g.beginPath(); g.arc(lean, shY - 18, 16, 0, Math.PI * 2); g.fill();
    g.strokeStyle = col; g.lineWidth = 5; g.stroke();
    g.fillStyle = C.white;
    g.beginPath(); g.arc(lean + dir * 5, shY - 20, 2.6, 0, Math.PI * 2); g.fill();

    if (opts.prop === "cash") {
      g.fillStyle = C.gold; rrect(g, handX - 14, handY - 12, 28, 22, 5); g.fill();
      g.font = `900 18px ${NUM_FONT}`; g.fillStyle = "#050914";
      g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("¥", handX, handY);
    } else if (opts.prop === "share") {
      g.fillStyle = C.green; rrect(g, handX - 14, handY - 12, 28, 22, 5); g.fill();
      g.font = `900 16px ${FONT}`; g.fillStyle = "#050914";
      g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("股", handX, handY);
    }
    g.restore();
  }

  /* ─── PARAMETERIZED 7-EPISODE SERIES ROADMAP CARD (Zero 北冥, Brand-Neutral Hook) ─── */
  function drawSeriesRoadmap(g, t, prog, activeEp, customList) {
    const items = customList || [
      { ep: 1, n: "01", name: "K 线" },
      { ep: 2, n: "02", name: "成交量" },
      { ep: 3, n: "03", name: "均线" },
      { ep: 4, n: "04", name: "KDJ" },
      { ep: 5, n: "05", name: "MACD" },
      { ep: 6, n: "06", name: "BBI" },
      { ep: 7, n: "07", name: "组合框架" },
    ];
    const x = 94, y = 178, w = 892, h = 940;
    drawFrostedCard(g, x, y, w, h, { r: 30, border: "rgba(56, 224, 255, 0.34)" });

    const brandTitle = window.__BRAND_NAME ? `${window.__BRAND_NAME} · 指标系列` : "速通指标 · 专栏";
    g.save();
    g.font = `800 54px ${FONT}`; g.fillStyle = C.white;
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(brandTitle, W / 2, y + 72);
    g.font = `600 28px ${FONT}`; g.fillStyle = C.cyan;
    g.fillText("7 期底层指标体系 · 从 0 到 1 串成一条线", W / 2, y + 124);
    g.restore();

    const rowH = 98, gap = 12, startY = y + 174;
    items.forEach((it, idx) => {
      const rp = easeBack(inv(prog, idx * 0.06, idx * 0.06 + 0.34));
      const ry = startY + idx * (rowH + gap);
      const isNow = it.ep === activeEp;
      const isDone = it.ep < activeEp;
      const isNext = it.ep === activeEp + 1;
      g.save();
      g.globalAlpha = clamp(rp, 0, 1);
      g.translate((1 - clamp(rp, 0, 1)) * 45, 0);

      rrect(g, x + 36, ry, w - 72, rowH, 20);
      if (isNow) {
        const hg = g.createLinearGradient(x + 36, ry, x + w - 36, ry);
        hg.addColorStop(0, "rgba(56, 224, 255, 0.22)");
        hg.addColorStop(0.55, "rgba(247, 197, 72, 0.16)");
        hg.addColorStop(1, "rgba(246, 69, 109, 0.14)");
        g.fillStyle = hg; g.fill();
        g.shadowColor = C.cyan; g.shadowBlur = 20;
        g.strokeStyle = C.cyan; g.lineWidth = 3.2; g.stroke();
        g.shadowBlur = 0;
      } else {
        g.fillStyle = isDone ? "rgba(43, 232, 167, 0.08)" : "rgba(12, 20, 38, 0.72)";
        g.fill();
        g.strokeStyle = isDone ? "rgba(43, 232, 167, 0.35)" : "rgba(120, 160, 220, 0.16)";
        g.lineWidth = 1.6; g.stroke();
      }

      rrect(g, x + 56, ry + 18, 78, 62, 14);
      g.fillStyle = isNow ? C.cyan : (isDone ? "rgba(43, 232, 167, 0.24)" : "rgba(120, 160, 220, 0.14)");
      g.fill();
      g.font = `900 34px ${NUM_FONT}`;
      g.fillStyle = isNow ? "#050914" : (isDone ? C.green : C.muted);
      g.textAlign = "center"; g.textBaseline = "middle";
      g.fillText(it.n, x + 95, ry + 50);

      g.font = `${isNow ? 800 : 600} ${isNow ? 42 : 36}px ${FONT}`;
      g.fillStyle = isNow ? C.white : (isDone ? C.ink : C.muted);
      g.textAlign = "left";
      g.fillText(it.name, x + 162, ry + 50);

      if (isNow) {
        drawPill(g, x + w - 134, ry + 49, "本期解锁", {
          fs: 28, border: C.gold, fg: "#050914", bg: C.gold, padX: 22, padY: 9,
        });
      } else if (isDone) {
        drawPill(g, x + w - 128, ry + 49, "已完结 ✓", {
          fs: 26, border: C.green, fg: C.green, bg: "rgba(10, 32, 26, 0.85)", padX: 18, padY: 8,
        });
      } else if (isNext) {
        g.font = `600 28px ${FONT}`; g.fillStyle = "rgba(247, 197, 72, 0.72)";
        g.textAlign = "right"; g.fillText("下期预告 →", x + w - 62, ry + 50);
      }
      g.restore();
    });
  }

  const API = {
    W, H, STAGE_B, FONT, NUM_FONT, C,
    clamp, lerp, inv, easeOut, easeInOut, easeBack, rrect,
    drawBackdrop, drawObsidianFloor, drawFrostedCard, drawPill, drawCalloutCircle,
    draw3DVolPrism, draw3DCandleHero, drawLuminousCurve, drawBalanceScale,
    drawStickmanActor, drawSeriesRoadmap,
  };
  window.IND = API;
  window.VL = API;
  window.KL = API;
})();
