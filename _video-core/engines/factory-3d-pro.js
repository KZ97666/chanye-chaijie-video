// _video-core/engines/factory-3d-pro.js (M2 v2.0 · Bright Studio Daylight + Industrial Orange CNC 3D Miniature Factory)
// Reborn from S2 浅色 3D 微缩工厂 in full C4D/Blender-grade Three.js PBR:
// Sawtooth daylight factory hall, CNC-beveled conveyor belt with moving slats, industrial-orange laser
// inspection gantry, 2 multi-axis beveled industrial-orange robotic arms, pass(blue/emerald) vs reject(red)
// sorting chute with physical reject pile, and rising 3D yield/capacity chip towers.
// Supports both bright daylight studio (default) and dark cleanroom mode!
(function () {
  const V = window.VFX;
  const D = window.VFX3D;
  const clamp = V.clamp, lerp = V.lerp;

  function buildFactoryRig(stage) {
    const { scene, mat } = stage;
    const root = new THREE.Group();
    scene.add(root);

    // 1. Architectural Cleanroom Floor Plinth (beveled porcelain slab + orange industrial accent stripe)
    const plinth = new THREE.Mesh(D.makeBeveledBox(13.2, 0.24, 7.6, 0.22, 0.03), mat.cleanWhite);
    plinth.position.y = 0.12; plinth.receiveShadow = true; plinth.castShadow = true;
    root.add(plinth);

    const safetyStripeF = new THREE.Mesh(new THREE.BoxGeometry(11.8, 0.012, 0.08), mat.industrialOrange);
    safetyStripeF.position.set(0, 0.246, 2.35); root.add(safetyStripeF);
    const safetyStripeB = safetyStripeF.clone(); safetyStripeB.position.z = -2.35; root.add(safetyStripeB);

    // 2. Iconic Sawtooth Industrial Factory Hall Backdrop (pure porcelain white + orange gables + sky glass)
    const hall = new THREE.Group();
    hall.position.set(-1.3, 0.24, -2.55);
    const mainWall = new THREE.Mesh(D.makeBeveledBox(8.6, 2.1, 2.1, 0.08, 0.025), mat.cleanWhite);
    mainWall.position.y = 1.05; mainWall.castShadow = true; mainWall.receiveShadow = true;
    hall.add(mainWall);

    // Orange architectural plinth trim around factory base
    const trim = new THREE.Mesh(D.makeBeveledBox(8.72, 0.16, 2.22, 0.08, 0.02), mat.industrialOrange);
    trim.position.y = 0.08; hall.add(trim);

    // 4 Sawtooth roof bays with sky-blue glass skylights + industrial-orange roof slopes
    const bayW = 8.4 / 4;
    for (let i = 0; i < 4; i++) {
      const bx = -4.2 + (i + 0.5) * bayW;
      const slope = new THREE.Mesh(D.makeBeveledBox(bayW * 0.92, 0.10, 2.02, 0.03, 0.015), mat.industrialOrange);
      slope.position.set(bx + 0.18, 2.42, 0);
      slope.rotation.z = -0.44; slope.castShadow = true;
      hall.add(slope);

      const glass = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.84, 1.88), mat.skylightGlass);
      glass.position.set(bx - 0.72, 2.48, 0);
      glass.rotation.z = 0.12;
      hall.add(glass);

      // Tall clean architectural windows along front facade
      const win = new THREE.Mesh(new THREE.BoxGeometry(0.54, 1.12, 0.05), mat.skylightGlass);
      win.position.set(bx, 1.15, 1.05); hall.add(win);
    }
    root.add(hall);

    // 3. CNC-Beveled Industrial Conveyor Belt Assembly + Moving Slat Bars + Support Legs
    const conv = new THREE.Group();
    conv.position.set(0, 0.24, 0.35);

    const beltBody = new THREE.Mesh(D.makeBeveledBox(11.4, 0.44, 1.66, 0.10, 0.028), mat.beltDark);
    beltBody.position.y = 0.66; beltBody.castShadow = true; beltBody.receiveShadow = true;
    conv.add(beltBody);

    // Brushed titanium side guard rails + orange trim accent
    const railF = new THREE.Mesh(D.makeBeveledBox(11.5, 0.12, 0.11, 0.04, 0.018), mat.titanium);
    railF.position.set(0, 0.92, 0.84); railF.castShadow = true; conv.add(railF);
    const railB = railF.clone(); railB.position.z = -0.84; conv.add(railB);

    // Support legs
    [-4.6, -1.6, 1.6, 4.6].forEach((lx) => {
      [-0.64, 0.64].forEach((lz) => {
        const leg = new THREE.Mesh(D.makeBeveledBox(0.24, 0.56, 0.24, 0.04, 0.015), mat.slateMetal);
        leg.position.set(lx, 0.28, lz); leg.castShadow = true; conv.add(leg);
      });
    });

    // Moving belt cleats / slats (28 instances)
    const slatCount = 28;
    const slats = new THREE.InstancedMesh(new THREE.BoxGeometry(0.06, 0.025, 1.48), mat.slateMetal, slatCount);
    slats.frustumCulled = false;
    conv.add(slats);
    root.add(conv);

    // 4. Iconic Industrial-Orange Laser Inspection Gantry (centerpiece!)
    const gantry = new THREE.Group();
    gantry.position.set(-0.25, 0.24, 0.35);

    const postGeo = D.makeBeveledBox(0.46, 3.05, 0.46, 0.08, 0.028);
    const postF = new THREE.Mesh(postGeo, mat.industrialOrange);
    postF.position.set(0, 1.52, 1.18); postF.castShadow = true; gantry.add(postF);
    const postB = new THREE.Mesh(postGeo, mat.industrialOrange);
    postB.position.set(0, 1.52, -1.18); postB.castShadow = true; gantry.add(postB);

    // Machined porcelain-white overhead laser bridge housing
    const head = new THREE.Mesh(D.makeBeveledBox(1.18, 0.64, 2.86, 0.10, 0.032), mat.cleanWhite);
    head.position.set(0, 3.02, 0); head.castShadow = true; gantry.add(head);

    // Top status beacon bar (emerald + cyan LED strips)
    const beacon = new THREE.Mesh(D.makeBeveledBox(0.92, 0.14, 0.48, 0.04, 0.015), mat.passEmerald);
    beacon.position.set(0, 3.38, 0); gantry.add(beacon);

    // Translucent cyan vertical laser scan curtain
    const laserMat = new THREE.MeshBasicMaterial({
      color: 0x0ea5e9, transparent: true, opacity: 0.36,
      blending: THREE.NormalBlending, depthWrite: false, side: THREE.DoubleSide
    });
    const laserSheet = new THREE.Mesh(new THREE.PlaneGeometry(1.52, 1.85), laserMat);
    laserSheet.rotation.y = Math.PI / 2;
    laserSheet.position.set(0, 1.82, 0); gantry.add(laserSheet);
    root.add(gantry);

    // 5. Two CNC-Beveled Multi-Axis Industrial-Orange Robotic Arms
    function makeRobotArm(bx, bz, flip) {
      const base = new THREE.Group();
      base.position.set(bx, 0.24, bz);

      const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.40, 0.48, 0.38, 28), mat.slateMetal);
      ped.position.y = 0.19; ped.castShadow = true; base.add(ped);
      const collar = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.18, 24), mat.industrialOrange);
      collar.position.y = 0.46; collar.castShadow = true; base.add(collar);

      const shoulder = new THREE.Group(); shoulder.position.y = 0.56; base.add(shoulder);
      const drum1 = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.40, 24), mat.slateMetal);
      drum1.rotation.x = Math.PI / 2; shoulder.add(drum1);
      const link1 = new THREE.Mesh(D.makeBeveledBox(0.30, 1.65, 0.28, 0.06, 0.022), mat.industrialOrange);
      link1.position.y = 0.84; link1.castShadow = true; shoulder.add(link1);

      const elbow = new THREE.Group(); elbow.position.y = 1.62; shoulder.add(elbow);
      const drum2 = new THREE.Mesh(new THREE.CylinderGeometry(0.20, 0.20, 0.34, 24), mat.chrome);
      drum2.rotation.x = Math.PI / 2; elbow.add(drum2);
      const link2 = new THREE.Mesh(D.makeBeveledBox(0.22, 1.38, 0.22, 0.05, 0.018), mat.industrialOrangeBright);
      link2.position.y = 0.68; link2.castShadow = true; elbow.add(link2);

      // Pneumatic precision gripper head
      const wrist = new THREE.Mesh(D.makeBeveledBox(0.34, 0.20, 0.34, 0.05, 0.015), mat.slateMetal);
      wrist.position.y = 1.38; elbow.add(wrist);
      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.08, 0.26), mat.passBlue);
      tip.position.y = 1.50; elbow.add(tip);

      root.add(base);
      return { base, shoulder, elbow, flip };
    }
    const armL = makeRobotArm(-2.65, -0.82, 1);
    const armR = makeRobotArm(2.45, -0.82, -1);

    // 6. Beveled Product Modules on Belt: White Raw -> Inspected -> Pass (Blue+Emerald) or Reject (Red Chute!)
    const units = [];
    const unitGeo = D.makeBeveledBox(0.86, 0.62, 0.86, 0.08, 0.025);
    const capGeo = D.makeBeveledBox(0.76, 0.12, 0.76, 0.05, 0.015);
    for (let i = 0; i < 7; i++) {
      const g = new THREE.Group();
      const bodyMat = mat.cleanWhite.clone();
      const capMat = mat.industrialOrange.clone();
      const body = new THREE.Mesh(unitGeo, bodyMat);
      body.castShadow = true; body.receiveShadow = true;
      const cap = new THREE.Mesh(capGeo, capMat);
      cap.position.y = 0.36; cap.castShadow = true;
      g.add(body); g.add(cap);
      root.add(g);
      units.push({ grp: g, bodyMat, capMat, phase: i / 7, isPass: (i % 3 === 0) });
    }

    // Foreground Reject Chute + Neat Stack of Rejected Red Units (iconic S2 visual signature!)
    const rejectChute = new THREE.Mesh(D.makeBeveledBox(2.45, 0.14, 1.32, 0.06, 0.018), mat.titanium);
    rejectChute.position.set(2.45, 0.31, 1.98); rejectChute.receiveShadow = true;
    root.add(rejectChute);

    const redPile = [];
    [[1.85, 0.69, 1.95], [2.85, 0.69, 1.95], [2.35, 1.32, 1.95]].forEach(([rx, ry, rz]) => {
      const m = new THREE.Mesh(unitGeo, mat.rejectRed);
      m.position.set(rx, ry, rz); m.castShadow = true; m.receiveShadow = true;
      root.add(m);
      redPile.push(m);
    });

    // 7. Right-Back Rising 3D Yield / Capacity Pillars (Beveled Ceramic + Industrial Orange Hero Tower)
    const pillars = [];
    const pilGeo = D.makeBeveledBox(0.62, 1.0, 0.62, 0.08, 0.022);
    for (let i = 0; i < 4; i++) {
      const m = new THREE.Mesh(pilGeo, i === 3 ? mat.industrialOrange : mat.cleanWhite);
      m.position.set(3.55 + i * 0.82, 0.74, -2.35);
      m.castShadow = true; m.receiveShadow = true;
      root.add(m);
      pillars.push({ mesh: m, targetH: 0.75 + i * 0.62 });
    }

    const dummy = new THREE.Object3D();

    function update(t, state = {}) {
      const speed = state.conveyorSpeed ?? 0.14;
      const pillarP = clamp(state.pillarProgress ?? 1, 0, 1);
      const scanActive = clamp(state.scan ?? 1, 0, 1);
      root.rotation.y = state.yaw ?? 0;

      // Animate conveyor belt slats seamlessly
      for (let i = 0; i < slatCount; i++) {
        const u = ((i / slatCount) + t * speed * 1.4) % 1;
        dummy.position.set(lerp(-5.5, 5.5, u), 0.895, 0);
        dummy.rotation.set(0, 0, 0); dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        slats.setMatrixAt(i, dummy.matrix);
      }
      slats.instanceMatrix.needsUpdate = true;

      // Animate units moving through laser gate -> pass turns gleaming blue/emerald, reject turns crimson & diverts!
      units.forEach((uObj) => {
        const u = (uObj.phase + t * speed) % 1;
        const x = lerp(-5.15, 5.15, u);
        let y = 1.44;
        let z = 0.35;

        if (x < -0.25) {
          uObj.bodyMat.color.setHex(0xeef2f6).convertSRGBToLinear();
          uObj.capMat.color.setHex(0xf26419).convertSRGBToLinear();
        } else if (uObj.isPass) {
          const pPass = clamp((x + 0.25) / 0.9, 0, 1);
          uObj.bodyMat.color.setRGB(lerp(0.93, 0.01, pPass), lerp(0.95, 0.52, pPass), lerp(0.96, 0.78, pPass)).convertSRGBToLinear();
          uObj.capMat.color.setRGB(lerp(0.95, 0.06, pPass), lerp(0.39, 0.72, pPass), lerp(0.10, 0.50, pPass)).convertSRGBToLinear();
        } else {
          const pRej = clamp((x + 0.25) / 0.85, 0, 1);
          uObj.bodyMat.color.setRGB(lerp(0.93, 0.86, pRej), lerp(0.95, 0.15, pRej), lerp(0.96, 0.15, pRej)).convertSRGBToLinear();
          uObj.capMat.color.setRGB(lerp(0.95, 0.68, pRej), lerp(0.39, 0.08, pRej), lerp(0.10, 0.08, pRej)).convertSRGBToLinear();
          const divert = clamp((x - 1.4) / 2.2, 0, 1);
          z = lerp(0.35, 1.38, V.easeInOutCubic(divert));
          y = lerp(1.44, 1.16, divert * divert);
        }
        uObj.grp.position.set(x, y, z);
      });

      // Laser scan curtain pulse
      laserMat.opacity = scanActive * (0.26 + 0.18 * Math.sin(t * 8.0));
      laserSheet.position.x = Math.sin(t * 2.6) * 0.14;

      // Multi-axis industrial-orange robotic arms synchronized motion
      [armL, armR].forEach((a, idx) => {
        const ph = t * 1.45 + idx * 1.9;
        a.base.rotation.y = (idx === 0 ? 0.35 : -0.35) + Math.sin(ph * 0.7) * 0.38;
        a.shoulder.rotation.x = 0.32 + Math.sin(ph) * 0.22;
        a.elbow.rotation.x = 0.85 - Math.cos(ph) * 0.28;
      });

      // Rising 3D capacity pillars
      pillars.forEach((p, idx) => {
        const st = V.easeOutCubic(clamp((pillarP - idx * 0.10) / 0.55, 0, 1));
        const h = Math.max(0.10, p.targetH * st);
        p.mesh.scale.y = h;
        p.mesh.position.y = 0.24 + h * 0.5;
      });
    }

    function getAnchors() {
      root.updateMatrixWorld(true);
      const wp = (obj) => { const v = new THREE.Vector3(); obj.getWorldPosition(v); return v; };
      return {
        gantry: wp(head),
        armL: wp(armL.elbow),
        armR: wp(armR.elbow),
        reject: wp(redPile[2]),
        pillars: wp(pillars[3].mesh),
      };
    }

    return { root, update, getAnchors };
  }

  window.VFX.style = { buildFactoryRig };
})();
