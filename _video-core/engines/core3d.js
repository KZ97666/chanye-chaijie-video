// _video-core/engines/core3d.js (v3.0 Unified Cinema PBR Edition — Dark & Bright C4D Studio)
// Deterministic Three.js (WebGL PBR) + Triplanar Box-UV CNC Beveled Geometry +
// Fresnel Multi-Layer AR Optical Glass Shader + Seamless Infinity Studio (Dark & Daylight) +
// Volumetric Studio Dust Motes + Dual Optical Bloom / Anamorphic Flare + Lean Architectural HUD
// for 半只肥猫 16:9 3D videos.
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp, invLerp = V.invLerp;
  const easeOut = V.easeOutCubic, easeInOut = V.easeInOutCubic;

  function makeCanvasTex(w, h, drawFn, opts = {}) {
    const cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    drawFn(cv.getContext("2d"), w, h);
    const tex = new THREE.CanvasTexture(cv);
    tex.encoding = opts.linear ? THREE.LinearEncoding : THREE.sRGBEncoding;
    tex.anisotropy = 8;
    tex.wrapS = opts.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
    tex.wrapT = opts.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
    tex.needsUpdate = true;
    return tex;
  }

  // Triplanar / box-projected UV fix so ExtrudeGeometry side bevels NEVER show stretched stripes!
  function applyBoxUV(geo, scale = 0.35) {
    geo.computeVertexNormals();
    const pos = geo.attributes.position;
    const norm = geo.attributes.normal;
    const uv = geo.attributes.uv;
    if (!pos || !norm || !uv) return geo;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const nx = Math.abs(norm.getX(i)), ny = Math.abs(norm.getY(i)), nz = Math.abs(norm.getZ(i));
      if (ny >= nx && ny >= nz) {
        uv.setXY(i, x * scale + 0.5, z * scale + 0.5);
      } else if (nx >= ny && nx >= nz) {
        uv.setXY(i, z * scale + 0.5, y * scale + 0.5);
      } else {
        uv.setXY(i, x * scale + 0.5, y * scale + 0.5);
      }
    }
    uv.needsUpdate = true;
    return geo;
  }

  // CNC-beveled rounded box (lies flat in XZ plane, thickness along Y, clean box-projected UVs)
  function makeBeveledBox(w, h, d, r = 0.08, bevel = 0.024) {
    const bw = Math.max(0.02, w - bevel * 2), bd = Math.max(0.02, d - bevel * 2);
    const rr = Math.min(r, bw * 0.45, bd * 0.45);
    const hw = bw / 2, hd = bd / 2;
    const s = new THREE.Shape();
    s.moveTo(-hw + rr, -hd);
    s.lineTo(hw - rr, -hd); s.quadraticCurveTo(hw, -hd, hw, -hd + rr);
    s.lineTo(hw, hd - rr); s.quadraticCurveTo(hw, hd, hw - rr, hd);
    s.lineTo(-hw + rr, hd); s.quadraticCurveTo(-hw, hd, -hw, hd - rr);
    s.lineTo(-hw, -hd + rr); s.quadraticCurveTo(-hw, -hd, -hw + rr, -hd);
    const depth = Math.max(0.01, h - bevel * 2);
    const geo = new THREE.ExtrudeGeometry(s, {
      depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 8
    });
    geo.rotateX(-Math.PI / 2);
    geo.translate(0, -depth / 2, 0);
    return applyBoxUV(geo, 0.32);
  }

  // CNC-beveled hollow frame (window cutout shroud with gleaming chamfered inner & outer edges)
  function makeBeveledFrame(ow, od, iw, id, h, r = 0.12, bevel = 0.028) {
    const bw = ow - bevel * 2, bd = od - bevel * 2;
    const hw = bw / 2, hd = bd / 2, rr = Math.min(r, hw * 0.4, hd * 0.4);
    const s = new THREE.Shape();
    s.moveTo(-hw + rr, -hd);
    s.lineTo(hw - rr, -hd); s.quadraticCurveTo(hw, -hd, hw, -hd + rr);
    s.lineTo(hw, hd - rr); s.quadraticCurveTo(hw, hd, hw - rr, hd);
    s.lineTo(-hw + rr, hd); s.quadraticCurveTo(-hw, hd, -hw, hd - rr);
    s.lineTo(-hw, -hd + rr); s.quadraticCurveTo(-hw, -hd, -hw + rr, -hd);

    const hiw = iw / 2 + bevel, hid = id / 2 + bevel, ir = Math.min(0.08, hiw * 0.25);
    const hole = new THREE.Path();
    hole.moveTo(-hiw + ir, -hid);
    hole.lineTo(hiw - ir, -hid); hole.quadraticCurveTo(hiw, -hid, hiw, -hid + ir);
    hole.lineTo(hiw, hid - ir); hole.quadraticCurveTo(hiw, hid, hiw - ir, hid);
    hole.lineTo(-hiw + ir, hid); hole.quadraticCurveTo(-hiw, hid, -hiw, hid - ir);
    hole.lineTo(-hiw, -hid + ir); hole.quadraticCurveTo(-hiw, -hid, -hiw + ir, -hid);
    s.holes.push(hole);

    const depth = Math.max(0.02, h - bevel * 2);
    const geo = new THREE.ExtrudeGeometry(s, {
      depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 4, curveSegments: 8
    });
    geo.rotateX(-Math.PI / 2);
    geo.translate(0, -depth / 2, 0);
    return applyBoxUV(geo, 0.32);
  }

  // Precision lathe-turned hydraulic quick-disconnect / piezo micrometer actuator nozzle
  function makeLatheNozzle() {
    const pts = [
      new THREE.Vector2(0.00, 0.00), new THREE.Vector2(0.28, 0.00),
      new THREE.Vector2(0.30, 0.04), new THREE.Vector2(0.30, 0.14),
      new THREE.Vector2(0.24, 0.18), new THREE.Vector2(0.24, 0.34),
      new THREE.Vector2(0.27, 0.36), new THREE.Vector2(0.27, 0.44),
      new THREE.Vector2(0.21, 0.46), new THREE.Vector2(0.21, 0.64),
      new THREE.Vector2(0.24, 0.67), new THREE.Vector2(0.24, 0.74),
      new THREE.Vector2(0.18, 0.80), new THREE.Vector2(0.12, 0.80),
      new THREE.Vector2(0.12, 0.68), new THREE.Vector2(0.00, 0.68),
    ];
    const geo = new THREE.LatheGeometry(pts, 36);
    geo.computeVertexNormals();
    return geo;
  }

  // Fresnel Multi-Layer Anti-Reflective Optical Glass Shader (real quartz sapphire + cyan/violet AR rim!)
  function makeOpticalGlassMat(opts = {}) {
    const tint = new THREE.Color(opts.tint ?? 0x7dd3fc);
    const rimA = new THREE.Color(opts.rimA ?? 0x38bdf8);
    const rimB = new THREE.Color(opts.rimB ?? 0xa78bfa);
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      side: THREE.DoubleSide,
      uniforms: {
        uTint: { value: tint },
        uRimA: { value: rimA },
        uRimB: { value: rimB },
        uOpacity: { value: opts.opacity ?? 0.34 },
        uTime: { value: 0 },
      },
      vertexShader: `
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec2 vUv;
        void main() {
          vUv = uv;
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vNormalW = normalize(mat3(modelMatrix) * normal);
          vViewDir = normalize(cameraPosition - wp.xyz);
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        uniform vec3 uTint;
        uniform vec3 uRimA;
        uniform vec3 uRimB;
        uniform float uOpacity;
        uniform float uTime;
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec2 vUv;
        void main() {
          vec3 N = normalize(vNormalW);
          if (!gl_FrontFacing) N = -N;
          vec3 V = normalize(vViewDir);
          float ndotv = clamp(abs(dot(N, V)), 0.0, 1.0);
          float fresnel = pow(1.0 - ndotv, 2.35);
          float filmPhase = 0.5 + 0.5 * sin(ndotv * 11.0 + vUv.x * 6.283 + uTime * 0.4);
          vec3 arCoat = mix(uRimA, uRimB, filmPhase);
          vec3 L1 = normalize(vec3(0.55, 0.80, 0.45));
          vec3 L2 = normalize(vec3(-0.65, 0.45, -0.55));
          vec3 H1 = normalize(L1 + V);
          vec3 H2 = normalize(L2 + V);
          float spec = pow(max(dot(N, H1), 0.0), 72.0) * 1.15 + pow(max(dot(N, H2), 0.0), 42.0) * 0.55;
          vec3 col = mix(uTint * 0.65, arCoat * 1.35, fresnel) + vec3(0.92, 0.98, 1.0) * spec;
          float alpha = clamp(uOpacity + fresnel * 0.56 + spec * 0.48, 0.08, 0.94);
          gl_FragColor = vec4(col, alpha);
        }
      `
    });
  }

  // Customizable laser-etched precision barrel/instrument scale ring texture
  function makeScaleRingTex(labels = ["PRECISION · ISO-1", "METROLOGY · ±0.5nm", "CNC · GRADE-0"]) {
    return makeCanvasTex(1024, 128, (c, w, h) => {
      c.fillStyle = "#182232"; c.fillRect(0, 0, w, h);
      c.fillStyle = "rgba(230, 184, 92, 0.85)";
      c.fillRect(0, 4, w, 3); c.fillRect(0, h - 7, w, 3);
      for (let i = 0; i < 128; i++) {
        const x = (i / 128) * w;
        const major = i % 8 === 0;
        const mid = i % 4 === 0;
        c.strokeStyle = major ? "#F8FAFC" : "rgba(203, 213, 225, 0.55)";
        c.lineWidth = major ? 2.4 : 1.2;
        const th = major ? 34 : (mid ? 22 : 12);
        c.beginPath(); c.moveTo(x, h - 10); c.lineTo(x, h - 10 - th); c.stroke();
      }
      c.fillStyle = "#E2E8F0";
      c.font = "700 19px monospace";
      c.textBaseline = "top";
      labels.forEach((lb, idx) => c.fillText(lb, 28 + idx * 340, 18));
    });
  }

  function buildProceduralTextures() {
    const pcbTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#081B18"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(32, 130, 112, 0.25)"; c.lineWidth = 1.2;
      for (let i = 0; i < 64; i++) {
        const y = i * 8 + 4;
        c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke();
      }
      c.strokeStyle = "rgba(218, 174, 88, 0.48)"; c.lineWidth = 2;
      const rng = V.mulberry32(101);
      for (let i = 0; i < 64; i++) {
        const x0 = Math.floor(rng() * 32) * 16 + 8;
        const y0 = Math.floor(rng() * 32) * 16 + 8;
        const len = (2 + Math.floor(rng() * 6)) * 16;
        const dir = rng() > 0.5 ? 1 : -1;
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + len * dir, y0);
        c.lineTo(x0 + (len + 12) * dir, y0 + 12); c.stroke();
        c.fillStyle = "#E6B85C"; c.beginPath(); c.arc(x0, y0, 2.2, 0, Math.PI * 2); c.fill();
      }
    });

    const pcbBump = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#404040"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "#C0C0C0"; c.lineWidth = 2;
      const rng = V.mulberry32(101);
      for (let i = 0; i < 64; i++) {
        const x0 = Math.floor(rng() * 32) * 16 + 8;
        const y0 = Math.floor(rng() * 32) * 16 + 8;
        const len = (2 + Math.floor(rng() * 6)) * 16;
        const dir = rng() > 0.5 ? 1 : -1;
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + len * dir, y0);
        c.lineTo(x0 + (len + 12) * dir, y0 + 12); c.stroke();
      }
    }, { linear: true });

    const siliconTex = makeCanvasTex(512, 512, (c, w, h) => {
      const g = c.createLinearGradient(0, 0, w, h);
      g.addColorStop(0, "#0A1426"); g.addColorStop(0.45, "#19345A");
      g.addColorStop(0.75, "#132948"); g.addColorStop(1, "#091322");
      c.fillStyle = g; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(110, 210, 255, 0.24)"; c.lineWidth = 1;
      for (let x = 0; x <= w; x += 16) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
      for (let y = 0; y <= h; y += 16) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
      const rng = V.mulberry32(202);
      for (let gx = 0; gx < 16; gx++) {
        for (let gy = 0; gy < 16; gy++) {
          const v = rng();
          if (v > 0.34) {
            c.fillStyle = v > 0.82 ? "rgba(56, 189, 248, 0.36)" : (v > 0.62 ? "rgba(148, 163, 184, 0.18)" : "rgba(255, 255, 255, 0.07)");
            c.fillRect(gx * 32 + 3, gy * 32 + 3, 26, 26);
          }
        }
      }
      c.strokeStyle = "rgba(230, 184, 92, 0.45)"; c.lineWidth = 3;
      c.strokeRect(18, 18, w - 36, h - 36);
    });

    // Ultra-fine satin anodized micro-grain (ZERO chunky banding!)
    const brushedTex = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = "#C2CDD9"; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(303);
      for (let y = 0; y < h; y++) {
        const a = 0.012 + rng() * 0.032;
        c.fillStyle = rng() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(14,20,30,${a})`;
        c.fillRect(0, y, w, 1);
      }
    });

    const brushedBump = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = "#808080"; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(303);
      for (let y = 0; y < h; y++) {
        const v = Math.floor(120 + rng() * 16);
        c.fillStyle = `rgb(${v},${v},${v})`;
        c.fillRect(0, y, w, 1);
      }
    }, { linear: true });

    // Anodized Optical / Metrology Breadboard (M6 tapped hole matrix)
    const breadboardTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#111824"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(148, 163, 184, 0.08)"; c.lineWidth = 1;
      for (let i = 0; i <= w; i += 32) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke();
      }
      for (let x = 16; x < w; x += 32) {
        for (let y = 16; y < h; y += 32) {
          c.fillStyle = "#04070D";
          c.beginPath(); c.arc(x, y, 4.2, 0, Math.PI * 2); c.fill();
          c.strokeStyle = "rgba(186, 210, 235, 0.28)"; c.lineWidth = 1;
          c.beginPath(); c.arc(x, y, 5.2, 0, Math.PI * 2); c.stroke();
        }
      }
    });

    const scaleRingTex = makeScaleRingTex();

    // Geological Granite/Basalt Strata Texture for Underground / Foundation Cutaways
    const rockTex = makeCanvasTex(512, 512, (c, w, h) => {
      const g = c.createLinearGradient(0, 0, 0, h);
      g.addColorStop(0.0, "#1E242E");
      g.addColorStop(0.35, "#151B24");
      g.addColorStop(0.70, "#10151E");
      g.addColorStop(1.0, "#0A0E15");
      c.fillStyle = g; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(707);
      for (let y = 0; y < h; y += 6) {
        c.strokeStyle = rng() > 0.5 ? "rgba(148,163,184,0.08)" : "rgba(56,189,248,0.05)";
        c.lineWidth = 1 + rng() * 3;
        c.beginPath();
        for (let x = 0; x <= w; x += 32) {
          const dy = Math.sin(x * 0.02 + y * 0.04) * 5 + (rng() - 0.5) * 4;
          if (x === 0) c.moveTo(x, y + dy); else c.lineTo(x, y + dy);
        }
        c.stroke();
      }
      for (let i = 0; i < 650; i++) {
        const rx = rng() * w, ry = rng() * h, rr = 1 + rng() * 4;
        c.fillStyle = rng() > 0.5 ? "rgba(255,255,255,0.035)" : "rgba(0,0,0,0.18)";
        c.fillRect(rx, ry, rr * 2, rr);
      }
    });

    // Seamless radial infinity studio floor (ZERO harsh horizon cut!)
    const floorTex = makeCanvasTex(1024, 1024, (c, w, h) => {
      c.clearRect(0, 0, w, h);
      const rg = c.createRadialGradient(w / 2, h / 2, 20, w / 2, h / 2, w * 0.48);
      rg.addColorStop(0.0, "rgba(20, 34, 54, 0.92)");
      rg.addColorStop(0.40, "rgba(10, 17, 29, 0.65)");
      rg.addColorStop(0.76, "rgba(6, 10, 18, 0.16)");
      rg.addColorStop(1.0, "rgba(5, 8, 15, 0.0)");
      c.fillStyle = rg; c.fillRect(0, 0, w, h);

      c.save();
      c.globalCompositeOperation = "source-atop";
      c.strokeStyle = "rgba(96, 165, 250, 0.13)"; c.lineWidth = 1;
      for (let i = 0; i <= w; i += 32) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke();
      }
      c.strokeStyle = "rgba(56, 189, 248, 0.22)"; c.lineWidth = 1.5;
      [185, 285, 390].forEach(rad => {
        c.beginPath(); c.arc(w / 2, h / 2, rad, 0, Math.PI * 2); c.stroke();
      });
      c.restore();
    }, { clamp: true });

    // Light daylight studio floor (seamless porcelain white fading into alabaster infinity)
    const floorLightTex = makeCanvasTex(1024, 1024, (c, w, h) => {
      c.clearRect(0, 0, w, h);
      const rg = c.createRadialGradient(w / 2, h / 2, 30, w / 2, h / 2, w * 0.49);
      rg.addColorStop(0.0, "rgba(255, 255, 255, 0.96)");
      rg.addColorStop(0.45, "rgba(244, 247, 252, 0.72)");
      rg.addColorStop(0.80, "rgba(239, 243, 248, 0.18)");
      rg.addColorStop(1.0, "rgba(239, 243, 248, 0.0)");
      c.fillStyle = rg; c.fillRect(0, 0, w, h);

      c.save();
      c.globalCompositeOperation = "source-atop";
      c.strokeStyle = "rgba(15, 23, 42, 0.065)"; c.lineWidth = 1;
      for (let i = 0; i <= w; i += 32) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke();
      }
      c.strokeStyle = "rgba(242, 100, 25, 0.14)"; c.lineWidth = 1.5;
      [210, 330].forEach(rad => {
        c.beginPath(); c.arc(w / 2, h / 2, rad, 0, Math.PI * 2); c.stroke();
      });
      c.restore();
    }, { clamp: true });

    return {
      pcbTex, pcbBump, siliconTex, brushedTex, brushedBump,
      breadboardTex, scaleRingTex, rockTex, floorTex, floorLightTex
    };
  }

  function createStudioEnv(renderer, isLight = false) {
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(isLight ? 0xe8eef6 : 0x05080f);

    const strips = isLight ? [
      { pos: [0, 10, 2], rot: [Math.PI / 2, 0, 0], size: [18, 8], col: 0xffffff, intensity: 1.65 },
      { pos: [-10, 5, 5], rot: [0, Math.PI / 2.3, 0], size: [12, 6], col: 0xfff4e6, intensity: 1.35 },
      { pos: [10, 4, -4], rot: [0, -Math.PI / 2.2, 0], size: [12, 6], col: 0xdbeafe, intensity: 1.25 },
      { pos: [0, 3, -11], rot: [0, 0, 0], size: [16, 5], col: 0xffffff, intensity: 1.15 },
    ] : [
      { pos: [0, 10, 2], rot: [Math.PI / 2, 0, 0], size: [18, 3.6], col: 0xfff8ee, intensity: 3.3 },
      { pos: [-11, 5, 4], rot: [0, Math.PI / 2.25, 0], size: [13, 4.4], col: 0x7dd3fc, intensity: 2.7 },
      { pos: [11, 4, -3], rot: [0, -Math.PI / 2.15, 0], size: [13, 3.8], col: 0xf59e0b, intensity: 2.1 },
      { pos: [0, 3, -12], rot: [0, 0, 0], size: [15, 3.0], col: 0xe0f2fe, intensity: 2.0 },
      { pos: [0, -6, 6], rot: [-Math.PI / 2.4, 0, 0], size: [14, 3.2], col: 0x38bdf8, intensity: 0.9 },
    ];
    for (const s of strips) {
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(s.size[0], s.size[1]),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(s.col).multiplyScalar(s.intensity), side: THREE.DoubleSide })
      );
      m.position.set(s.pos[0], s.pos[1], s.pos[2]);
      m.rotation.set(s.rot[0], s.rot[1], s.rot[2]);
      envScene.add(m);
    }
    const rt = pmrem.fromScene(envScene, isLight ? 0.035 : 0.032);
    pmrem.dispose();
    return rt.texture;
  }

  function createMaterials(tex) {
    return {
      titanium: new THREE.MeshStandardMaterial({
        color: 0xc2cfe0, map: tex.brushedTex, bumpMap: tex.brushedBump, bumpScale: 0.005,
        metalness: 0.90, roughness: 0.24, envMapIntensity: 1.25
      }),
      chrome: new THREE.MeshStandardMaterial({
        color: 0xe8eef5, metalness: 0.97, roughness: 0.14, envMapIntensity: 1.35
      }),
      slateMetal: new THREE.MeshStandardMaterial({
        color: 0x1d293b, map: tex.brushedTex, bumpMap: tex.brushedBump, bumpScale: 0.004,
        metalness: 0.82, roughness: 0.32, envMapIntensity: 1.05
      }),
      darkChassis: new THREE.MeshStandardMaterial({
        color: 0x0f172a, metalness: 0.68, roughness: 0.38, envMapIntensity: 0.85
      }),
      breadboard: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.breadboardTex, metalness: 0.72, roughness: 0.34, envMapIntensity: 0.95
      }),
      scaleRing: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.scaleRingTex, metalness: 0.65, roughness: 0.28, envMapIntensity: 1.10
      }),
      rock: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.rockTex, bumpMap: tex.rockTex, bumpScale: 0.06,
        metalness: 0.08, roughness: 0.88, envMapIntensity: 0.45
      }),
      copper: new THREE.MeshStandardMaterial({
        color: 0xce7946, bumpMap: tex.brushedBump, bumpScale: 0.005,
        metalness: 0.92, roughness: 0.24, envMapIntensity: 1.20
      }),
      copperBright: new THREE.MeshStandardMaterial({
        color: 0xeb945c, metalness: 0.95, roughness: 0.18, envMapIntensity: 1.30
      }),
      gold: new THREE.MeshStandardMaterial({
        color: 0xebc062, metalness: 0.96, roughness: 0.18, envMapIntensity: 1.25
      }),
      pcb: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.pcbTex, bumpMap: tex.pcbBump, bumpScale: 0.015,
        metalness: 0.28, roughness: 0.44, envMapIntensity: 0.70
      }),
      silicon: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.siliconTex, bumpMap: tex.siliconTex, bumpScale: 0.008,
        metalness: 0.76, roughness: 0.15, envMapIntensity: 1.30,
        emissive: new THREE.Color(0x000000), emissiveIntensity: 0.0
      }),
      hbmDie: new THREE.MeshStandardMaterial({
        color: 0x1b2940, map: tex.siliconTex, metalness: 0.78, roughness: 0.20, envMapIntensity: 1.05
      }),
      glass: new THREE.MeshPhysicalMaterial({
        color: 0xcceeff, metalness: 0.05, roughness: 0.08,
        transparent: true, opacity: 0.22, envMapIntensity: 1.35
      }),
      arGlass: makeOpticalGlassMat({ tint: 0x67e8f9, rimA: 0x38bdf8, rimB: 0xa78bfa, opacity: 0.32 }),
      cleanWhite: new THREE.MeshStandardMaterial({
        color: 0xeff3f8, metalness: 0.04, roughness: 0.52, envMapIntensity: 0.35
      }),
      industrialOrange: new THREE.MeshStandardMaterial({
        color: new THREE.Color(0xf26419).convertSRGBToLinear(), metalness: 0.12, roughness: 0.40, envMapIntensity: 0.42
      }),
      industrialOrangeBright: new THREE.MeshStandardMaterial({
        color: new THREE.Color(0xff7828).convertSRGBToLinear(), metalness: 0.14, roughness: 0.34, envMapIntensity: 0.45
      }),
      passBlue: new THREE.MeshStandardMaterial({
        color: new THREE.Color(0x0284c7).convertSRGBToLinear(), metalness: 0.14, roughness: 0.34, envMapIntensity: 0.42
      }),
      passEmerald: new THREE.MeshStandardMaterial({
        color: new THREE.Color(0x10b981).convertSRGBToLinear(), metalness: 0.12, roughness: 0.36, envMapIntensity: 0.40
      }),
      rejectRed: new THREE.MeshStandardMaterial({
        color: new THREE.Color(0xdc2626).convertSRGBToLinear(), metalness: 0.10, roughness: 0.42, envMapIntensity: 0.36
      }),
      beltDark: new THREE.MeshStandardMaterial({
        color: 0x181f2a, bumpMap: tex.brushedBump, bumpScale: 0.014,
        metalness: 0.28, roughness: 0.65, envMapIntensity: 0.38
      }),
      skylightGlass: new THREE.MeshPhysicalMaterial({
        color: 0x38bdf8, metalness: 0.12, roughness: 0.14,
        transparent: true, opacity: 0.58, envMapIntensity: 0.75
      }),
      emissiveCyan: new THREE.MeshStandardMaterial({
        color: 0x38bdf8, emissive: new THREE.Color(0x0ea5e9), emissiveIntensity: 1.60, metalness: 0.2, roughness: 0.20
      }),
      emissiveEmerald: new THREE.MeshStandardMaterial({
        color: 0x34d399, emissive: new THREE.Color(0x10b981), emissiveIntensity: 1.55, metalness: 0.2, roughness: 0.20
      }),
      emissiveAmber: new THREE.MeshStandardMaterial({
        color: 0xfbbf24, emissive: new THREE.Color(0xf59e0b), emissiveIntensity: 1.55, metalness: 0.2, roughness: 0.20
      }),
      emissiveRed: new THREE.MeshStandardMaterial({
        color: 0xf43f5e, emissive: new THREE.Color(0xe11d48), emissiveIntensity: 1.45, metalness: 0.2, roughness: 0.22
      }),
      crimsonSteel: new THREE.MeshStandardMaterial({
        color: 0x991b1b, emissive: new THREE.Color(0x7f1d1d), emissiveIntensity: 0.65, metalness: 0.62, roughness: 0.30, envMapIntensity: 0.95
      }),
    };
  }

  function createStage(glCanvas, hudCanvas, opts = {}) {
    const W = glCanvas.width, H = glCanvas.height;
    const isLight = opts.theme === "light";
    const renderer = new THREE.WebGLRenderer({
      canvas: glCanvas, antialias: true, alpha: false, preserveDrawingBuffer: true
    });
    renderer.setSize(W, H, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = opts.exposure ?? (isLight ? 0.90 : 1.18);
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const bgHex = opts.bg ?? (isLight ? 0xeaf0f6 : 0x05080f);
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(bgHex);
    scene.fog = new THREE.FogExp2(bgHex, opts.fogDensity ?? (isLight ? 0.0045 : 0.032));

    const envMap = createStudioEnv(renderer, isLight);
    scene.environment = envMap;

    const camera = new THREE.PerspectiveCamera(opts.fov ?? 34, W / H, 0.1, 120);
    camera.position.set(6, 4.5, 8);
    camera.lookAt(0, 0, 0);

    // Three-point cinema studio lighting (sculptural C4D daylight shadows vs dark moody studio)
    const keyLight = new THREE.DirectionalLight(isLight ? 0xfff8ee : 0xfff4e2, isLight ? 1.48 : 2.35);
    keyLight.position.set(9.5, 13.5, 8.0);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 1; keyLight.shadow.camera.far = 42;
    const sc = isLight ? 11.5 : 9.5;
    keyLight.shadow.camera.left = -sc; keyLight.shadow.camera.right = sc;
    keyLight.shadow.camera.top = sc; keyLight.shadow.camera.bottom = -sc;
    keyLight.shadow.bias = -0.0004;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(isLight ? 0x93c5fd : 0x38bdf8, isLight ? 0.48 : 1.65);
    rimLight.position.set(-9.5, 6.5, -6.5);
    scene.add(rimLight);

    const accentLight = new THREE.PointLight(isLight ? 0xfed7aa : 0xf59e0b, isLight ? 0.32 : 1.55, 26, 1.5);
    accentLight.position.set(4.5, 3.8, -5.0);
    scene.add(accentLight);

    const hemi = new THREE.HemisphereLight(isLight ? 0xf8fafc : 0x93c5fd, isLight ? 0x94a3b8 : 0x060a12, isLight ? 0.46 : 0.45);
    scene.add(hemi);

    const tex = buildProceduralTextures();
    const mat = createMaterials(tex);

    // Seamless radial alpha-faded infinity studio turntable (NO horizon line!)
    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(isLight ? 34 : 26, isLight ? 34 : 26),
      new THREE.MeshStandardMaterial({
        map: isLight ? tex.floorLightTex : tex.floorTex, transparent: true, depthWrite: false,
        metalness: isLight ? 0.08 : 0.55, roughness: isLight ? 0.72 : 0.48, envMapIntensity: isLight ? 0.35 : 0.5
      })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = opts.floorY ?? (isLight ? -0.02 : -1.42);
    floor.receiveShadow = true;
    scene.add(floor);

    // Subtle deterministic floating studio photon/cleanroom dust motes for depth (dark mode by default)
    let dustPoints = null;
    if (opts.dust ?? !isLight) {
      const dustN = 140;
      const dustPos = new Float32Array(dustN * 3);
      const rng = V.mulberry32(909);
      for (let i = 0; i < dustN; i++) {
        dustPos[i * 3]     = (rng() - 0.5) * 14.0;
        dustPos[i * 3 + 1] = (rng() - 0.2) * 7.5;
        dustPos[i * 3 + 2] = (rng() - 0.5) * 12.0;
      }
      const dustGeo = new THREE.BufferGeometry();
      dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
      const dustMat = new THREE.PointsMaterial({
        color: 0x7dd3fc, size: 0.045, transparent: true, opacity: 0.26,
        blending: THREE.AdditiveBlending, depthWrite: false
      });
      dustPoints = new THREE.Points(dustGeo, dustMat);
      scene.add(dustPoints);
    }

    const hudCtx = hudCanvas.getContext("2d");

    return {
      W, H, isLight, renderer, scene, camera, hudCtx,
      lights: { keyLight, rimLight, accentLight, hemi },
      tex, mat, floor, dustPoints,
      project(v3) {
        const p = v3.clone().project(camera);
        return { x: (p.x * 0.5 + 0.5) * W, y: (-p.y * 0.5 + 0.5) * H, z: p.z, visible: p.z < 1 };
      },
      setCamera(pos, target, fov) {
        camera.position.set(pos[0], pos[1], pos[2]);
        if (fov && Math.abs(camera.fov - fov) > 0.01) {
          camera.fov = fov;
          camera.updateProjectionMatrix();
        }
        camera.lookAt(target[0], target[1], target[2]);
        camera.updateMatrixWorld(true);
      },
      render(t) {
        if (mat.arGlass && mat.arGlass.uniforms) mat.arGlass.uniforms.uTime.value = t;
        if (dustPoints) {
          dustPoints.rotation.y = t * 0.018;
          dustPoints.position.y = Math.sin(t * 0.25) * 0.18;
        }
        renderer.render(scene, camera);
      }
    };
  }

  // Cinema optical post-polish: dual additive optical bloom + optional anamorphic flare + filmic vignette
  function drawCinemaPostFX(ctx, W, H, opts = {}) {
    ctx.save();
    if (opts.bloomPt && opts.bloomAlpha > 0.01) {
      ctx.globalCompositeOperation = "lighter";
      const r = opts.bloomRadius || 440;
      const col = opts.bloomColor || "56, 189, 248";
      const g = ctx.createRadialGradient(opts.bloomPt.x, opts.bloomPt.y, 8, opts.bloomPt.x, opts.bloomPt.y, r);
      g.addColorStop(0, `rgba(${col}, ${(0.30 * opts.bloomAlpha).toFixed(3)})`);
      g.addColorStop(0.42, `rgba(${col}, ${(0.11 * opts.bloomAlpha).toFixed(3)})`);
      g.addColorStop(1, `rgba(${col}, 0)`);
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
      if (opts.flare) {
        const fw = W * 0.42;
        const fg = ctx.createLinearGradient(opts.bloomPt.x - fw, opts.bloomPt.y, opts.bloomPt.x + fw, opts.bloomPt.y);
        fg.addColorStop(0, `rgba(${col}, 0)`);
        fg.addColorStop(0.5, `rgba(${col}, ${(0.16 * opts.bloomAlpha).toFixed(3)})`);
        fg.addColorStop(1, `rgba(${col}, 0)`);
        ctx.fillStyle = fg;
        ctx.fillRect(opts.bloomPt.x - fw, opts.bloomPt.y - 3, fw * 2, 6);
      }
    }
    if (opts.bloomPt2 && opts.bloomAlpha2 > 0.01) {
      ctx.globalCompositeOperation = "lighter";
      const r2 = opts.bloomRadius2 || 300;
      const col2 = opts.bloomColor2 || "230, 184, 92";
      const g2 = ctx.createRadialGradient(opts.bloomPt2.x, opts.bloomPt2.y, 6, opts.bloomPt2.x, opts.bloomPt2.y, r2);
      g2.addColorStop(0, `rgba(${col2}, ${(0.24 * opts.bloomAlpha2).toFixed(3)})`);
      g2.addColorStop(1, `rgba(${col2}, 0)`);
      ctx.fillStyle = g2;
      ctx.fillRect(0, 0, W, H);
    }
    ctx.globalCompositeOperation = "source-over";
    if (!opts.noVignette) {
      const vg = ctx.createRadialGradient(W * 0.5, H * 0.48, W * 0.30, W * 0.5, H * 0.5, W * 0.70);
      vg.addColorStop(0, "rgba(0,0,0,0)");
      vg.addColorStop(1, "rgba(3,6,11,0.50)");
      ctx.fillStyle = vg;
      ctx.fillRect(0, 0, W, H);
    }
    ctx.restore();
  }

  // Refined 1px Architectural Engineering Callout (supports both dark & bright daylight studio!)
  function drawCallout3D(ctx, ax, ay, lx, ly, title, val, accent, alpha, opts = {}) {
    const a = clamp(alpha, 0, 1);
    if (a <= 0.01) return;
    const light = !!opts.light;
    const safeAy = clamp(ay, 120, 830);
    const safeLy = clamp(ly, 140, 800);
    ctx.save();
    ctx.globalAlpha = a;
    const alignRight = lx < ax;
    const bendX = alignRight ? lx + 28 : lx - 28;

    ctx.fillStyle = accent;
    ctx.beginPath(); ctx.arc(ax, safeAy, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(ax, safeAy, 11, 0, Math.PI * 2); ctx.stroke();

    ctx.strokeStyle = accent; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(ax, safeAy); ctx.lineTo(bendX, safeLy); ctx.lineTo(lx, safeLy); ctx.stroke();

    ctx.font = `800 28px ${V.FONT_SANS}`;
    const tw = Math.max(ctx.measureText(title).width, val ? ctx.measureText(val).width * 0.84 : 0);
    const pw = Math.max(220, tw + 46), ph = val ? 82 : 50;
    const bx = alignRight ? lx - pw : lx;
    const by = safeLy - ph / 2;

    if (light) {
      ctx.shadowColor = "rgba(15, 23, 42, 0.12)"; ctx.shadowBlur = 22; ctx.shadowOffsetY = 8;
      ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
      V.roundRect(ctx, bx, by, pw, ph, 10); ctx.fill();
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
      ctx.strokeStyle = "rgba(15, 23, 42, 0.10)"; ctx.lineWidth = 1; ctx.stroke();
    } else {
      ctx.fillStyle = "rgba(6, 10, 18, 0.82)";
      V.roundRect(ctx, bx, by, pw, ph, 8); ctx.fill();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.16)"; ctx.lineWidth = 1; ctx.stroke();
    }

    ctx.strokeStyle = accent; ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(bx, by + 14); ctx.lineTo(bx, by); ctx.lineTo(bx + 14, by);
    ctx.moveTo(bx + pw - 14, by + ph); ctx.lineTo(bx + pw, by + ph); ctx.lineTo(bx + pw, by + ph - 14);
    ctx.stroke();

    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillStyle = light ? "#141820" : "#F8FAFC"; ctx.font = `800 27px ${V.FONT_SANS}`;
    ctx.fillText(title, bx + 20, by + (val ? 11 : 12));
    if (val) {
      ctx.fillStyle = accent; ctx.font = `700 22px ${V.FONT_SANS}`;
      ctx.fillText(val, bx + 20, by + 46);
    }
    ctx.restore();
  }

  function drawBrandChrome(ctx, W, H, opts = {}) {
    const a = opts.alpha ?? 1;
    if (a <= 0.01) return;
    const light = !!opts.light;
    ctx.save();
    ctx.globalAlpha = a;
    const rx = W - 110, ry = 54;
    V.drawHalfCatBadge(ctx, rx - 150, ry + 14, 0.40, 0);
    ctx.fillStyle = light ? "#161A22" : "rgba(248, 250, 252, 0.90)";
    ctx.font = `800 26px ${V.FONT_SANS}`;
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText("半只肥猫", rx, ry + 14);
    if (opts.topic) {
      ctx.fillStyle = light ? "rgba(22, 26, 34, 0.72)" : "rgba(203, 213, 225, 0.72)";
      ctx.font = `700 24px ${V.FONT_SANS}`;
      ctx.textAlign = "left";
      ctx.fillText(opts.topic, 110, ry + 14);
    }
    ctx.restore();
  }

  // Refined 1px Architectural Telemetry Card with optional real-time sparkline waveform or progress bar
  function drawTelemetryCard(ctx, x, y, w, h, label, valueStr, unit, accent, p, opts = {}) {
    const a = clamp(p, 0, 1);
    if (a <= 0.01) return;
    const ep = easeOut(a);
    const light = !!opts.light;
    ctx.save();
    ctx.globalAlpha = ep;
    ctx.translate(x, y + (1 - ep) * 20);

    if (light) {
      ctx.shadowColor = "rgba(15, 23, 42, 0.10)"; ctx.shadowBlur = 22; ctx.shadowOffsetY = 8;
      ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
      V.roundRect(ctx, 0, 0, w, h, 10); ctx.fill();
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
      ctx.strokeStyle = "rgba(15, 23, 42, 0.10)"; ctx.lineWidth = 1; ctx.stroke();
    } else {
      ctx.fillStyle = "rgba(6, 10, 18, 0.82)";
      V.roundRect(ctx, 0, 0, w, h, 10); ctx.fill();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.14)"; ctx.lineWidth = 1; ctx.stroke();
    }

    ctx.strokeStyle = accent; ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(0, 20); ctx.lineTo(0, 0); ctx.lineTo(22, 0);
    ctx.moveTo(w - 22, h); ctx.lineTo(w, h); ctx.lineTo(w, h - 20);
    ctx.stroke();

    ctx.fillStyle = light ? "rgba(30, 41, 59, 0.78)" : "rgba(203, 213, 225, 0.80)";
    ctx.font = `700 23px ${V.FONT_SANS}`;
    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText(label, 24, 18);

    ctx.fillStyle = accent;
    ctx.font = `900 66px ${V.FONT_SANS}`;
    ctx.fillText(valueStr, 24, 54);
    if (unit) {
      const vw = ctx.measureText(valueStr).width;
      ctx.fillStyle = light ? "#1E293B" : "#E2E8F0";
      ctx.font = `800 28px ${V.FONT_SANS}`;
      ctx.fillText(unit, 34 + vw, 84);
    }

    if (opts.curve !== undefined) {
      const cx0 = 24, cy0 = h - 20, cw = w - 48, ch = 34;
      ctx.strokeStyle = light ? "rgba(15,23,42,0.12)" : "rgba(255,255,255,0.12)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(cx0, cy0); ctx.lineTo(cx0 + cw, cy0); ctx.stroke();
      ctx.strokeStyle = accent; ctx.lineWidth = 2.4;
      ctx.beginPath();
      const steps = 28;
      for (let i = 0; i <= steps; i++) {
        const u = (i / steps) * clamp(opts.curve, 0, 1);
        const px = cx0 + u * cw;
        const py = cy0 - Math.pow(u, 1.85) * ch;
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    } else if (opts.bar !== undefined) {
      const bw = w - 48;
      ctx.fillStyle = light ? "rgba(15,23,42,0.10)" : "rgba(255,255,255,0.10)";
      V.roundRect(ctx, 24, h - 22, bw, 6, 3); ctx.fill();
      ctx.fillStyle = accent;
      V.roundRect(ctx, 24, h - 22, bw * clamp(opts.bar, 0, 1), 6, 3); ctx.fill();
    }
    ctx.restore();
  }

  // Ultra-clean 2-line architectural badge (anti-PPT, lets the 3D scene dominate!)
  function drawMinimalTag(ctx, x, y, title, sub, accent, p, opts = {}) {
    const a = clamp(p, 0, 1);
    if (a <= 0.01) return;
    const ep = easeOut(a);
    const light = !!opts.light;
    const w = opts.w || 430, h = sub ? 104 : 66;
    ctx.save();
    ctx.globalAlpha = ep;
    ctx.translate(x, y + (1 - ep) * 18);
    if (light) {
      ctx.shadowColor = "rgba(15, 23, 42, 0.10)"; ctx.shadowBlur = 20; ctx.shadowOffsetY = 6;
      ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
      V.roundRect(ctx, 0, 0, w, h, 10); ctx.fill();
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
      ctx.strokeStyle = "rgba(15, 23, 42, 0.10)"; ctx.lineWidth = 1; ctx.stroke();
    } else {
      ctx.fillStyle = "rgba(6, 10, 18, 0.82)";
      V.roundRect(ctx, 0, 0, w, h, 10); ctx.fill();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.14)"; ctx.lineWidth = 1; ctx.stroke();
    }
    ctx.fillStyle = accent; ctx.fillRect(0, 14, 5, h - 28);
    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillStyle = light ? "#141820" : "#F8FAFC"; ctx.font = `900 32px ${V.FONT_SANS}`;
    ctx.fillText(title, 24, sub ? 18 : 17);
    if (sub) {
      ctx.fillStyle = accent; ctx.font = `700 22px ${V.FONT_SANS}`;
      ctx.fillText(sub, 24, 62);
    }
    ctx.restore();
  }

  function lerpVec3(a, b, t) {
    const u = easeInOut(clamp(t, 0, 1));
    return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
  }

  window.VFX3D = {
    createStage,
    applyBoxUV,
    makeBeveledBox,
    makeBeveledFrame,
    makeLatheNozzle,
    makeOpticalGlassMat,
    makeScaleRingTex,
    drawCinemaPostFX,
    drawCallout3D,
    drawBrandChrome,
    drawTelemetryCard,
    drawMinimalTag,
    lerpVec3,
    buildProceduralTextures,
  };
})();
