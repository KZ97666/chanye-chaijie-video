// _video-core/engines/factory-3d.js (S2 · 浅色 3D 微缩工厂)
(function () {
  const V = window.VFX;
  const FONT = V.FONT_SANS;
  const vSub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const vDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const vCross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const vNorm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const LIGHT = vNorm([0.55, 0.82, 0.42]);

  function makeCamera(L, pos, target, fovDeg = 38) {
    const fwd = vNorm(vSub(target, pos));
    const right = vNorm(vCross(fwd, [0, 1, 0]));
    const up = vCross(right, fwd);
    const f = (Math.min(L.W, L.H) * 0.52) / Math.tan((fovDeg * Math.PI) / 360);
    return { pos, fwd, right, up, f, cx: L.cx, cy: L.cy };
  }

  function project(cam, p) {
    const d = vSub(p, cam.pos), z = vDot(d, cam.fwd);
    if (z <= 0.15) return null;
    return { x: cam.cx + (vDot(d, cam.right) * cam.f) / z, y: cam.cy - (vDot(d, cam.up) * cam.f) / z, z };
  }

  function shade(rgb, n, ambient = 0.58, spec = 0) {
    const k = V.clamp(ambient + Math.max(0, vDot(n, LIGHT)) * 0.48 + (n[1] * 0.5 + 0.5) * 0.16 + spec, 0.18, 1.18);
    return `rgb(${V.clamp(Math.round(rgb[0] * k), 0, 255)},${V.clamp(Math.round(rgb[1] * k), 0, 255)},${V.clamp(Math.round(rgb[2] * k), 0, 255)})`;
  }

  function createScene3D(ctx, cam) {
    const faces = [];
    function addPoly(pts, rgb, opts = {}) {
      const n = vNorm(vCross(vSub(pts[1], pts[0]), vSub(pts[2], pts[0])));
      const proj = []; let zSum = 0;
      for (const p of pts) { const pp = project(cam, p); if (!pp) return; proj.push(pp); zSum += pp.z; }
      const area = (proj[1].x - proj[0].x) * (proj[2].y - proj[0].y) - (proj[1].y - proj[0].y) * (proj[2].x - proj[0].x);
      if (!opts.doubleSided && area > 0) return;
      faces.push({
        proj, z: zSum / pts.length + (opts.zBias || 0),
        fill: opts.emissive ? `rgb(${rgb[0]},${rgb[1]},${rgb[2]})` : shade(rgb, n, opts.ambient ?? 0.58, opts.spec ?? 0),
        stroke: opts.stroke || null, lineWidth: opts.lineWidth || 1, alpha: opts.alpha ?? 1,
        label: opts.label || null, labelColor: opts.labelColor || "#161A22", labelSize: opts.labelSize || 28
      });
    }
    function addBox(cx, cy, cz, sx, sy, sz, col, opts = {}) {
      const hx = sx / 2, hy = sy / 2, hz = sz / 2, c = Math.cos(opts.rotY || 0), s = Math.sin(opts.rotY || 0);
      const xf = (x, y, z) => [cx + x * c - z * s, cy + y, cz + x * s + z * c];
      const v = [xf(-hx,-hy,-hz), xf(hx,-hy,-hz), xf(hx,hy,-hz), xf(-hx,hy,-hz), xf(-hx,-hy,hz), xf(hx,-hy,hz), xf(hx,hy,hz), xf(-hx,hy,hz)];
      const st = opts.stroke || "rgba(22,26,34,0.06)";
      addPoly([v[3],v[2],v[6],v[7]], opts.topColor || col,   { ...opts, stroke: st, doubleSided: true });
      addPoly([v[4],v[5],v[6],v[7]], opts.frontColor || col, { ...opts, stroke: st, label: opts.frontLabel || null, doubleSided: true });
      addPoly([v[1],v[0],v[3],v[2]], opts.sideColor || col,  { ...opts, stroke: st, doubleSided: true });
      addPoly([v[0],v[4],v[7],v[3]], opts.sideColor || col,  { ...opts, stroke: st, doubleSided: true });
      addPoly([v[5],v[1],v[2],v[6]], opts.sideColor || col,  { ...opts, stroke: st, doubleSided: true });
    }
    function addCylinder(cx, cy, cz, r, h, segs, sideRgb, topRgb, opts = {}) {
      const y0 = cy - h / 2, y1 = cy + h / 2, topPts = [];
      for (let i = 0; i < segs; i++) {
        const a0 = (i / segs) * Math.PI * 2, a1 = ((i + 1) / segs) * Math.PI * 2;
        const p0 = [cx + Math.cos(a0) * r, y0, cz + Math.sin(a0) * r], p1 = [cx + Math.cos(a1) * r, y0, cz + Math.sin(a1) * r];
        const p2 = [cx + Math.cos(a1) * r, y1, cz + Math.sin(a1) * r], p3 = [cx + Math.cos(a0) * r, y1, cz + Math.sin(a0) * r];
        addPoly([p0, p1, p2, p3], sideRgb, { ...opts, stroke: "rgba(22,26,34,0.05)" });
        topPts.push(p3);
      }
      topPts.reverse(); addPoly(topPts, topRgb || sideRgb, { ...opts, stroke: "rgba(255,255,255,0.22)" });
    }
    function addSawtoothFactory(cx, cy, cz, w, h, d, bays = 4) {
      addBox(cx, cy + h * 0.5, cz, w, h, d, [246,248,252], { topColor: [255,255,255], stroke: "rgba(22,26,34,0.09)" });
      addBox(cx, cy + 0.08, cz, w + 0.06, 0.16, d + 0.06, [242,100,25], { topColor: [252,122,46] });
      const bw = w / bays;
      for (let i = 0; i < bays; i++) {
        const x0 = cx - w / 2 + i * bw, x1 = x0 + bw, xm = x0 + bw * 0.28, z0 = cz - d / 2, z1 = cz + d / 2, yb = cy + h, yp = cy + h + 0.65;
        addPoly([[xm,yp,z1],[x1,yb,z1],[x1,yb,z0],[xm,yp,z0]], [242,100,25], { doubleSided: true });
        addPoly([[x0,yb,z1],[xm,yp,z1],[xm,yp,z0],[x0,yb,z0]], [200,232,248], { doubleSided: true });
        addPoly([[x0,yb,z1],[x1,yb,z1],[xm,yp,z1]], [244,246,250], { doubleSided: true });
      }
    }
    function addRobotArm(bx, by, bz, a1, a2, flip = 1) {
      addCylinder(bx, by + 0.18, bz, 0.34, 0.36, 10, [52,58,70], [72,80,96]);
      const jx = bx + Math.cos(a1) * 1.05 * flip, jy = by + 0.36 + Math.sin(a1) * 1.05;
      for (let k = 1; k <= 4; k++) addBox(V.lerp(bx, jx, k / 4), V.lerp(by + 0.36, jy, k / 4), bz, 0.22, 0.22, 0.22, [242,100,25]);
      addCylinder(jx, jy, bz, 0.18, 0.26, 8, [40,46,58], [60,68,82]);
      const ex = jx + Math.cos(a2) * 0.95 * flip, ey = jy + Math.sin(a2) * 0.95;
      for (let k = 1; k <= 4; k++) addBox(V.lerp(jx, ex, k / 4), V.lerp(jy, ey, k / 4), bz, 0.16, 0.16, 0.16, [248,124,42]);
      addBox(ex, ey - 0.08, bz, 0.24, 0.16, 0.24, [14,165,233], { emissive: true });
    }
    function addChipStack(cx, baseY, cz, count, progress, rgb = [242,100,25]) {
      const n = Math.floor(count * V.clamp(progress, 0, 1));
      for (let i = 0; i < n; i++) addBox(cx, baseY + i * 0.16, cz, 0.85, 0.13, 0.85, rgb, { topColor: [255,154,76] });
    }
    function render(alphaMult = 1) {
      faces.sort((a, b) => b.z - a.z);
      ctx.save();
      for (const f of faces) {
        ctx.globalAlpha = f.alpha * alphaMult;
        ctx.beginPath(); ctx.moveTo(f.proj[0].x, f.proj[0].y);
        for (let i = 1; i < f.proj.length; i++) ctx.lineTo(f.proj[i].x, f.proj[i].y);
        ctx.closePath(); ctx.fillStyle = f.fill; ctx.fill();
        if (f.stroke) { ctx.strokeStyle = f.stroke; ctx.lineWidth = f.lineWidth; ctx.stroke(); }
        if (f.label) {
          const cx = f.proj.reduce((s, p) => s + p.x, 0) / f.proj.length;
          const cy = f.proj.reduce((s, p) => s + p.y, 0) / f.proj.length;
          ctx.fillStyle = f.labelColor; ctx.font = `800 ${f.labelSize}px ${FONT}`;
          ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(f.label, cx, cy);
        }
      }
      ctx.restore();
    }
    return { addPoly, addBox, addCylinder, addSawtoothFactory, addRobotArm, addChipStack, render };
  }

  function drawBackdrop(ctx, L, lt, gt, opts = {}) {
    const cool = opts.coolShift || 0;
    const wg = ctx.createLinearGradient(0, 0, 0, L.H * 0.68);
    wg.addColorStop(0, cool > 0.5 ? "#EDF6FC" : "#F3F5F8"); wg.addColorStop(1, "#FFFFFF");
    ctx.fillStyle = wg; ctx.fillRect(0, 0, L.W, L.H);
    const hy = L.H * 0.63;
    const fg = ctx.createLinearGradient(0, hy, 0, L.H);
    fg.addColorStop(0, "#E7ECF2"); fg.addColorStop(0.15, "#F6F8FB"); fg.addColorStop(1, "#ECEFF4");
    ctx.fillStyle = fg; ctx.fillRect(0, hy, L.W, L.H - hy);
    ctx.save();
    ctx.fillStyle = cool > 0.5 ? "#0EA5E9" : "#F26419";
    ctx.fillRect(0, hy - 10, L.W, 8); ctx.globalAlpha = 0.25; ctx.fillRect(0, hy + 6, L.W, 6);
    ctx.restore();
  }

  function drawCalloutBadge(ctx, x, y, title, val, accent = "#F26419") {
    ctx.save();
    ctx.shadowColor = "rgba(15,23,42,0.12)"; ctx.shadowBlur = 22; ctx.shadowOffsetY = 8;
    ctx.fillStyle = "#FFFFFF"; V.roundRect(ctx, x - 160, y - 54, 320, 108, 20); ctx.fill();
    ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent"; ctx.strokeStyle = accent; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = accent; ctx.font = `900 46px ${FONT}`; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(val, x, y - 12);
    ctx.fillStyle = "#475569"; ctx.font = `800 28px ${FONT}`; ctx.fillText(title, x, y + 32);
    ctx.restore();
  }

  function drawChrome(ctx, L, t) { V.drawBrandChrome(ctx, L, t, { dark: false, accent: "#F26419" }); }

  V.style = { makeCamera, project, createScene3D, drawBackdrop, drawCalloutBadge, drawChrome };
})();
