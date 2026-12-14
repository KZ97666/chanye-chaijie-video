/* _video-core/engines/cinema-v7.js — 半只肥猫 v7.0 Anti-PPT Hybrid PBR 3D Cinema Core
 * HARD BANS: No top progress bar, no left accent-bar PPT title blocks, no roundRect comparison cards.
 * FEATURES: Clean full-bleed dark-studio B-roll with WebGL Sobel relighting & brisk gimbal motion,
 * pure-black Apple/A24 cinema metric & chapter cards, 3D-tracked floating hairline labels (zero boxes),
 * film finish + whisper-quiet corner mark, and locked permanent Silicon-Wafer Feimao 4s metallic outro.
 */
(function () {
  const V = window.VFX;
  const D = window.VFX3D;
  const clamp = V.clamp, lerp = V.lerp, invLerp = V.invLerp;

  function easeInCub(x) { return x * x * x; }
  function easeOutQuint(x) { return 1 - Math.pow(1 - clamp(x, 0, 1), 5); }

  const IMG_CACHE = {};
  function preloadImages(map) {
    Object.keys(map).forEach((k) => {
      const im = new Image();
      im.src = map[k];
      IMG_CACHE[k] = im;
    });
  }
  function getImg(key) {
    const im = IMG_CACHE[key];
    return im && im.complete && im.naturalWidth > 0 ? im : null;
  }

  // Clean 0.14s cinema dip-to-black at shot boundaries (zero cross-fade ghosting)
  function shotFade(localT, dur, fadeDur) {
    const fd = fadeDur || 0.14;
    return Math.min(clamp(localT / fd, 0, 1), clamp((dur - localT) / fd, 0, 1));
  }

  // Full-bleed dark-studio hardware B-roll shot (ZERO PPT text blocks, brisk ease-out push/pan + WebGL relighting)
  function drawStudioBroll(ctx, W, H, imgKey, localT, dur, opts) {
    const o = opts || {};
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);
    const im = getImg(imgKey);
    if (!im) { ctx.restore(); return; }

    const u = clamp(localT / Math.max(0.1, dur), 0, 1);
    const eu = o.linear ? u : easeOutQuint(u);
    const sc = lerp(o.s0 ?? 1.04, o.s1 ?? 1.15, eu);
    const px = lerp(o.x0 ?? 0, o.x1 ?? 0, eu);
    const py = lerp(o.y0 ?? 0, o.y1 ?? 0, eu);

    let src = im;
    const fx = window.CINEMA_FX;
    if (fx && fx.renderPhoto && o.noGL !== true) {
      const envArr = window.__AUDIO_ENV || null;
      const energy = envArr ? (envArr[Math.min(envArr.length - 1, Math.floor((o.absT || localT) * 30))] || 0.25) : 0.3;
      const glOut = fx.renderPhoto(im, (o.absT || localT) * 0.9, {
        parallax: o.parallax ?? 0.55,
        voiceEnergy: energy,
        lightColor: o.lightColor || "#F5D08A",
        bloom: o.bloom ?? 0.24,
        grain: 0.016
      });
      if (glOut) src = glOut;
    }

    const iw = im.naturalWidth, ih = im.naturalHeight;
    const baseScale = Math.max(W / iw, H / ih) * sc;
    const dw = iw * baseScale, dh = ih * baseScale;
    const dx = (W - dw) / 2 + px;
    const dy = (H - dh) / 2 + py;
    ctx.drawImage(src, dx, dy, dw, dh);

    // Restrained cinematic edge darkening so subject pops with Leica studio contrast
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.24, W * 0.5, H * 0.5, W * 0.68);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(0,0,0,0.58)");
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  // Pure-black Apple/A24 cinema metric or chapter impact card (ZERO boxes, ZERO borders)
  function drawMetricCard(ctx, W, H, bigStr, subStr, u, opts) {
    const o = opts || {};
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);

    const inP = V.easeOutCubic(clamp(u / 0.24, 0, 1));
    const accent = o.accent || "#F5B94C";
    const scale = lerp(0.93, 1.0, inP);

    ctx.translate(W / 2, H * 0.45);
    ctx.scale(scale, scale);

    // Precision architectural horizontal metric hairlines + subtle scale ticks
    const lineW = (o.lineW || 430) * inP;
    ctx.strokeStyle = o.ruleColor || "rgba(226, 232, 240, 0.24)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-lineW, -112); ctx.lineTo(lineW, -112);
    ctx.moveTo(-lineW, 118); ctx.lineTo(lineW, 118);
    ctx.stroke();

    for (let k = -8; k <= 8; k++) {
      const tx = (k / 8) * lineW;
      const th = k % 4 === 0 ? 11 : 5;
      ctx.beginPath(); ctx.moveTo(tx, 118); ctx.lineTo(tx, 118 + th); ctx.stroke();
    }

    if (o.eyebrow) {
      ctx.globalAlpha = inP * 0.85;
      ctx.fillStyle = accent;
      ctx.font = `700 22px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(o.eyebrow, 0, -148);
    }

    ctx.globalAlpha = inP;
    ctx.fillStyle = o.numColor || "#F8FAFC";
    const fsize = o.size || (bigStr.length > 7 ? 118 : (bigStr.length > 5 ? 148 : 176));
    ctx.font = `900 ${fsize}px "SF Pro Display", "PingFang SC", sans-serif`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(bigStr, 0, -4);

    if (subStr) {
      ctx.fillStyle = "rgba(148, 163, 184, 0.88)";
      ctx.font = `600 28px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.fillText(subStr, 0, 168);
    }
    ctx.restore();
  }

  // 3D-tracked floating hairline architectural callout (ZERO boxes! Pure pointer + floating numeral/label)
  function drawHairlineCallout(ctx, ax, ay, lx, ly, mainStr, subStr, accent, alpha, align) {
    const a = clamp(alpha, 0, 1);
    if (a <= 0.01) return;
    const isRight = align === "right";
    ctx.save();
    ctx.globalAlpha = a;
    ctx.strokeStyle = accent || "rgba(245, 185, 76, 0.78)";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(ax, ay);
    ctx.lineTo(isRight ? lx + 20 : lx - 20, ly);
    ctx.stroke();

    ctx.fillStyle = accent || "#F5B94C";
    ctx.beginPath(); ctx.arc(ax, ay, 4, 0, Math.PI * 2); ctx.fill();

    ctx.textAlign = isRight ? "right" : "left";
    ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(0,0,0,0.85)"; ctx.shadowBlur = 18;
    ctx.fillStyle = "#F8FAFC";
    ctx.font = `900 72px "SF Pro Display", "PingFang SC", sans-serif`;
    ctx.fillText(mainStr, lx, ly - 8);
    ctx.shadowBlur = 0; ctx.shadowColor = "transparent";

    if (subStr) {
      ctx.fillStyle = accent || "#F5B94C";
      ctx.font = `600 22px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.fillText(subStr, lx, ly + 40);
    }
    ctx.restore();
  }

  // Floating sky/negative-space pure headline (ZERO boxes, only when upper sky is pure black!)
  function drawSkyMetric(ctx, W, mainStr, subStr, accent, alpha, yPos) {
    const a = clamp(alpha, 0, 1);
    if (a <= 0.01) return;
    const y = (yPos || 162) + (1 - a) * 14;
    ctx.save();
    ctx.globalAlpha = a;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.shadowColor = "rgba(0,0,0,0.88)"; ctx.shadowBlur = 24;
    ctx.fillStyle = "#F8FAFC";
    ctx.font = `900 116px "SF Pro Display", "PingFang SC", sans-serif`;
    ctx.fillText(mainStr, W / 2, y);
    ctx.shadowBlur = 0; ctx.shadowColor = "transparent";
    if (subStr) {
      ctx.fillStyle = accent || "rgba(125, 211, 252, 0.92)";
      ctx.font = `600 26px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.fillText(subStr, W / 2, y + 78);
    }
    ctx.restore();
  }

  // Subtle film finish + whisper-quiet brand mark + shot dip-to-black
  function drawFilmFinish(ctx, W, H, dipAlpha, bloomOpts) {
    if (D && D.drawCinemaPostFX) {
      D.drawCinemaPostFX(ctx, W, H, bloomOpts || {});
    }
    ctx.save();
    ctx.fillStyle = "rgba(226, 232, 240, 0.28)";
    ctx.font = `600 19px "PingFang SC", "Noto Sans SC", sans-serif`;
    ctx.textAlign = "right"; ctx.textBaseline = "top";
    ctx.fillText("半只肥猫", W - 54, 38);
    ctx.restore();

    if (dipAlpha < 0.999) {
      ctx.save();
      ctx.fillStyle = `rgba(0,0,0,${(1 - clamp(dipAlpha, 0, 1)).toFixed(3)})`;
      ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }
  }

  // LOCKED PERMANENT 4.0s METALLIC SILICON-WAFER FEIMAO OUTRO
  function renderLockedOutro(ctx, W, H, localT, emblemElemId) {
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);

    const fadeIn = V.easeOutCubic(clamp(localT / 0.85, 0, 1));
    const fadeOut = 1 - easeInCub(clamp((localT - 3.35) / 0.65, 0, 1));
    const masterA = fadeIn * fadeOut;
    if (masterA <= 0.005) { ctx.restore(); return; }

    const scale = lerp(0.95, 1.025, V.easeOutCubic(clamp(localT / 3.6, 0, 1)));
    const el = document.getElementById(emblemElemId || "feimao-emblem-preload");
    const emblemImg = (el && el.complete && el.naturalWidth > 0) ? el : getImg("feimaoOutro");

    if (emblemImg) {
      const ew = W * 0.56 * scale;
      const eh = ew * (emblemImg.naturalHeight / emblemImg.naturalWidth);
      const ex = (W - ew) / 2;
      const ey = (H - eh) / 2 - 58;

      const sweepU = V.easeInOutCubic(clamp((localT - 0.30) / 2.25, 0, 1));
      const fx = window.CINEMA_FX;
      let src = emblemImg;
      if (fx && fx.renderPhoto) {
        const rendered = fx.renderPhoto(emblemImg, localT * 1.4, {
          parallax: 0.25,
          voiceEnergy: Math.sin(sweepU * Math.PI) * 0.65,
          lightColor: "#F5C46C",
          bloom: 0.14 + Math.sin(sweepU * Math.PI) * 0.16,
          grain: 0.010
        });
        if (rendered) src = rendered;
      }

      ctx.save();
      ctx.globalAlpha = masterA;
      ctx.drawImage(src, ex, ey, ew, eh);
      ctx.restore();

      if (sweepU > 0.04 && sweepU < 0.96) {
        const glintX = ex + ew * lerp(0.26, 0.74, sweepU);
        const glintY = ey + eh * 0.48;
        const glintA = Math.sin(sweepU * Math.PI) * 0.26 * masterA;
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        const g = ctx.createRadialGradient(glintX, glintY, 6, glintX, glintY, 240);
        g.addColorStop(0, `rgba(245, 196, 108, ${glintA.toFixed(3)})`);
        g.addColorStop(1, "rgba(245, 196, 108, 0)");
        ctx.fillStyle = g;
        ctx.fillRect(ex, ey, ew, eh);
        ctx.restore();
      }
    }

    const textIn = V.easeOutCubic(clamp((localT - 0.72) / 0.75, 0, 1)) * fadeOut;
    if (textIn > 0.01) {
      ctx.save();
      ctx.globalAlpha = textIn;
      const ty = H * 0.795 + (1 - textIn) * 14;
      ctx.fillStyle = "#F1F5F9";
      ctx.font = `700 44px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      const chars = ["半", "只", "肥", "猫"];
      const spacing = 78;
      const startX = W / 2 - ((chars.length - 1) * spacing) / 2;
      chars.forEach((ch, idx) => ctx.fillText(ch, startX + idx * spacing, ty));

      const rw = 144 * V.easeOutCubic(clamp((localT - 1.02) / 0.65, 0, 1));
      const lg = ctx.createLinearGradient(W / 2 - rw, ty + 46, W / 2 + rw, ty + 46);
      lg.addColorStop(0, "rgba(217, 161, 74, 0)");
      lg.addColorStop(0.5, "rgba(217, 161, 74, 0.78)");
      lg.addColorStop(1, "rgba(217, 161, 74, 0)");
      ctx.fillStyle = lg;
      ctx.fillRect(W / 2 - rw, ty + 44, rw * 2, 1.5);
      ctx.restore();
    }
    ctx.restore();
  }

  window.CINEMA_V7 = {
    preloadImages,
    getImg,
    shotFade,
    easeOutQuint,
    drawStudioBroll,
    drawMetricCard,
    drawHairlineCallout,
    drawSkyMetric,
    drawFilmFinish,
    renderLockedOutro,
  };
})();
