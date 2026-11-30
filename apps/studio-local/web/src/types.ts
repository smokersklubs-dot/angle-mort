export type Any = Record<string, any>;
export interface Asset extends Any {
  id: string;
  label: string;
  kind: string;
  url: string;
  metadata: Any;
  sizeBytes: number;
  thumbnailUrl?: string;
  waveformUrl?: string;
}
export interface Clip extends Any {
  id: string;
  trackId: string;
  assetId: string;
  label: string;
  startFrame: number;
  inFrame: number;
  durationFrames: number;
  gainDb: number;
  speed: number;
  muted: boolean;
  shotId?: string;
}
export interface Track extends Any {
  id: string;
  name: string;
  kind: string;
  muted: boolean;
  gainDb: number;
}
export interface Project extends Any {
  id: string;
  title: string;
  fps: number;
  totalFrames: number;
  chapters: Any[];
  sets: Any[];
  characters: Any[];
  shots: Any[];
  timeline: { tracks: Track[]; clips: Clip[] };
  voices: Any[];
  missions: Any[];
}
export interface StudioState {
  project: Project;
  revision: number;
  assets: Asset[];
  jobs: Any[];
  revisions: Any[];
  diagnostics: Any;
}
export type Command = (type: string, payload: Any) => Promise<boolean>;
export type StartJob = (type: string, params?: Any) => Promise<void>;
export type View =
  | "montage"
  | "stage"
  | "voices"
  | "takes"
  | "missions"
  | "history"
  | "exports"
  | "connections";
export const names: Record<string, string> = {
  marvin: "Marvin",
  carla: "Carla",
  ji: "Ji",
  dylan: "Dylan",
};
export const uid = (prefix = "id") =>
  prefix + "_" + crypto.randomUUID().slice(0, 12);
export function tc(frame: number, fps = 24, full = false) {
  const f = Math.max(0, Math.floor(frame));
  const s = Math.floor(f / fps);
  return (
    (full ? String(Math.floor(s / 3600)).padStart(2, "0") + ":" : "") +
    String(Math.floor(s / 60) % 60).padStart(2, "0") +
    ":" +
    String(s % 60).padStart(2, "0") +
    ":" +
    String(f % fps).padStart(2, "0")
  );
}
export function seconds(frame: number, fps = 24) {
  return Math.round((frame / fps) * 1000) / 1000;
}
export function bytes(n = 0) {
  return n > 1e9
    ? (n / 1e9).toFixed(2) + " Go"
    : n > 1e6
      ? (n / 1e6).toFixed(1) + " Mo"
      : Math.round(n / 1000) + " Ko";
}
export function assetDuration(a?: Asset, fps = 24) {
  return Math.max(1, Math.round((a?.metadata?.duration || 5) * fps));
}
export function download(
  data: Blob | string,
  name: string,
  type = "application/json",
) {
  const url = URL.createObjectURL(
    data instanceof Blob ? data : new Blob([data], { type }),
  );
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
export function cameraPatch(current: Any, patch: Any) {
  const out = { ...current, ...patch };
  if (current.keyframes?.length) {
    out.keyframes = current.keyframes.map((k: Any) => ({
      ...k,
      ...(patch.position
        ? {
            position: (k.position || current.position).map(
              (v: number, i: number) =>
                v + patch.position[i] - current.position[i],
            ),
          }
        : {}),
      ...(patch.target
        ? {
            target: (k.target || current.target).map(
              (v: number, i: number) => v + patch.target[i] - current.target[i],
            ),
          }
        : {}),
      ...(patch.focalMm
        ? {
            focalMm:
              (k.focalMm || current.focalMm) + patch.focalMm - current.focalMm,
          }
        : {}),
    }));
  }
  return out;
}
export function movePosition(object: Any, position: number[]) {
  const delta = position.map((n, i) => n - object.position[i]);
  return {
    ...object,
    position,
    keyframes: object.keyframes?.map((k: Any) => ({
      ...k,
      position: k.position?.map((n: number, i: number) => n + delta[i]),
    })),
  };
}
export const titleStatus: Record<string, string> = {
  queued: "En attente",
  running: "En cours",
  completed: "Terminé",
  failed: "Échec",
  cancelled: "Annulé",
  working: "En cours",
  review: "À revoir",
  done: "Terminé",
  received: "Reçue",
  selected: "Retenue",
  rejected: "Écartée",
  existing_edit: "Montage existant",
  draft_preproduction: "Préproduction",
  approved: "Approuvée",
  draft: "Proposée",
};
