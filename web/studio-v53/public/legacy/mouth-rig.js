import * as THREE from './vendor/build/three.module.js';

// Neutral inspection proxy. This is neither a MASTER face nor a phoneme rig.
export function createMouthRig() {
  const group = new THREE.Group();
  group.name = 'MouthRig';
  group.userData.kind = 'neutral-technical-proxy';
  group.userData.frontAxis = '+Z';
  const head = new THREE.Group();
  head.name = 'Head';
  group.add(head);
  const jaw = new THREE.Group();
  jaw.name = 'Jaw';
  jaw.position.set(0, -0.018, -0.045);
  head.add(jaw);

  const skin = new THREE.MeshStandardMaterial({ color: 0x686d73, roughness: 0.88 });
  const lipsMaterial = new THREE.MeshStandardMaterial({ color: 0x373c42, roughness: 0.76 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x07090c, roughness: 1 });
  const gold = new THREE.MeshStandardMaterial({
    color: 0xd1ac55, metalness: 0.94, roughness: 0.19, envMapIntensity: 1.25,
  });
  const sphere = new THREE.SphereGeometry(1, 24, 16);
  const detailSphere = new THREE.SphereGeometry(1, 16, 10);
  function ellipsoid(parent, name, material, position, scale, geometry = detailSphere) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.name = name;
    mesh.position.set(...position);
    mesh.scale.set(...scale);
    parent.add(mesh);
    return mesh;
  }

  ellipsoid(head, 'NeutralHead', skin, [0, 0.06, -0.025], [0.235, 0.29, 0.17], sphere);
  ellipsoid(jaw, 'LowerFace', skin, [0, -0.205, 0.007], [0.17, 0.125, 0.12], sphere);
  // Connect the lip surfaces to the face in profile without filling the oral gap.
  ellipsoid(head, 'UpperMouthSupport', skin, [0, -0.062, 0.12], [0.125, 0.035, 0.115]);
  ellipsoid(jaw, 'LowerMouthSupport', skin, [0, -0.122, 0.165], [0.125, 0.035, 0.11]);
  ellipsoid(head, 'Nose', skin, [0, 0.025, 0.15], [0.032, 0.049, 0.045]);
  ellipsoid(head, 'LeftEyeMarker', dark, [-0.079, 0.112, 0.126], [0.03, 0.012, 0.009]);
  ellipsoid(head, 'RightEyeMarker', dark, [0.079, 0.112, 0.126], [0.03, 0.012, 0.009]);
  const cavity = ellipsoid(head, 'MouthCavity', dark, [0, -0.106, 0.17], [0.086, 0.005, 0.012]);
  const upperLip = ellipsoid(head, 'UpperLip', lipsMaterial, [0, -0.096, 0.204], [0.098, 0.012, 0.02]);
  const lowerLip = ellipsoid(jaw, 'LowerLip', lipsMaterial, [0, -0.095, 0.249], [0.098, 0.012, 0.017]);
  // An actual opaque closure surface plus tooth visibility gating guarantees
  // that the rest pose never exposes a gold strip, even at oblique angles.
  const closure = ellipsoid(head, 'ClosedLipSeal', lipsMaterial, [0, -0.105, 0.215], [0.09, 0.008, 0.01]);

  const upper = new THREE.Group();
  upper.name = 'UpperGrillz';
  head.add(upper);
  const lower = new THREE.Group();
  lower.name = 'LowerGrillz';
  jaw.add(lower);

  // One small, bevelled cap geometry is shared by all sixteen teeth.
  const outline = new THREE.Shape();
  const w = 0.0155, h = 0.024, r = 0.0025;
  outline.moveTo(-w / 2 + r, -h / 2);
  outline.lineTo(w / 2 - r, -h / 2);
  outline.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  outline.lineTo(w / 2, h / 2 - r);
  outline.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  outline.lineTo(-w / 2 + r, h / 2);
  outline.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  outline.lineTo(-w / 2, -h / 2 + r);
  outline.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const cap = new THREE.ExtrudeGeometry(outline, {
    depth: 0.008, bevelEnabled: true, bevelThickness: 0.001,
    bevelSize: 0.001, bevelSegments: 1, steps: 1, curveSegments: 2,
  });
  cap.translate(0, 0, -0.004);
  for (let i = 0; i < 8; i++) {
    const x = (i - 3.5) * 0.0185;
    const z = 0.19 - 0.012 * Math.pow(Math.abs(x) / 0.065, 2);
    const top = new THREE.Mesh(cap, gold);
    top.name = `UpperCap${i + 1}`;
    top.position.set(x, -0.113, z);
    top.rotation.y = -x * 2.1;
    upper.add(top);
    const bottom = new THREE.Mesh(cap, gold);
    bottom.name = `LowerCap${i + 1}`;
    // Coordinates are relative to the mandibular hinge, never to Head.
    bottom.position.set(x, -0.087, z + 0.045);
    bottom.rotation.y = -x * 2.1;
    bottom.scale.y = 0.84;
    lower.add(bottom);
  }

  const maxAngle = THREE.MathUtils.degToRad(22);
  const closedThreshold = 0.025;
  const axis = new THREE.Vector3(1, 0, 0);
  const lowerLipInHead = new THREE.Vector3();
  const state = { jawOpen: 0, pucker: 0, close: 0, disposed: false, inputIssues: [] };
  function unit(value, label) {
    if (value === undefined) return 0;
    if (typeof value !== 'number' || !Number.isFinite(value)) {
      state.inputIssues.push(`${label}: non-finite or non-numeric input replaced by 0`);
      return 0;
    }
    return THREE.MathUtils.clamp(value, 0, 1);
  }
  function visibleThroughParents(object) {
    for (let node = object; node; node = node.parent) if (!node.visible) return false;
    return true;
  }
  function inspect() {
    const issues = [...state.inputIssues];
    if (upper.parent !== head) issues.push('UpperGrillz must be attached directly to Head');
    if (lower.parent !== jaw) issues.push('LowerGrillz must be attached directly to Jaw');
    if (jaw.parent !== head) issues.push('Jaw hinge must be attached to Head');
    const atRest = state.jawOpen <= closedThreshold;
    const teethVisible = [...upper.children, ...lower.children].some(visibleThroughParents);
    const teethVisibleClosed = atRest && teethVisible;
    if (teethVisibleClosed) issues.push('Gold teeth are visible in the closed pose');
    if (atRest && !closure.visible) issues.push('Closed lip seal is missing in the rest pose');
    if (Math.abs(jaw.rotation.x - state.jawOpen * maxAngle) > 1e-6) {
      issues.push('Jaw rotation differs from the bounded opening command');
    }
    if (state.disposed) issues.push('Rig has been disposed');
    return {
      jawOpen: state.jawOpen,
      jawAngleDegrees: THREE.MathUtils.radToDeg(jaw.rotation.x),
      pucker: state.pucker, close: state.close,
      upperParent: upper.parent?.name ?? null,
      lowerParent: lower.parent?.name ?? null,
      teethVisibleClosed, teethVisible, atRest, issues,
      note: 'Neutral diagnostic geometry; not a MASTER identity or certified lip sync.',
    };
  }
  function setPose(open, options = {}) {
    if (state.disposed) return inspect();
    state.inputIssues = [];
    options = options && typeof options === 'object' ? options : {};
    state.pucker = unit(options.pucker, 'pucker');
    state.close = unit(options.close, 'close');
    state.jawOpen = unit(open, 'open') * (1 - state.close);
    const atRest = state.jawOpen <= closedThreshold;
    jaw.rotation.set(state.jawOpen * maxAngle, 0, 0);
    const lipWidth = 0.098 * (1 - 0.12 * state.pucker);
    upperLip.scale.x = lowerLip.scale.x = lipWidth;
    upperLip.position.z = 0.204 + 0.012 * state.pucker;
    lowerLip.position.z = 0.249 + 0.012 * state.pucker;
    upperLip.position.y = -0.096 + 0.002 * state.jawOpen;
    lowerLipInHead.copy(lowerLip.position).applyAxisAngle(axis, jaw.rotation.x).add(jaw.position);
    cavity.position.y = (-0.105 + lowerLipInHead.y) * 0.5;
    // The lower teeth recede with the hinged jaw. Keep the cavity BEHIND them.
    cavity.position.z = Math.min(0.158, lowerLipInHead.z - 0.025);
    cavity.scale.set(
      0.086 * (1 - 0.08 * state.pucker),
      Math.max(0.004, Math.abs(lowerLipInHead.y + 0.105) * 0.52 + 0.006),
      0.012,
    );
    cavity.visible = !atRest;
    closure.visible = atRest;
    closure.scale.x = 0.09 * (1 - 0.12 * state.pucker);
    closure.position.z = 0.215 + 0.012 * state.pucker;
    upper.visible = lower.visible = !atRest;
    group.updateMatrixWorld(true);
    return inspect();
  }
  function dispose() {
    if (state.disposed) return;
    const geometries = new Set(), materials = new Set();
    group.traverse(node => {
      if (node.geometry) geometries.add(node.geometry);
      if (node.material) {
        (Array.isArray(node.material) ? node.material : [node.material]).forEach(m => materials.add(m));
      }
    });
    geometries.forEach(g => g.dispose());
    materials.forEach(m => m.dispose());
    group.removeFromParent();
    state.disposed = true;
  }
  setPose(0);
  return { group, setPose, inspect, dispose };
}
