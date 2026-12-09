// _video-core/engines/hardware-3d-pro.js (M1 · 3D 精密硬件爆炸解剖 Pro)
// Real Three.js PBR multi-layer hardware rig: PCB Substrate -> Interposer + GPU Die + 4x HBM ->
// 2mm Copper Micro-Channel Cold Plate (36 real fins + coolant stream) -> Machined Titanium Cover ->
// Coolant Manifolds + 3D Airflow Failure Ribbons + Thermal Emissive Shimmer.
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp;

  function buildHardwareRig(stage) {
    const { scene, mat } = stage;
    const root = new THREE.Group();
    scene.add(root);

    // Layer 0: Dark Carrier Base & PCB Substrate
    const layerBase = new THREE.Group();
    const pcb = new THREE.Mesh(new THREE.BoxGeometry(5.8, 0.24, 4.6), mat.pcb);
    pcb.castShadow = true; pcb.receiveShadow = true;
    layerBase.add(pcb);

    // Gold edge fingers / capacitors around PCB perimeter
    const capGeo = new THREE.BoxGeometry(0.16, 0.14, 0.10);
    for (let i = -9; i <= 9; i++) {
      const c1 = new THREE.Mesh(capGeo, mat.gold);
      c1.position.set(i * 0.28, 0.16, 2.08); layerBase.add(c1);
      const c2 = new THREE.Mesh(capGeo, mat.gold);
      c2.position.set(i * 0.28, 0.16, -2.08); layerBase.add(c2);
    }
    // 4 Corner titanium mounting standoffs
    const boltGeo = new THREE.CylinderGeometry(0.16, 0.18, 0.34, 16);
    [[-2.55, -1.95], [2.55, -1.95], [-2.55, 1.95], [2.55, 1.95]].forEach(([bx, bz]) => {
      const b = new THREE.Mesh(boltGeo, mat.titanium);
      b.position.set(bx, 0.18, bz); b.castShadow = true;
      layerBase.add(b);
    });
    root.add(layerBase);

    // Layer 1: Silicon Interposer + Central Compute Die + 4x HBM3E Memory Stacks
    const layerSilicon = new THREE.Group();
    const interposer = new THREE.Mesh(new THREE.BoxGeometry(4.2, 0.12, 3.2), mat.slateMetal);
    interposer.position.y = 0.20; interposer.castShadow = true; interposer.receiveShadow = true;
    layerSilicon.add(interposer);

    // Central high-power GPU compute die (independent material instance for dynamic thermal glow)
    const gpuMat = mat.silicon.clone();
    const gpuDie = new THREE.Mesh(new THREE.BoxGeometry(1.85, 0.16, 1.75), gpuMat);
    gpuDie.position.set(0, 0.34, 0); gpuDie.castShadow = true; gpuDie.receiveShadow = true;
    layerSilicon.add(gpuDie);

    // Fine gold wire-bond bezel around GPU die
    const bezel = new THREE.Mesh(new THREE.BoxGeometry(1.96, 0.05, 1.86), mat.gold);
    bezel.position.set(0, 0.27, 0); layerSilicon.add(bezel);

    // 4x HBM multi-layer stacks (left & right of compute die)
    const hbmStacks = [];
    [[-1.42, -0.68], [-1.42, 0.68], [1.42, -0.68], [1.42, 0.68]].forEach(([hx, hz]) => {
      const g = new THREE.Group();
      for (let k = 0; k < 4; k++) {
        const slice = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.045, 0.96), k % 2 === 0 ? mat.hbmDie : mat.titanium);
        slice.position.y = 0.28 + k * 0.052;
        slice.castShadow = true;
        g.add(slice);
      }
      g.position.set(hx, 0, hz);
      layerSilicon.add(g);
      hbmStacks.push(g);
    });
    root.add(layerSilicon);

    // Layer 2: 2mm Precision Copper Micro-Channel Cold Plate (HERO LAYER!)
    const layerColdPlate = new THREE.Group();
    const cpBase = new THREE.Mesh(new THREE.BoxGeometry(4.35, 0.10, 3.35), mat.copper);
    cpBase.position.y = 0.56; cpBase.castShadow = true; cpBase.receiveShadow = true;
    layerColdPlate.add(cpBase);

    // Perimeter machined sealing gasket
    const frameThick = 0.18;
    const frameH = 0.34;
    const fFront = new THREE.Mesh(new THREE.BoxGeometry(4.35, frameH, frameThick), mat.copperBright);
    fFront.position.set(0, 0.74, 1.58); layerColdPlate.add(fFront);
    const fBack = fFront.clone(); fBack.position.z = -1.58; layerColdPlate.add(fBack);
    const fLeft = new THREE.Mesh(new THREE.BoxGeometry(frameThick, frameH, 3.35), mat.copperBright);
    fLeft.position.set(-2.08, 0.74, 0); layerColdPlate.add(fLeft);
    const fRight = fLeft.clone(); fRight.position.x = 2.08; layerColdPlate.add(fRight);

    // 32 real machined 3D copper micro-channel fins inside the cold plate!
    const finCount = 32;
    const finGeo = new THREE.BoxGeometry(0.036, 0.28, 2.86);
    const finInst = new THREE.InstancedMesh(finGeo, mat.copperBright, finCount);
    finInst.castShadow = true; finInst.receiveShadow = true;
    const dummy = new THREE.Object3D();
    for (let i = 0; i < finCount; i++) {
      const fx = lerp(-1.84, 1.84, i / (finCount - 1));
      dummy.position.set(fx, 0.74, 0);
      dummy.updateMatrix();
      finInst.setMatrixAt(i, dummy.matrix);
    }
    finInst.instanceMatrix.needsUpdate = true;
    layerColdPlate.add(finInst);

    // Glowing cyan coolant stream filaments racing cleanly inside the 32 copper micro-channels
    const dropCount = 240;
    const dropGeo = new THREE.BoxGeometry(0.030, 0.055, 0.34);
    const dropMat = new THREE.MeshStandardMaterial({
      color: 0x0284c7, emissive: new THREE.Color(0x00b4ff), emissiveIntensity: 1.35,
      metalness: 0.1, roughness: 0.2, transparent: true, opacity: 0.90
    });
    const coolantDrops = new THREE.InstancedMesh(dropGeo, dropMat, dropCount);
    coolantDrops.frustumCulled = false;
    const dropSeeds = [];
    const rng = V.mulberry32(888);
    for (let i = 0; i < dropCount; i++) {
      const lane = i % (finCount - 1);
      dropSeeds.push({
        x: lerp(-1.78, 1.78, lane / (finCount - 2)),
        phase: rng(),
        speed: 0.65 + rng() * 0.45,
        yOff: (rng() - 0.5) * 0.10
      });
    }
    layerColdPlate.add(coolantDrops);
    root.add(layerColdPlate);

    // Layer 3: Translucent Glass Inspection Seal + Titanium Top Shroud + Dual Coolant Manifolds
    const layerTopCover = new THREE.Group();
    const sealGlass = new THREE.Mesh(new THREE.BoxGeometry(3.96, 0.07, 2.98), mat.glass);
    sealGlass.position.y = 0.95;
    layerTopCover.add(sealGlass);

    // Cutaway titanium shroud rim (leaves center window open to see glowing micro-channels)
    const rimT = 0.58;
    const rTop = new THREE.Mesh(new THREE.BoxGeometry(5.2, 0.22, rimT), mat.titanium);
    rTop.position.set(0, 1.08, -1.78); rTop.castShadow = true; layerTopCover.add(rTop);
    const rBot = rTop.clone(); rBot.position.z = 1.78; layerTopCover.add(rBot);
    const rL = new THREE.Mesh(new THREE.BoxGeometry(rimT, 0.22, 4.14), mat.titanium);
    rL.position.set(-2.31, 1.08, 0); rL.castShadow = true; layerTopCover.add(rL);
    const rR = rL.clone(); rR.position.x = 2.31; layerTopCover.add(rR);

    // Dual machined liquid-cooling quick-disconnect nozzles (Inlet Cyan + Outlet Amber)
    const pipeGeo = new THREE.CylinderGeometry(0.22, 0.22, 0.72, 20);
    const inletNozzle = new THREE.Mesh(pipeGeo, mat.titanium);
    inletNozzle.position.set(-1.35, 1.45, -1.78); inletNozzle.castShadow = true; layerTopCover.add(inletNozzle);
    const inletRing = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.045, 12, 24), mat.emissiveCyan);
    inletRing.rotation.x = Math.PI / 2; inletRing.position.set(-1.35, 1.66, -1.78); layerTopCover.add(inletRing);

    const outletNozzle = new THREE.Mesh(pipeGeo, mat.titanium);
    outletNozzle.position.set(1.35, 1.45, 1.78); outletNozzle.castShadow = true; layerTopCover.add(outletNozzle);
    const outletRing = new THREE.Mesh(new THREE.TorusGeometry(0.24, 0.045, 12, 24), mat.emissiveAmber);
    outletRing.rotation.x = Math.PI / 2; outletRing.position.set(1.35, 1.66, 1.78); layerTopCover.add(outletRing);

    // 4 Corner hex locking bolts (animate upward during unbolt)
    const screws = [];
    [[-2.32, -1.78], [2.32, -1.78], [-2.32, 1.78], [2.32, 1.78]].forEach(([sx, sz]) => {
      const s = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.16, 6), mat.gold);
      s.position.set(sx, 1.24, sz);
      layerTopCover.add(s);
      screws.push(s);
    });
    root.add(layerTopCover);

    // Layer 4: Thermal Heat Rising Particles (shown when heat > 0)
    const heatCount = 90;
    const heatGeo = new THREE.SphereGeometry(0.055, 8, 8);
    const heatMat = new THREE.MeshStandardMaterial({
      color: 0xff5a1f, emissive: new THREE.Color(0xff2d20), emissiveIntensity: 2.2,
      transparent: true, opacity: 0.0
    });
    const heatParts = new THREE.InstancedMesh(heatGeo, heatMat, heatCount);
    heatParts.frustumCulled = false;
    const heatSeeds = [];
    for (let i = 0; i < heatCount; i++) {
      heatSeeds.push({
        x: (rng() - 0.5) * 2.4,
        z: (rng() - 0.5) * 2.1,
        phase: rng(),
        speed: 0.45 + rng() * 0.55,
        swirl: (rng() - 0.5) * 1.6
      });
    }
    root.add(heatParts);

    // Layer 5: Traditional Air-Cooling Failure Deflected Ribbons
    const airGroup = new THREE.Group();
    const airMat = new THREE.MeshStandardMaterial({
      color: 0xf43f5e, emissive: new THREE.Color(0xe11d48), emissiveIntensity: 1.4,
      transparent: true, opacity: 0.0, roughness: 0.3
    });
    const airTubes = [];
    for (let i = 0; i < 5; i++) {
      const zOff = lerp(-1.2, 1.2, i / 4);
      const pts = [
        new THREE.Vector3(-4.2, 1.45, zOff),
        new THREE.Vector3(-1.8, 1.38, zOff * 0.9),
        new THREE.Vector3(-0.3, 1.65 + (i % 2) * 0.25, zOff * 1.1),
        new THREE.Vector3(0.6, 2.55, zOff * 1.45),
        new THREE.Vector3(2.2, 3.2, zOff * 1.8),
      ];
      const curve = new THREE.CatmullRomCurve3(pts);
      const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 36, 0.036, 8, false), airMat);
      airGroup.add(mesh);
      airTubes.push(mesh);
    }
    root.add(airGroup);

    // Point light inside GPU die to cast real dynamic red/cyan bounce light onto copper fins!
    const coreLight = new THREE.PointLight(0x38bdf8, 0.8, 9, 1.6);
    coreLight.position.set(0, 0.9, 0);
    root.add(coreLight);

    function update(t, state = {}) {
      const explode = clamp(state.explode ?? 0, 0, 1);
      const heat = clamp(state.heat ?? 0, 0, 1);
      const coolant = clamp(state.coolant ?? 0, 0, 1);
      const airFail = clamp(state.airFail ?? 0, 0, 1);
      const yaw = state.yaw ?? 0;

      root.rotation.y = yaw;

      // Staggered Z/Y-axis precision mechanical explosion
      layerBase.position.y = lerp(0, -0.75, explode);
      layerSilicon.position.y = lerp(0, -0.05, explode);
      layerColdPlate.position.y = lerp(0, 1.05, explode);
      layerTopCover.position.y = lerp(0, 2.45, explode);

      // Corner hex screws lift smoothly only when explode > 0.48 (stay flush on cover!)
      const screwLift = clamp((explode - 0.48) * 2.2, 0, 1);
      screws.forEach((s) => {
        s.position.y = 1.24 + screwLift * 0.42;
        s.rotation.y = screwLift * Math.PI * 3;
      });

      // Dynamic GPU silicon thermal state (cool sapphire -> incandescent crimson -> cooled cyan)
      if (heat > 0.01) {
        gpuMat.emissive.setRGB(1.0 * heat, 0.16 * heat, 0.04 * heat);
        gpuMat.emissiveIntensity = 2.6 * heat;
        coreLight.color.setRGB(1.0, 0.25, 0.12);
        coreLight.intensity = 1.2 + 3.4 * heat;
      } else {
        gpuMat.emissive.setRGB(0.05, 0.42 * coolant, 0.82 * coolant);
        gpuMat.emissiveIntensity = 1.1 * coolant;
        coreLight.color.setRGB(0.18, 0.72, 1.0);
        coreLight.intensity = 0.8 + 2.4 * coolant;
      }

      // Update glowing coolant micro-channel stream
      dropMat.opacity = coolant * 0.95;
      coolantDrops.visible = coolant > 0.02;
      if (coolantDrops.visible) {
        const dObj = new THREE.Object3D();
        for (let i = 0; i < dropCount; i++) {
          const sd = dropSeeds[i];
          const u = (sd.phase + t * sd.speed) % 1;
          const z = lerp(-1.38, 1.38, u);
          dObj.position.set(sd.x, 0.80 + sd.yOff * 0.35, z);
          dObj.scale.set(1.0, 1.0, 0.72 + 0.48 * Math.sin(u * Math.PI));
          dObj.updateMatrix();
          coolantDrops.setMatrixAt(i, dObj.matrix);
        }
        coolantDrops.instanceMatrix.needsUpdate = true;
      }

      // Update thermal rising shimmer particles
      heatMat.opacity = heat * 0.85;
      heatParts.visible = heat > 0.02;
      if (heatParts.visible) {
        const hObj = new THREE.Object3D();
        for (let i = 0; i < heatCount; i++) {
          const sd = heatSeeds[i];
          const u = (sd.phase + t * sd.speed) % 1;
          const y = 0.45 + u * 2.5;
          const x = sd.x + Math.sin(t * 3.0 + sd.phase * 12) * 0.18 * sd.swirl;
          const sc = (1 - u) * (0.6 + 0.7 * heat);
          hObj.position.set(x, y, sd.z);
          hObj.scale.set(sc, sc * 1.4, sc);
          hObj.updateMatrix();
          heatParts.setMatrixAt(i, hObj.matrix);
        }
        heatParts.instanceMatrix.needsUpdate = true;
      }

      // Air-cooling stalled deflection ribbons
      airMat.opacity = airFail * 0.78;
      airGroup.visible = airFail > 0.02;
      if (airGroup.visible) {
        airGroup.position.x = Math.sin(t * 9) * 0.04;
      }
    }

    // World anchor points for crisp 2D HUD callout tracking
    function getAnchors() {
      root.updateMatrixWorld(true);
      const toW = (grp, x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(grp.matrixWorld);
      return {
        pcb: toW(layerBase, 2.2, 0.15, 1.4),
        gpu: toW(layerSilicon, 0.0, 0.42, 0.0),
        hbm: toW(layerSilicon, -1.42, 0.45, 0.68),
        coldPlate: toW(layerColdPlate, 1.65, 0.78, 0.55),
        nozzle: toW(layerTopCover, -1.35, 1.65, -1.78),
      };
    }

    return { root, update, getAnchors };
  }

  window.VFX.style = { buildHardwareRig };
})();
