// _video-core/engines/exploded-hardware.js (S5 · Apple 级 3D 硬件爆炸解剖)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;

  function isoProj(cx, cy, x, y, z, yaw = 0, pitch = 0.46, scale = 1.0) {
    const c = Math.cos(yaw), s = Math.sin(yaw);
    const rx = x * c - z * s, rz = x * s + z * c;
    return { x: cx + (rx - rz) * 0.866 * scale, y: cy + (rx + rz) * pitch * scale - y * scale };
  }

  function drawIsoSlab(ctx, cx, cy, x0, x1, z0, z1, yBot, yTop, colors, opts = {}) {
    const yaw = opts.yaw || 0, pitch = opts.pitch || 0.46, sc = opts.scale || 1;
    const p = (x, y, z) => isoProj(cx, cy, x, y, z, yaw, pitch, sc);
    const t0 = p(x0, yTop, z0), t1 = p(x1, yTop, z0), t2 = p(x1, yTop, z1), t3 = p(x0, yTop, z1);
    const b1 = p(x1, yBot, z0), b2 = p(x1, yBot, z1), b3 = p(x0, yBot, z1);
    ctx.save(); ctx.globalAlpha = opts.alpha ?? 1;
    ctx.beginPath(); ctx.moveTo(t3.x, t3.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(b2.x, b2.y); ctx.lineTo(b3.x, b3.y); ctx.closePath();
    ctx.fillStyle = colors.left; ctx.fill();
    ctx.beginPath(); ctx.moveTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(b2.x, b2.y); ctx.lineTo(b1.x, b1.y); ctx.closePath();
    ctx.fillStyle = colors.right; ctx.fill();
    ctx.beginPath(); ctx.moveTo(t0.x, t0.y); ctx.lineTo(t1.x, t1.y); ctx.lineTo(t2.x, t2.y); ctx.lineTo(t3.x, t3.y); ctx.closePath();
    if (colors.topGrad) {
      const g = ctx.createLinearGradient(t0.x, t0.y, t2.x, t2.y);
      g.addColorStop(0, colors.topGrad[0]); g.addColorStop(1, colors.topGrad[1]); ctx.fillStyle = g;
    } else ctx.fillStyle = colors.top;
    ctx.fill(); ctx.strokeStyle = colors.rim || "rgba(255,255,255,0.55)"; ctx.lineWidth = 1.8; ctx.stroke();
    ctx.restore();
  }

  function drawBackdrop(ctx, L) {
    const g = ctx.createRadialGradient(L.cx, L.H * 0.42, 60, L.cx, L.H * 0.46, Math.max(L.W, L.H) * 0.72);
    g.addColorStop(0, "#FFFFFF"); g.addColorStop(0.55, "#F2F4F8"); g.addColorStop(1, "#DFE5EE");
    ctx.fillStyle = g; ctx.fillRect(0, 0, L.W, L.H);
    ctx.save(); ctx.strokeStyle = "rgba(100,116,139,0.16)"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(L.safeL, L.safeT); ctx.lineTo(L.W - L.safeR, L.safeT);
    ctx.moveTo(L.safeL, L.H - L.safeB + 20); ctx.lineTo(L.W - L.safeR, L.H - L.safeB + 20); ctx.stroke(); ctx.restore();
  }

  function drawLayerBase(ctx, cx, cy, yOff, sc, yaw, flowT) {
    drawIsoSlab(ctx, cx, cy, -185, 185, -135, 135, yOff, yOff + 24, { topGrad: ["#E2E8F0", "#CBD5E1"], left: "#94A3B8", right: "#64748B", rim: "#FFFFFF" }, { scale: sc, yaw });
    drawIsoSlab(ctx, cx, cy, 135, 172, -120, 120, yOff + 24, yOff + 42, { topGrad: ["#38BDF8", "#0284C7"], left: "#0284C7", right: "#0369A1", rim: "#BAE6FD" }, { scale: sc, yaw });
    for (let k = 0; k < 4; k++) {
      const pt = isoProj(cx, cy, 154, yOff + 44, V.lerp(-105, 105, (flowT * 0.8 + k * 0.25) % 1), yaw, 0.46, sc);
      ctx.fillStyle = "#E0F2FE"; ctx.beginPath(); ctx.arc(pt.x, pt.y, 5.5 * sc, 0, Math.PI * 2); ctx.fill();
    }
  }

  function drawLayerPCB(ctx, cx, cy, yOff, sc, yaw, heat = 0) {
    drawIsoSlab(ctx, cx, cy, -180, 180, -130, 130, yOff, yOff + 16, { topGrad: ["#1E293B", "#0F172A"], left: "#0F172A", right: "#020617", rim: "rgba(148,163,184,0.35)" }, { scale: sc, yaw });
    for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) {
      const gx = -118 + c * 78, gz = -52 + r * 104;
      drawIsoSlab(ctx, cx, cy, gx - 28, gx + 28, gz - 30, gz + 30, yOff + 16, yOff + 28, {
        topGrad: heat > 0.3 ? ["#FB923C", "#EF4444"] : ["#38BDF8", "#0284C7"],
        left: heat > 0.3 ? "#DC2626" : "#0369A1", right: heat > 0.3 ? "#991B1B" : "#075985",
        rim: heat > 0.3 ? "#FED7AA" : "#BAE6FD"
      }, { scale: sc, yaw });
    }
  }

  function drawLayerCopperPlate(ctx, cx, cy, yOff, sc, yaw) {
    drawIsoSlab(ctx, cx, cy, -168, 168, -118, 118, yOff, yOff + 18, { topGrad: ["#F59E0B", "#B45309"], left: "#B45309", right: "#78350F", rim: "#FDE68A" }, { scale: sc, yaw });
    ctx.save(); ctx.strokeStyle = "#38BDF8"; ctx.lineWidth = 5.5 * sc; ctx.lineCap = "round"; ctx.beginPath();
    for (let r = 0; r < 4; r++) {
      const zz = -72 + r * 48, pL = isoProj(cx, cy, -135, yOff + 21, zz, yaw, 0.46, sc), pR = isoProj(cx, cy, 135, yOff + 21, zz, yaw, 0.46, sc);
      if (r === 0) ctx.moveTo(pL.x, pL.y); ctx.lineTo(r % 2 === 0 ? pR.x : pL.x, r % 2 === 0 ? pR.y : pL.y);
    }
    ctx.stroke(); ctx.restore();
  }

  function drawLayerLid(ctx, cx, cy, yOff, sc, yaw, alpha = 1) {
    drawIsoSlab(ctx, cx, cy, -188, 188, -138, 138, yOff, yOff + 18, { topGrad: ["#FFFFFF", "#DCE3EC"], left: "#CBD5E1", right: "#94A3B8", rim: "#FFFFFF" }, { scale: sc, yaw, alpha });
  }

  function drawCallout(ctx, ax, ay, lx, ly, title, sub = "", accent = "#0284C7", alignRight = false, alpha = 1) {
    if (alpha <= 0.01) return;
    ctx.save(); ctx.globalAlpha = alpha;
    ctx.fillStyle = accent; ctx.beginPath(); ctx.arc(ax, ay, 8, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 3; ctx.stroke();
    ctx.strokeStyle = accent; ctx.lineWidth = 2.8; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(V.lerp(ax, lx, 0.45), ly); ctx.lineTo(lx, ly); ctx.stroke();
    ctx.textAlign = alignRight ? "right" : "left"; ctx.textBaseline = "bottom"; ctx.fillStyle = "#0F172A"; ctx.font = `900 34px ${FONT}`;
    ctx.fillText(title, alignRight ? lx - 12 : lx + 12, ly - 4);
    if (sub) { ctx.textBaseline = "top"; ctx.fillStyle = accent; ctx.font = `800 28px ${FONT}`; ctx.fillText(sub, alignRight ? lx - 12 : lx + 12, ly + 4); }
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#0284C7" }); }

  V.style = { isoProj, drawIsoSlab, drawBackdrop, drawLayerBase, drawLayerPCB, drawLayerCopperPlate, drawLayerLid, drawCallout, drawChrome };
})();
