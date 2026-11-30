export type CameraPoint = [number, number, number];
export type EditableCamera = {
  position: CameraPoint;
  target: CameraPoint;
  focalMm: number;
  [extra: string]: unknown;
};

function isPoint(value: unknown): value is CameraPoint {
  return Array.isArray(value) && value.length === 3 && value.every((coordinate) => typeof coordinate === "number" && Number.isFinite(coordinate));
}

/**
 * Edit a camera's base framing while preserving its relative animated path.
 * The existing offset from the base to the first key is intentional and stays
 * unchanged. No frame numbers, duration, or interpolation metadata are altered.
 * Pure browser/Worker helper; it never mutates either input.
 */
export function applyCameraEdit<T extends EditableCamera>(currentCamera: T, patch: Partial<T>): T {
  const next = { ...currentCamera, ...patch };
  const positionDelta = next.position.map((coordinate, index) => coordinate - currentCamera.position[index]);
  const targetDelta = next.target.map((coordinate, index) => coordinate - currentCamera.target[index]);
  const focalDelta = next.focalMm - currentCamera.focalMm;
  const keyframes = Array.isArray(patch.keyframes) ? patch.keyframes : currentCamera.keyframes;
  if (!Array.isArray(keyframes)) return next;
  return {
    ...next,
    keyframes: keyframes.map((entry: unknown) => {
      if (!entry || typeof entry !== "object" || Array.isArray(entry)) return entry;
      const key = entry as Record<string, unknown>;
      return {
        ...key,
        ...(isPoint(key.position) ? { position: key.position.map((coordinate, index) => coordinate + positionDelta[index]) } : {}),
        ...(isPoint(key.target) ? { target: key.target.map((coordinate, index) => coordinate + targetDelta[index]) } : {}),
        ...(typeof key.focalMm === "number" && Number.isFinite(key.focalMm) ? { focalMm: key.focalMm + focalDelta } : {}),
      };
    }),
  };
}
