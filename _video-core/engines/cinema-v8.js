/* _video-core/engines/cinema-v8.js — 半只肥猫 v8.0 Pure Photoreal Black-Studio Cinema Engine
 * ZERO PPT master slides · ZERO low-poly code 3D blocks · ZERO floating lines · ZERO black-flash cuts!
 * Every frame shares ONE cohesive Figure-7 dark-studio industrial photography universe:
 *   1. drawStudioShot: Full-bleed photoreal hardware shot with WebGL Sobel metallic relighting,
 *      voice-driven specular breathing, nonlinear ease-out gimbal push/pan, and ZERO black dip between cuts!
 *   2. drawMetricCard: Ultra-clean pure-black Apple/A24 typographic impact beat (1.8-3.0s, zero boxes).
 *   3. drawFilmFinish: Restrained optical vignette + whisper-quiet corner brand mark (28% opacity).
 *   4. renderLockedOutro: Permanent 4.0s Silicon-Wafer Half-Cat Metallic Outro.
 */
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp;

  function easeInCub(x) { return x * x * x; }
  function easeOutCubic(x) { return 1 - Math.pow(1 - clamp(x, 0, 1), 3); }
  function easeInOutCubic(x) { const c = clamp(x, 0, 1); return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2; }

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

  // Full-bleed photoreal dark-studio shot — CLEAN HARD CUTS (zero black blink!) + organic gimbal motion + Sobel metal light
  function drawStudioShot(ctx, W, H, imgKey, localT, dur, opts) {
    const o = opts || {};
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);
    const im = getImg(imgKey);
    if (!im) { ctx.restore(); return; }

    const u = clamp(localT / Math.max(0.1, dur), 0, 1);
    const eu = o.ease === "inOut" ? easeInOutCubic(u) : (o.ease === "linear" ? u : easeOutCubic(u));

    // Subtle filmic motion: smooth zoom/pan with focal crop support (e.g. wide 1.04->1.14 OR macro crop 1.38->1.52)
    const sc = lerp(o.s0 ?? 1.04, o.s1 ?? 1.14, eu);
    const px = lerp(o.x0 ?? 0, o.x1 ?? 0, eu);
    const py = lerp(o.y0 ?? 0, o.y1 ?? 0, eu);

    let src = im;
    const fx = window.CINEMA_FX;
    if (fx && fx.renderPhoto && o.noGL !== true) {
      const envArr = window.__AUDIO_ENV || null;
      const energy = envArr ? (envArr[Math.min(envArr.length - 1, Math.floor((o.absT || localT) * 30))] || 0.25) : 0.28;
      const glOut = fx.renderPhoto(im, (o.absT || localT) * 0.85, {
        parallax: o.parallax ?? 0.48,
        voiceEnergy: energy,
        lightColor: o.lightColor || "#F5D08A",
        bloom: o.bloom ?? 0.22,
        grain: 0.015
      });
      if (glOut) src = glOut;
    }

    const iw = im.naturalWidth, ih = im.naturalHeight;
    const baseScale = Math.max(W / iw, H / ih) * sc;
    const dw = iw * baseScale, dh = ih * baseScale;
    const dx = (W - dw) / 2 + px;
    const dy = (H - dh) / 2 + py;
    ctx.drawImage(src, dx, dy, dw, dh);

    // Subtle optical cinema vignette (keeps pure black edges sleek without crushing subject)
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.28, W * 0.5, H * 0.5, W * 0.72);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(0,0,0,0.52)");
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  // Pure-black Apple/A24 cinema metric or key punchline impact card (ZERO boxes, ZERO borders, ZERO black blink)
  function drawMetricCard(ctx, W, H, bigStr, subStr, u, opts) {
    const o = opts || {};
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);

    const inP = easeOutCubic(clamp(u / 0.22, 0, 1));
    const accent = o.accent || "#F5B94C";
    const scale = lerp(0.94, 1.0, inP);

    ctx.translate(W / 2, H * 0.45);
    ctx.scale(scale, scale);

    const lineW = (o.lineW || 430) * inP;
    ctx.strokeStyle = "rgba(226, 232, 240, 0.22)";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-lineW, -112); ctx.lineTo(lineW, -112);
    ctx.moveTo(-lineW, 118); ctx.lineTo(lineW, 118);
    ctx.stroke();

    for (let k = -8; k <= 8; k++) {
      const tx = (k / 8) * lineW;
      const th = k % 4 === 0 ? 10 : 5;
      ctx.beginPath(); ctx.moveTo(tx, 118); ctx.lineTo(tx, 118 + th); ctx.stroke();
    }

    if (o.eyebrow) {
      ctx.globalAlpha = inP * 0.88;
      ctx.fillStyle = accent;
      ctx.font = `700 23px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText(o.eyebrow, 0, -148);
    }

    ctx.globalAlpha = inP;
    ctx.fillStyle = o.numColor || "#F8FAFC";
    const fsize = o.size || (bigStr.length > 7 ? 116 : (bigStr.length > 5 ? 148 : 176));
    ctx.font = `900 ${fsize}px "SF Pro Display", "PingFang SC", sans-serif`;
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(bigStr, 0, -4);

    if (subStr) {
      ctx.fillStyle = "rgba(148, 163, 184, 0.90)";
      ctx.font = `600 28px "PingFang SC", "Noto Sans SC", sans-serif`;
      ctx.fillText(subStr, 0, 168);
    }
    ctx.restore();
  }

  // Whisper-quiet corner brand mark (NO top bar, NO left line, NO black blink!)
  function drawCornerBrand(ctx, W, H, fadeToBlack) {
    ctx.save();
    ctx.fillStyle = "rgba(226, 232, 240, 0.28)";
    ctx.font = `600 19px "PingFang SC", "Noto Sans SC", sans-serif`;
    ctx.textAlign = "right"; ctx.textBaseline = "top";
    ctx.fillText("半只肥猫", W - 54, 38);
    ctx.restore();

    if (fadeToBlack && fadeToBlack > 0.001) {
      ctx.save();
      ctx.fillStyle = `rgba(0,0,0,${clamp(fadeToBlack, 0, 1).toFixed(3)})`;
      ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }
  }

  // LOCKED PERMANENT 4.0s METALLIC SILICON-WAFER FEIMAO OUTRO
  function renderLockedOutro(ctx, W, H, localT, emblemElemId) {
    ctx.save();
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, H);

    const fadeIn = easeOutCubic(clamp(localT / 0.85, 0, 1));
    const fadeOut = 1 - easeInCub(clamp((localT - 3.35) / 0.65, 0, 1));
    const masterA = fadeIn * fadeOut;
    if (masterA <= 0.005) { ctx.restore(); return; }

    const scale = lerp(0.95, 1.025, easeOutCubic(clamp(localT / 3.6, 0, 1)));
    const el = document.getElementById(emblemElemId || "feimao-emblem-preload");
    const emblemImg = (el && el.complete && el.naturalWidth > 0) ? el : getImg("feimaoOutro");

    if (emblemImg) {
      const ew = W * 0.56 * scale;
      const eh = ew * (emblemImg.naturalHeight / emblemImg.naturalWidth);
      const ex = (W - ew) / 2;
      const ey = (H - eh) / 2 - 58;

      const sweepU = easeInOutCubic(clamp((localT - 0.30) / 2.25, 0, 1));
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

    const textIn = easeOutCubic(clamp((localT - 0.72) / 0.75, 0, 1)) * fadeOut;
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

      const rw = 144 * easeOutCubic(clamp((localT - 1.02) / 0.65, 0, 1));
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

  window.CINEMA_V8 = {
    preloadImages,
    getImg,
    drawStudioShot,
    drawMetricCard,
    drawCornerBrand,
    renderLockedOutro,
  };
})();
