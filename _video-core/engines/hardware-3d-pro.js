// _video-core/engines/hardware-3d-pro.js (M1 v2.0 · Cinema CNC-Beveled 3D Hardware Cutaway)
// Features: CNC beveled frames & slabs, lathe-turned hydraulic quick-disconnects, BGA solder ball array,
// high-density micro-SMD capacitors, custom GLSL infrared thermal wave shader (zero sphere blobs!),
// aerodynamic deflected airflow ribbons, and additive luminous cyan coolant micro-streams.
(function () {
  const V = window.VFX;
  const D = window.VFX3D;
  const clamp = V.clamp, lerp = V.lerp;

  function makeThermalShaderMat() {
    return new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: {
        uTime: { value: 0 },
        uHeat: { value: 0 },
      },
      vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        uniform float uTime;
        uniform float uHeat;
        varying vec2 vUv;
        void main() {
          vec2 p = (vUv - 0.5) * 2.0;
          float d = length(p);
          float wave = 0.5 + 0.5 * sin(d * 18.0 - uTime * 7.5);
          float core = smoothstep(1.15, 0.05, d);
          float ring = smoothstep(0.06, 0.0, abs(fract(d * 3.5 - uTime * 0.9) - 0.5)) * (1.0 - d * 0.65);
          vec3 colHot = mix(vec3(0.95, 0.28, 0.08), vec3(1.0, 0.68, 0.16), core * 0.75 + wave * 0.25);
          vec3 col = colHot + vec3(1.0, 0.35, 0.15) * ring * 0.55;
          float alpha = clamp((core * 0.72 + ring * 0.35) * uHeat, 0.0, 0.92);
          gl_FragColor = vec4(col, alpha);
        }
      `
    });
  }

  function buildHardwareRig(stage) {
    const { scene, mat } = stage;
    const root = new THREE.Group();
    scene.add(root);

    // Layer 0: Beveled Dark Emerald PCB Carrier + Realistic Micro-SMD Array + Corner Machined Standoffs
    const layerBase = new THREE.Group();
    const pcb = new THREE.Mesh(D.makeBeveledBox(5.9, 0.24, 4.7, 0.14, 0.028), mat.pcb);
    pcb.castShadow = true; pcb.receiveShadow = true;
    layerBase.add(pcb);

    // Subtle dark aluminum backplate frame beneath PCB
    const backplate = new THREE.Mesh(D.makeBeveledBox(6.02, 0.08, 4.82, 0.15, 0.02), mat.slateMetal);
    backplate.position.y = -0.14; backplate.castShadow = true;
    layerBase.add(backplate);

    // Realistic micro-SMD capacitors (tiny ceramic bodies + chrome solder endcaps, 2 rows x 24)
    const smdCount = 48;
    const smdBody = new THREE.InstancedMesh(new THREE.BoxGeometry(0.11, 0.065, 0.055), mat.copper, smdCount);
    const smdCap = new THREE.InstancedMesh(new THREE.BoxGeometry(0.135, 0.068, 0.048), mat.chrome, smdCount);
    smdBody.frustumCulled = false; smdCap.frustumCulled = false;
    const dummy = new THREE.Object3D();
    let idx = 0;
    for (let side of [-1, 1]) {
      for (let i = 0; i < 24; i++) {
        const x = lerp(-2.35, 2.35, i / 23);
        const z = side * (2.06 + (i % 2) * 0.12);
        dummy.position.set(x, 0.15, z);
        dummy.rotation.set(0, 0, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        smdBody.setMatrixAt(idx, dummy.matrix);
        smdCap.setMatrixAt(idx, dummy.matrix);
        idx++;
      }
    }
    smdBody.instanceMatrix.needsUpdate = true;
    smdCap.instanceMatrix.needsUpdate = true;
    layerBase.add(smdBody); layerBase.add(smdCap);

    // 4 Machined stepped corner bushings
    const bushGeo = new THREE.CylinderGeometry(0.15, 0.19, 0.30, 24);
    [[-2.58, -1.98], [2.58, -1.98], [-2.58, 1.98], [2.58, 1.98]].forEach(([bx, bz]) => {
      const b = new THREE.Mesh(bushGeo, mat.chrome);
      b.position.set(bx, 0.18, bz); b.castShadow = true;
      layerBase.add(b);
    });
    root.add(layerBase);

    // Layer 1: BGA Solder Ball Grid + Beveled Silicon Interposer + Compute GPU Die + 4x HBM3E Stacks
    const layerSilicon = new THREE.Group();

    // BGA Solder Ball Grid Array underneath interposer (14 x 10 = 140 micro tin-silver spheres)
    const bgaCount = 140;
    const bgaMesh = new THREE.InstancedMesh(new THREE.SphereGeometry(0.042, 10, 10), mat.chrome, bgaCount);
    bgaMesh.frustumCulled = false;
    let bi = 0;
    for (let ix = 0; ix < 14; ix++) {
      for (let iz = 0; iz < 10; iz++) {
        dummy.position.set(lerp(-1.95, 1.95, ix / 13), 0.135, lerp(-1.45, 1.45, iz / 9));
        dummy.scale.set(1, 0.82, 1);
        dummy.updateMatrix();
        bgaMesh.setMatrixAt(bi++, dummy.matrix);
      }
    }
    bgaMesh.instanceMatrix.needsUpdate = true;
    layerSilicon.add(bgaMesh);

    const interposer = new THREE.Mesh(D.makeBeveledBox(4.3, 0.13, 3.3, 0.09, 0.022), mat.slateMetal);
    interposer.position.y = 0.23; interposer.castShadow = true; interposer.receiveShadow = true;
    layerSilicon.add(interposer);

    // Gold micro-bezel + Beveled Central GPU Silicon Die
    const bezel = new THREE.Mesh(D.makeBeveledBox(2.04, 0.055, 1.94, 0.05, 0.012), mat.gold);
    bezel.position.set(0, 0.31, 0); layerSilicon.add(bezel);

    const gpuMat = mat.silicon.clone();
    const gpuDie = new THREE.Mesh(D.makeBeveledBox(1.88, 0.14, 1.78, 0.045, 0.018), gpuMat);
    gpuDie.position.set(0, 0.38, 0); gpuDie.castShadow = true; gpuDie.receiveShadow = true;
    layerSilicon.add(gpuDie);

    // Custom GLSL Infrared Thermal Wave Plane right over the GPU die (replaces ugly sphere blobs!)
    const thermalShaderMat = makeThermalShaderMat();
    const thermalOverlay = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 2.35), thermalShaderMat);
    thermalOverlay.rotation.x = -Math.PI / 2;
    thermalOverlay.position.set(0, 0.465, 0);
    layerSilicon.add(thermalOverlay);

    // 4x Multi-layer beveled HBM3E memory stacks with micro copper thermal shims
    [[-1.46, -0.70], [-1.46, 0.70], [1.46, -0.70], [1.46, 0.70]].forEach(([hx, hz]) => {
      const g = new THREE.Group();
      for (let k = 0; k < 5; k++) {
        const slice = new THREE.Mesh(
          D.makeBeveledBox(0.68, 0.044, 0.98, 0.03, 0.008),
          k % 2 === 0 ? mat.hbmDie : mat.titanium
        );
        slice.position.y = 0.32 + k * 0.046;
        slice.castShadow = true;
        g.add(slice);
      }
      g.position.set(hx, 0, hz);
      layerSilicon.add(g);
    });
    root.add(layerSilicon);

    // Layer 2: 2mm Precision CNC Copper Micro-Channel Cold Plate (HERO LAYER!)
    const layerColdPlate = new THREE.Group();
    const cpBase = new THREE.Mesh(D.makeBeveledBox(4.42, 0.11, 3.42, 0.10, 0.022), mat.copper);
    cpBase.position.y = 0.59; cpBase.castShadow = true; cpBase.receiveShadow = true;
    layerColdPlate.add(cpBase);

    // CNC-beveled copper perimeter wall frame (gleaming chamfered inner/outer rim!)
    const cpRim = new THREE.Mesh(D.makeBeveledFrame(4.42, 3.42, 3.92, 2.92, 0.34, 0.10, 0.028), mat.copperBright);
    cpRim.position.y = 0.78; cpRim.castShadow = true; cpRim.receiveShadow = true;
    layerColdPlate.add(cpRim);

    // 34 ultra-fine machined 3D copper micro-channel fins
    const finCount = 34;
    const finGeo = new THREE.BoxGeometry(0.032, 0.28, 2.86);
    const finInst = new THREE.InstancedMesh(finGeo, mat.copperBright, finCount);
    finInst.castShadow = true; finInst.receiveShadow = true; finInst.frustumCulled = false;
    for (let i = 0; i < finCount; i++) {
      dummy.position.set(lerp(-1.86, 1.86, i / (finCount - 1)), 0.78, 0);
      dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1); dummy.updateMatrix();
      finInst.setMatrixAt(i, dummy.matrix);
    }
    finInst.instanceMatrix.needsUpdate = true;
    layerColdPlate.add(finInst);

    // Luminous sapphire-cyan coolant micro-stream filaments (AdditiveBlending so they glow cleanly between fins!)
    const dropCount = 260;
    const dropGeo = new THREE.BoxGeometry(0.034, 0.05, 0.36);
    const dropMat = new THREE.MeshBasicMaterial({
      color: 0x18b8ff, transparent: true, opacity: 0.0,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    const coolantDrops = new THREE.InstancedMesh(dropGeo, dropMat, dropCount);
    coolantDrops.frustumCulled = false;
    const dropSeeds = [];
    const rng = V.mulberry32(888);
    for (let i = 0; i < dropCount; i++) {
      const lane = i % (finCount - 1);
      dropSeeds.push({
        x: lerp(-1.80, 1.80, lane / (finCount - 2)),
        phase: rng(),
        speed: 0.62 + rng() * 0.42,
        yOff: (rng() - 0.5) * 0.06
      });
    }
    layerColdPlate.add(coolantDrops);

    // Subtle glowing thermal heat-wave on cold plate surface during overload
    const cpHeatMat = makeThermalShaderMat();
    const cpHeatMesh = new THREE.Mesh(new THREE.PlaneGeometry(3.85, 2.85), cpHeatMat);
    cpHeatMesh.rotation.x = -Math.PI / 2;
    cpHeatMesh.position.y = 0.94;
    layerColdPlate.add(cpHeatMesh);

    root.add(layerColdPlate);

    // Layer 3: Optical Inspection Glass + CNC-Beveled Titanium Shroud + Lathe-Turned Hydraulic Couplings
    const layerTopCover = new THREE.Group();
    const sealGlass = new THREE.Mesh(new THREE.BoxGeometry(3.92, 0.06, 2.94), mat.glass);
    sealGlass.position.y = 0.99;
    layerTopCover.add(sealGlass);

    // CNC-beveled brushed titanium window shroud (ONE single precision machined piece!)
    const shroud = new THREE.Mesh(D.makeBeveledFrame(5.28, 4.18, 3.92, 2.94, 0.24, 0.14, 0.035), mat.titanium);
    shroud.position.y = 1.12; shroud.castShadow = true; shroud.receiveShadow = true;
    layerTopCover.add(shroud);

    // Precision lathe-turned hydraulic quick-disconnect fittings (Inlet Cyan + Outlet Amber)
    const nozzleGeo = D.makeLatheNozzle();
    const inletNozzle = new THREE.Mesh(nozzleGeo, mat.chrome);
    inletNozzle.position.set(-1.38, 1.22, -1.78); inletNozzle.castShadow = true;
    layerTopCover.add(inletNozzle);
    const inletRing = new THREE.Mesh(new THREE.TorusGeometry(0.245, 0.026, 14, 32), mat.emissiveCyan);
    inletRing.rotation.x = Math.PI / 2; inletRing.position.set(-1.38, 1.62, -1.78);
    layerTopCover.add(inletRing);

    const outletNozzle = new THREE.Mesh(nozzleGeo, mat.chrome);
    outletNozzle.position.set(1.38, 1.22, 1.78); outletNozzle.castShadow = true;
    layerTopCover.add(outletNozzle);
    const outletRing = new THREE.Mesh(new THREE.TorusGeometry(0.245, 0.026, 14, 32), mat.emissiveAmber);
    outletRing.rotation.x = Math.PI / 2; outletRing.position.set(1.38, 1.62, 1.78);
    layerTopCover.add(outletRing);

    // 4 Countersunk titanium socket-head screws with gold washer collars
    const screws = [];
    [[-2.32, -1.78], [2.32, -1.78], [-2.32, 1.78], [2.32, 1.78]].forEach(([sx, sz]) => {
      const sg = new THREE.Group();
      const head = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.12, 6), mat.gold);
      const collar = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.022, 10, 24), mat.slateMetal);
      collar.rotation.x = Math.PI / 2; collar.position.y = -0.04;
      sg.add(head); sg.add(collar);
      sg.position.set(sx, 1.27, sz);
      layerTopCover.add(sg);
      screws.push(sg);
    });
    root.add(layerTopCover);

    // Layer 4: Sleek Aerodynamic Air-Cooling Rejection Streams (Additive glow curves + moving energy pulses)
    const airGroup = new THREE.Group();
    const airRibbonMat = new THREE.MeshBasicMaterial({
      color: 0xf43f5e, transparent: true, opacity: 0.0,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    const airCurves = [];
    for (let i = 0; i < 6; i++) {
      const zOff = lerp(-1.25, 1.25, i / 5);
      const pts = [
        new THREE.Vector3(-4.4, 1.52, zOff * 0.9),
        new THREE.Vector3(-1.8, 1.44, zOff * 0.85),
        new THREE.Vector3(-0.2, 1.68 + (i % 2) * 0.22, zOff * 1.05),
        new THREE.Vector3(0.75, 2.55, zOff * 1.35),
        new THREE.Vector3(2.3, 3.25, zOff * 1.65),
      ];
      const curve = new THREE.CatmullRomCurve3(pts);
      airCurves.push(curve);
      const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 44, 0.018, 8, false), airRibbonMat);
      airGroup.add(mesh);
    }
    // Traveling bright pulses along the deflected airflow streamlines (sleek directional dashes, NOT big blobs!)
    const pulseCount = 36;
    const pulseMat = new THREE.MeshBasicMaterial({
      color: 0xff7a59, transparent: true, opacity: 0.0,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    const airPulses = new THREE.InstancedMesh(new THREE.BoxGeometry(0.28, 0.026, 0.026), pulseMat, pulseCount);
    airPulses.frustumCulled = false;
    airGroup.add(airPulses);
    root.add(airGroup);

    // Internal core bounce point light
    const coreLight = new THREE.PointLight(0x38bdf8, 1.0, 10, 1.6);
    coreLight.position.set(0, 0.95, 0);
    root.add(coreLight);

    function update(t, state = {}) {
      const explode = clamp(state.explode ?? 0, 0, 1);
      const heat = clamp(state.heat ?? 0, 0, 1);
      const coolant = clamp(state.coolant ?? 0, 0, 1);
      const airFail = clamp(state.airFail ?? 0, 0, 1);
      const yaw = state.yaw ?? 0;

      root.rotation.y = yaw;

      // Precision staggered mechanical explosion along Y
      layerBase.position.y = lerp(0, -0.72, explode);
      layerSilicon.position.y = lerp(0, -0.04, explode);
      layerColdPlate.position.y = lerp(0, 1.04, explode);
      layerTopCover.position.y = lerp(0, 2.38, explode);

      // Corner screws stay flush until explode > 0.48
      const screwLift = clamp((explode - 0.48) * 2.2, 0, 1);
      screws.forEach((s) => {
        s.position.y = 1.27 + screwLift * 0.40;
        s.rotation.y = screwLift * Math.PI * 3;
      });

      // Custom GLSL Infrared Thermal Wave Shader on die + cold plate
      thermalShaderMat.uniforms.uTime.value = t;
      thermalShaderMat.uniforms.uHeat.value = heat;
      cpHeatMat.uniforms.uTime.value = t * 1.1;
      cpHeatMat.uniforms.uHeat.value = heat * (1 - coolant * 0.85) * 0.65;

      // Dynamic core silicon die emissive & real bounce light
      if (heat > 0.02) {
        gpuMat.emissive.setRGB(0.95 * heat, 0.18 * heat, 0.04 * heat);
        gpuMat.emissiveIntensity = 1.9 * heat;
        coreLight.color.setRGB(1.0, 0.28, 0.12);
        coreLight.intensity = 1.2 + 3.6 * heat;
      } else {
        gpuMat.emissive.setRGB(0.04, 0.48 * coolant, 0.88 * coolant);
        gpuMat.emissiveIntensity = 1.0 * coolant;
        coreLight.color.setRGB(0.14, 0.72, 1.0);
        coreLight.intensity = 0.9 + 2.5 * coolant;
      }

      // Luminous additive electric-cyan micro-channel liquid streams
      dropMat.opacity = coolant * 0.82;
      coolantDrops.visible = coolant > 0.02;
      if (coolantDrops.visible) {
        for (let i = 0; i < dropCount; i++) {
          const sd = dropSeeds[i];
          const u = (sd.phase + t * sd.speed) % 1;
          dummy.position.set(sd.x, 0.84 + sd.yOff, lerp(-1.34, 1.34, u));
          dummy.rotation.set(0, 0, 0);
          dummy.scale.set(1, 1, 0.65 + 0.55 * Math.sin(u * Math.PI));
          dummy.updateMatrix();
          coolantDrops.setMatrixAt(i, dummy.matrix);
        }
        coolantDrops.instanceMatrix.needsUpdate = true;
      }

      // Aerodynamic deflected air streamlines + directional dashes
      airRibbonMat.opacity = airFail * 0.42;
      pulseMat.opacity = airFail * 0.90;
      airGroup.visible = airFail > 0.02;
      if (airGroup.visible) {
        const up = new THREE.Vector3(0, 1, 0);
        for (let i = 0; i < pulseCount; i++) {
          const curve = airCurves[i % airCurves.length];
          const u = ((i / 6) * 0.16 + t * 0.68) % 1;
          const pos = curve.getPointAt(u);
          const tan = curve.getTangentAt(u);
          dummy.position.copy(pos);
          dummy.lookAt(pos.clone().add(tan));
          dummy.rotateY(Math.PI / 2);
          dummy.scale.set(0.8 + 0.5 * Math.sin(u * Math.PI), 1, 1);
          dummy.updateMatrix();
          airPulses.setMatrixAt(i, dummy.matrix);
        }
        airPulses.instanceMatrix.needsUpdate = true;
      }
    }

    function getAnchors() {
      root.updateMatrixWorld(true);
      const toW = (grp, x, y, z) => new THREE.Vector3(x, y, z).applyMatrix4(grp.matrixWorld);
      return {
        pcb: toW(layerBase, 2.35, 0.16, 1.15),
        gpu: toW(layerSilicon, 0.0, 0.44, 0.0),
        hbm: toW(layerSilicon, -1.46, 0.46, 0.70),
        coldPlate: toW(layerColdPlate, 1.72, 0.84, 0.45),
        nozzle: toW(layerTopCover, -1.38, 1.72, -1.78),
      };
    }

    return { root, update, getAnchors };
  }

  window.VFX.style = { buildHardwareRig };
})();
