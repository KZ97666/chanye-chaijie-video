// _video-core/engines/core3d.js
// Deterministic Three.js (WebGL PBR) + 2D Engineering HUD runtime for 半只肥猫 16:9 3D videos.
// Zero Math.random, zero Date.now, zero requestAnimationFrame — 100% driven by HyperFrames hf-seek(t).
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp, invLerp = V.invLerp;
  const easeOut = V.easeOutCubic, easeInOut = V.easeInOutCubic;

  function makeCanvasTex(w, h, drawFn) {
    const cv = document.createElement("canvas");
    cv.width = w; cv.height = h;
    drawFn(cv.getContext("2d"), w, h);
    const tex = new THREE.CanvasTexture(cv);
    tex.encoding = THREE.sRGBEncoding;
    tex.anisotropy = 8;
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
    tex.needsUpdate = true;
    return tex;
  }

  function buildProceduralTextures() {
    const pcbTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#0B2923"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(44, 152, 124, 0.34)"; c.lineWidth = 2;
      for (let i = 0; i < 32; i++) {
        const y = i * 16 + 8;
        c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke();
      }
      c.strokeStyle = "rgba(230, 184, 92, 0.52)"; c.lineWidth = 2.5;
      const rng = V.mulberry32(101);
      for (let i = 0; i < 44; i++) {
        const x0 = Math.floor(rng() * 16) * 32 + 16;
        const y0 = Math.floor(rng() * 16) * 32 + 16;
        const len = (2 + Math.floor(rng() * 5)) * 32;
        const dir = rng() > 0.5 ? 1 : -1;
        c.beginPath(); c.moveTo(x0, y0); c.lineTo(x0 + len * dir, y0);
        c.lineTo(x0 + (len + 16) * dir, y0 + 16); c.stroke();
        c.fillStyle = "#E6B85C"; c.beginPath(); c.arc(x0, y0, 3.2, 0, Math.PI * 2); c.fill();
      }
    });

    const siliconTex = makeCanvasTex(512, 512, (c, w, h) => {
      const g = c.createLinearGradient(0, 0, w, h);
      g.addColorStop(0, "#101D30"); g.addColorStop(0.5, "#1E3554"); g.addColorStop(1, "#0E1A2B");
      c.fillStyle = g; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(110, 198, 255, 0.24)"; c.lineWidth = 1.5;
      for (let x = 0; x <= w; x += 32) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); }
      for (let y = 0; y <= h; y += 32) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
      const rng = V.mulberry32(202);
      for (let gx = 0; gx < 16; gx++) {
        for (let gy = 0; gy < 16; gy++) {
          const v = rng();
          if (v > 0.45) {
            c.fillStyle = v > 0.8 ? "rgba(96, 195, 255, 0.26)" : "rgba(255, 255, 255, 0.08)";
            c.fillRect(gx * 32 + 4, gy * 32 + 4, 24, 24);
          }
        }
      }
    });

    const brushedTex = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = "#B8C2CE"; c.fillRect(0, 0, w, h);
      const rng = V.mulberry32(303);
      for (let y = 0; y < h; y++) {
        const a = 0.03 + rng() * 0.09;
        c.fillStyle = rng() > 0.5 ? `rgba(255,255,255,${a})` : `rgba(20,30,45,${a})`;
        c.fillRect(0, y, w, 1);
      }
    });

    const floorGridTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = "#080D16"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(96, 165, 250, 0.12)"; c.lineWidth = 1;
      for (let i = 0; i <= 512; i += 64) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, 512); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(512, i); c.stroke();
      }
      c.strokeStyle = "rgba(96, 165, 250, 0.28)"; c.lineWidth = 2;
      c.strokeRect(0, 0, 512, 512);
    });
    floorGridTex.repeat.set(14, 14);

    return { pcbTex, siliconTex, brushedTex, floorGridTex };
  }

  function createStudioEnv(renderer) {
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const envScene = new THREE.Scene();
    envScene.background = new THREE.Color(0x0a101a);

    const strips = [
      { pos: [0, 8, 2], rot: [Math.PI / 2, 0, 0], size: [14, 5], col: 0xfff3e0, intensity: 2.2 },
      { pos: [-9, 4, 5], rot: [0, Math.PI / 2.4, 0], size: [10, 6], col: 0x7dd3fc, intensity: 1.9 },
      { pos: [9, 3, -4], rot: [0, -Math.PI / 2.2, 0], size: [10, 5], col: 0xf59e0b, intensity: 1.5 },
      { pos: [0, 2, -10], rot: [0, 0, 0], size: [12, 4], col: 0x93c5fd, intensity: 1.3 },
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
    const rt = pmrem.fromScene(envScene, 0.04);
    pmrem.dispose();
    return rt.texture;
  }

  function createMaterials(tex) {
    return {
      titanium: new THREE.MeshStandardMaterial({
        color: 0xcbd5e1, map: tex.brushedTex, metalness: 0.86, roughness: 0.34, envMapIntensity: 0.85
      }),
      slateMetal: new THREE.MeshStandardMaterial({
        color: 0x263142, map: tex.brushedTex, metalness: 0.76, roughness: 0.42, envMapIntensity: 0.75
      }),
      darkChassis: new THREE.MeshStandardMaterial({
        color: 0x131b27, metalness: 0.55, roughness: 0.48, envMapIntensity: 0.65
      }),
      copper: new THREE.MeshStandardMaterial({
        color: 0xd9834f, metalness: 0.90, roughness: 0.30, envMapIntensity: 0.95
      }),
      copperBright: new THREE.MeshStandardMaterial({
        color: 0xf09d67, metalness: 0.92, roughness: 0.24, envMapIntensity: 1.05
      }),
      gold: new THREE.MeshStandardMaterial({
        color: 0xe6b85c, metalness: 0.94, roughness: 0.24, envMapIntensity: 1.0
      }),
      pcb: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.pcbTex, metalness: 0.22, roughness: 0.52, envMapIntensity: 0.55
      }),
      silicon: new THREE.MeshStandardMaterial({
        color: 0xffffff, map: tex.siliconTex, metalness: 0.68, roughness: 0.22, envMapIntensity: 1.05,
        emissive: new THREE.Color(0x000000), emissiveIntensity: 0.0
      }),
      hbmDie: new THREE.MeshStandardMaterial({
        color: 0x1e2c42, map: tex.siliconTex, metalness: 0.72, roughness: 0.26, envMapIntensity: 0.9
      }),
      glass: new THREE.MeshPhysicalMaterial({
        color: 0xbfe9ff, metalness: 0.05, roughness: 0.12, transmission: 0.0,
        transparent: true, opacity: 0.28, envMapIntensity: 1.1
      }),
      cleanWhite: new THREE.MeshStandardMaterial({
        color: 0xeaf0f6, metalness: 0.12, roughness: 0.44, envMapIntensity: 0.6
      }),
      emissiveCyan: new THREE.MeshStandardMaterial({
        color: 0x38bdf8, emissive: new THREE.Color(0x0ea5e9), emissiveIntensity: 1.6, metalness: 0.2, roughness: 0.25
      }),
      emissiveAmber: new THREE.MeshStandardMaterial({
        color: 0xfbbf24, emissive: new THREE.Color(0xf59e0b), emissiveIntensity: 1.5, metalness: 0.2, roughness: 0.25
      }),
      emissiveRed: new THREE.MeshStandardMaterial({
        color: 0xf43f5e, emissive: new THREE.Color(0xe11d48), emissiveIntensity: 1.8, metalness: 0.2, roughness: 0.25
      }),
    };
  }

  function createStage(glCanvas, hudCanvas, opts = {}) {
    const W = glCanvas.width, H = glCanvas.height;
    const renderer = new THREE.WebGLRenderer({
      canvas: glCanvas, antialias: true, alpha: false, preserveDrawingBuffer: true
    });
    renderer.setSize(W, H, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = opts.exposure ?? 1.12;
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(opts.bg ?? 0x070b12);
    scene.fog = new THREE.FogExp2(opts.bg ?? 0x070b12, opts.fogDensity ?? 0.028);

    const envMap = createStudioEnv(renderer);
    scene.environment = envMap;

    const camera = new THREE.PerspectiveCamera(opts.fov ?? 36, W / H, 0.1, 120);
    camera.position.set(6, 4.5, 8);
    camera.lookAt(0, 0, 0);

    // Three-point cinema lighting (warm key + cool cyan rim + top fill)
    const keyLight = new THREE.DirectionalLight(0xfff1dc, 2.1);
    keyLight.position.set(7.5, 11.0, 6.5);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 1;
    keyLight.shadow.camera.far = 35;
    const sc = 8.5;
    keyLight.shadow.camera.left = -sc; keyLight.shadow.camera.right = sc;
    keyLight.shadow.camera.top = sc; keyLight.shadow.camera.bottom = -sc;
    keyLight.shadow.bias = -0.0006;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x38bdf8, 1.35);
    rimLight.position.set(-8.5, 5.2, -6.0);
    scene.add(rimLight);

    const accentLight = new THREE.PointLight(0xf59e0b, 1.4, 22, 1.6);
    accentLight.position.set(4.0, 2.6, -5.0);
    scene.add(accentLight);

    const hemi = new THREE.HemisphereLight(0x93c5fd, 0x0f172a, 0.55);
    scene.add(hemi);

    const tex = buildProceduralTextures();
    const mat = createMaterials(tex);

    // Subtle studio floor with reflection grid
    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(56, 56),
      new THREE.MeshStandardMaterial({
        map: tex.floorGridTex, metalness: 0.45, roughness: 0.62, envMapIntensity: 0.4
      })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.position.y = opts.floorY ?? -1.35;
    floor.receiveShadow = true;
    scene.add(floor);

    const hudCtx = hudCanvas.getContext("2d");

    return {
      W, H, renderer, scene, camera, hudCtx,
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
      },
      render(t) {
        renderer.render(scene, camera);
      }
    };
  }

  // Crisp 2D Engineering HUD primitives layered on top of WebGL
  function drawCallout3D(ctx, ax, ay, lx, ly, title, val, accent, alpha) {
    const a = clamp(alpha, 0, 1);
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    const alignRight = lx < ax;
    const bendX = alignRight ? lx + 34 : lx - 34;

    // Anchor glow ring on 3D object
    ctx.fillStyle = accent;
    ctx.beginPath(); ctx.arc(ax, ay, 6, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.arc(ax, ay, 13, 0, Math.PI * 2); ctx.stroke();

    // Precision engineering leader line
    ctx.strokeStyle = accent; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bendX, ly); ctx.lineTo(lx, ly); ctx.stroke();

    // Dark glass tag pill
    ctx.font = `900 30px ${V.FONT_SANS}`;
    const tw = Math.max(ctx.measureText(title).width, val ? ctx.measureText(val).width * 0.85 : 0);
    const pw = Math.max(220, tw + 48), ph = val ? 88 : 54;
    const bx = alignRight ? lx - pw : lx;
    const by = ly - ph / 2;

    ctx.fillStyle = "rgba(8, 13, 22, 0.86)";
    V.roundRect(ctx, bx, by, pw, ph, 12); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 2; ctx.stroke();

    // Left accent bar
    ctx.fillStyle = accent;
    ctx.fillRect(bx, by + 10, 6, ph - 20);

    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillStyle = "#F8FAFC"; ctx.font = `800 29px ${V.FONT_SANS}`;
    ctx.fillText(title, bx + 22, by + (val ? 12 : 13));
    if (val) {
      ctx.fillStyle = accent; ctx.font = `800 24px ${V.FONT_SANS}`;
      ctx.fillText(val, bx + 22, by + 48);
    }
    ctx.restore();
  }

  function drawBrandChrome(ctx, W, H, opts = {}) {
    const a = opts.alpha ?? 1;
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    // Top-right clean brand badge: 半只肥猫 ONLY (100% unbound from 逻辑黑箱)
    const rx = W - 110, ry = 54;
    V.drawHalfCatBadge(ctx, rx - 154, ry + 14, 0.42, 0);
    ctx.fillStyle = "#F8FAFC"; ctx.font = `800 28px ${V.FONT_SANS}`;
    ctx.textAlign = "right"; ctx.textBaseline = "middle";
    ctx.fillText("半只肥猫", rx, ry + 14);
    if (opts.topic) {
      ctx.fillStyle = "rgba(248, 250, 252, 0.72)";
      ctx.textAlign = "left";
      ctx.fillText(opts.topic, 110, ry + 14);
    }
    ctx.restore();
  }

  function drawTelemetryCard(ctx, x, y, w, h, label, valueStr, unit, accent, p, opts = {}) {
    const a = clamp(p, 0, 1);
    if (a <= 0.01) return;
    const ep = easeOut(a);
    ctx.save();
    ctx.globalAlpha = ep;
    ctx.translate(x, y + (1 - ep) * 26);
    ctx.fillStyle = "rgba(9, 15, 26, 0.88)";
    V.roundRect(ctx, 0, 0, w, h, 18); ctx.fill();
    ctx.strokeStyle = accent; ctx.lineWidth = 2.5; ctx.stroke();

    ctx.fillStyle = accent;
    ctx.fillRect(0, 18, 7, h - 36);

    ctx.fillStyle = "rgba(226, 232, 240, 0.78)";
    ctx.font = `700 26px ${V.FONT_SANS}`;
    ctx.textAlign = "left"; ctx.textBaseline = "top";
    ctx.fillText(label, 28, 22);

    ctx.fillStyle = accent;
    ctx.font = `900 72px ${V.FONT_SANS}`;
    ctx.fillText(valueStr, 28, 60);
    if (unit) {
      const vw = ctx.measureText(valueStr).width;
      ctx.fillStyle = "#F8FAFC";
      ctx.font = `800 32px ${V.FONT_SANS}`;
      ctx.fillText(unit, 38 + vw, 92);
    }
    if (opts.bar !== undefined) {
      const bw = w - 56;
      ctx.fillStyle = "rgba(255,255,255,0.12)";
      V.roundRect(ctx, 28, h - 28, bw, 10, 5); ctx.fill();
      ctx.fillStyle = accent;
      V.roundRect(ctx, 28, h - 28, bw * clamp(opts.bar, 0, 1), 10, 5); ctx.fill();
    }
    ctx.restore();
  }

  function lerpVec3(a, b, t) {
    const u = easeInOut(clamp(t, 0, 1));
    return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
  }

  window.VFX3D = {
    createStage,
    drawCallout3D,
    drawBrandChrome,
    drawTelemetryCard,
    lerpVec3,
    buildProceduralTextures,
  };
})();
