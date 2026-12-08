// _video-core/engines/pixel-rpg.js (胖虎 · 16位像素 RPG 打怪财经)
(function () {
  const V = window.VFX;
  const SANS = V.FONT_SANS;

  function drawBackdrop(ctx, L, lt, gt, opts = {}) {
    const g = ctx.createLinearGradient(0, 0, 0, L.H);
    g.addColorStop(0, opts.skyTop || "#122B55"); g.addColorStop(0.65, opts.skyBot || "#1B4982"); g.addColorStop(1, "#181425");
    ctx.fillStyle = g; ctx.fillRect(0, 0, L.W, L.H);
    // Pixel grid stars + ground tiles
    ctx.save(); ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "rgba(254,231,97,0.45)";
    for (let i = 0; i < 28; i++) {
      const sx = Math.floor(V.hash(i * 11.3) * (L.W / 8)) * 8;
      const sy = Math.floor(V.hash(i * 19.7) * (L.H * 0.45 / 8)) * 8;
      const tw = (Math.floor(gt * 4 + i) % 3 === 0) ? 8 : 4;
      ctx.fillRect(sx, sy, tw, tw);
    }
    const gy = L.H - L.safeB - 140;
    ctx.fillStyle = "#265C42"; ctx.fillRect(0, gy, L.W, 24);
    ctx.fillStyle = "#3E2731"; ctx.fillRect(0, gy + 24, L.W, L.H - gy);
    ctx.fillStyle = "#5A3B49";
    for (let x = 0; x < L.W; x += 64) ctx.fillRect(x + 8, gy + 44, 48, 16);
    ctx.restore();
  }

  function drawRpgBox(ctx, x, y, w, h, bg = "rgba(24,20,37,0.92)") {
    ctx.save();
    ctx.fillStyle = bg; ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 6; ctx.strokeRect(x + 3, y + 3, w - 6, h - 6);
    ctx.strokeStyle = "#181425"; ctx.lineWidth = 4; ctx.strokeRect(x - 2, y - 2, w + 4, h + 4);
    ctx.restore();
  }

  function drawHpBar(ctx, x, y, w, h, ratio, label, valText, color = "#63C74D") {
    const r = V.clamp(ratio, 0, 1);
    ctx.save();
    ctx.fillStyle = "#FFFDF7"; ctx.font = `900 32px ${SANS}`; ctx.textAlign = "left"; ctx.textBaseline = "bottom";
    ctx.fillText(label, x, y - 8);
    ctx.fillStyle = "#FEE761"; ctx.textAlign = "right"; ctx.fillText(valText, x + w, y - 8);
    ctx.fillStyle = "#181425"; ctx.fillRect(x, y, w, h);
    ctx.fillStyle = color; ctx.fillRect(x + 4, y + 4, Math.max(0, (w - 8) * r), h - 8);
    ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 4; ctx.strokeRect(x, y, w, h);
    ctx.restore();
  }

  function drawPixelSprite(ctx, cx, cy, grid, palette, px = 12) {
    ctx.save(); ctx.imageSmoothingEnabled = false;
    const rows = grid.length, cols = grid[0].length;
    const ox = Math.round(cx - (cols * px) / 2), oy = Math.round(cy - (rows * px) / 2);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const ch = grid[r][c], col = palette[ch];
      if (col) { ctx.fillStyle = col; ctx.fillRect(ox + c * px, oy + r * px, px, px); }
    }
    ctx.restore();
  }

  function drawDamagePop(ctx, x, y, text, p, color = "#E43B44") {
    if (p <= 0 || p >= 1) return;
    const dy = -Math.sin(p * Math.PI) * 72;
    ctx.save(); ctx.globalAlpha = p < 0.75 ? 1 : 1 - (p - 0.75) / 0.25;
    ctx.font = `900 62px ${SANS}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.strokeStyle = "#181425"; ctx.lineWidth = 10; ctx.strokeText(text, x, y + dy);
    ctx.fillStyle = color; ctx.fillText(text, x, y + dy); ctx.restore();
  }

  function drawChrome() {}
  V.style = { drawBackdrop, drawRpgBox, drawHpBar, drawPixelSprite, drawDamagePop, drawChrome };
})();
