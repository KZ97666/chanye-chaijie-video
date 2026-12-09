// _video-core/engines/core3d.js (v2.0 Cinema PBR Edition)
// Deterministic Three.js (WebGL PBR) + CNC Beveled Geometry + Seamless Infinity Studio +
// Optical Bloom/Vignette + 1px Architectural Engineering HUD for 半只肥猫 16:9 3D videos.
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

  // CNC-beveled rounded box (lies flat in XZ plane, thickness along Y, centered at origin)
  function makeBeveledBox(w, h, d, r = 0.08, bevel = 0.028) {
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
    geo.computeVertexNormals();
    return geo;
  }

  // CNC-beveled hollow frame (window cutout shroud with gleaming chamfered inner & outer edges)
  function makeBeveledFrame(ow, od, iw, id, h, r = 0.12, bevel = 0.032) {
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
    geo.computeVertexNormals();
    return geo;
  }

  // Precision lathe-turned hydraulic quick-disconnect manifold fitting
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

  function buildProceduralTextures() {
    const pcbTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#081C19"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(32, 130, 112, 0.28)"; c.lineWidth = 1.5;
      for (let i = 0; i < 64; i++) {
        const y = i * 8 + 4;
        c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke();
      }
      c.strokeStyle = "rgba(218, 174, 88, 0.46)"; c.lineWidth = 2;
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
      g.addColorStop(0, "#0C1628"); g.addColorStop(0.45, "#1A3254");
      g.addColorStop(0.75, "#162A48"); g.addColorStop(1, "#0B1524");
      c.fillStyle = g; c.fillRect(0, 0, w, h);
      // Multi-core compute tile micro-lithography grid
      c.strokeStyle = "rgba(110, 210, 255, 0.22)"; c.lineWidth = 1;
      for (let x = 0; x <= w; x += 16) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
      for (let y = 0; y <= h; y += 16) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
      const rng = V.mulberry32(202);
      for (let gx = 0; gx < 16; gx++) {
        for (let gy = 0; gy < 16; gy++) {
          const v = rng();
          if (v > 0.35) {
            c.fillStyle = v > 0.82 ? "rgba(56, 189, 248, 0.32)" : (v > 0.62 ? "rgba(148, 163, 184, 0.18)" : "rgba(255, 255, 255, 0.06)");
            c.fillRect(gx * 32 + 3, gy * 32 + 3, 26, 26);
          }
        }
      }
      // Core die silkscreen micro-frame
      c.strokeStyle = "rgba(230, 184, 92, 0.45)"; c.lineWidth = 3;
      c.strokeRect(18, 18, w - 36, h - 36);
    });

    const brushedTex = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = "#B8C4D2"; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(303);
      for (let y = 0; y < h; y++) {
        const a = 0.02 + rng() * 0.07;
        c.fillStyle = rng() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(12,18,28,${a})`;
        c.fillRect(0, y, w, 1);
      }
    });

    const brushedBump = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = "#808080"; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(303);
      for (let y = 0; y < h; y++) {
        const v = Math.floor(110 + rng() * 36);
        c.fillStyle = `rgb(${v},${v},${v})`;
        c.fillRect(0, y, w, 1);
      }
    }, { linear: true });

    // Seamless radial infinity studio floor (ZERO harsh horizon cut!)
    const floorTex = makeCanvasTex(1024, 1024, (c, w, h) => {
      c.clearRect(0, 0, w, h);
      const rg = c.createRadialGradient(w / 2, h / 2, 20, w / 2, h / 2, w * 0.48);
      rg.addColorStop(0.0, "rgba(22, 36, 56, 0.92)");
      rg.addColorStop(0.38, "rgba(11, 18, 30, 0.65)");
      rg.addColorStop(0.75, "rgba(6, 10, 18, 0.18)");
      rg.addColorStop(1.0, "rgba(5, 8, 15, 0.0)");
      c.fillStyle = rg; c.fillRect(0, 0, w, h);

      // Subtle architectural micro-grid clipped smoothly inside radial fade
      c.save();
      c.globalCompositeOperation = "source-atop";
      c.strokeStyle = "rgba(96, 165, 250, 0.14)"; c.lineWidth = 1;
      for (let i = 0; i <= w; i += 32) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(w, i); c.stroke();
      }
      // Fine concentric studio turntable calibration rings
      c.strokeStyle = "rgba(56, 189, 248, 0.20)"; c.lineWidth = 1.5;
      [190, 290, 390].forEach(rad => {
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

    return { pcbTex, pcbBump, siliconTex, brushedTex, brushedBump, floorTex, floorLightTex };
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
      { pos: [0, 9, 2], rot: [Math.PI / 2, 0, 0], size: [16, 3.2], col: 0xfff6ea, intensity: 3.1 },
      { pos: [-10, 4.5, 4], rot: [0, Math.PI / 2.3, 0], size: [12, 4.2], col: 0x7dd3fc, intensity: 2.5 },
      { pos: [10, 3.5, -3], rot: [0, -Math.PI / 2.2, 0], size: [12, 3.6], col: 0xf59e0b, intensity: 1.9 },
      { pos: [0, 2.5, -11], rot: [0, 0, 0], size: [14, 2.8], col: 0xe0f2fe, intensity: 1.8 },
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
    const rt = pmrem.fromScene(envScene, 0.035);
    pmrem.dispose();
    return rt.texture;
  }

  function createMaterials(tex) {
    return {
      titanium: new THREE.MeshStandardMaterial({
        color: 0xb8c5d6, map: tex.brushedTex, bumpMap: tex.brushedBump, bumpScale: 0.012,
        metalness: 0.90, roughness: 0.28, envMapIntensity: 1.15
      }),
      chrome: new THREE.MeshStandardMaterial({
        color: 0xe2e8f0, metalness: 0.96, roughness: 0.16, envMapIntensity: 1.25
      }),
      slateMetal: new THREE.MeshStandardMaterial({
        color: 0x1e293b, map: tex.brushedTex, bumpMap: tex.brushedBump, bumpScale: 0.01,
        metalness: 0.80, roughness: 0.36, envMapIntensity: 0.95
      }),
      darkChassis: new THREE.MeshStandardMaterial({
        color: 0x0f172a, metalness: 0.62, roughness: 0.44, envMapIntensity: 0.75
      }),
      copper: new THREE.MeshStandardMaterial({
        color: 0xc97442, bumpMap: tex.brushedBump, bumpScale: 0.008,
        metalness: 0.92, roughness: 0.26, envMapIntensity: 1.15
      }),
      copperBright: new THREE.MeshStandardMaterial({
        color: 0xe68d56, metalness: 0.94, roughness: 0.20, envMapIntensity: 1.25
      }),
      gold: new THREE.MeshStandardMaterial({
        color: 0xe6b85c, metalness: 0.96, roughness: 0.20, envMapIntensity: 1.15
      }),
      pcb: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.pcbTex, bumpMap: tex.pcbBump, bumpScale: 0.015,
        metalness: 0.28, roughness: 0.46, envMapIntensity: 0.65
      }),
      silicon: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.siliconTex, bumpMap: tex.siliconTex, bumpScale: 0.008,
        metalness: 0.74, roughness: 0.16, envMapIntensity: 1.25,
        emissive: new THREE.Color(0x000000), emissiveIntensity: 0.0
      }),
      hbmDie: new THREE.MeshStandardMaterial({
        color: 0x1b2940, map: tex.siliconTex, metalness: 0.78, roughness: 0.20, envMapIntensity: 1.05
      }),
      glass: new THREE.MeshPhysicalMaterial({
        color: 0xcceeff, metalness: 0.05, roughness: 0.08,
        transparent: true, opacity: 0.22, envMapIntensity: 1.35
      }),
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
        color: 0x38bdf8, emissive: new THREE.Color(0x0ea5e9), emissiveIntensity: 1.45, metalness: 0.2, roughness: 0.22
      }),
      emissiveAmber: new THREE.MeshStandardMaterial({
        color: 0xfbbf24, emissive: new THREE.Color(0xf59e0b), emissiveIntensity: 1.45, metalness: 0.2, roughness: 0.22
      }),
      emissiveRed: new THREE.MeshStandardMaterial({
        color: 0xf43f5e, emissive: new THREE.Color(0xe11d48), emissiveIntensity: 1.55, metalness: 0.2, roughness: 0.22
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
    renderer.toneMappingExposure = opts.exposure ?? (isLight ? 0.90 : 1.15);
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const bgHex = opts.bg ?? (isLight ? 0xeaf0f6 : 0x05080f);
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(bgHex);
    scene.fog = new THREE.FogExp2(bgHex, opts.fogDensity ?? (isLight ? 0.0045 : 0.036));

    const envMap = createStudioEnv(renderer, isLight);
    scene.environment = envMap;

    const camera = new THREE.PerspectiveCamera(opts.fov ?? 34, W / H, 0.1, 120);
    camera.position.set(6, 4.5, 8);
    camera.lookAt(0, 0, 0);

    // Three-point cinema studio lighting (sculptural C4D daylight shadows vs dark moody studio)
    const keyLight = new THREE.DirectionalLight(isLight ? 0xfff8ee : 0xfff3e0, isLight ? 1.48 : 2.3);
    keyLight.position.set(9.5, 13.5, 8.0);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 1; keyLight.shadow.camera.far = 38;
    const sc = isLight ? 11.5 : 8.0;
    keyLight.shadow.camera.left = -sc; keyLight.shadow.camera.right = sc;
    keyLight.shadow.camera.top = sc; keyLight.shadow.camera.bottom = -sc;
    keyLight.shadow.bias = -0.0005;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(isLight ? 0x93c5fd : 0x38bdf8, isLight ? 0.48 : 1.55);
    rimLight.position.set(-9.5, 6.5, -6.5);
    scene.add(rimLight);

    const accentLight = new THREE.PointLight(isLight ? 0xfed7aa : 0xf59e0b, isLight ? 0.32 : 1.45, 24, 1.5);
    accentLight.position.set(4.5, 3.8, -5.0);
    scene.add(accentLight);

    const hemi = new THREE.HemisphereLight(isLight ? 0xf8fafc : 0x93c5fd, isLight ? 0x94a3b8 : 0x060a12, isLight ? 0.46 : 0.42);
    scene.add(hemi);

    const tex = buildProceduralTextures();
    const mat = createMaterials(tex);

    // Seamless radial alpha-faded infinity studio turntable (NO horizon line!)
    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(isLight ? 34 : 24, isLight ? 34 : 24),
      new THREE.MeshStandardMaterial({
        map: isLight ? tex.floorLightTex : tex.floorTex, transparent: true, depthWrite: false,
        metalness: isLight ? 0.08 : 0.55, roughness: isLight ? 0.72 : 0.48, envMapIntensity: isLight ? 0.35 : 0.5
      })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = opts.floorY ?? (isLight ? -0.02 : -1.38);
    floor.receiveShadow = true;
    scene.add(floor);

    const hudCtx = hudCanvas.getContext("2d");

    return {
      W, H, isLight, renderer, scene, camera, hudCtx,
      lights: { keyLight, rimLight, accentLight, hemi },
      tex, mat, floor,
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
        renderer.render(scene, camera);
      }
    };
  }

  // Cinema optical post-polish: soft radial bloom glow + filmic lens vignette
  function drawCinemaPostFX(ctx, W, H, opts = {}) {
    ctx.save();
    // Optional additive optical bloom anchored at a 3D projected hotspot
    if (opts.bloomPt && opts.bloomAlpha > 0.01) {
      ctx.globalCompositeOperation = "lighter";
      const r = opts.bloomRadius || 420;
      const g = ctx.createRadialGradient(opts.bloomPt.x, opts.bloomPt.y, 10, opts.bloomPt.x, opts.bloomPt.y, r);
      const col = opts.bloomColor || "56, 189, 248";
      g.addColorStop(0, `rgba(${col}, ${(0.28 * opts.bloomAlpha).toFixed(3)})`);
      g.addColorStop(0.45, `rgba(${col}, ${(0.10 * opts.bloomAlpha).toFixed(3)})`);
      g.addColorStop(1, `rgba(${col}, 0)`);
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, W, H);
    }
    ctx.globalCompositeOperation = "source-over";
    // Subtle cinema lens vignette
    const vg = ctx.createRadialGradient(W * 0.5, H * 0.46, W * 0.28, W * 0.5, H * 0.5, W * 0.68);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(3,6,11,0.52)");
    ctx.fillStyle = vg;
    ctx.fillRect(0, 0, W, H);
    ctx.restore();
  }

  // Refined 1px Architectural Engineering Callout (supports both dark & bright daylight studio!)
  function drawCallout3D(ctx, ax, ay, lx, ly, title, val, accent, alpha, opts = {}) {
    const a = clamp(alpha, 0, 1);
    if (a <= 0.01) return;
    const light = !!opts.light;
    const safeAy = Math.min(ay, 825);
    const safeLy = Math.min(ly, 800);
    ctx.save();
    ctx.globalAlpha = a;
    const alignRight = lx < ax;
    const bendX = alignRight ? lx + 30 : lx - 30;

    ctx.fillStyle = accent;
    ctx.beginPath(); ctx.arc(ax, safeAy, 4.5, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(ax, safeAy, 11, 0, Math.PI * 2); ctx.stroke();

    ctx.strokeStyle = accent; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(ax, safeAy); ctx.lineTo(bendX, safeLy); ctx.lineTo(lx, safeLy); ctx.stroke();

    ctx.font = `800 28px ${V.FONT_SANS}`;
    const tw = Math.max(ctx.measureText(title).width, val ? ctx.measureText(val).width * 0.84 : 0);
    const pw = Math.max(228, tw + 46), ph = val ? 82 : 50;
    const bx = alignRight ? lx - pw : lx;
    const by = safeLy - ph / 2;

    if (light) {
      ctx.shadowColor = "rgba(15, 23, 42, 0.12)"; ctx.shadowBlur = 22; ctx.shadowOffsetY = 8;
      ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
      V.roundRect(ctx, bx, by, pw, ph, 10); ctx.fill();
      ctx.shadowBlur = 0; ctx.shadowOffsetX = 0; ctx.shadowOffsetY = 0; ctx.shadowColor = "transparent";
      ctx.strokeStyle = "rgba(15, 23, 42, 0.10)"; ctx.lineWidth = 1; ctx.stroke();
    } else {
      ctx.fillStyle = "rgba(6, 10, 18, 0.78)";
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
      ctx.fillStyle = light ? "rgba(22, 26, 34, 0.72)" : "rgba(203, 213, 225, 0.70)";
      ctx.font = `700 24px ${V.FONT_SANS}`;
      ctx.textAlign = "left";
      ctx.fillText(opts.topic, 110, ry + 14);
    }
    ctx.restore();
  }

  // Refined 1px Architectural Telemetry Card with optional real-time sparkline waveform
  function drawTelemetryCard(ctx, x, y, w, h, label, valueStr, unit, accent, p, opts = {}) {
    const a = clamp(p, 0, 1);
    if (a <= 0.01) return;
    const ep = easeOut(a);
    ctx.save();
    ctx.globalAlpha = ep;
    ctx.translate(x, y + (1 - ep) * 22);

    ctx.fillStyle = "rgba(6, 10, 18, 0.80)";
    V.roundRect(ctx, 0, 0, w, h, 10); ctx.fill();
    ctx.strokeStyle = "rgba(255, 255, 255, 0.14)"; ctx.lineWidth = 1; ctx.stroke();

    // Precision L-reticles
    ctx.strokeStyle = accent; ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(0, 20); ctx.lineTo(0, 0); ctx.lineTo(22, 0);
    ctx.moveTo(w - 22, h); ctx.lineTo(w, h); ctx.lineTo(w, h - 20);
    ctx.stroke();

    ctx.fillStyle = "rgba(203, 213, 225, 0.78)";
    ctx.font = `700 24px ${V.FONT_SANS}`;
    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText(label, 26, 20);

    ctx.fillStyle = accent;
    ctx.font = `900 70px ${V.FONT_SANS}`;
    ctx.fillText(valueStr, 26, 56);
    if (unit) {
      const vw = ctx.measureText(valueStr).width;
      ctx.fillStyle = "#E2E8F0";
      ctx.font = `800 30px ${V.FONT_SANS}`;
      ctx.fillText(unit, 36 + vw, 88);
    }

    if (opts.curve !== undefined) {
      // Live exponential thermal surge curve
      const cx0 = 26, cy0 = h - 22, cw = w - 52, ch = 36;
      ctx.strokeStyle = "rgba(255,255,255,0.12)"; ctx.lineWidth = 1;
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
      const bw = w - 52;
      ctx.fillStyle = "rgba(255,255,255,0.10)";
      V.roundRect(ctx, 26, h - 24, bw, 6, 3); ctx.fill();
      ctx.fillStyle = accent;
      V.roundRect(ctx, 26, h - 24, bw * clamp(opts.bar, 0, 1), 6, 3); ctx.fill();
    }
    ctx.restore();
  }

  function lerpVec3(a, b, t) {
    const u = easeInOut(clamp(t, 0, 1));
    return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
  }

  window.VFX3D = {
    createStage,
    makeBeveledBox,
    makeBeveledFrame,
    makeLatheNozzle,
    drawCinemaPostFX,
    drawCallout3D,
    drawBrandChrome,
    drawTelemetryCard,
    lerpVec3,
    buildProceduralTextures,
  };
})();
