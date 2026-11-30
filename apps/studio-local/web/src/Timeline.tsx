import { memo, useEffect, useRef, useState } from "react";
import {
  Scissors,
  Trash2,
  Volume2,
  VolumeX,
  ZoomIn,
  ZoomOut,
  ChevronDown,
  Plus,
  Lock,
} from "lucide-react";
import { type Project, type Asset, type Clip, type Command, tc } from "./types";
import { sourceWave } from "./editorLogic";
import { IconButton } from "./ui";
const waveformCache = new Map<string, number[]>();
const Wave = memo(function Wave({
  url,
  clip,
  fps,
  duration,
}: {
  url?: string;
  clip: Clip;
  fps: number;
  duration: number;
}) {
  const [peaks, setPeaks] = useState<number[]>(
    url ? waveformCache.get(url) || [] : [],
  );
  useEffect(() => {
    if (!url) return;
    let live = true;
    if (waveformCache.has(url)) {
      setPeaks(waveformCache.get(url)!);
      return;
    }
    fetch(url)
      .then((r) => r.json())
      .then((d) => {
        const p = d.peaks || [];
        waveformCache.set(url, p);
        if (live) setPeaks(p);
      })
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [url]);
  if (!peaks.length) return <span className="audio-line" />;
  const trimmed = sourceWave(peaks, clip, fps, duration);
  const p = trimmed.filter(
    (_, i) => i % Math.max(1, Math.floor(trimmed.length / 300)) === 0,
  );
  return (
    <svg
      className="wave"
      viewBox={`0 0 ${p.length * 2} 30`}
      preserveAspectRatio="none"
      aria-hidden
    >
      {p.map((v, i) => (
        <path key={i} d={`M${i * 2},${15 - v * 14}v${v * 28}`} />
      ))}
    </svg>
  );
});
export const Timeline = memo(function Timeline({
  project,
  assets,
  frame,
  setFrame,
  selectedId,
  onSelect,
  command,
  playing,
  onPlay,
  onAdd,
}: {
  project: Project;
  assets: Asset[];
  frame: number;
  setFrame: (f: number) => void;
  selectedId: string;
  onSelect: (id: string) => boolean;
  command: Command;
  playing: boolean;
  onPlay: () => void;
  onAdd: () => void;
}) {
  const [zoom, setZoom] = useState(4);
  const [drag, setDrag] = useState<{
    id: string;
    start: number;
    client: number;
    next: number;
  } | null>(null);
  const scroll = useRef<HTMLDivElement>(null);
  const scale = zoom / project.fps;
  const width = Math.max(850, project.totalFrames * scale);
  const selected = project.timeline.clips.find((c) => c.id === selectedId);
  const step = zoom >= 16 ? 5 : zoom >= 6 ? 10 : 30;
  const seek = (e: React.PointerEvent<HTMLElement>) => {
    if ((e.target as HTMLElement).closest(".timeline-clip,.track-label"))
      return;
    const rect = e.currentTarget.getBoundingClientRect();
    setFrame(
      Math.min(
        project.totalFrames - 1,
        Math.max(0, Math.round((e.clientX - rect.left) / scale)),
      ),
    );
  };
  const startDrag = (e: React.PointerEvent, clip: Clip) => {
    if (e.button !== 0) return;
    e.stopPropagation();
    if (!onSelect(clip.id)) return;
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    setDrag({
      id: clip.id,
      start: clip.startFrame,
      client: e.clientX,
      next: clip.startFrame,
    });
  };
  const moveDrag = (e: React.PointerEvent) => {
    if (drag)
      setDrag({
        ...drag,
        next: Math.min(
          project.totalFrames - (selected?.durationFrames || 1),
          Math.max(
            0,
            Math.round(drag.start + (e.clientX - drag.client) / scale),
          ),
        ),
      });
  };
  const endDrag = () => {
    if (drag && drag.start !== drag.next)
      void command("timeline.clip.update", {
        clipId: drag.id,
        patch: { startFrame: drag.next },
      });
    setDrag(null);
  };
  return (
    <section className="timeline" aria-label="Timeline multipiste">
      <div className="timeline-toolbar">
        <div className="row">
          <strong>MONTAGE</strong>
          <span className="count">{project.timeline.clips.length} clips</span>
          <IconButton
            title="Découper le clip à la tête de lecture"
            disabled={
              !selected ||
              frame <= selected.startFrame ||
              frame >= selected.startFrame + selected.durationFrames
            }
            onClick={() =>
              selected &&
              void command("timeline.clip.split", {
                clipId: selected.id,
                frame,
              })
            }
          >
            <Scissors size={15} />
          </IconButton>
          <IconButton
            title="Retirer le clip du montage"
            disabled={!selected}
            onClick={() =>
              selected &&
              void command("timeline.clip.remove", { clipId: selected.id })
            }
          >
            <Trash2 size={15} />
          </IconButton>
          <button className="text-button" onClick={onAdd}>
            <Plus size={14} /> Ajouter un média
          </button>
        </div>
        <div className="row">
          <span className="muted hint">
            Glisser pour déplacer · Espace pour lire
          </span>
          <IconButton
            title="Dézoomer la timeline"
            onClick={() => setZoom((z) => Math.max(1, z / 1.5))}
          >
            <ZoomOut size={15} />
          </IconButton>
          <input
            aria-label="Zoom de la timeline"
            type="range"
            min="1"
            max="40"
            step=".5"
            value={zoom}
            onChange={(e) => setZoom(Number(e.target.value))}
          />
          <IconButton
            title="Zoomer la timeline"
            onClick={() => setZoom((z) => Math.min(40, z * 1.5))}
          >
            <ZoomIn size={15} />
          </IconButton>
          <button
            className="text-button"
            onClick={() => {
              if (scroll.current)
                scroll.current.scrollLeft = Math.max(
                  0,
                  frame * scale - scroll.current.clientWidth / 2,
                );
            }}
          >
            Suivre la tête
          </button>
        </div>
      </div>
      <div className="timeline-scroll" ref={scroll}>
        <div className="timeline-inner" style={{ width: width + 138 }}>
          <div className="ruler-row">
            <div className="track-label ruler-label">
              <span>{project.fps} i/s</span>
              <Lock size={11} />
            </div>
            <div className="ruler" style={{ width }} onPointerDown={seek}>
              {Array.from(
                {
                  length:
                    Math.ceil(project.totalFrames / project.fps / step) + 1,
                },
                (_, i) => (
                  <span key={i} style={{ left: i * step * zoom }}>
                    {tc(i * step * project.fps, project.fps).slice(0, 5)}
                  </span>
                ),
              )}
              {project.chapters.map((c) => (
                <i
                  key={c.id}
                  title={c.title}
                  style={{ left: c.startFrame * scale }}
                />
              ))}
            </div>
          </div>
          {project.timeline.tracks.map((track) => (
            <div
              key={track.id}
              className={
                "track-row " + track.kind + (track.muted ? " muted-track" : "")
              }
            >
              <div className="track-label">
                <b>{track.id}</b>
                <span title={track.name}>{track.name}</span>
                <IconButton
                  title={
                    track.muted
                      ? "Activer " + track.name
                      : "Couper " + track.name
                  }
                  onClick={() =>
                    void command("timeline.track.update", {
                      trackId: track.id,
                      patch: { muted: !track.muted },
                    })
                  }
                >
                  {track.muted ? <VolumeX size={12} /> : <Volume2 size={12} />}
                </IconButton>
              </div>
              <div
                className="track-area"
                style={{ width }}
                onPointerDown={seek}
              >
                {project.timeline.clips
                  .filter((c) => c.trackId === track.id)
                  .map((clip) => {
                    const asset = assets.find((a) => a.id === clip.assetId);
                    return (
                      <button
                        key={clip.id}
                        title={`${clip.label} · ${tc(clip.startFrame, project.fps)} · ${tc(clip.durationFrames, project.fps)}`}
                        className={
                          "timeline-clip " +
                          (selectedId === clip.id ? "selected " : "") +
                          (clip.muted ? "clip-muted" : "")
                        }
                        style={{
                          left:
                            (drag?.id === clip.id
                              ? drag.next
                              : clip.startFrame) * scale,
                          width: Math.max(5, clip.durationFrames * scale),
                        }}
                        onPointerDown={(e) => startDrag(e, clip)}
                        onPointerMove={moveDrag}
                        onPointerUp={endDrag}
                        onPointerCancel={() => setDrag(null)}
                        onDoubleClick={() => setFrame(clip.startFrame)}
                      >
                        {track.kind === "video" && asset?.thumbnailUrl && (
                          <img src={asset.thumbnailUrl} alt="" />
                        )}
                        {track.kind === "audio" && (
                          <Wave
                            url={asset?.waveformUrl}
                            clip={clip}
                            fps={project.fps}
                            duration={asset?.metadata?.duration || 0}
                          />
                        )}
                        <span>{clip.label || asset?.label || "Clip"}</span>
                        <i className="clip-edge start" />
                        <i className="clip-edge end" />
                      </button>
                    );
                  })}
              </div>
            </div>
          ))}
          <div className="playhead" style={{ left: 138 + frame * scale }}>
            <ChevronDown size={17} />
          </div>
        </div>
      </div>
      <div className="timeline-footer">
        <span>
          <i className="live-dot" /> Sauvegarde locale versionnée
        </span>
        <span>
          {tc(frame, project.fps)} <em>·</em>{" "}
          {Math.round((frame / project.fps) * 100) / 100} s
        </span>
        <button className="text-button" onClick={onPlay}>
          {playing ? "Mettre en pause" : "Lire le montage"}
        </button>
      </div>
    </section>
  );
});
