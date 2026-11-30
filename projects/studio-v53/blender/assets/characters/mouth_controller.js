// Shared pose equations for the V53 Blender-exported neutral proxies.
// Technical geometry only: no MASTER likeness or approved phoneme alignment.
export function setProxyMouth(root, name, openness = 0, pucker = 0) {
  const a = Math.max(0, Math.min(1, Number(openness) || 0));
  const p = Math.max(0, Math.min(1, Number(pucker) || 0));
  const q = .52;
  const find = suffix => root.getObjectByName(`${name}_${suffix}`);
  const jaw = find('Jaw'), upper = find('UpperLip'), lower = find('LowerLip');
  const seal = find('ClosedLipSeal'), cavity = find('MouthCavity');
  if (![jaw, upper, lower, seal, cavity].every(Boolean)) return false;
  const angle = 22 * Math.PI / 180 * a;
  jaw.rotation.x = angle;
  upper.scale.x = lower.scale.x = .098 * q * (1 - .12 * p);
  upper.position.set(0, (-.096 + .002 * a) * q, (.204 + .012 * p) * q);
  lower.position.set(0, -.095 * q, (.249 + .012 * p) * q);
  const closing = Math.max(.001, 1 - Math.min(1, a / .07));
  seal.scale.set(.115 * q * (1 - .12 * p) * closing, .022 * q * closing, .065 * q * closing);
  seal.position.set(0, -.105 * q, (.195 + .012 * p) * q);
  const ly = -.095 * q, lz = (.249 + .012 * p) * q;
  const lowerY = ly * Math.cos(angle) - lz * Math.sin(angle) - .018 * q;
  const lowerZ = ly * Math.sin(angle) + lz * Math.cos(angle) - .045 * q;
  cavity.position.set(0, (-.105 * q + lowerY) / 2, Math.min(.158 * q, lowerZ - .025 * q));
  cavity.scale.y = Math.max(.004 * q, Math.abs(lowerY + .105 * q) * .52 + .006 * q);
  root.updateMatrixWorld(true);
  return true;
}

export function setProxySeated(root, name, seated) {
  const find = suffix => root.getObjectByName(`${name}_${suffix}`);
  for (const side of ['L', 'R']) {
    const hip = find(`Hip_${side}`), knee = find(`Knee_${side}`);
    if (hip) hip.rotation.x = seated ? -Math.PI / 2 : 0;
    if (knee) knee.rotation.x = seated ? Math.PI / 2 : 0;
  }
  const body = find('Body');
  if (body) body.position.y = seated ? -.18 : 0;
}

// The rear-seat cameras intersect the simple front headrests. This explicit
// technical cutaway keeps their view usable while retaining all four seats.
export function setVehicleCutaway(setRoot, shot) {
  const cut = shot?.setId === 'utilitaire'
    && ['utilitaire_M', 'utilitaire_D'].includes(shot?.camera?.id);
  setRoot.traverse(node => {
    if (node.name.includes('Headrest') && node.position.z > 0) node.visible = !cut;
  });
}
