/* black-studio-cinema.js — 半只肥猫 v4.0 Dark-Studio Cinema Compositing, Zoom-to-Detail & Physics MG Core (1920x1080, deterministic) */
(function () {
  const W = 1920, H = 1080;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invLerp = (a, b, v) => (b === a ? 0 : clamp((v - a) / (b - a), 0, 1));
  const easeOut = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const easeInOut = (t) => { t = clamp(t, 0, 1); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  const easeOutBack = (t) => { t = clamp(t, 0, 1); const c1 = 1.45, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
  const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

  const FONT = '"CJKDisplay", "PingFang SC", "Hiragino Sans GB", sans-serif';
  const MONO = '"SF Mono", "Menlo", "PingFang SC", monospace';
  const IMGS = {};

  function preloadImages(map) {
    Object.keys(map || {}).forEach((k) => {
      const im = new Image();
      im.src = map[k];
      IMGS[k] = im;
    });
  }

  function clearBlack(g) { g.fillStyle = "#000000"; g.fillRect(0, 0, W, H); }

  function roundRectPath(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r);
    g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r);
    g.arcTo(x, y, x + w, y, r); g.closePath();
  }

  function fillRoundRect(g, x, y, w, h, r, fill, stroke, lw) {
    g.save(); g.beginPath(); roundRectPath(g, x, y, w, h, r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 2; g.stroke(); }
    g.restore();
  }

  function drawPhoto(g, key, opts) {
    const im = IMGS[key];
    if (!im || !im.complete || !im.naturalWidth) return;
    const o = opts || {};
    const alpha = o.alpha !== undefined ? o.alpha : 1;
    if (alpha <= 0.002) return;
    const zoom = o.zoom !== undefined ? o.zoom : 1;
    const cx = o.cx !== undefined ? o.cx : W * 0.5;
    const cy = o.cy !== undefined ? o.cy : H * 0.5;
    const bw = o.w || W, bh = o.h || H;
    const sc = (o.fit === "contain" ? Math.min(bw / im.naturalWidth, bh / im.naturalHeight) : Math.max(bw / im.naturalWidth, bh / im.naturalHeight)) * zoom;
    const dw = im.naturalWidth * sc, dh = im.naturalHeight * sc;
    g.save();
    g.globalAlpha = clamp(alpha, 0, 1);
    if (o.blend) g.globalCompositeOperation = o.blend;
    if (o.clip) { g.beginPath(); roundRectPath(g, o.clip.x, o.clip.y, o.clip.w, o.clip.h, o.radius || 0); g.clip(); }
    g.drawImage(im, cx - dw * 0.5 + (o.panX || 0), cy - dh * 0.5 + (o.panY || 0), dw, dh);
    if (o.vignette) {
      const vg = g.createRadialGradient(cx, cy, Math.min(bw, bh) * 0.25, cx, cy, Math.max(bw, bh) * 0.65);
      vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, `rgba(0,0,0,${o.vignette})`);
      g.globalCompositeOperation = "source-over"; g.fillStyle = vg; g.fillRect(0, 0, W, H);
    }
    g.restore();
  }

  function drawText(g, txt, x, y, opts) {
    const o = opts || {};
    g.save();
    g.globalAlpha = o.alpha !== undefined ? clamp(o.alpha, 0, 1) : 1;
    g.font = `${o.weight || 800} ${o.size || 48}px ${o.mono ? MONO : FONT}`;
    g.fillStyle = o.color || "#F8FAFC";
    g.textAlign = o.align || "center";
    g.textBaseline = o.base || "middle";
    if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.blur || 26; g.shadowOffsetX = 0; g.shadowOffsetY = 0; }
    else if (o.shadow) { g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 18; g.shadowOffsetX = 0; g.shadowOffsetY = 4; }
    g.fillText(txt, x, y);
    g.restore();
  }

  function drawFramelessCallout(g, opts) {
    const { x, y, tx, ty, title, line1, line2, color, alpha, active, align } = opts;
    if (alpha <= 0.01) return;
    const isLeft = align === "right";
    g.save();
    g.globalAlpha = alpha * (active ? 1.0 : 0.42);
    g.strokeStyle = color; g.lineWidth = active ? 3 : 1.8;
    const elbowX = isLeft ? x + 32 : x - 32;
    g.beginPath(); g.moveTo(x, y); g.lineTo(elbowX, y); g.lineTo(tx, ty); g.stroke();
    g.fillStyle = color; g.beginPath(); g.arc(tx, ty, active ? 7.5 : 5, 0, Math.PI * 2); g.fill();
    const textX = isLeft ? x - 22 : x + 22;
    drawText(g, title, textX, y - 24, { size: 38, weight: 900, color: active ? color : "#F1F5F9", align, glow: active ? color : null, blur: 18, shadow: !active });
    if (line1) drawText(g, line1, textX, y + 20, { size: 25, weight: 700, color: "#CBD5E1", align, shadow: true });
    if (line2) drawText(g, line2, textX, y + 54, { size: 23, weight: 600, color: "#94A3B8", align, shadow: true });
    g.restore();
  }

  function drawEmbers(g, t, x0, y0, w, h, count, alpha) {
    if (alpha <= 0.01) return;
    g.save(); g.globalCompositeOperation = "lighter";
    for (let i = 0; i < count; i++) {
      const life = ((t * (22 + hash(i * 3.1) * 58) * 0.015 + hash(i * 7.3)) % 1);
      const px = x0 + hash(i * 11.7) * w + Math.sin(t * 1.4 + i) * 26;
      const py = y0 + h * (1 - life);
      const a = Math.sin(life * Math.PI) * alpha * (0.45 + 0.55 * hash(i * 2.3));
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
      segs.push({ x0: pts[i][0], y0: pts[i][1], x1: pts[i + 1][0], y1: pts[i + 1][1], len, s: total });
      total += len;
    }
    g.save();
    g.strokeStyle = color; g.globalAlpha = 0.28; g.lineWidth = lw; g.lineCap = "round"; g.lineJoin = "round";
    g.beginPath(); pts.forEach((p, idx) => (idx === 0 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1]))); g.stroke();
    g.globalCompositeOperation = "lighter";
    const n = count || 3;
    for (let k = 0; k < n; k++) {
      const u = ((t * (speed || 0.55) + k / n) % 1) * total;
      for (let i = 0; i < segs.length; i++) {
        const s = segs[i];
        if (u >= s.s && u <= s.s + s.len) {
          const f = (u - s.s) / Math.max(1, s.len);
          const x = lerp(s.x0, s.x1, f), y = lerp(s.y0, s.y1, f);
          const rg = g.createRadialGradient(x, y, 0, x, y, lw * 5.2);
          rg.addColorStop(0, "#FFFFFF"); rg.addColorStop(0.3, color); rg.addColorStop(1, "rgba(0,0,0,0)");
          g.globalAlpha = 0.95; g.fillStyle = rg; g.beginPath(); g.arc(x, y, lw * 5.2, 0, Math.PI * 2); g.fill();
          break;
        }
      }
    }
    g.restore();
  }

  function drawSweep(g, prog, angle, alpha) {
    if (prog <= 0 || prog >= 1) return;
    g.save(); g.globalCompositeOperation = "lighter"; g.translate(W * 0.5, H * 0.5); g.rotate(angle || -0.35);
    const x = lerp(-1350, 1350, prog);
    const grd = g.createLinearGradient(x - 160, 0, x + 160, 0);
    grd.addColorStop(0, "rgba(255,255,255,0)"); grd.addColorStop(0.5, `rgba(210,235,255,${alpha || 0.14})`); grd.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = grd; g.fillRect(x - 160, -900, 320, 1800); g.restore();
  }

  function drawFadeTransition(g, t, start, end, dur) {
    return Math.min(invLerp(start, start + dur, t), 1 - invLerp(end - dur, end, t));
  }

  function drawBrandMark(g, alpha) {
    if (alpha <= 0.01) return;
    g.save(); g.globalAlpha = alpha;
    drawText(g, "半只肥猫", W - 76, 54, { size: 26, weight: 700, color: "rgba(226,232,240,0.48)", align: "right" });
    g.restore();
  }

  window.STUDIO = {
    W, H, FONT, MONO, IMGS, preloadImages,
    clamp, lerp, invLerp, easeOut, easeInOut, easeOutBack, hash,
    clearBlack, drawPhoto, roundRectPath, fillRoundRect, drawText, drawFramelessCallout,
    drawEmbers, drawPulsePath, drawSweep, drawFadeTransition, drawBrandMark,
  };
})();
