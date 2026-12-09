// _video-core/engines/micro-physics-3d.js (M3 · 微观物理与光学机理场 3D)
// Real Three.js 3D atomic/silicon crystal lattice with thermal phonon vibration +
// precision optical laser beam bouncing across tilted dielectric mirrors + energy field rings.
(function () {
  const V = window.VFX;
  const clamp = V.clamp, lerp = V.lerp;

  function buildPhysicsRig(stage) {
    const { scene, mat } = stage;
    const root = new THREE.Group();
    scene.add(root);

    // 3D 6x3x6 Crystal Lattice (108 atoms with bond struts)
    const nx = 6, ny = 3, nz = 6;
    const atomCount = nx * ny * nz;
    const atomGeo = new THREE.SphereGeometry(0.16, 16, 16);
    const atomMat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8, emissive: new THREE.Color(0x0284c7), emissiveIntensity: 0.7,
      metalness: 0.45, roughness: 0.22
    });
    const atoms = new THREE.InstancedMesh(atomGeo, atomMat, atomCount);
    atoms.frustumCulled = false;
    const basePos = [];
    const rng = V.mulberry32(555);
    for (let ix = 0; ix < nx; ix++) {
      for (let iy = 0; iy < ny; iy++) {
        for (let iz = 0; iz < nz; iz++) {
          basePos.push({
            x: (ix - (nx - 1) / 2) * 0.92,
            y: (iy - (ny - 1) / 2) * 0.92 + 0.65,
            z: (iz - (nz - 1) / 2) * 0.92,
            ph: rng() * Math.PI * 2,
            freq: 2.5 + rng() * 3.0
          });
        }
      }
    }
    root.add(atoms);

    // 3 Precision optical dielectric mirrors + glowing laser beam path
    const mirrorPts = [
      new THREE.Vector3(-4.4, 2.2, 1.8),
      new THREE.Vector3(-1.4, 2.2, -1.6),
      new THREE.Vector3(1.8, 1.6, 1.4),
      new THREE.Vector3(4.6, 2.4, -1.2),
    ];
    const mirrors = [];
    mirrorPts.slice(1, 3).forEach((p, idx) => {
      const m = new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.68, 0.10, 32), mat.titanium);
      m.position.copy(p);
      m.rotation.set(Math.PI / 2, idx === 0 ? 0.55 : -0.65, 0);
      m.castShadow = true;
      root.add(m);
      mirrors.push(m);
    });

    const beamCurve = new THREE.CatmullRomCurve3(mirrorPts);
    const beamMat = new THREE.MeshStandardMaterial({
      color: 0xfbbf24, emissive: new THREE.Color(0xf59e0b), emissiveIntensity: 1.75,
      transparent: true, opacity: 0.92
    });
    const laserTube = new THREE.Mesh(new THREE.TubeGeometry(beamCurve, 64, 0.045, 10, false), beamMat);
    root.add(laserTube);

    // Traveling photon pulse spheres along laser path
    const photons = [];
    for (let i = 0; i < 6; i++) {
      const s = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 12), mat.emissiveAmber);
      root.add(s);
      photons.push(s);
    }

    // Concentric electromagnetic / thermal resonance rings
    const rings = [];
    for (let i = 0; i < 3; i++) {
      const r = new THREE.Mesh(new THREE.TorusGeometry(2.4 + i * 0.95, 0.024, 10, 72), mat.emissiveCyan);
      r.rotation.x = Math.PI / 2;
      r.position.y = -0.55 + i * 0.14;
      root.add(r);
      rings.push(r);
    }

    function update(t, state = {}) {
      const chaos = clamp(state.thermalNoise ?? 0.25, 0, 1);
      const laserOn = clamp(state.laser ?? 1, 0, 1);
      root.rotation.y = state.yaw ?? t * 0.12;

      // Shift atom glow from cool cyan to hot crimson as thermal noise rises
      atomMat.color.setRGB(lerp(0.22, 0.98, chaos), lerp(0.74, 0.24, chaos), lerp(0.97, 0.20, chaos));
      atomMat.emissive.setRGB(lerp(0.02, 0.95, chaos), lerp(0.52, 0.12, chaos), lerp(0.78, 0.06, chaos));

      const dummy = new THREE.Object3D();
      for (let i = 0; i < atomCount; i++) {
        const bp = basePos[i];
        const amp = 0.03 + chaos * 0.22;
        dummy.position.set(
          bp.x + Math.sin(t * bp.freq + bp.ph) * amp,
          bp.y + Math.cos(t * bp.freq * 1.15 + bp.ph) * amp,
          bp.z + Math.sin(t * bp.freq * 0.85 - bp.ph) * amp
        );
        const sc = 0.92 + 0.18 * Math.sin(t * 2.4 + bp.ph);
        dummy.scale.set(sc, sc, sc);
        dummy.updateMatrix();
        atoms.setMatrixAt(i, dummy.matrix);
      }
      atoms.instanceMatrix.needsUpdate = true;

      laserTube.visible = laserOn > 0.02;
      beamMat.opacity = laserOn * 0.9;
      photons.forEach((ph, idx) => {
        ph.visible = laserOn > 0.02;
        const u = (t * 0.55 + idx / photons.length) % 1;
        ph.position.copy(beamCurve.getPointAt(u));
      });

      rings.forEach((r, idx) => {
        const sc = 1 + 0.05 * Math.sin(t * 2.0 + idx * 1.1);
        r.scale.set(sc, sc, 1);
      });
    }

    return { root, update };
  }

  window.VFX.style = { buildPhysicsRig };
})();
