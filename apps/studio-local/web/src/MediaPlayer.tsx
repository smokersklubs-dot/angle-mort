import { useEffect, useRef, useState, type CSSProperties } from "react";
import {
  Maximize,
  Play,
  Pause,
  SkipBack,
  SkipForward,
  Volume2,
  VolumeX,
  Film,
} from "lucide-react";
import { type Asset, type Clip, type Project, tc } from "./types";
import { IconButton } from "./ui";
import {
  sourceSeconds,
  fadeEnvelope,
  orderedActiveClips,
  cropMode,
} from "./editorLogic";
let audioContext: AudioContext | undefined;
const audioNodes = new WeakMap<
  HTMLMediaElement,
  { source: MediaElementAudioSourceNode; gain: GainNode }
>();
function context() {
  audioContext ??= new AudioContext();
  return audioContext;
}
function mediaStyle(clip: Clip, frame: number, aspect: number): CSSProperties {
  const c = clip.color || {},
    fade = fadeEnvelope(clip, frame);
  return {
    objectFit: cropMode(clip, aspect),
    objectPosition: `${(clip.crop?.x ?? 0.5) * 100}% ${(clip.crop?.y ?? 0.5) * 100}%`,
    filter: `contrast(${c.contrast ?? 1}) brightness(${Math.max(0, 1 + (c.brightness || 0))}) saturate(${c.saturation ?? 1}) brightness(${fade})`,
  };
}
function SyncedMedia({
  clip,
  asset,
  frame,
  fps,
  playing,
  audio,
  gain = 0,
  monitorMuted,
  onError,
  aspect,
}: {
  clip: Clip;
  asset: Asset;
  frame: number;
  fps: number;
  playing: boolean;
  audio: boolean;
  gain?: number;
  monitorMuted: boolean;
  onError: (message: string) => void;
  aspect: number;
}) {
  const ref = useRef<HTMLVideoElement & HTMLAudioElement>(null),
    nodes = useRef<{
      source: MediaElementAudioSourceNode;
      gain: GainNode;
    } | null>(null),
    lastError = useRef("");
  const time = sourceSeconds(clip, frame, fps),
    url = asset.url;
  useEffect(() => {
    const el = ref.current;
    if (!el || !audio) return;
    try {
      const ctx = context();
      let entry = audioNodes.get(el);
      if (!entry) {
        entry = {
          source: ctx.createMediaElementSource(el),
          gain: ctx.createGain(),
        };
        audioNodes.set(el, entry);
      }
      const { source, gain } = entry;
      source.connect(gain);
      gain.connect(ctx.destination);
      nodes.current = entry;
      return () => {
        source.disconnect();
        gain.disconnect();
        nodes.current = null;
      };
    } catch (e) {
      onError("Mélange audio Web Audio indisponible : " + String(e));
    }
  }, [audio, url, onError]);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const sync = () => {
      if (
        Number.isFinite(time) &&
        Math.abs(el.currentTime - time) > (playing ? 1 / fps : 0.005)
      ) {
        try {
          el.currentTime = Math.max(0, time);
        } catch {}
      }
    };
    sync();
    el.addEventListener("loadedmetadata", sync, { once: true });
    return () => el.removeEventListener("loadedmetadata", sync);
  }, [time, playing, url, fps]);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.playbackRate = clip.speed || 1;
    el.muted = !audio || monitorMuted;
    const value =
      Math.pow(10, (gain + (clip.gainDb || 0)) / 20) *
      fadeEnvelope(clip, frame);
    if (nodes.current) {
      el.volume = 1;
      nodes.current.gain.gain.value = value;
    } else el.volume = audio ? Math.max(0, Math.min(1, value)) : 0;
  }, [audio, gain, clip, frame, monitorMuted]);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (playing) {
      if (audio)
        void context()
          .resume()
          .catch((e) => onError(e.message));
      el.play().catch((e) => {
        if (e.name !== "AbortError" && lastError.current !== e.message) {
          lastError.current = e.message;
          onError("Lecture audio/vidéo : " + e.message);
        }
      });
    } else el.pause();
    return () => el.pause();
  }, [playing, url, onError, audio]);
  const common = {
    ref,
    src: url,
    preload: "auto",
    onError: () => onError("Média illisible : " + asset.label),
  };
  if (audio) return <audio {...common} />;
  return (
    <div className="media-layer">
      <video
        {...common}
        playsInline
        muted
        style={mediaStyle(clip, frame, aspect)}
      />
    </div>
  );
}
export function MediaPlayer({
  project,
  assets,
  frame,
  setFrame,
  playing,
  setPlaying,
  aspect,
  setAspect,
  onError,
}: {
  project: Project;
  assets: Asset[];
  frame: number;
  setFrame: (f: number) => void;
  playing: boolean;
  setPlaying: (v: boolean) => void;
  aspect: number;
  setAspect: (v: number) => void;
  onError: (m: string) => void;
}) {
  const wrapper = useRef<HTMLDivElement>(null);
  const [muted, setMuted] = useState(false);
  const byId = new Map(assets.map((a) => [a.id, a]));
  const videos = orderedActiveClips(project, frame, "video")
    .map(({ clip }) => ({ clip, asset: byId.get(clip.assetId) }))
    .filter((v) => v.asset);
  const audios = orderedActiveClips(project, frame, "audio")
    .map(({ clip, track }) => ({
      clip,
      asset: byId.get(clip.assetId),
      gain: track.gainDb,
    }))
    .filter((v) => v.asset);
  const currentShot = project.shots.find(
      (s) => frame >= s.startFrame && frame < s.endFrame,
    ),
    hasColor = videos.some(
      (v) => v.clip.color && Object.keys(v.clip.color).length,
    );
  return (
    <div className="monitor">
      <div className="monitor-toolbar">
        <span>
          <i className="live-dot" /> MONITEUR PROGRAMME
        </span>
        <span>
          {currentShot?.id || "Timeline"} <em>·</em> {project.fps} i/s
        </span>
        <div className="segmented small">
          <button
            onClick={() => setAspect(16 / 9)}
            className={aspect > 1 ? "active" : ""}
          >
            16:9
          </button>
          <button
            onClick={() => setAspect(9 / 16)}
            className={aspect < 1 ? "active" : ""}
          >
            9:16
          </button>
        </div>
      </div>
      <div className="monitor-canvas" ref={wrapper}>
        <div
          className={"screen " + (aspect < 1 ? "portrait" : "")}
          style={{ aspectRatio: aspect }}
        >
          {videos.map(({ clip, asset }) =>
            asset?.kind === "image" ? (
              <div key={clip.id} className="media-layer">
                <img
                  src={asset.url}
                  alt={asset.label}
                  style={mediaStyle(clip, frame, aspect)}
                />
              </div>
            ) : (
              <SyncedMedia
                key={clip.id}
                clip={clip}
                asset={asset!}
                frame={frame}
                fps={project.fps}
                playing={playing}
                audio={false}
                monitorMuted={muted}
                onError={onError}
                aspect={aspect}
              />
            ),
          )}
          {!videos.length && (
            <div className="no-frame">
              <Film size={34} />
              <strong>Aucun média sur cette image</strong>
              <span>Ajoutez une prise à la timeline pour la monter.</span>
              <small>Les zones vides seront noires à l’export.</small>
            </div>
          )}
          {audios.map(({ clip, asset, gain }) => (
            <SyncedMedia
              key={clip.id}
              clip={clip}
              asset={asset!}
              frame={frame}
              fps={project.fps}
              playing={playing}
              audio
              gain={gain}
              monitorMuted={muted}
              onError={onError}
              aspect={aspect}
            />
          ))}
        </div>
        <span
          className="monitor-tag"
          title="Aperçu HTML5 temps réel. Dérive corrigée au-delà d’une image ; l’export court sert de référence pour contrôler la synchronisation bouche/voix."
        >
          {videos.length
            ? "MÉDIA RÉEL · APERÇU TEMPS RÉEL"
            : "MONTAGE À COMPLÉTER"}
          {hasColor ? " · COULEUR APPROXIMÉE" : ""}
          {aspect < 1 ? " · RECADRAGE VERTICAL" : ""}
        </span>
      </div>
      <div className="transport">
        <div className="timecode">
          {tc(frame, project.fps, true)}{" "}
          <span>/ {tc(project.totalFrames, project.fps, true)}</span>
        </div>
        <div className="transport-main">
          <IconButton
            title="Image précédente"
            onClick={() => {
              setPlaying(false);
              setFrame(Math.max(0, frame - 1));
            }}
          >
            <SkipBack size={16} />
          </IconButton>
          <IconButton
            title={playing ? "Pause" : "Lecture"}
            onClick={() => {
              if (!playing) void context().resume();
              setPlaying(!playing);
            }}
            className="play-button"
          >
            {playing ? <Pause size={21} /> : <Play size={21} />}
          </IconButton>
          <IconButton
            title="Image suivante"
            onClick={() => {
              setPlaying(false);
              setFrame(Math.min(project.totalFrames - 1, frame + 1));
            }}
          >
            <SkipForward size={16} />
          </IconButton>
        </div>
        <div className="row">
          <IconButton
            title={
              muted
                ? "Réactiver le son du moniteur"
                : "Couper le son du moniteur"
            }
            active={muted}
            onClick={() => setMuted(!muted)}
          >
            {muted ? <VolumeX size={16} /> : <Volume2 size={16} />}
          </IconButton>
          <IconButton
            title="Plein écran"
            onClick={() =>
              wrapper.current
                ?.requestFullscreen()
                .catch((e) => onError(e.message))
            }
          >
            <Maximize size={16} />
          </IconButton>
        </div>
      </div>
    </div>
  );
}
export function SourcePlayer({
  asset,
  inFrame = 0,
  fps = 24,
}: {
  asset?: Asset;
  inFrame?: number;
  fps?: number;
}) {
  const ref = useRef<HTMLVideoElement>(null);
  useEffect(() => {
    if (ref.current) ref.current.currentTime = inFrame / fps;
  }, [asset?.id, inFrame, fps]);
  if (!asset)
    return <div className="source-empty">Aucun média sélectionné</div>;
  return (
    <div className="source-player">
      {asset.kind === "video" ? (
        <video
          ref={ref}
          controls
          preload="metadata"
          src={asset.url}
          onLoadedMetadata={() => {
            if (ref.current) ref.current.currentTime = inFrame / fps;
          }}
        />
      ) : asset.kind === "audio" ? (
        <div className="audio-source">
          <Volume2 />
          <strong>{asset.label}</strong>
          <audio src={asset.url} controls preload="metadata" />
        </div>
      ) : asset.kind === "image" ? (
        <img src={asset.url} alt={asset.label} />
      ) : (
        <div className="source-empty">
          {asset.label}
          <a className="button" href={asset.url} download>
            Télécharger le fichier
          </a>
        </div>
      )}
    </div>
  );
}
