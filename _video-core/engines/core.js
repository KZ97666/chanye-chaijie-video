// _video-core/engines/core.js
// Universal deterministic Canvas 2D runtime for short (45-65s) & long (3-4+ min) multi-act videos.
(function () {
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const invLerp = (a, b, v) => clamp((v - a) / Math.max(1e-6, b - a), 0, 1);
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
  const easeInOutCubic = (t) => { const x = clamp(t, 0, 1); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const easeOutBack = (t) => { const c1 = 1.70158, c3 = c1 + 1, x = clamp(t, 0, 1); return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const spring = (t, k = 10, d = 0.65) => {
    const x = clamp(t, 0, 1);
    return x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.exp(-d * k * x) * Math.cos(k * Math.sqrt(Math.max(0.05, 1 - d * d)) * x);
  };
  const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return x - Math.floor(x); };
  const mulberry32 = (seed) => {
    let a = seed >>> 0;
    return () => {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  const FONT_SANS = '"Inter", "CJKDisplay", "PingFang SC", sans-serif';
  const FONT_SERIF = '"CJKDisplay", "Songti SC", "STSong", "PingFang SC", serif';

  function layout(ctx) {
    const W = ctx.canvas.width, H = ctx.canvas.height;
    const isWide = W > H, isTall = H >= 1800;
    const safeL = isWide ? 110 : 84;
    const safeR = isWide ? 110 : (isTall ? 148 : 84);
    const safeT = isWide ? 84 : (isTall ? 210 : 150);
    const safeB = isWide ? 185 : (isTall ? 560 : 250);
    const stageW = W - safeL - safeR;
    const stageH = H - safeT - safeB;
    return {
      W, H, cx: safeL + stageW * 0.5, cy: safeT + stageH * 0.5,
      safeL, safeR, safeT, safeB, stageW, stageH,
      sc: Math.min(stageW / 912, stageH / 1040),
      isWide, isTall
    };
  }

  function roundRect(c, x, y, w, h, r) {
    const rr = Math.min(r, w / 2, h / 2);
    c.beginPath(); c.moveTo(x + rr, y);
    c.arcTo(x + w, y, x + w, y + h, rr); c.arcTo(x + w, y + h, x, y + h, rr);
    c.arcTo(x, y + h, x, y, rr); c.arcTo(x, y, x + w, y, rr); c.closePath();
  }

  function drawOdometer(ctx, x, y, targetStr, progress, opts = {}) {
    const p = easeOutCubic(clamp(progress, 0, 1));
    const fs = opts.size || 112, col = opts.color || "#F26419", font = opts.font || FONT_SANS;
    ctx.save(); ctx.font = `900 ${fs}px ${font}`; ctx.fillStyle = col;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    const chars = String(targetStr).split("");
    const widths = chars.map(ch => ctx.measureText(ch).width);
    const totalW = widths.reduce((a, b) => a + b, 0);
    let cx = x - totalW / 2;
    const slotH = fs * 1.12;
    chars.forEach((ch, idx) => {
      const cw = widths[idx];
      if (/\d/.test(ch)) {
        const d = parseInt(ch, 10);
        const stagger = clamp((p - idx * 0.06) / (1 - Math.min(0.4, idx * 0.06)), 0, 1);
        const roll = (10 + d) * easeOutCubic(stagger);
        const base = Math.floor(roll), frac = roll - base;
        ctx.save();
        ctx.beginPath(); ctx.rect(cx - 2, y - slotH / 2, cw + 4, slotH); ctx.clip();
        ctx.fillText(String(base % 10), cx + cw / 2, y - frac * slotH);
        ctx.fillText(String((base + 1) % 10), cx + cw / 2, y + (1 - frac) * slotH);
        ctx.restore();
      } else {
        ctx.globalAlpha = clamp(p * 1.4, 0, 1);
        ctx.fillText(ch, cx + cw / 2, y);
        ctx.globalAlpha = 1;
      }
      cx += cw;
    });
    ctx.restore();
  }

  function drawStampSlam(ctx, cx, cy, text, progress, opts = {}) {
    const p = clamp(progress, 0, 1);
    if (p <= 0.01) return;
    const slam = p < 0.35 ? lerp(1.65, 0.94, p / 0.35) : (p < 0.65 ? lerp(0.94, 1.03, (p - 0.35) / 0.30) : lerp(1.03, 1.0, (p - 0.65) / 0.35));
    const col = opts.color || "#DC2626", bg = opts.bg || "rgba(255,250,245,0.92)", rot = opts.rot ?? -0.10;
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(slam, slam);
    ctx.globalAlpha = clamp(p * 4, 0, 1);
    ctx.font = `900 ${opts.size || 54}px ${FONT_SANS}`;
    const bw = ctx.measureText(text).width + 58, bh = (opts.size || 54) + 38;
    ctx.fillStyle = bg; ctx.fillRect(-bw / 2, -bh / 2, bw, bh);
    ctx.strokeStyle = col; ctx.lineWidth = 7; ctx.strokeRect(-bw / 2, -bh / 2, bw, bh);
    ctx.lineWidth = 2.5; ctx.strokeRect(-bw / 2 + 8, -bh / 2 + 8, bw - 16, bh - 16);
    ctx.fillStyle = col; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(text, 0, 2);
    ctx.restore();
    if (p > 0.30 && p < 0.95) {
      const rp = (p - 0.30) / 0.65;
      ctx.save(); ctx.strokeStyle = col; ctx.globalAlpha = (1 - rp) * 0.55; ctx.lineWidth = 5 * (1 - rp);
      ctx.beginPath(); ctx.arc(cx, cy, 70 + rp * 110, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
    }
  }

  function drawWarmArchiveCard(ctx, x, y, w, h, title, lines, hlProgress, opts = {}) {
    ctx.save();
    ctx.translate(x + w / 2, y + h / 2); ctx.rotate(opts.rot ?? -0.025); ctx.translate(-w / 2, -h / 2);
    ctx.shadowColor = "rgba(20,16,10,0.22)"; ctx.shadowBlur = 28; ctx.shadowOffsetY = 12;
    ctx.fillStyle = "#F5EFE2"; roundRect(ctx, 0, 0, w, h, 18); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = "#D6CBB6"; ctx.lineWidth = 2.5; ctx.stroke();
    ctx.fillStyle = "rgba(232,216,172,0.78)"; ctx.fillRect(w * 0.36, -16, w * 0.28, 32);
    ctx.fillStyle = "#8B5E34"; ctx.font = `800 30px ${FONT_SANS}`; ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText(title, 38, 34);
    ctx.strokeStyle = "rgba(18,32,38,0.14)"; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(38, 78); ctx.lineTo(w - 38, 78); ctx.stroke();
    lines.forEach((ln, idx) => {
      const ly = 104 + idx * 58;
      if (idx === (opts.hlIndex ?? 0) && hlProgress > 0.01) {
        ctx.fillStyle = "rgba(247,207,91,0.78)";
        ctx.fillRect(34, ly - 4, (w - 68) * clamp(hlProgress, 0, 1), 46);
      }
      ctx.fillStyle = "#122026"; ctx.font = `800 36px ${FONT_SANS}`; ctx.fillText(ln, 38, ly);
    });
    ctx.restore();
  }

  function drawHalfCatBadge(ctx, cx, cy, scale = 1, nod = 0) {
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(nod); ctx.scale(scale, scale);
    ctx.strokeStyle = "#D4AF37"; ctx.lineWidth = 4; ctx.fillStyle = "rgba(15,20,30,0.88)";
    ctx.beginPath(); ctx.arc(0, 0, 34, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-24, -22); ctx.lineTo(-18, -42); ctx.lineTo(-6, -28); ctx.moveTo(24, -22); ctx.lineTo(18, -42); ctx.lineTo(6, -28); ctx.stroke();
    ctx.beginPath(); ctx.arc(-11, -2, 8, 0, Math.PI * 2); ctx.arc(11, -2, 8, 0, Math.PI * 2); ctx.moveTo(-3, -2); ctx.lineTo(3, -2); ctx.stroke();
    ctx.restore();
  }

  function drawBrandChrome(ctx, L, t, opts = {}) {
    const meta = window.__VIDEO_META || {};
    if (meta.profile === "panghu") return; // Panghu uses its own warm paper identity
    const dark = !!opts.dark;
    const fg = dark ? "#F8FAFC" : "#161A22";
    const subFg = dark ? "rgba(248,250,252,0.55)" : "rgba(22,26,34,0.52)";
    const pillBg = dark ? "rgba(255,255,255,0.10)" : "rgba(22,26,34,0.07)";
    const accent = opts.accent || "#F26419";
    const topY = L.isWide ? 48 : (L.isTall ? 128 : 88);
    ctx.save();
    if (t >= (meta.coverDur || 0.60)) {
      const comp = opts.subject || meta.company || "";
      if (comp) {
        ctx.font = `800 30px ${FONT_SANS}`;
        const pw = Math.max(180, ctx.measureText(comp).width + 52);
        ctx.fillStyle = pillBg; roundRect(ctx, L.safeL, topY - 26, pw, 52, 26); ctx.fill();
        ctx.fillStyle = fg; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(comp, L.safeL + pw / 2, topY + 1);
      }
    }
    const rightX = L.W - (L.isWide ? 110 : 76);
    ctx.fillStyle = accent; ctx.beginPath(); ctx.arc(rightX - 148, topY, 7, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = fg; ctx.font = `800 32px ${FONT_SANS}`; ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText(meta.brandTop || "半只肥猫", rightX, topY + 1);

    if (meta.brandBottom !== "") {
      ctx.fillStyle = subFg; ctx.font = `800 28px ${FONT_SANS}`; ctx.textAlign = "left"; ctx.textBaseline = "middle";
      ctx.fillText(meta.brandBottom || "逻辑黑箱", L.safeL, L.H - (L.isWide ? 42 : 70));
    }
    if (meta.showProgress === true && meta.totalDur > 90 && t >= (meta.coverDur || 0.60)) {
      const prog = clamp((t - (meta.coverDur || 0.6)) / Math.max(1, meta.totalDur - (meta.coverDur || 0.6)), 0, 1);
      const bx = L.safeL + 148, bw = rightX - bx, by = L.H - (L.isWide ? 42 : 70);
      ctx.fillStyle = dark ? "rgba(255,255,255,0.14)" : "rgba(22,26,34,0.12)";
      roundRect(ctx, bx, by - 4, bw, 8, 4); ctx.fill();
      ctx.fillStyle = accent; roundRect(ctx, bx, by - 4, bw * prog, 8, 4); ctx.fill();
    }
    ctx.restore();
  }

  const acts = [];
  function registerAct(def) {
    acts.push(def);
    acts.sort((a, b) => a.start - b.start);
  }

  function renderFrame(ctx, t) {
    const L = layout(ctx);
    ctx.clearRect(0, 0, L.W, L.H);
    if (!acts.length) return;
    let active = acts[0], prev = null;
    for (let i = 0; i < acts.length; i++) {
      if (t >= acts[i].start) { prev = i > 0 ? acts[i - 1] : null; active = acts[i]; }
    }
    const lt = Math.max(0, t - active.start);
    const dur = Math.max(0.1, active.end - active.start);
    const p = clamp(lt / dur, 0, 1);
    const fadeW = 0.28;
    if (prev && lt < fadeW && active.transition !== "cut") {
      const k = easeInOutCubic(lt / fadeW);
      ctx.save(); ctx.globalAlpha = 1 - k;
      prev.draw(ctx, Math.max(0, prev.end - prev.start), t, 1);
      ctx.restore();
      ctx.save(); ctx.globalAlpha = k;
      active.draw(ctx, lt, t, p);
      ctx.restore();
    } else {
      active.draw(ctx, lt, t, p);
    }
    if (window.VFX.style && window.VFX.style.drawChrome) {
      window.VFX.style.drawChrome(ctx, L, t);
    } else {
      drawBrandChrome(ctx, L, t);
    }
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
    const d = decay || 0.22;
    if (dt < 0 || dt > d * 3) return 0;
    return Math.exp(-dt / d);
  }

  window.VFX = {
    clamp, lerp, invLerp, easeOutCubic, easeInOutCubic, easeOutBack, spring, hash, mulberry32,
    nearestBeat, beatPulse,
    FONT_SANS, FONT_SERIF, layout, roundRect, drawOdometer, drawStampSlam, drawWarmArchiveCard,
    drawHalfCatBadge, drawBrandChrome, registerAct, renderFrame, acts, style: {}
  };
})();
