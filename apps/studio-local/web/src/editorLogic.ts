import type { Any, Clip, Project } from "./types";
const clipFields = new Set([
  "trackId",
  "assetId",
  "label",
  "startFrame",
  "inFrame",
  "durationFrames",
  "gainDb",
  "speed",
  "muted",
  "shotId",
  "crop",
  "fadeInFrames",
  "fadeOutFrames",
  "color",
]);
export function clipPatch(clip: Clip): Any {
  return Object.fromEntries(
    Object.entries(clip).filter(([k]) => clipFields.has(k)),
  );
}
export function sourceSeconds(clip: Clip, frame: number, fps: number) {
  return (clip.inFrame + (frame - clip.startFrame) * (clip.speed || 1)) / fps;
}
export function fadeEnvelope(clip: Clip, frame: number) {
  const local = frame - clip.startFrame,
    clamp = (n: number) => Math.max(0, Math.min(1, n));
  return (
    (clip.fadeInFrames ? clamp(local / clip.fadeInFrames) : 1) *
    (clip.fadeOutFrames
      ? clamp((clip.durationFrames - local) / clip.fadeOutFrames)
      : 1)
  );
}
export function orderedActiveClips(
  project: Project,
  frame: number,
  kind: string,
) {
  return project.timeline.tracks
    .filter((t) => t.kind === kind && !t.muted)
    .flatMap((track) =>
      project.timeline.clips
        .filter(
          (c) =>
            c.trackId === track.id &&
            !c.muted &&
            frame >= c.startFrame &&
            frame < c.startFrame + c.durationFrames,
        )
        .sort(
          (a, b) =>
            a.startFrame - b.startFrame ||
            (a.id < b.id ? -1 : a.id > b.id ? 1 : 0),
        )
        .map((clip) => ({ track, clip })),
    );
}
export function cropMode(clip: Clip, aspect: number) {
  return aspect < 1
    ? "cover"
    : clip.crop?.mode === "fill"
      ? "cover"
      : "contain";
}
export function sourceWave(
  peaks: number[],
  clip: Clip,
  fps: number,
  durationSeconds: number,
) {
  if (!peaks.length || durationSeconds <= 0) return [];
  const from = Math.max(
    0,
    Math.floor((clip.inFrame / fps / durationSeconds) * peaks.length),
  );
  const to = Math.min(
    peaks.length,
    Math.ceil(
      ((clip.inFrame + clip.durationFrames * (clip.speed || 1)) /
        fps /
        durationSeconds) *
        peaks.length,
    ),
  );
  return peaks.slice(from, to);
}
