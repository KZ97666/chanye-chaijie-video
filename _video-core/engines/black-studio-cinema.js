/* black-studio-cinema.js v9.0 — 半只肥猫 Full Kinetic Motion-Graphics + Photoreal Black-Studio Cinema Engine
 * Benchmarked on final approved Ascend 950 EP1 (v9) & EP2 (kinetic):
 *   - WebGL 2.5D Parallax Relighting + Edge Feather + Voice Envelope + Optical Loupe (dark pill label)
 *   - Frameless Kinetic Primitives: Top/Bottom & Side Scrims, GlowBar, Stamp, CJK-safe Odometer,
 *     ParticleStream, PulsePath, WarmDossierCard (max 1-2x/video), FlareCut, Locked 4s Silicon-Wafer Outro
 *   - ANTI-PPT: Never use fillRoundRect to draw boxed side-by-side comparison cards or KPI grids!
 */
(function () {
  const W = 1920, H = 1080;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invLerp = (a, b, v) => (b === a ? 0 : clamp((v - a) / (b - a), 0, 1));
  const easeOut = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const easeInOut = (t) => { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  const easeOutBack = (t) => { t = clamp(t, 0, 1); const c1 = 1.55, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
  const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const FONT = '"CJKDisplay", "PingFang SC", "Hiragino Sans GB", sans-serif';
  const MONO = '"SF Mono", "Menlo", "PingFang SC", monospace';
  const IMGS = {};
  let curT = 0;

  function setTime(t) { curT = t || 0; }
  function preloadImages(map) {
    Object.keys(map || {}).forEach((k) => { const im = new Image(); im.src = map[k]; IMGS[k] = im; });
  }
  function getVoiceEnergy(t) {
    const env = window.__VOICE_ENV;
    const tt = t !== undefined ? t : curT;
    if (!env || !env.data || !env.data.length) return 0.35 + 0.25 * Math.sin(tt * 3.8);
    const idx = clamp(Math.floor(tt * (env.fps || 30)), 0, env.data.length - 1);
    const v0 = (env.data.charCodeAt(idx) - 48) / 9;
    const v1 = (env.data.charCodeAt(Math.min(idx + 1, env.data.length - 1)) - 48) / 9;
    return clamp(lerp(v0, v1, (tt * (env.fps || 30)) % 1), 0, 1);
  }
  function clearBlack(g) { g.fillStyle = "#000000"; g.fillRect(0, 0, W, H); }
  function roundRectPath(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }
  function fillRoundRect(g, x, y, w, h, r, fill, stroke, lw) {
    g.save(); g.beginPath(); roundRectPath(g, x, y, w, h, r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 2; g.stroke(); }
    g.restore();
  }
  function shakeOffset(t, hitT, amp) {
    const dt = t - hitT;
    if (dt < 0 || dt > 0.42) return [0, 0];
    const decay = Math.exp(-dt * 9.5) * (amp || 5);
    return [Math.sin(dt * 72) * decay, Math.cos(dt * 58) * decay * 0.75];
  }
  function drawShockwave(g, cx, cy, t, hitT, color, maxR) {
    const dt = t - hitT;
    if (dt < 0 || dt > 0.85) return;
    g.save(); g.globalCompositeOperation = "lighter";
    [0, 0.12].forEach((delay, idx) => {
      const p = clamp((dt - delay) / 0.65, 0, 1);
      if (p <= 0 || p >= 1) return;
      const r = lerp(24, (maxR || 420) * (idx === 0 ? 1 : 0.75), easeOut(p));
      g.strokeStyle = color; g.globalAlpha = (1 - p) * (idx === 0 ? 0.72 : 0.42);
      g.lineWidth = lerp(idx === 0 ? 5 : 3, 1, p);
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.stroke();
    });
    g.restore();
  }
  function drawScanGrid(g, t, alpha, color) {
    if (alpha <= 0.01) return;
    const ve = getVoiceEnergy(t);
    g.save(); g.globalAlpha = alpha * (0.85 + ve * 0.3);
    g.strokeStyle = color || "rgba(56,189,248,0.07)"; g.lineWidth = 1;
    const step = 96, ox = (t * 10) % step;
    for (let x = -step + ox; x < W + step; x += step) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
    for (let y = 0; y < H; y += step) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    const sy = ((t * 135) % (H + 200)) - 100;
    const grd = g.createLinearGradient(0, sy - 60, 0, sy + 60);
    grd.addColorStop(0, "rgba(56,189,248,0)"); grd.addColorStop(0.5, "rgba(56,189,248,0.09)"); grd.addColorStop(1, "rgba(56,189,248,0)");
    g.fillStyle = grd; g.fillRect(0, sy - 60, W, 120); g.restore();
  }
  function drawSpotlight(g, tx, ty, r, strength) {
    if (strength <= 0.01) return;
    g.save();
    const rg = g.createRadialGradient(tx, ty, r * 0.45, tx, ty, r * 1.65);
    rg.addColorStop(0, "rgba(0,0,0,0)"); rg.addColorStop(1, `rgba(0,0,0,${clamp(strength, 0, 0.92).toFixed(2)})`);
    g.fillStyle = rg; g.fillRect(0, 0, W, H); g.restore();
  }
  function drawOdometer(g, str, x, y, prog, opts) {
    if (prog <= 0.001) return;
    const o = opts || {}, size = o.size || 120, color = o.color || "#F5B94C";
    const alpha = (o.alpha !== undefined ? o.alpha : 1) * clamp(prog * 5, 0, 1);
    const chars = String(str).split("");
    g.save(); g.globalAlpha = clamp(alpha, 0, 1);
    g.font = `900 ${size}px ${MONO}`; g.textBaseline = "middle"; g.textAlign = "center";
    const cw = size * 0.62;
    const charWidth = (c) => (/[\u4e00-\u9fff]/.test(c) ? size * 1.04 : (c === "," || c === "." ? cw * 0.45 : (c === " " ? cw * 0.48 : cw)));
    const totalW = chars.reduce((s, c) => s + charWidth(c), 0);
    let curX = o.align === "left" ? x : (o.align === "right" ? x - totalW : x - totalW * 0.5);
    const clipH = size * 1.18;
    chars.forEach((ch, idx) => {
      const w = charWidth(ch), cx = curX + w * 0.5;
      curX += w;
      if (/\d/.test(ch)) {
        const target = parseInt(ch, 10), eased = easeOut(clamp((prog - idx * 0.06) / Math.max(0.25, 1 - chars.length * 0.05), 0, 1));
        const roll = lerp(target + 9 + idx * 2, target, eased), d0 = ((Math.floor(roll) % 10) + 10) % 10, d1 = (d0 + 1) % 10, frac = roll - Math.floor(roll);
        g.save(); g.beginPath(); g.rect(cx - w * 0.6, y - clipH * 0.5, w * 1.2, clipH); g.clip();
        if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.blur || 28; g.shadowOffsetX = 0; g.shadowOffsetY = 0; }
        g.fillStyle = color; g.fillText(String(d0), cx, y + frac * size * 1.05);
        if (frac > 0.01) g.fillText(String(d1), cx, y - (1 - frac) * size * 1.05);
        g.restore();
      } else {
        g.save();
        if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.blur || 24; g.shadowOffsetX = 0; g.shadowOffsetY = 0; }
        g.fillStyle = color; g.fillText(ch, cx, y); g.restore();
      }
    });
    g.restore();
  }
  function drawParticleStream(g, x0, y0, x1, y1, t, opts) {
    const o = opts || {}, count = o.count || 24, speed = o.speed || 0.8, spread = o.spread || 14;
    const col = o.color || "#38BDF8", sz = o.size || 4, alpha = o.alpha !== undefined ? o.alpha : 1;
    if (alpha <= 0.01) return;
    g.save(); g.globalCompositeOperation = "lighter";
    for (let i = 0; i < count; i++) {
      const u = ((t * speed + hash(i * 19.3)) % 1), lane = (hash(i * 7.1) - 0.5) * 2 * spread;
      const px = lerp(x0, x1, u), py = lerp(y0, y1, u) + lane + Math.sin(u * 12 + i) * (spread * 0.12);
      g.fillStyle = col; g.globalAlpha = Math.sin(u * Math.PI) * alpha * (0.45 + 0.55 * hash(i * 3.7));
      g.beginPath(); g.ellipse(px, py, sz * (o.stretch || 2.4), sz * 0.65, Math.atan2(y1 - y0, x1 - x0), 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }
  function drawWarmDossierCard(g, cx, cy, w, h, tilt, t, startT, badge, title, items, hlIdx, alpha) {
    if (alpha <= 0.01) return;
    const pop = easeOutBack(invLerp(startT, startT + 0.55, t));
    g.save(); g.globalAlpha = clamp(alpha * pop, 0, 1);
    g.translate(cx, cy + lerp(48, 0, clamp(pop, 0, 1)));
    g.rotate((tilt || -0.028) + Math.sin(t * 0.9) * 0.004);
    g.shadowColor = "rgba(0,0,0,0.72)"; g.shadowBlur = 44; g.shadowOffsetX = 0; g.shadowOffsetY = 22;
    fillRoundRect(g, -w * 0.5, -h * 0.5, w, h, 18, "#F5EFE2", "#D6CBB4", 3);
    g.shadowBlur = 0; g.shadowOffsetX = 0; g.shadowOffsetY = 0; g.shadowColor = "transparent";
    g.font = `900 19px ${MONO}`;
    const bw = Math.min(w - 72, Math.max(220, Math.ceil(g.measureText(badge).width) + 40));
    fillRoundRect(g, -w * 0.5 + 36, -h * 0.5 + 30, bw, 36, 6, "#1E293B");
    drawText(g, badge, -w * 0.5 + 36 + bw * 0.5, -h * 0.5 + 48, { size: 19, weight: 900, color: "#F5B94C", mono: true });
    drawText(g, title, -w * 0.5 + 38, -h * 0.5 + 110, { size: 40, weight: 900, color: "#0F172A", align: "left" });
    g.strokeStyle = "#CBD5E1"; g.lineWidth = 2;
    g.beginPath(); g.moveTo(-w * 0.5 + 36, -h * 0.5 + 146); g.lineTo(w * 0.5 - 36, -h * 0.5 + 146); g.stroke();
    items.forEach((it, idx) => {
      const iy = -h * 0.5 + 196 + idx * 62, ip = easeOut(invLerp(startT + 0.35 + idx * 0.28, startT + 0.75 + idx * 0.28, t));
      if (ip <= 0.01) return;
      g.save(); g.globalAlpha = clamp(alpha * ip, 0, 1);
      if (idx === hlIdx) {
        const hp = easeOut(invLerp(startT + 1.1 + idx * 0.25, startT + 1.7 + idx * 0.25, t));
        g.fillStyle = "rgba(250,204,21,0.58)"; g.fillRect(-w * 0.5 + 34, iy - 22, (w - 72) * hp, 44);
      }
      drawText(g, `0${idx + 1}`, -w * 0.5 + 44, iy, { size: 24, weight: 900, color: "#B45309", align: "left", mono: true });
      drawText(g, it, -w * 0.5 + 94, iy, { size: 29, weight: 800, color: "#1E293B", align: "left" });
      g.restore();
    });
    g.restore();
  }
  // A locked photographic layer. Render the mechanism separately in the act.
  function drawPlate(g, key) {
    drawPhoto(g, key, { fx: false, zoom: 1, panX: 0, panY: 0 });
  }

  function drawPhoto(g, key, opts) {
    const im = IMGS[key];
    if (!im || !im.complete || !im.naturalWidth) return;
    const o = opts || {}, alpha = o.alpha !== undefined ? o.alpha : 1;
    if (alpha <= 0.002) return;
    const zoom = o.zoom !== undefined ? o.zoom : 1, bw = o.w || W, bh = o.h || H;
    const cx = o.cx !== undefined ? o.cx : W * 0.5, cy = o.cy !== undefined ? o.cy : H * 0.5;
    const sc = (o.fit === "contain" ? Math.min(bw / im.naturalWidth, bh / im.naturalHeight) : Math.max(bw / im.naturalWidth, bh / im.naturalHeight)) * zoom;
    const dw = im.naturalWidth * sc, dh = im.naturalHeight * sc;
    let src = im;
    if (o.fx !== false && window.CINEMA_FX) {
      const glCanvas = window.CINEMA_FX.renderPhoto(im, o.t !== undefined ? o.t : curT, {
        parallax: o.parallax !== undefined ? o.parallax : 1.0, voiceEnergy: getVoiceEnergy(), lightColor: o.lightColor, bloom: o.bloom, grain: o.grain,
      });
      if (glCanvas) src = glCanvas;
    }
    g.save(); g.globalAlpha = clamp(alpha, 0, 1);
    if (o.blend) g.globalCompositeOperation = o.blend;
    if (o.clip) { g.beginPath(); roundRectPath(g, o.clip.x, o.clip.y, o.clip.w, o.clip.h, o.radius || 0); g.clip(); }
    g.drawImage(src, cx - dw * 0.5 + (o.panX || 0), cy - dh * 0.5 + (o.panY || 0), dw, dh);
    if (o.vignette) {
      const vg = g.createRadialGradient(cx, cy, Math.min(bw, bh) * 0.25, cx, cy, Math.max(bw, bh) * 0.65);
      vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, `rgba(0,0,0,${o.vignette})`);
      g.globalCompositeOperation = "source-over"; g.fillStyle = vg; g.fillRect(0, 0, W, H);
    }
    g.restore();
  }
  function drawLoupe(g, key, opts) {
    const im = IMGS[key], o = opts || {}, alpha = o.alpha !== undefined ? o.alpha : 1;
    if (!im || !im.complete || !im.naturalWidth || alpha <= 0.01) return;
    const lx = o.x || 960, ly = o.y || 520, r = o.r || 138, mag = o.mag || 2.15, col = o.color || "#38BDF8";
    const sw = im.naturalWidth / mag, sh = im.naturalHeight / mag;
    const sx = clamp((o.srcU !== undefined ? o.srcU : 0.5) * im.naturalWidth - sw * 0.5, 0, im.naturalWidth - sw);
    const sy = clamp((o.srcV !== undefined ? o.srcV : 0.5) * im.naturalHeight - sh * 0.5, 0, im.naturalHeight - sh);
    g.save(); g.globalAlpha = clamp(alpha, 0, 1);
    g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 32; g.shadowOffsetX = 0; g.shadowOffsetY = 14;
    g.fillStyle = "#05070B"; g.beginPath(); g.arc(lx, ly, r, 0, Math.PI * 2); g.fill();
    g.shadowBlur = 0; g.shadowOffsetX = 0; g.shadowOffsetY = 0; g.shadowColor = "transparent";
    g.save(); g.beginPath(); g.arc(lx, ly, r - 4, 0, Math.PI * 2); g.clip();
    g.drawImage(im, sx, sy, sw, sh, lx - r, ly - r, r * 2, r * 2);
    const glr = g.createLinearGradient(lx - r, ly - r, lx + r, ly + r);
    glr.addColorStop(0, "rgba(255,255,255,0.22)"); glr.addColorStop(0.35, "rgba(255,255,255,0)"); glr.addColorStop(1, "rgba(56,189,248,0.12)");
    g.fillStyle = glr; g.fillRect(lx - r, ly - r, r * 2, r * 2);
    g.strokeStyle = "rgba(56,189,248,0.45)"; g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(lx - 22, ly); g.lineTo(lx + 22, ly); g.moveTo(lx, ly - 22); g.lineTo(lx, ly + 22); g.stroke();
    g.restore();
    g.strokeStyle = col; g.lineWidth = 4; g.beginPath(); g.arc(lx, ly, r, 0, Math.PI * 2); g.stroke();
    if (o.label) {
      g.font = `900 22px ${MONO}`;
      const lw = Math.ceil(g.measureText(o.label).width) + 34;
      fillRoundRect(g, lx - lw * 0.5, ly + r + 10, lw, 38, 6, "rgba(5,7,11,0.90)", col, 1.5);
      drawText(g, o.label, lx, ly + r + 29, { size: 22, weight: 900, color: col, mono: true });
    }
    g.restore();
  }
  function drawFlareCut(g, prog, color) {
    if (prog <= 0.01 || prog >= 0.99) return;
    const env = Math.sin(prog * Math.PI);
    g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha = env * 0.72;
    const cy = H * 0.5, cx = lerp(-240, W + 240, prog);
    const rg = g.createLinearGradient(0, cy - 36, 0, cy + 36);
    rg.addColorStop(0, "rgba(0,0,0,0)"); rg.addColorStop(0.5, color || "#38BDF8"); rg.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = rg; g.fillRect(0, cy - 18, W, 36);
    const core = g.createRadialGradient(cx, cy, 0, cx, cy, 260);
    core.addColorStop(0, "#FFFFFF"); core.addColorStop(0.35, color || "#F5B94C"); core.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = core; g.beginPath(); g.arc(cx, cy, 260, 0, Math.PI * 2); g.fill(); g.restore();
  }
  function drawText(g, txt, x, y, opts) {
    const o = opts || {};
    g.save(); g.globalAlpha = o.alpha !== undefined ? clamp(o.alpha, 0, 1) : 1;
    g.font = `${o.weight || 800} ${o.size || 48}px ${o.mono ? MONO : FONT}`;
    g.fillStyle = o.color || "#F8FAFC"; g.textAlign = o.align || "center"; g.textBaseline = o.base || "middle";
    if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.blur || 26; g.shadowOffsetX = 0; g.shadowOffsetY = 0; }
    else if (o.shadow) { g.shadowColor = "rgba(0,0,0,0.92)"; g.shadowBlur = 18; g.shadowOffsetX = 0; g.shadowOffsetY = 4; }
    g.fillText(txt, x, y); g.restore();
  }
  function drawFramelessCallout(g, opts) {
    const { x, y, tx, ty, title, line1, line2, color, alpha, active, align } = opts;
    if (alpha <= 0.01) return;
    const isLeft = align === "right", elbowX = isLeft ? x + 32 : x - 32, textX = isLeft ? x - 22 : x + 22, ve = getVoiceEnergy();
    g.save(); g.globalAlpha = alpha * (active ? 1.0 : 0.68);
    g.strokeStyle = color; g.lineWidth = active ? 3.2 : 2.0;
    g.beginPath(); g.moveTo(x, y); g.lineTo(elbowX, y); g.lineTo(tx, ty); g.stroke();
    if (active) {
      const rr = 12 + ((curT * 1.4) % 1) * (16 + ve * 10);
      g.save(); g.globalAlpha = alpha * (1 - ((curT * 1.4) % 1)) * 0.65; g.lineWidth = 2;
      g.beginPath(); g.arc(tx, ty, rr, 0, Math.PI * 2); g.stroke(); g.restore();
    }
    g.fillStyle = color; g.beginPath(); g.arc(tx, ty, active ? 7.5 + ve * 2.2 : 5, 0, Math.PI * 2); g.fill();
    drawText(g, title, textX, y - 22, { size: 38, weight: 900, color: active ? color : "#F8FAFC", align, glow: active ? color : null, blur: 16 + ve * 6, shadow: true });
    if (line1) drawText(g, line1, textX, y + 22, { size: 26, weight: 700, color: active ? "#F1F5F9" : "#CBD5E1", align, shadow: true });
    if (line2) drawText(g, line2, textX, y + 54, { size: 22, weight: 600, color: "#94A3B8", align, shadow: true });
    g.restore();
  }
  function drawSideScrim(g, side, alpha) {
    if (alpha <= 0.01) return;
    g.save(); g.globalAlpha = alpha;
    const grd = side === "left" ? g.createLinearGradient(0, 0, 980, 0) : g.createLinearGradient(940, 0, W, 0);
    if (side === "left") { grd.addColorStop(0, "rgba(0,0,0,0.92)"); grd.addColorStop(0.55, "rgba(0,0,0,0.74)"); grd.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = grd; g.fillRect(0, 0, 980, H); }
    else { grd.addColorStop(0, "rgba(0,0,0,0)"); grd.addColorStop(0.45, "rgba(0,0,0,0.74)"); grd.addColorStop(1, "rgba(0,0,0,0.92)"); g.fillStyle = grd; g.fillRect(940, 0, 980, H); }
    g.restore();
  }
  function drawEmbers(g, t, x0, y0, w, h, count, alpha) {
    if (alpha <= 0.01) return;
    const ve = getVoiceEnergy(t);
    g.save(); g.globalCompositeOperation = "lighter";
    for (let i = 0; i < count; i++) {
      const life = ((t * (22 + hash(i * 3.1) * 58) * 0.015 + hash(i * 7.3)) % 1);
      const px = x0 + hash(i * 11.7) * w + Math.sin(t * 1.4 + i) * 26, py = y0 + h * (1 - life);
      const a = Math.sin(life * Math.PI) * alpha * (0.45 + 0.55 * hash(i * 2.3)) * (0.85 + ve * 0.35);
      g.fillStyle = hash(i * 13.1) > 0.35 ? `rgba(255,176,66,${a.toFixed(3)})` : `rgba(255,232,168,${a.toFixed(3)})`;
      g.beginPath(); g.arc(px, py, 1.6 + hash(i * 5.9) * 3.6, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }
  function drawPulsePath(g, pts, t, color, lw, speed, count) {
    if (!pts || pts.length < 2) return;
    const segs = []; let total = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const len = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      segs.push({ x0: pts[i][0], y0: pts[i][1], x1: pts[i + 1][0], y1: pts[i + 1][1], len, s: total }); total += len;
    }
    g.save(); g.strokeStyle = color; g.globalAlpha = 0.28; g.lineWidth = lw; g.lineCap = "round"; g.lineJoin = "round";
    g.beginPath(); pts.forEach((p, idx) => (idx === 0 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1]))); g.stroke();
    g.globalCompositeOperation = "lighter";
    const n = count || 3;
    for (let k = 0; k < n; k++) {
      const u = ((t * (speed || 0.55) + k / n) % 1) * total;
      for (let i = 0; i < segs.length; i++) {
        const s = segs[i];
        if (u >= s.s && u <= s.s + s.len) {
          const f = (u - s.s) / Math.max(1, s.len), x = lerp(s.x0, s.x1, f), y = lerp(s.y0, s.y1, f);
          const rg = g.createRadialGradient(x, y, 0, x, y, lw * 5.2);
          rg.addColorStop(0, "#FFFFFF"); rg.addColorStop(0.3, color); rg.addColorStop(1, "rgba(0,0,0,0)");
          g.globalAlpha = 0.95; g.fillStyle = rg; g.beginPath(); g.arc(x, y, lw * 5.2, 0, Math.PI * 2); g.fill(); break;
        }
      }
    }
    g.restore();
  }
  function drawSweep(g, prog, angle, alpha) {
    if (prog <= 0 || prog >= 1) return;
    g.save(); g.globalCompositeOperation = "lighter"; g.translate(W * 0.5, H * 0.5); g.rotate(angle || -0.35);
    const x = lerp(-1350, 1350, prog), grd = g.createLinearGradient(x - 160, 0, x + 160, 0);
    grd.addColorStop(0, "rgba(255,255,255,0)"); grd.addColorStop(0.5, `rgba(210,235,255,${alpha || 0.14})`); grd.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grd; g.fillRect(x - 160, -900, 320, 1800); g.restore();
  }
  function drawFadeTransition(g, t, start, end, dur) { return Math.min(invLerp(start, start + dur, t), 1 - invLerp(end - dur, end, t)); }
  function drawTopBotScrim(g, topH, botH, alpha) {
    if (alpha <= 0.01) return;
    g.save(); g.globalAlpha = clamp(alpha, 0, 1);
    if (topH > 0) {
      const tg = g.createLinearGradient(0, 0, 0, topH);
      tg.addColorStop(0, "rgba(0,0,0,0.92)"); tg.addColorStop(0.6, "rgba(0,0,0,0.48)"); tg.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = tg; g.fillRect(0, 0, W, topH);
    }
    if (botH > 0) {
      const bg = g.createLinearGradient(0, H - botH, 0, H);
      bg.addColorStop(0, "rgba(0,0,0,0)"); bg.addColorStop(0.5, "rgba(0,0,0,0.62)"); bg.addColorStop(1, "rgba(0,0,0,0.94)");
      g.fillStyle = bg; g.fillRect(0, H - botH, W, botH);
    }
    g.restore();
  }
  function drawGlowBar(g, x, y, w, h, col, alpha) {
    if (w <= 4 || (alpha !== undefined && alpha <= 0.01)) return;
    g.save(); if (alpha !== undefined) g.globalAlpha = clamp(alpha, 0, 1);
    const grd = g.createLinearGradient(x, y, x + w, y);
    grd.addColorStop(0, "rgba(15,23,42,0.55)"); grd.addColorStop(0.28, col); grd.addColorStop(1, col);
    g.beginPath(); roundRectPath(g, x, y, w, h, Math.min(10, h * 0.4));
    g.fillStyle = grd; g.fill();
    const hl = g.createLinearGradient(x, y, x, y + h);
    hl.addColorStop(0, "rgba(255,255,255,0.34)"); hl.addColorStop(0.4, "rgba(255,255,255,0.03)"); hl.addColorStop(1, "rgba(0,0,0,0.28)");
    g.fillStyle = hl; g.fill();
    g.globalCompositeOperation = "lighter";
    const fx = x + w - 4, fy = y + h * 0.5;
    const rg = g.createRadialGradient(fx, fy, 2, fx, fy, h * 1.1);
    rg.addColorStop(0, "#FFFFFF"); rg.addColorStop(0.32, col); rg.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = rg; g.beginPath(); g.arc(fx, fy, h * 1.1, 0, Math.PI * 2); g.fill();
    g.restore();
  }
  function drawStamp(g, cx, cy, txt, col, bg, rot, prog, alpha) {
    if (prog <= 0.01) return;
    const sc = lerp(1.9, 1.0, easeOutBack(clamp(prog, 0, 1)));
    g.save(); g.translate(cx, cy); g.rotate(rot || -0.12); g.scale(sc, sc);
    g.globalAlpha = clamp(prog * 2, 0, 1) * (alpha !== undefined ? alpha : 1);
    g.font = `900 34px ${FONT}`;
    const w = Math.ceil(g.measureText(txt).width) + 56;
    fillRoundRect(g, -w * 0.5, -34, w, 68, 10, bg || "rgba(180,83,9,0.94)", col || "#F5B94C", 3);
    drawText(g, txt, 0, 2, { size: 34, weight: 900, color: "#FFFBEB" });
    g.restore();
  }
  function drawLetterbox(g, barH, alpha) {
    const a = alpha !== undefined ? clamp(alpha, 0, 1) : 1;
    if (a <= 0.01) return;
    const bh = barH || 138; // 2.39:1 cinema letterbox bars on 1920x1080
    g.save(); g.globalAlpha = a; g.fillStyle = "#000000";
    g.fillRect(0, 0, W, bh); g.fillRect(0, H - bh, W, bh);
    g.restore();
  }
  function drawDiagonalSplit(g, leftKey, rightKey, opts) {
    const o = opts || {}, alpha = o.alpha !== undefined ? o.alpha : 1;
    if (alpha <= 0.01) return;
    const cx = o.cx || W * 0.5, slant = o.slant !== undefined ? o.slant : 150;
    const topX = cx + slant, botX = cx - slant;
    g.save();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(topX, 0); g.lineTo(botX, H); g.lineTo(0, H); g.closePath(); g.clip();
    drawPhoto(g, leftKey, Object.assign({ cx: W * 0.30, cy: H * 0.50, zoom: 1.06, alpha, vignette: 0.45 }, o.leftOpts || {}));
    g.restore();
    g.save();
    g.beginPath(); g.moveTo(topX, 0); g.lineTo(W, 0); g.lineTo(W, H); g.lineTo(botX, H); g.closePath(); g.clip();
    drawPhoto(g, rightKey, Object.assign({ cx: W * 0.70, cy: H * 0.50, zoom: 1.06, alpha, vignette: 0.45 }, o.rightOpts || {}));
    g.restore();
    if (o.lineColor !== false) {
      drawPulsePath(g, [[topX, 0], [botX, H]], o.t !== undefined ? o.t : curT, o.lineColor || "#F5B94C", o.lineWidth || 4, 0.9, 4);
    }
  }
  function drawBleedBackdropText(g, txt, cx, cy, opts) {
    const o = opts || {}, alpha = o.alpha !== undefined ? o.alpha : 0.14;
    if (alpha <= 0.005) return;
    g.save(); g.globalAlpha = clamp(alpha, 0, 1);
    g.font = `900 ${o.size || 260}px ${o.mono ? MONO : FONT}`;
    g.textAlign = o.align || "center"; g.textBaseline = "middle";
    if (o.stroke) {
      g.strokeStyle = o.color || "#F8FAFC"; g.lineWidth = o.strokeWidth || 2.5;
      g.strokeText(txt, cx, cy);
    } else {
      g.fillStyle = o.color || "#F8FAFC";
      g.fillText(txt, cx, cy);
    }
    g.restore();
  }
  function renderLockedOutro(g, localT, imgKey) {
    if (window.CINEMA_V8 && window.CINEMA_V8.renderLockedOutro) {
      window.CINEMA_V8.renderLockedOutro(g, W, H, localT);
      return;
    }
    const easeInCub = (x) => x * x * x;
    g.save(); clearBlack(g);
    const fadeIn = easeOut(clamp(localT / 0.85, 0, 1));
    const fadeOut = 1 - easeInCub(clamp((localT - 3.35) / 0.65, 0, 1));
    const masterA = fadeIn * fadeOut;
    if (masterA <= 0.005) { g.restore(); return; }
    const emblemImg = IMGS[imgKey || "feimaoOutro"];
    if (emblemImg && emblemImg.complete && emblemImg.naturalWidth > 0) {
      const scale = lerp(0.95, 1.025, easeOut(clamp(localT / 3.6, 0, 1)));
      const ew = W * 0.56 * scale, eh = ew * (emblemImg.naturalHeight / emblemImg.naturalWidth);
      const ex = (W - ew) * 0.5, ey = (H - eh) * 0.5 - 58;
      const sweepU = easeInOut(clamp((localT - 0.30) / 2.25, 0, 1));
      let src = emblemImg;
      if (window.CINEMA_FX && window.CINEMA_FX.renderPhoto) {
        const rendered = window.CINEMA_FX.renderPhoto(emblemImg, localT * 1.4, {
          parallax: 0.25, voiceEnergy: Math.sin(sweepU * Math.PI) * 0.65,
          lightColor: "#F5C46C", bloom: 0.14 + Math.sin(sweepU * Math.PI) * 0.16, grain: 0.010,
        });
        if (rendered) src = rendered;
      }
      g.save(); g.globalAlpha = masterA; g.drawImage(src, ex, ey, ew, eh); g.restore();
      if (sweepU > 0.04 && sweepU < 0.96) {
        const glintX = ex + ew * lerp(0.26, 0.74, sweepU), glintY = ey + eh * 0.48;
        const glintA = Math.sin(sweepU * Math.PI) * 0.26 * masterA;
        g.save(); g.globalCompositeOperation = "lighter";
        const rg = g.createRadialGradient(glintX, glintY, 6, glintX, glintY, 240);
        rg.addColorStop(0, `rgba(245,196,108,${glintA.toFixed(3)})`); rg.addColorStop(1, "rgba(245,196,108,0)");
        g.fillStyle = rg; g.fillRect(ex, ey, ew, eh); g.restore();
      }
    }
    const textIn = easeOut(clamp((localT - 0.72) / 0.75, 0, 1)) * fadeOut;
    if (textIn > 0.01) {
      g.save(); g.globalAlpha = textIn;
      const ty = H * 0.795 + (1 - textIn) * 14;
      g.fillStyle = "#F1F5F9"; g.font = `700 44px ${FONT}`; g.textAlign = "center"; g.textBaseline = "middle";
      const chars = ["半", "只", "肥", "猫"], spacing = 78, startX = W * 0.5 - ((chars.length - 1) * spacing) * 0.5;
      chars.forEach((ch, idx) => g.fillText(ch, startX + idx * spacing, ty));
      const rw = 144 * easeOut(clamp((localT - 1.02) / 0.65, 0, 1));
      const lg = g.createLinearGradient(W * 0.5 - rw, ty + 46, W * 0.5 + rw, ty + 46);
      lg.addColorStop(0, "rgba(217,161,74,0)"); lg.addColorStop(0.5, "rgba(217,161,74,0.78)"); lg.addColorStop(1, "rgba(217,161,74,0)");
      g.fillStyle = lg; g.fillRect(W * 0.5 - rw, ty + 44, rw * 2, 1.5); g.restore();
    }
    g.restore();
  }
  function getBeatList(downbeatsOnly) {
    const b = window.__BGM_BEATS;
    if (!b) return [];
    return (downbeatsOnly && b.downbeats && b.downbeats.length) ? b.downbeats : (b.beatTimes || []);
  }
  function nearestBeat(t, tol, downbeatsOnly) {
    const arr = getBeatList(downbeatsOnly);
    if (!arr.length) return t;
    let lo = 0, hi = arr.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (arr[mid] < t) lo = mid + 1; else hi = mid;
    }
    let best = arr[lo];
    if (lo > 0 && Math.abs(arr[lo - 1] - t) < Math.abs(best - t)) best = arr[lo - 1];
    return (tol === undefined || Math.abs(best - t) <= tol) ? best : t;
  }
  function beatPulse(t, decay, downbeatsOnly) {
    const arr = getBeatList(downbeatsOnly);
    if (!arr.length) return 0;
    let lo = 0, hi = arr.length - 1, idx = -1;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (arr[mid] <= t) { idx = mid; lo = mid + 1; } else hi = mid - 1;
    }
    if (idx < 0) return 0;
    const dt = t - arr[idx];
    const d = decay || 0.24;
    if (dt < 0 || dt > d * 3) return 0;
    return Math.exp(-dt / d);
  }
  function drawBrandMark(g, alpha) { if (alpha <= 0.01) return; g.save(); g.globalAlpha = alpha; drawText(g, "半只肥猫", W - 76, 54, { size: 26, weight: 700, color: "rgba(226,232,240,0.42)", align: "right" }); g.restore(); }
  function drawStationBadge(g, num, name, alpha) { if (alpha <= 0.01) return; g.save(); g.globalAlpha = alpha; fillRoundRect(g, 92, 46, 5, 34, 3, "#F5B94C"); drawText(g, `${num}  ·  ${name}`, 114, 63, { size: 26, weight: 800, color: "#CBD5E1", align: "left", mono: true, shadow: true }); g.restore(); }

  window.STUDIO = {
    W, H, FONT, MONO, IMGS, setTime, preloadImages, getVoiceEnergy, nearestBeat, beatPulse,
    clamp, lerp, invLerp, easeOut, easeInOut, easeOutBack, hash,
    clearBlack, drawPlate, drawPhoto, drawLoupe, drawFlareCut, roundRectPath, fillRoundRect, drawText, drawFramelessCallout,
    drawSideScrim, drawTopBotScrim, drawGlowBar, drawStamp, drawLetterbox, drawDiagonalSplit, drawBleedBackdropText,
    drawEmbers, drawPulsePath, drawSweep, drawFadeTransition, drawBrandMark, drawStationBadge, renderLockedOutro,
    shakeOffset, drawShockwave, drawScanGrid, drawSpotlight, drawOdometer, drawParticleStream, drawWarmDossierCard,
  };
})();
