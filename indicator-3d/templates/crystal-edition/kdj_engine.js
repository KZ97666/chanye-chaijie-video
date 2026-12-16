/* assets/kdj_engine.js — 3:4 (1080x1440) v8 Unified 3D Crystal-Glass & Machined-Metal KDJ Engine */
(function () {
  const W = 1080, H = 1440, STAGE_B = 1192;
  const FONT = '"CJKDisplay", "PingFang SC", "Hiragino Sans GB", sans-serif';
  const NUM_FONT = '"DIN Alternate", "Helvetica Neue", "CJKDisplay", sans-serif';

  const C = {
    bg: "#050912",
    bgDeep: "#03060C",
    red: "#F23B63",
    redHi: "#FF92AC",
    redSide: "#8F1435",
    green: "#25DC9D",
    greenHi: "#86FFD6",
    greenSide: "#0B7250",
    gold: "#F5C249",
    goldHi: "#FFE6A0",
    goldDark: "#8F6210",
    blue: "#4FC2FF",
    blueHi: "#AEE6FF",
    blueSide: "#105E8F",
    purple: "#D65BFF",
    purpleHi: "#F5C6FF",
    purpleDark: "#6A168F",
    white: "#F2F6FF",
    whiteDark: "#7C8AA6",
    ink: "#D6E2FA",
    muted: "#7687A8",
  };

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function inv(v, a, b) { return clamp((v - a) / (b - a || 1e-6), 0, 1); }
  function easeOut(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
  function easeInOut(t) { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }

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

    const sx = opts.spotX != null ? opts.spotX : W * 0.52 + Math.sin(t * 0.45) * 24;
    const sy = opts.spotY != null ? opts.spotY : 470 + Math.cos(t * 0.36) * 20;
    const rad = g.createRadialGradient(sx, sy, 20, sx, sy, opts.spotR || 690);
    rad.addColorStop(0, opts.warmSpot ? "rgba(175, 42, 78, 0.20)" : "rgba(24, 58, 128, 0.34)");
    rad.addColorStop(0.55, "rgba(11, 24, 52, 0.14)");
    rad.addColorStop(1, "rgba(5, 9, 18, 0)");
    g.fillStyle = rad;
    g.fillRect(0, 0, W, STAGE_B);

    if (!opts.noGrid) {
      g.strokeStyle = "rgba(115, 165, 255, 0.038)";
      g.lineWidth = 1;
      g.beginPath();
      for (let x = 36; x < W; x += 36) { g.moveTo(x, 0); g.lineTo(x, STAGE_B); }
      for (let y = 36; y < STAGE_B; y += 36) { g.moveTo(0, y); g.lineTo(W, y); }
      g.stroke();
    }

    if (!opts.noDock) {
      g.fillStyle = C.bgDeep;
      g.fillRect(0, STAGE_B, W, H - STAGE_B);
      const sep = g.createLinearGradient(0, STAGE_B, W, STAGE_B);
      sep.addColorStop(0, "rgba(120, 160, 240, 0.02)");
      sep.addColorStop(0.5, "rgba(155, 195, 255, 0.16)");
      sep.addColorStop(1, "rgba(120, 160, 240, 0.02)");
      g.strokeStyle = sep; g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(0, STAGE_B); g.lineTo(W, STAGE_B); g.stroke();
    }

    // Persistent top-left compliance disclaimer (>=28px mobile floor)
    g.font = `400 28px ${FONT}`;
    g.fillStyle = "rgba(148, 166, 198, 0.64)";
    g.textAlign = "left"; g.textBaseline = "middle";
    g.fillText("本视频仅为知识科普，不构成任何投资建议", 52, 44);
    g.restore();
  }

  function drawObsidianFloor(g, yFloor) {
    g.save();
    const fl = g.createLinearGradient(0, yFloor, 0, yFloor + 175);
    fl.addColorStop(0, "rgba(85, 190, 255, 0.13)");
    fl.addColorStop(0.5, "rgba(22, 44, 88, 0.06)");
    fl.addColorStop(1, "rgba(5, 9, 18, 0)");
    g.fillStyle = fl;
    g.fillRect(0, yFloor, W, 175);
    g.strokeStyle = "rgba(120, 170, 255, 0.12)";
    g.lineWidth = 1.1;
    for (let k = 0; k <= 5; k++) {
      const yy = yFloor + k * k * 6.5;
      g.beginPath(); g.moveTo(28, yy); g.lineTo(W - 28, yy); g.stroke();
    }
    for (let k = -6; k <= 6; k++) {
      g.beginPath(); g.moveTo(W / 2 + k * 56, yFloor); g.lineTo(W / 2 + k * 145, yFloor + 165); g.stroke();
    }
    g.strokeStyle = "rgba(245, 194, 73, 0.42)"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(56, yFloor); g.lineTo(W - 56, yFloor); g.stroke();
    g.restore();
  }

  /* Restrained Apple-grade dark frosted glass (NO garish neon borders!) */
  function drawFrostedCard(g, x, y, w, h, opts) {
    opts = opts || {};
    const r = opts.r || 24;
    g.save();
    rrect(g, x, y, w, h, r);
    const bg = g.createLinearGradient(x, y, x, y + h);
    bg.addColorStop(0, opts.bgTop || "rgba(18, 28, 50, 0.88)");
    bg.addColorStop(1, opts.bgBot || "rgba(8, 13, 25, 0.94)");
    g.fillStyle = bg; g.fill();
    g.strokeStyle = opts.border || "rgba(155, 190, 245, 0.18)";
    g.lineWidth = opts.lw || 1.6; g.stroke();

    // Subtle specular glass top rim catch-light
    const hi = g.createLinearGradient(x + r, y, x + w - r, y);
    hi.addColorStop(0, "rgba(255,255,255,0)");
    hi.addColorStop(0.5, opts.topSheen || "rgba(255,255,255,0.26)");
    hi.addColorStop(1, "rgba(255,255,255,0)");
    g.strokeStyle = hi; g.lineWidth = 1.8;
    g.beginPath(); g.moveTo(x + r, y + 1); g.lineTo(x + w - r, y + 1); g.stroke();
    g.restore();
  }

  /* Refined crisp pill badge (clean high-contrast surface, restrained border, zero fuzzy bloat) */
  function drawPill(g, cx, cy, text, opts) {
    opts = opts || {};
    const fs = opts.fs || 30, padX = opts.padX || 22, padY = opts.padY || 10;
    const border = opts.border || C.gold, fg = opts.fg || C.white;
    const bg = opts.bg || "rgba(10, 16, 30, 0.94)";
    const alpha = opts.alpha != null ? opts.alpha : 1;
    if (alpha <= 0.01) return;
    g.save();
    g.globalAlpha = alpha;
    g.font = `${opts.weight || 800} ${fs}px ${FONT}`;
    const tw = g.measureText(text).width;
    const pw = tw + padX * 2, ph = fs + padY * 2;
    rrect(g, cx - pw / 2, cy - ph / 2, pw, ph, opts.radius != null ? opts.radius : ph / 2);
    // Subtle dark drop shadow for crisp lift over charts
    g.shadowColor = "rgba(0, 0, 0, 0.72)"; g.shadowBlur = 14; g.shadowOffsetY = 5;
    g.fillStyle = bg; g.fill();
    g.shadowBlur = 0; g.shadowOffsetY = 0;
    if (opts.glow) { g.shadowColor = border; g.shadowBlur = 10; }
    g.strokeStyle = border; g.lineWidth = opts.lw || 2.0; g.stroke();
    g.restore();

    g.save();
    g.globalAlpha = alpha;
    g.font = `${opts.weight || 800} ${fs}px ${FONT}`;
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(text, cx, cy + 1);
    g.restore();
  }

  /* Machined 3D metallic target ring (replaces fuzzy neon circle) */
  function drawCalloutCircle(g, x, y, r, color, t, alpha) {
    if (alpha != null && alpha <= 0.01) return;
    const pulse = 1 + Math.sin((t || 0) * 5.0) * 0.06;
    const R = r * pulse;
    g.save();
    g.globalAlpha = alpha != null ? alpha : 1;
    // Drop shadow
    g.strokeStyle = "rgba(0,0,0,0.65)"; g.lineWidth = 6;
    g.beginPath(); g.arc(x, y + 3, R, 0, Math.PI * 2); g.stroke();
    // Main ring
    g.shadowColor = color; g.shadowBlur = 12;
    g.strokeStyle = color; g.lineWidth = 3.8;
    g.beginPath(); g.arc(x, y, R, 0, Math.PI * 2); g.stroke();
    // Crisp white upper-arc specular highlight
    g.shadowBlur = 0;
    g.strokeStyle = "rgba(255,255,255,0.75)"; g.lineWidth = 1.6;
    g.beginPath(); g.arc(x, y, R - 1, -Math.PI * 0.82, -Math.PI * 0.18); g.stroke();
    // Subtle outer pulse halo
    g.globalAlpha = (alpha != null ? alpha : 1) * 0.24;
    g.strokeStyle = color; g.lineWidth = 1.6;
    g.beginPath(); g.arc(x, y, R * 1.34, 0, Math.PI * 2); g.stroke();
    g.restore();
  }

  /* ─── 3D EXTRUDED LUMINOUS CRYSTAL CANDLESTICK (EP01 Signature!) ─── */
  function draw3DCandle(g, cx, yO, yC, yH, yL, bw, depth, isRed, opts) {
    opts = opts || {};
    const top = Math.min(yO, yC);
    const bot = Math.max(yO, yC);
    const bh = Math.max(6, bot - top);
    const xL = cx - bw / 2, xR = cx + bw / 2;
    const dx = depth, dy = -depth * 0.52;
    const col = isRed ? C.red : C.green;
    const hiCol = isRed ? C.redHi : C.greenHi;
    const sideCol = isRed ? C.redSide : C.greenSide;
    const alpha = opts.alpha != null ? opts.alpha : 1;

    g.save();
    g.globalAlpha = alpha;

    if (opts.yFloor != null) {
      const dist = Math.max(0, opts.yFloor - bot);
      const refY = opts.yFloor + 6 + dist * 0.20;
      const refH = Math.min(bh * 0.36, 76);
      const rg = g.createLinearGradient(0, refY, 0, refY + refH);
      rg.addColorStop(0, isRed ? "rgba(242, 59, 99, 0.25)" : "rgba(37, 220, 157, 0.22)");
      rg.addColorStop(1, "rgba(0, 0, 0, 0)");
      g.fillStyle = rg;
      g.fillRect(xL, refY, bw, refH);
    }

    // Wicks
    g.save();
    g.strokeStyle = opts.wickColor || col;
    g.lineWidth = Math.max(2.6, bw * 0.12);
    g.lineCap = "round";
    if (yH < top - 1) {
      g.beginPath(); g.moveTo(cx + dx * 0.4, yH); g.lineTo(cx + dx * 0.4, top + dy * 0.4); g.stroke();
    }
    if (yL > bot + 1) {
      g.beginPath(); g.moveTo(cx, bot); g.lineTo(cx, yL); g.stroke();
    }
    g.restore();

    // Right 3D extruded bevel face
    g.fillStyle = sideCol;
    g.beginPath();
    g.moveTo(xR, top); g.lineTo(xR + dx, top + dy);
    g.lineTo(xR + dx, bot + dy); g.lineTo(xR, bot);
    g.closePath(); g.fill();

    // Front luminous crystal gradient face
    const fg = g.createLinearGradient(xL, top, xL, bot);
    if (isRed) {
      fg.addColorStop(0, opts.hot ? "#FFA0B6" : "#FF648A");
      fg.addColorStop(0.55, "#F0335F");
      fg.addColorStop(1, "#A3153B");
    } else {
      fg.addColorStop(0, opts.hot ? "#A8FFE2" : "#5BFFC7");
      fg.addColorStop(0.55, "#23DB9B");
      fg.addColorStop(1, "#0C865C");
    }
    if (opts.hot) { g.shadowColor = col; g.shadowBlur = 18; }
    g.fillStyle = fg;
    g.fillRect(xL, top, bw, bh);
    g.shadowBlur = 0;

    // Specular inner left glass sheen
    g.fillStyle = "rgba(255, 255, 255, 0.28)";
    g.fillRect(xL + 2, top + 2, Math.max(2, bw * 0.16), Math.max(1, bh - 4));

    // Top glossy diamond cap
    g.fillStyle = hiCol;
    g.beginPath();
    g.moveTo(xL, top); g.lineTo(xL + dx, top + dy);
    g.lineTo(xR + dx, top + dy); g.lineTo(xR, top);
    g.closePath(); g.fill();

    if (opts.hot) {
      g.strokeStyle = "rgba(255, 245, 225, 0.85)";
      g.lineWidth = 2; g.strokeRect(xL, top, bw, bh);
    }
    g.restore();
  }

  /* ─── 3D EXTRUDED CRYSTAL PRISM BAR (for RSV 90% KDJ Column — matches 3D Candles!) ─── */
  function draw3DCrystalPrism(g, x, yTop, w, h, depth, opts) {
    opts = opts || {};
    const dx = depth, dy = -depth * 0.52;
    const xL = x, xR = x + w, yBot = yTop + h;
    g.save();
    // Side extruded dark face
    g.fillStyle = opts.sideCol || C.blueSide;
    g.beginPath();
    g.moveTo(xR, yTop); g.lineTo(xR + dx, yTop + dy);
    g.lineTo(xR + dx, yBot + dy); g.lineTo(xR, yBot);
    g.closePath(); g.fill();

    // Front rich vertical crystal gradient
    const fg = g.createLinearGradient(xL, yTop, xL, yBot);
    fg.addColorStop(0, opts.topCol || "#7CE2FF");
    fg.addColorStop(0.55, opts.midCol || "#2CB8F5");
    fg.addColorStop(1, opts.botCol || "#14B88A");
    g.fillStyle = fg;
    g.fillRect(xL, yTop, w, h);

    // Specular left edge glass ridge
    g.fillStyle = "rgba(255, 255, 255, 0.34)";
    g.fillRect(xL + 3, yTop + 2, Math.max(4, w * 0.18), Math.max(2, h - 4));

    // Top diamond glossy cap
    g.fillStyle = opts.capCol || "#C4F2FF";
    g.beginPath();
    g.moveTo(xL, yTop); g.lineTo(xL + dx, yTop + dy);
    g.lineTo(xR + dx, yTop + dy); g.lineTo(xR, yTop);
    g.closePath(); g.fill();

    // Crisp rim outline
    g.strokeStyle = "rgba(255, 255, 255, 0.35)";
    g.lineWidth = 1.4; g.strokeRect(xL, yTop, w, h);
    g.restore();
  }

  /* ─── TRUE SCULPTED 3D METALLIC/CRYSTAL TUBE CURVE (Dark underside + Rich body + Crisp specular highlight, ZERO cheap neon blur!) ─── */
  function strokeSmoothPath(g, pts) {
    if (pts.length < 2) return;
    g.beginPath();
    g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < pts.length - 1; i++) {
      const p0 = pts[Math.max(0, i - 1)];
      const p1 = pts[i];
      const p2 = pts[i + 1];
      const p3 = pts[Math.min(pts.length - 1, i + 2)];
      const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
      const cp1y = p1[1] + (p2[1] - p0[1]) / 6;
      const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
      const cp2y = p2[1] - (p3[1] - p1[1]) / 6;
      g.bezierCurveTo(cp1x, cp1y, cp2x, cp2y, p2[0], p2[1]);
    }
    g.stroke();
  }

  function draw3DCurve(g, pts, color, hiColor, darkColor, opts) {
    opts = opts || {};
    if (!pts || pts.length < 2) return;
    const lw = opts.lw || 9.5;
    const alpha = opts.alpha != null ? opts.alpha : 1;
    if (alpha <= 0.01) return;

    g.save();
    g.globalAlpha = alpha;
    g.lineCap = "round";
    g.lineJoin = "round";

    // 1. Soft physical cast drop shadow below the 3D tube
    g.save();
    g.translate(3, 10);
    g.strokeStyle = "rgba(0, 0, 0, 0.68)";
    g.lineWidth = lw + 2;
    g.shadowColor = "rgba(0, 0, 0, 0.55)"; g.shadowBlur = 10;
    strokeSmoothPath(g, pts);
    g.restore();

    // 2. Dark metallic 3D cylindrical underside bevel (creates real roundness!)
    g.save();
    g.translate(0, lw * 0.24);
    g.strokeStyle = darkColor || "rgba(20, 26, 40, 0.9)";
    g.lineWidth = lw;
    strokeSmoothPath(g, pts);
    g.restore();

    // 3. Main solid cylindrical body (crisp, restrained micro-glow only)
    g.save();
    if (opts.glow > 0) { g.shadowColor = color; g.shadowBlur = opts.glow; }
    g.strokeStyle = color;
    g.lineWidth = lw * 0.88;
    strokeSmoothPath(g, pts);
    g.restore();

    // 4. Razor-sharp upper-edge studio specular streak (makes tube read as glossy machined 3D rod!)
    g.save();
    g.translate(0, -lw * 0.22);
    g.strokeStyle = hiColor || "#FFFFFF";
    g.globalAlpha = alpha * 0.86;
    g.lineWidth = Math.max(2.0, lw * 0.28);
    strokeSmoothPath(g, pts);
    g.restore();

    // 5. Optional subtle floor reflection below yFloor
    if (opts.yFloor != null) {
      g.save();
      g.globalAlpha = alpha * 0.14;
      g.translate(0, opts.yFloor + 36);
      g.scale(1, -0.22);
      g.translate(0, -opts.yFloor);
      g.strokeStyle = color;
      g.lineWidth = lw * 1.4;
      g.shadowColor = color; g.shadowBlur = 18;
      strokeSmoothPath(g, pts);
      g.restore();
    }
    g.restore();
  }

  /* ─── REAL SOFTWARE KDJ SUB-CHART GRID (0 / 20 / 50 / 80 / 100 + Subtle Tinted Zones) ─── */
  function drawKDJGrid(g, box, opts) {
    opts = opts || {};
    const { x, y, w, h } = box;
    const minV = opts.minV != null ? opts.minV : -12;
    const maxV = opts.maxV != null ? opts.maxV : 124;
    const yOf = (v) => y + (1 - (v - minV) / (maxV - minV)) * h;

    g.save();
    const y100 = yOf(100), y80 = yOf(80), y50 = yOf(50), y20 = yOf(20), y0 = yOf(0);
    g.fillStyle = "rgba(242, 59, 99, 0.085)";
    g.fillRect(x, y100, w, y80 - y100);
    g.fillStyle = "rgba(37, 220, 157, 0.075)";
    g.fillRect(x, y20, w, y0 - y20);

    // 100 Hard Ceiling Metallic Beam (3D 2-tone bar!)
    g.fillStyle = "rgba(120, 18, 38, 0.85)";
    g.fillRect(x, y100 - 1, w, 5);
    g.fillStyle = "rgba(255, 115, 145, 0.92)";
    g.fillRect(x, y100 - 2, w, 2.2);

    // 80 Overbought Dashed Red Rail
    g.strokeStyle = "rgba(242, 59, 99, 0.58)";
    g.lineWidth = 2; g.setLineDash([10, 7]);
    g.beginPath(); g.moveTo(x, y80); g.lineTo(x + w, y80); g.stroke();

    // 50 Midline
    g.strokeStyle = "rgba(130, 160, 210, 0.22)";
    g.lineWidth = 1.5; g.setLineDash([4, 6]);
    g.beginPath(); g.moveTo(x, y50); g.lineTo(x + w, y50); g.stroke();

    // 20 Oversold Dashed Green Rail
    g.strokeStyle = "rgba(37, 220, 157, 0.62)";
    g.lineWidth = 2; g.setLineDash([10, 7]);
    g.beginPath(); g.moveTo(x, y20); g.lineTo(x + w, y20); g.stroke();

    // 0 Floor Line
    g.setLineDash([]);
    g.strokeStyle = "rgba(130, 160, 210, 0.36)";
    g.lineWidth = 1.8;
    g.beginPath(); g.moveTo(x, y0); g.lineTo(x + w, y0); g.stroke();

    // Right-Edge Scale Numerals
    const fs = opts.tickFs || 26;
    g.font = `800 ${fs}px ${NUM_FONT}`;
    g.textAlign = "left"; g.textBaseline = "middle";
    const tx = x + w + 14;
    g.fillStyle = C.red;   g.fillText("100", tx, y100);
    g.fillStyle = C.redHi; g.fillText("80",  tx, y80);
    if (!opts.skip50) { g.fillStyle = C.muted; g.fillText("50", tx, y50); }
    g.fillStyle = C.green; g.fillText("20",  tx, y20);
    g.fillStyle = C.muted; g.fillText("0",   tx, y0);

    if (opts.zoneTags !== false) {
      g.font = `700 22px ${FONT}`;
      g.fillStyle = "rgba(255, 130, 155, 0.66)";
      g.fillText("超买区", x + 12, (y100 + y80) * 0.5);
      g.fillStyle = "rgba(95, 245, 195, 0.66)";
      g.fillText("超卖区", x + 12, (y20 + y0) * 0.5);
    }
    g.restore();
    return { yOf, y100, y80, y50, y20, y0 };
  }

  function drawLegendBar(g, x, y, opts) {
    opts = opts || {};
    const fs = opts.fs || 26;
    const items = [
      { col: C.white,  txt: "K 线(白)" },
      { col: C.gold,   txt: "D 线(黄)" },
      { col: C.purple, txt: "J 线(紫)" },
    ];
    g.save();
    g.font = `700 ${fs}px ${FONT}`;
    g.textAlign = "left"; g.textBaseline = "middle";
    let cx = x;
    items.forEach((it) => {
      g.fillStyle = it.col;
      rrect(g, cx, y - 4, 24, 8, 4); g.fill();
      g.fillText(it.txt, cx + 32, y);
      cx += 32 + g.measureText(it.txt).width + 24;
    });
    g.restore();
  }

  window.KD = {
    W, H, STAGE_B, FONT, NUM_FONT, C,
    clamp, lerp, inv, easeOut, easeInOut, rrect,
    drawBackdrop, drawObsidianFloor, drawFrostedCard, drawPill,
    drawCalloutCircle, draw3DCandle, draw3DCrystalPrism, draw3DCurve,
    drawKDJGrid, drawLegendBar,
  };
})();
