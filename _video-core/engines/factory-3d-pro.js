// _video-core/engines/factory-3d-pro.js (M2 · 3D 微缩洁净室与产线 Pro)
// Real Three.js PBR cleanroom factory: glossy wafer floor, conveyor line with silicon wafers,
// 2 multi-axis articulated robotic arms, overhead laser inspection gantry, rising 3D telemetry yield towers.
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp;

  function buildFactoryRig(stage) {
    const { scene, mat } = stage;
    const root = new THREE.Group();
    scene.add(root);

    // Cleanroom foundation slab
    const slab = new THREE.Mesh(new THREE.BoxGeometry(10.5, 0.35, 6.4), mat.darkChassis);
    slab.position.y = -0.18; slab.receiveShadow = true;
    root.add(slab);

    // Subtle illuminated cleanroom floor tracks
    const trackL = new THREE.Mesh(new THREE.BoxGeometry(9.6, 0.04, 0.12), mat.emissiveCyan);
    trackL.position.set(0, 0.02, 1.35); root.add(trackL);
    const trackR = trackL.clone(); trackR.position.z = -1.35; root.add(trackR);

    // Central conveyor assembly
    const beltBase = new THREE.Mesh(new THREE.BoxGeometry(9.2, 0.42, 1.48), mat.slateMetal);
    beltBase.position.set(0, 0.24, 0); beltBase.castShadow = true; beltBase.receiveShadow = true;
    root.add(beltBase);

    const railGeo = new THREE.BoxGeometry(9.2, 0.12, 0.10);
    const railF = new THREE.Mesh(railGeo, mat.titanium); railF.position.set(0, 0.50, 0.72); root.add(railF);
    const railB = railF.clone(); railB.position.z = -0.72; root.add(railB);

    // Moving silicon wafers on conveyor (8 circular discs)
    const wafers = [];
    const waferGeo = new THREE.CylinderGeometry(0.42, 0.42, 0.05, 32);
    for (let i = 0; i < 8; i++) {
      const w = new THREE.Mesh(waferGeo, mat.silicon);
      w.position.set(lerp(-4.2, 4.2, i / 8), 0.49, 0);
      w.castShadow = true;
      root.add(w);
      wafers.push({ mesh: w, phase: i / 8 });
    }

    // Overhead laser inspection gantry
    const gantry = new THREE.Group();
    const postGeo = new THREE.BoxGeometry(0.32, 2.6, 0.36);
    const p1 = new THREE.Mesh(postGeo, mat.cleanWhite); p1.position.set(0.4, 1.3, 1.25); p1.castShadow = true; gantry.add(p1);
    const p2 = p1.clone(); p2.position.z = -1.25; gantry.add(p2);
    const beam = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.42, 2.86), mat.cleanWhite);
    beam.position.set(0.4, 2.55, 0); beam.castShadow = true; gantry.add(beam);
    const laserMat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8, emissive: new THREE.Color(0x0ea5e9), emissiveIntensity: 2.2,
      transparent: true, opacity: 0.48
    });
    const laserSheet = new THREE.Mesh(new THREE.BoxGeometry(0.04, 1.95, 1.32), laserMat);
    laserSheet.position.set(0.4, 1.48, 0); gantry.add(laserSheet);
    root.add(gantry);

    // 2 Articulated multi-axis robotic arms (Copper + Titanium industrial finish)
    function makeRobotArm(bx, bz, flip) {
      const base = new THREE.Group();
      base.position.set(bx, 0, bz);
      const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.50, 0.45, 20), mat.slateMetal);
      ped.position.y = 0.22; ped.castShadow = true; base.add(ped);

      const shoulder = new THREE.Group(); shoulder.position.y = 0.45; base.add(shoulder);
      const arm1 = new THREE.Mesh(new THREE.BoxGeometry(0.26, 1.55, 0.26), mat.copper);
      arm1.position.y = 0.78; arm1.castShadow = true; shoulder.add(arm1);

      const elbow = new THREE.Group(); elbow.position.y = 1.52; shoulder.add(elbow);
      const joint = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.36, 16), mat.titanium);
      joint.rotation.x = Math.PI / 2; elbow.add(joint);
      const arm2 = new THREE.Mesh(new THREE.BoxGeometry(0.20, 1.32, 0.20), mat.copperBright);
      arm2.position.y = 0.66; arm2.castShadow = true; elbow.add(arm2);

      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.16, 0.32), mat.emissiveAmber);
      tip.position.y = 1.34; elbow.add(tip);

      root.add(base);
      return { base, shoulder, elbow, flip };
    }
    const armA = makeRobotArm(-2.4, -1.85, 1);
    const armB = makeRobotArm(2.8, 1.85, -1);

    // Rising 3D Yield / Capacity Pillars on back platform
    const pillars = [];
    for (let i = 0; i < 6; i++) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.62, 1.0, 0.62), i >= 4 ? mat.emissiveAmber : mat.titanium);
      m.position.set(lerp(-3.4, 3.4, i / 5), 0.5, -2.55);
      m.castShadow = true;
      root.add(m);
      pillars.push({ mesh: m, targetH: 0.7 + i * 0.48 });
    }

    function update(t, state = {}) {
      const speed = state.conveyorSpeed ?? 0.18;
      const pillarP = clamp(state.pillarProgress ?? 1, 0, 1);
      const scanActive = clamp(state.scan ?? 1, 0, 1);
      root.rotation.y = state.yaw ?? 0;

      wafers.forEach((w) => {
        const u = (w.phase + t * speed) % 1;
        w.mesh.position.x = lerp(-4.35, 4.35, u);
        w.mesh.rotation.y = t * 0.6;
      });

      laserMat.opacity = scanActive * (0.32 + 0.24 * Math.sin(t * 9.0));
      laserSheet.position.x = 0.4 + Math.sin(t * 2.4) * 0.22;

      [armA, armB].forEach((a, idx) => {
        const ph = t * 1.5 + idx * Math.PI * 0.8;
        a.base.rotation.y = Math.sin(ph * 0.7) * 0.45;
        a.shoulder.rotation.z = (0.35 + Math.sin(ph) * 0.28) * a.flip;
        a.elbow.rotation.z = (-0.95 - Math.cos(ph) * 0.35) * a.flip;
      });

      pillars.forEach((p, idx) => {
        const st = V.easeOutCubic(clamp((pillarP - idx * 0.08) / 0.55, 0, 1));
        const h = Math.max(0.08, p.targetH * st);
        p.mesh.scale.y = h;
        p.mesh.position.y = h * 0.5;
      });
    }

    return { root, update };
  }

  window.VFX.style = { buildFactoryRig };
})();
