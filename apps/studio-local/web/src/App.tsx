import {
  lazy,
  Suspense,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import {
  Film,
  Box,
  Mic,
  Layers,
  ClipboardList,
  History,
  Settings,
  Download,
  Upload,
  Search,
  Plus,
  ChevronRight,
  ChevronDown,
  X,
  Check,
  AlertTriangle,
  LoaderCircle,
  FolderOpen,
  FileJson,
  Clapperboard,
  PanelRightClose,
  PanelRightOpen,
  RefreshCw,
  Play,
  Pause,
  Keyboard,
  Link,
} from "lucide-react";
import { api, ApiError, connect, upload } from "./api";
import {
  type Any,
  type Asset,
  type Clip,
  type Project,
  type StudioState,
  type View,
  type Command,
  type StartJob,
  uid,
  tc,
  bytes,
  assetDuration,
  download,
} from "./types";
import { IconButton, Empty, Field, NumberField, Pill, AssetIcon } from "./ui";
import { MediaPlayer, SourcePlayer } from "./MediaPlayer";
import { Timeline } from "./Timeline";
import {
  ClipInspector,
  AssetInspector,
  ShotInspector,
  NoInspector,
  type Dirty,
} from "./editors";
import {
  VoicesPanel,
  TakesPanel,
  MissionsPanel,
  HistoryPanel,
  ExportsPanel,
  ConnectionsPanel,
} from "./ProductionPanels";
const StageWorkspace = lazy(() => import("./StageWorkspace"));
const nav: { id: View; name: string; icon: typeof Film }[] = [
  { id: "montage", name: "Montage", icon: Film },
  { id: "stage", name: "Plateau 3D", icon: Box },
  { id: "takes", name: "Prises", icon: Layers },
  { id: "voices", name: "Voix", icon: Mic },
  { id: "missions", name: "Missions", icon: ClipboardList },
  { id: "history", name: "Historique", icon: History },
  { id: "exports", name: "Exports", icon: Download },
  { id: "connections", name: "Connexions", icon: Settings },
];

function Modal({
  title,
  onClose,
  children,
  wide = false,
}: {
  title: string;
  onClose: () => void;
  children: React.ReactNode;
  wide?: boolean;
}) {
  const root = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const prev = document.activeElement as HTMLElement;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      if (e.key === "Tab" && root.current) {
        const els = Array.from(
          root.current.querySelectorAll<HTMLElement>(
            "button:not(:disabled),input,select,textarea,a[href]",
          ),
        );
        if (!els.length) return;
        const first = els[0],
          last = els.at(-1)!;
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault();
          last.focus();
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault();
          first.focus();
        }
      }
    };
    document.addEventListener("keydown", onKey);
    root.current?.querySelector<HTMLElement>("button,input")?.focus();
    return () => {
      document.removeEventListener("keydown", onKey);
      prev?.focus();
    };
  }, [onClose]);
  return (
    <div
      className="modal-backdrop"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
    >
      <div
        className={"modal " + (wide ? "wide" : "")}
        role="dialog"
        aria-modal="true"
        aria-label={title}
        ref={root}
      >
        <header>
          <h2>{title}</h2>
          <IconButton title="Fermer la fenêtre" onClick={onClose}>
            <X size={19} />
          </IconButton>
        </header>
        {children}
      </div>
    </div>
  );
}
function AddClipModal({
  asset,
  project,
  frame,
  initialTrack,
  initialStart,
  initialDuration,
  initialIn = 0,
  onClose,
  onAdd,
}: {
  asset: Asset;
  project: Project;
  frame: number;
  initialTrack?: string;
  initialStart?: number;
  initialDuration?: number;
  initialIn?: number;
  onClose: () => void;
  onAdd: (c: Clip, audio: boolean) => Promise<void>;
}) {
  const kind = asset.kind === "audio" ? "audio" : "video",
    tracks = project.timeline.tracks.filter((t) => t.kind === kind);
  const [track, setTrack] = useState(initialTrack || tracks[0]?.id || ""),
    [start, setStart] = useState(initialStart ?? frame),
    [duration, setDuration] = useState(
      initialDuration ??
        Math.min(
          assetDuration(asset, project.fps),
          project.totalFrames - frame,
        ),
    ),
    [inFrame, setInFrame] = useState(initialIn),
    [includeAudio, setIncludeAudio] = useState(false),
    [busy, setBusy] = useState(false);
  const isAudio =
    project.timeline.tracks.find((t) => t.id === track)?.kind === "audio";
  return (
    <Modal title="Ajouter au montage" onClose={onClose}>
      <form
        className="modal-form"
        onSubmit={async (e) => {
          e.preventDefault();
          setBusy(true);
          await onAdd(
            {
              id: uid("clip"),
              assetId: asset.id,
              label: asset.label,
              trackId: track,
              startFrame: start,
              inFrame,
              durationFrames: duration,
              speed: 1,
              gainDb: 0,
              muted: false,
              fadeInFrames: 0,
              fadeOutFrames: 0,
              crop: { mode: "fit", x: 0.5, y: 0.5 },
            },
            includeAudio && !isAudio,
          );
          setBusy(false);
        }}
      >
        <div className="asset-summary">
          <AssetIcon asset={asset} />
          <strong>{asset.label}</strong>
          <span>{bytes(asset.sizeBytes)}</span>
        </div>
        <Field label="Piste">
          <select
            required
            value={track}
            onChange={(e) => setTrack(e.target.value)}
          >
            {project.timeline.tracks
              .filter(
                (t) =>
                  t.kind === kind ||
                  (asset.metadata?.hasAudio && t.kind === "audio"),
              )
              .map((t) => (
                <option key={t.id} value={t.id}>
                  {t.id} · {t.name}
                </option>
              ))}
          </select>
        </Field>
        <div className="two-cols">
          <NumberField
            label="Début timeline (images)"
            value={start}
            onChange={setStart}
            min={0}
            max={project.totalFrames - 1}
          />
          <NumberField
            label="Entrée source (images)"
            value={inFrame}
            onChange={setInFrame}
            min={0}
          />
          <NumberField
            label="Durée (images)"
            value={duration}
            onChange={setDuration}
            min={1}
            max={project.totalFrames - start}
          />
        </div>
        {asset.kind === "video" && asset.metadata?.hasAudio && !isAudio && (
          <label className="checkbox">
            <input
              type="checkbox"
              checked={includeAudio}
              onChange={(e) => setIncludeAudio(e.target.checked)}
            />{" "}
            Ajouter aussi le son sur la première piste audio
          </label>
        )}
        <p className="subtle">
          Un clip supplémentaire est ajouté sans remplacer les clips existants.
          Ajustez la piste et la plage pour éviter les superpositions.
        </p>
        <button className="button primary full" disabled={busy || !track}>
          {busy ? (
            <LoaderCircle className="spin" size={15} />
          ) : (
            <Plus size={15} />
          )}{" "}
          Ajouter {isAudio ? "l’audio" : "le média"}
        </button>
      </form>
    </Modal>
  );
}

export default function App() {
  const [state, setState] = useState<StudioState | null>(null),
    [bootError, setBootError] = useState(""),
    [view, setView] = useState<View>("montage"),
    [frame, setFrame] = useState(0),
    [playing, setPlaying] = useState(false),
    [aspect, setAspect] = useState(16 / 9),
    [selectedShotId, setSelectedShotId] = useState(""),
    [selectedClipId, setSelectedClipId] = useState(""),
    [selectedAssetId, setSelectedAssetId] = useState(""),
    [inspector, setInspector] = useState<"shot" | "clip" | "asset">("clip"),
    [showInspector, setShowInspector] = useState(true),
    [stageSelection, setStageSelection] = useState("marvin"),
    [libraryTab, setLibraryTab] = useState<"shots" | "assets">("shots"),
    [search, setSearch] = useState(""),
    [chapter, setChapter] = useState("all"),
    [assetFilter, setAssetFilter] = useState("all"),
    [toast, setToast] = useState<{ message: string; error?: boolean } | null>(
      null,
    ),
    [pendingRevision, setPendingRevision] = useState<number | null>(null),
    [busy, setBusy] = useState(false),
    [importOpen, setImportOpen] = useState(false),
    [importPath, setImportPath] = useState(""),
    [importing, setImporting] = useState(false),
    [importMessage, setImportMessage] = useState(""),
    [source, setSource] = useState<Asset | null>(null),
    [add, setAdd] = useState<{
      asset: Asset;
      track?: string;
      start?: number;
      duration?: number;
      inFrame?: number;
    } | null>(null),
    [help, setHelp] = useState(false);
  const stateRef = useRef(state),
    dirty = useRef(new Set<string>()),
    mutation = useRef(false),
    fileInput = useRef<HTMLInputElement>(null),
    mounted = useRef(true);
  stateRef.current = state;
  const notify = useCallback(
    (message: string, error = false) => setToast({ message, error }),
    [],
  );
  const onError = useCallback((m: string) => notify(m, true), [notify]);
  const onDirty: Dirty = useCallback((id, value) => {
    if (value) dirty.current.add(id);
    else dirty.current.delete(id);
  }, []);
  const refresh = useCallback(async (force = false) => {
    const incoming: StudioState = await api("/api/state");
    if (!mounted.current) return;
    const current = stateRef.current;
    if (current && incoming.revision < current.revision) return;
    if (
      current &&
      incoming.revision !== current.revision &&
      dirty.current.size &&
      !force
    ) {
      setPendingRevision(incoming.revision);
      const updated = {
        ...current,
        assets: incoming.assets,
        jobs: incoming.jobs,
        revisions: incoming.revisions,
        diagnostics: incoming.diagnostics,
      };
      stateRef.current = updated;
      setState(updated);
      return;
    }
    stateRef.current = incoming;
    setState(incoming);
    setPendingRevision(null);
  }, []);
  useEffect(() => {
    mounted.current = true;
    connect()
      .then(() => refresh())
      .catch((e) => setBootError(e.message));
    const timer = setInterval(() => {
      if (!mutation.current) void refresh().catch(() => {});
    }, 4000);
    return () => {
      mounted.current = false;
      clearInterval(timer);
    };
  }, [refresh]);
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), toast.error ? 12000 : 5000);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    if (!state) return;
    if (!selectedShotId) setSelectedShotId(state.project.shots[0]?.id || "");
    if (!selectedClipId && state.project.timeline.clips.length)
      setSelectedClipId(
        state.project.timeline.clips.find(
          (c) =>
            state.project.timeline.tracks.find((t) => t.id === c.trackId)
              ?.kind === "video",
        )?.id || state.project.timeline.clips[0].id,
      );
  }, [state, selectedShotId, selectedClipId]);
  const command: Command = useCallback(
    async (type, payload) => {
      if (mutation.current) {
        notify(
          "Une modification est déjà en cours. Réessayez dans un instant.",
          true,
        );
        return false;
      }
      if (!stateRef.current) return false;
      mutation.current = true;
      setBusy(true);
      try {
        const result = await api("/api/command", {
          expectedRevision: stateRef.current.revision,
          actor: "studio-ui",
          type,
          payload,
        });
        const next = { ...stateRef.current, ...result };
        stateRef.current = next;
        setState(next);
        setPendingRevision(null);
        notify("Enregistré · révision " + result.revision);
        return true;
      } catch (e) {
        if (e instanceof ApiError && e.status === 409) {
          notify(
            "Le projet a changé dans un autre outil. Vos champs sont conservés ; chargez la dernière révision avant de réessayer.",
            true,
          );
          void refresh();
        } else notify(e instanceof Error ? e.message : String(e), true);
        return false;
      } finally {
        mutation.current = false;
        setBusy(false);
      }
    },
    [notify, refresh],
  );
  const startJob: StartJob = useCallback(
    async (type, params = {}) => {
      try {
        await api("/api/jobs", {
          type,
          expectedRevision: stateRef.current?.revision,
          ...params,
        });
        notify("Tâche ajoutée à la file locale.");
        await refresh();
      } catch (e) {
        onError(e instanceof Error ? e.message : String(e));
      }
    },
    [refresh, notify, onError],
  );
  const cancelJob = useCallback(
    async (id: string) => {
      try {
        await api("/api/jobs/" + encodeURIComponent(id) + "/cancel", {});
        await refresh();
        notify("Annulation demandée.");
      } catch (e) {
        onError(String(e));
      }
    },
    [refresh, notify, onError],
  );
  const discardGuard = useCallback(() => {
    if (!dirty.current.size) return true;
    return window.confirm(
      "Des champs ne sont pas encore enregistrés. Quitter ce panneau et abandonner ces modifications ?",
    );
  }, []);
  const navigate = (next: View) => {
    if (view === next) return;
    if (!discardGuard()) return;
    setPlaying(false);
    setView(next);
    if (next === "stage") {
      setInspector("shot");
      const s = stateRef.current?.project.shots.find(
        (s) => s.id === selectedShotId,
      );
      if (s && (frame < s.startFrame || frame >= s.endFrame))
        setFrame(s.startFrame);
    }
  };
  const setShot = (id: string) => {
    if (!discardGuard()) return;
    const s = stateRef.current?.project.shots.find((s) => s.id === id);
    setSelectedShotId(id);
    setInspector("shot");
    if (s) {
      setFrame(s.startFrame);
      setPlaying(false);
      setStageSelection(s.actors?.[0]?.id || "");
    }
  };
  const setClip = (id: string) => {
    if (dirty.current.size) {
      notify(
        "Enregistrez ou annulez les champs en cours avant de déplacer un clip.",
        true,
      );
      return false;
    }
    setSelectedClipId(id);
    setInspector("clip");
    const c = stateRef.current?.project.timeline.clips.find((c) => c.id === id);
    if (c?.shotId) setSelectedShotId(c.shotId);
    return true;
  };
  const requestAdd = (
    asset: Asset,
    track?: string,
    start?: number,
    duration?: number,
    inFrame?: number,
  ) => {
    if (!["video", "audio", "image"].includes(asset.kind)) {
      notify(
        "Ce fichier est une ressource de production. Seuls les médias image, vidéo ou audio se montent sur la timeline.",
        true,
      );
      return;
    }
    setPlaying(false);
    setAdd({ asset, track, start, duration, inFrame });
  };
  const importFiles = async (files: FileList | File[]) => {
    setImporting(true);
    setImportOpen(true);
    const done: Asset[] = [];
    for (const f of Array.from(files)) {
      setImportMessage("Import de " + f.name + "…");
      try {
        const r = await upload(f);
        done.push(r.asset);
      } catch (e) {
        setImportMessage("Import interrompu : " + String(e));
        onError(String(e));
        break;
      }
    }
    await refresh();
    setImporting(false);
    if (done.length) {
      setImportMessage(
        done.length + " fichier(s) importé(s) dans le coffre local.",
      );
      setLibraryTab("assets");
      setSelectedAssetId(done[0].id);
      setInspector("asset");
      notify(done.length + " média(s) importé(s).");
    }
  };
  const openImport = () => {
    setImportOpen(true);
    setImportMessage("");
  };
  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (
        el?.closest(
          'input,textarea,select,button,[contenteditable="true"],[role="dialog"]',
        )
      )
        return;
      if (e.code === "Space") {
        e.preventDefault();
        setPlaying((v) => !v);
      }
      if (e.key === "ArrowRight") {
        e.preventDefault();
        setPlaying(false);
        setFrame((f) =>
          Math.min(
            (stateRef.current?.project.totalFrames || 1) - 1,
            f + (e.shiftKey ? 24 : 1),
          ),
        );
      }
      if (e.key === "ArrowLeft") {
        e.preventDefault();
        setPlaying(false);
        setFrame((f) => Math.max(0, f - (e.shiftKey ? 24 : 1)));
      }
    };
    window.addEventListener("keydown", handler);
    const unload = (e: BeforeUnloadEvent) => {
      if (dirty.current.size) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    window.addEventListener("beforeunload", unload);
    return () => {
      window.removeEventListener("keydown", handler);
      window.removeEventListener("beforeunload", unload);
    };
  }, []);
  useEffect(() => {
    if (!playing || !state) return;
    let raf = 0;
    const start = performance.now(),
      from = frame,
      fps = state.project.fps,
      total =
        view === "stage"
          ? state.project.shots.find((s) => s.id === selectedShotId)
              ?.endFrame || state.project.totalFrames
          : state.project.totalFrames;
    const tick = (now: number) => {
      const next = from + Math.floor(((now - start) * fps) / 1000);
      if (next >= total) {
        setFrame(total - 1);
        setPlaying(false);
        return;
      }
      setFrame(next);
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [
    playing,
    state?.project.fps,
    state?.project.totalFrames,
    view,
    selectedShotId,
  ]);
  if (!state)
    return (
      <div className="boot">
        <div className="brand-mark">
          A<span>M</span>
        </div>
        <h1>ANGLE MORT</h1>
        <p>STUDIO LOCAL / V54</p>
        {bootError ? (
          <>
            <p className="error-text">{bootError}</p>
            <code>python studio.py serve</code>
            <button
              className="button primary"
              onClick={() => location.reload()}
            >
              Réessayer
            </button>
          </>
        ) : (
          <>
            <LoaderCircle className="spin" size={23} />
            <span>Ouverture du projet local…</span>
          </>
        )}
      </div>
    );
  const p = state.project,
    shot = p.shots.find((s) => s.id === selectedShotId) || p.shots[0],
    clip = p.timeline.clips.find((c) => c.id === selectedClipId),
    asset = state.assets.find((a) => a.id === selectedAssetId),
    workspace = ["montage", "stage", "takes", "voices"].includes(view),
    timelineVisible = view === "montage" || view === "stage",
    activeJobs = state.jobs.filter((j) =>
      ["queued", "running"].includes(j.status),
    ).length;
  const filteredShots = p.shots.filter(
    (s) =>
      (chapter === "all" || s.chapterId === chapter) &&
      [s.id, s.action, p.sets.find((x) => x.id === s.setId)?.name]
        .join(" ")
        .toLowerCase()
        .includes(search.toLowerCase()),
  );
  const filteredAssets = state.assets.filter(
    (a) =>
      (assetFilter === "all" || a.kind === assetFilter) &&
      a.label.toLowerCase().includes(search.toLowerCase()),
  );
  return (
    <div
      className={
        "app " +
        (showInspector && workspace ? "with-inspector" : "") +
        (timelineVisible ? " has-timeline" : "")
      }
    >
      <header className="topbar">
        <button
          className="brand"
          onClick={() => navigate("montage")}
          title="Retour au montage"
        >
          <span className="brand-mark">
            A<span>M</span>
          </span>
          <div>
            <strong>ANGLE MORT</strong>
            <small>STUDIO CINÉMA</small>
          </div>
        </button>
        <div className="project-title">
          <span>MINI-SAISON 01</span>
          <ChevronRight size={13} />
          <strong>Plus une goutte</strong>
          <span className="pill local">
            <i className="live-dot" /> LOCAL
          </span>
        </div>
        <div className="topbar-actions">
          <span className="save-state">
            {busy ? (
              <LoaderCircle className="spin" size={12} />
            ) : (
              <Check size={12} />
            )}{" "}
            r{state.revision}
          </span>
          <IconButton
            title="Raccourcis et mode d’emploi"
            onClick={() => setHelp(true)}
          >
            <Keyboard size={18} />
          </IconButton>
          <button className="button" onClick={openImport}>
            <Upload size={14} /> Importer
          </button>
          <button
            className="button primary"
            onClick={() => navigate("exports")}
          >
            <Download size={14} /> Exporter
            {activeJobs > 0 && <b className="badge">{activeJobs}</b>}
          </button>
        </div>
      </header>
      <nav className="main-nav" aria-label="Espaces de travail">
        {nav.map((n) => (
          <button
            key={n.id}
            onClick={() => navigate(n.id)}
            className={view === n.id ? "active" : ""}
          >
            <n.icon size={16} />
            <span>{n.name}</span>
            {n.id === "missions" &&
              p.missions.filter((m) => m.status === "queued").length > 0 && (
                <i>{p.missions.filter((m) => m.status === "queued").length}</i>
              )}
          </button>
        ))}
        <div className="nav-spacer" />
        <span className="nav-meta">
          {p.shots.length} PLANS <em>·</em> {p.fps} i/s <em>·</em>{" "}
          {Math.round(p.totalFrames / p.fps / 60)} MIN
        </span>
        {workspace && (
          <IconButton
            title={
              showInspector ? "Masquer l’inspecteur" : "Afficher l’inspecteur"
            }
            onClick={() => setShowInspector(!showInspector)}
          >
            {showInspector ? (
              <PanelRightClose size={17} />
            ) : (
              <PanelRightOpen size={17} />
            )}
          </IconButton>
        )}
      </nav>
      {pendingRevision !== null && (
        <div className="conflict-banner">
          <AlertTriangle size={17} />
          <span>
            La révision r{pendingRevision} est arrivée d’un autre outil. Vos
            champs en cours restent conservés.
          </span>
          <button
            className="button"
            onClick={() =>
              download(
                JSON.stringify(p, null, 2),
                "angle-mort-base-r" + state.revision + ".json",
              )
            }
          >
            Copie de l’état ouvert
          </button>
          <button
            className="button primary"
            onClick={() => {
              if (discardGuard()) {
                dirty.current.clear();
                void refresh(true);
                setView("history");
              }
            }}
          >
            Charger la dernière révision
          </button>
        </div>
      )}
      <div className="main-workspace">
        {workspace && (
          <aside className="library">
            <div className="library-title">
              <h2>EXPLORATEUR</h2>
              <IconButton title="Importer des médias" onClick={openImport}>
                <Plus size={15} />
              </IconButton>
            </div>
            <div className="library-tabs">
              <button
                className={libraryTab === "shots" ? "active" : ""}
                onClick={() => {
                  setLibraryTab("shots");
                  setSearch("");
                }}
              >
                Plans <span>{p.shots.length}</span>
              </button>
              <button
                className={libraryTab === "assets" ? "active" : ""}
                onClick={() => {
                  setLibraryTab("assets");
                  setSearch("");
                }}
              >
                Médias <span>{state.assets.length}</span>
              </button>
            </div>
            <div className="search-box">
              <Search size={14} />
              <input
                aria-label="Rechercher dans la bibliothèque"
                placeholder={
                  libraryTab === "shots"
                    ? "Rechercher un plan…"
                    : "Rechercher un média…"
                }
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
              {search && (
                <button
                  aria-label="Effacer la recherche"
                  onClick={() => setSearch("")}
                >
                  <X size={12} />
                </button>
              )}
            </div>
            {libraryTab === "shots" ? (
              <>
                <select
                  className="library-filter"
                  aria-label="Chapitre"
                  value={chapter}
                  onChange={(e) => setChapter(e.target.value)}
                >
                  <option value="all">Toute la mini-saison</option>
                  {p.chapters.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.id.slice(1)} · {c.title}
                    </option>
                  ))}
                </select>
                <div className="shot-list">
                  {filteredShots.map((s) => (
                    <button
                      key={s.id}
                      className={
                        "shot-item " + (shot.id === s.id ? "selected" : "")
                      }
                      onClick={() => setShot(s.id)}
                    >
                      <div className="shot-thumb">
                        <img
                          src={"/static/previews/shots/" + s.id + ".png"}
                          alt=""
                          loading="lazy"
                          onError={(e) => {
                            e.currentTarget.style.visibility = "hidden";
                          }}
                        />
                        <span>{s.id.startsWith("E01") ? "RÉF." : "PRÉV."}</span>
                      </div>
                      <div className="shot-item-info">
                        <strong>
                          {s.id}
                          <i
                            className={
                              s.status === "existing_edit" ? "existing" : ""
                            }
                          />
                        </strong>
                        <span>{s.action}</span>
                        <small>
                          {tc(s.startFrame, p.fps).slice(0, 5)} ·{" "}
                          {(s.durationFrames / p.fps).toFixed(1)} s
                        </small>
                      </div>
                    </button>
                  ))}
                </div>
                <div className="library-bottom">
                  <span>
                    <i className="live-dot" /> 150 s de montage existant
                  </span>
                  <span>7 min 30 de préproduction</span>
                </div>
              </>
            ) : (
              <>
                <select
                  className="library-filter"
                  aria-label="Type de média"
                  value={assetFilter}
                  onChange={(e) => setAssetFilter(e.target.value)}
                >
                  <option value="all">Tous les médias</option>
                  <option value="video">Vidéos</option>
                  <option value="audio">Audio</option>
                  <option value="image">Images / MASTER</option>
                  <option value="model">Modèles 3D</option>
                </select>
                <div className="asset-list">
                  {filteredAssets.map((a) => (
                    <button
                      key={a.id}
                      onClick={() => {
                        if (!discardGuard()) return;
                        setSelectedAssetId(a.id);
                        setInspector("asset");
                      }}
                      onDoubleClick={() => {
                        setPlaying(false);
                        setSource(a);
                      }}
                      className={
                        "asset-item " + (asset?.id === a.id ? "selected" : "")
                      }
                    >
                      <div className="asset-thumb">
                        {a.thumbnailUrl ? (
                          <img src={a.thumbnailUrl} alt="" loading="lazy" />
                        ) : a.kind === "image" ? (
                          <img src={a.url} alt="" loading="lazy" />
                        ) : (
                          <AssetIcon asset={a} size={22} />
                        )}
                      </div>
                      <div>
                        <strong>{a.label}</strong>
                        <small>
                          {a.kind} · {bytes(a.sizeBytes)}
                        </small>
                      </div>
                    </button>
                  ))}
                  {!filteredAssets.length && (
                    <Empty
                      icon={<FolderOpen size={22} />}
                      heading="Aucun média trouvé"
                    >
                      Importez vos vidéos, sons, références ou fichiers GLB.
                    </Empty>
                  )}
                </div>
                {asset && (
                  <div className="library-bottom row">
                    <button
                      className="button"
                      onClick={() => {
                        setPlaying(false);
                        setSource(asset);
                      }}
                    >
                      <Play size={12} /> Lire la source
                    </button>
                    <button
                      className="button primary"
                      onClick={() => requestAdd(asset)}
                    >
                      <Plus size={12} /> Monter
                    </button>
                  </div>
                )}
              </>
            )}
          </aside>
        )}
        <main className="workspace-center">
          {view === "montage" && (
            <>
              <div className="workspace-heading">
                <div>
                  <span className="eyebrow">TABLE DE MONTAGE</span>
                  <h1>Le film prend forme.</h1>
                </div>
                <div>
                  <span className="pill">EP 01 · V52 référence</span>
                  <span className="subtle">Corrections cinéma à contrôler</span>
                </div>
              </div>
              <MediaPlayer
                project={p}
                assets={state.assets}
                frame={frame}
                setFrame={setFrame}
                playing={playing}
                setPlaying={setPlaying}
                aspect={aspect}
                setAspect={setAspect}
                onError={onError}
              />
              <div className="context-strip">
                <Clapperboard size={17} />
                <div>
                  <strong>{shot.id}</strong>
                  <span>{shot.action}</span>
                </div>
                <button
                  className="text-button"
                  onClick={() => navigate("takes")}
                >
                  Contrôler les prises <ChevronRight size={14} />
                </button>
              </div>
            </>
          )}
          {view === "stage" && (
            <Suspense
              fallback={
                <Empty
                  icon={<LoaderCircle className="spin" />}
                  heading="Ouverture du plateau"
                />
              }
            >
              <StageWorkspace
                shot={shot}
                project={p}
                assets={state.assets}
                frame={frame}
                aspect={aspect}
                selected={stageSelection}
                setSelected={setStageSelection}
                command={command}
                startJob={startJob}
                onError={onError}
              />
              <div className="stage-play">
                <IconButton
                  title={playing ? "Pause" : "Lire le plan 3D"}
                  onClick={() => setPlaying(!playing)}
                >
                  {playing ? <Pause size={17} /> : <Play size={17} />}
                </IconButton>
                <input
                  aria-label="Image locale du plan"
                  type="range"
                  min={shot.startFrame}
                  max={shot.endFrame - 1}
                  value={Math.max(
                    shot.startFrame,
                    Math.min(frame, shot.endFrame - 1),
                  )}
                  onChange={(e) => {
                    setPlaying(false);
                    setFrame(Number(e.target.value));
                  }}
                />
                <span className="timecode">
                  {tc(
                    Math.max(
                      0,
                      Math.min(
                        shot.durationFrames - 1,
                        frame - shot.startFrame,
                      ),
                    ),
                    p.fps,
                  )}
                </span>
                <div className="segmented small">
                  <button
                    className={aspect > 1 ? "active" : ""}
                    onClick={() => setAspect(16 / 9)}
                  >
                    16:9
                  </button>
                  <button
                    className={aspect < 1 ? "active" : ""}
                    onClick={() => setAspect(9 / 16)}
                  >
                    9:16
                  </button>
                </div>
              </div>
            </Suspense>
          )}
          {view === "voices" && (
            <VoicesPanel
              project={p}
              shot={shot}
              assets={state.assets}
              command={command}
              onDirty={onDirty}
              onPlace={requestAdd}
            />
          )}
          {view === "takes" && (
            <TakesPanel
              project={p}
              shot={shot}
              assets={state.assets}
              command={command}
              onDirty={onDirty}
              onPlace={requestAdd}
              onImport={openImport}
            />
          )}
          {view === "missions" && (
            <MissionsPanel
              project={p}
              shot={shot}
              revision={state.revision}
              command={command}
              onDirty={onDirty}
            />
          )}
          {view === "history" && (
            <HistoryPanel
              revisions={state.revisions}
              revision={state.revision}
              command={command}
              onError={onError}
            />
          )}
          {view === "exports" && (
            <ExportsPanel
              project={p}
              jobs={state.jobs}
              revision={state.revision}
              startJob={startJob}
              cancelJob={cancelJob}
            />
          )}
          {view === "connections" && (
            <ConnectionsPanel
              diagnostics={state.diagnostics}
              onRefresh={() =>
                void refresh()
                  .then(() => notify("Diagnostics actualisés."))
                  .catch(onError)
              }
            />
          )}
        </main>
        {workspace && showInspector && (
          <aside className="inspector">
            <div className="inspector-title">
              <h2>INSPECTEUR</h2>
              <div className="segmented small">
                <button
                  className={inspector === "shot" ? "active" : ""}
                  onClick={() => {
                    if (discardGuard()) setInspector("shot");
                  }}
                >
                  Plan
                </button>
                <button
                  className={inspector === "clip" ? "active" : ""}
                  onClick={() => {
                    if (discardGuard()) setInspector("clip");
                  }}
                >
                  Clip
                </button>
                {asset && (
                  <button
                    className={inspector === "asset" ? "active" : ""}
                    onClick={() => {
                      if (discardGuard()) setInspector("asset");
                    }}
                  >
                    Média
                  </button>
                )}
              </div>
            </div>
            <div className="inspector-scroll">
              {inspector === "clip" && clip ? (
                <ClipInspector
                  key={clip.id}
                  clip={clip}
                  asset={state.assets.find((a) => a.id === clip.assetId)}
                  project={p}
                  command={command}
                  frame={frame}
                  setFrame={setFrame}
                  onDirty={onDirty}
                />
              ) : inspector === "shot" ? (
                <ShotInspector
                  key={shot.id}
                  shot={shot}
                  project={p}
                  command={command}
                  onDirty={onDirty}
                  stageSelection={stageSelection}
                  setStageSelection={setStageSelection}
                />
              ) : inspector === "asset" && asset ? (
                <AssetInspector
                  asset={asset}
                  startJob={startJob}
                  onAdd={() => requestAdd(asset)}
                  onTake={async () => {
                    if (
                      await command("take.add", {
                        shotId: shot.id,
                        take: {
                          id: uid("take"),
                          assetId: asset.id,
                          status: "received",
                          createdAt: new Date().toISOString(),
                          provider: "local",
                        },
                      })
                    )
                      notify("Prise associée au plan " + shot.id);
                  }}
                />
              ) : (
                <NoInspector />
              )}
            </div>
          </aside>
        )}
      </div>
      {timelineVisible && (
        <Timeline
          project={p}
          assets={state.assets}
          frame={frame}
          setFrame={(f) => {
            setPlaying(false);
            setFrame(f);
          }}
          selectedId={selectedClipId}
          onSelect={setClip}
          command={command}
          playing={playing}
          onPlay={() => setPlaying(!playing)}
          onAdd={() => {
            setLibraryTab("assets");
            if (asset) requestAdd(asset);
            else openImport();
          }}
        />
      )}
      {toast && (
        <div
          className={"toast " + (toast.error ? "error" : "")}
          role={toast.error ? "alert" : "status"}
        >
          {toast.error ? <AlertTriangle size={18} /> : <Check size={18} />}
          <span>{toast.message}</span>
          <button
            aria-label="Fermer la notification"
            onClick={() => setToast(null)}
          >
            <X size={15} />
          </button>
        </div>
      )}
      <input
        type="file"
        multiple
        ref={fileInput}
        hidden
        onChange={(e) => {
          if (e.target.files) void importFiles(e.target.files);
          e.target.value = "";
        }}
      />
      {importOpen && (
        <Modal
          title="Importer dans le studio"
          onClose={() => {
            if (!importing) setImportOpen(false);
          }}
        >
          <div className="modal-form">
            <button
              className="dropzone"
              disabled={importing}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                void importFiles(e.dataTransfer.files);
              }}
              onClick={() => fileInput.current?.click()}
            >
              <Upload size={32} />
              <strong>Déposez vos fichiers ici</strong>
              <span>ou cliquez pour les choisir</span>
              <small>
                Vidéo, audio, images, GLB et documents de production
              </small>
            </button>
            <p className="subtle">
              Chaque import est copié dans le coffre local et reçoit une
              empreinte. Les sources restent intactes.
            </p>
            <form
              className="path-import"
              onSubmit={async (e) => {
                e.preventDefault();
                setImporting(true);
                try {
                  const r = await api("/api/assets/import", {
                    path: importPath,
                  });
                  await refresh();
                  setSelectedAssetId(r.asset.id);
                  setInspector("asset");
                  setLibraryTab("assets");
                  setImportMessage("Fichier importé : " + r.asset.label);
                  setImportPath("");
                } catch (e) {
                  onError(String(e));
                }
                setImporting(false);
              }}
            >
              <Field label="Ou importer depuis un chemin sur la machine du studio">
                <input
                  placeholder="/chemin/vers/ma-prise.mp4"
                  value={importPath}
                  onChange={(e) => setImportPath(e.target.value)}
                />
              </Field>
              <button className="button" disabled={importing || !importPath}>
                Importer ce chemin
              </button>
            </form>
            {(importing || importMessage) && (
              <div className="info-strip">
                {importing ? (
                  <LoaderCircle className="spin" size={16} />
                ) : (
                  <Check size={16} />
                )}
                <span>{importMessage || "Import en cours…"}</span>
              </div>
            )}
          </div>
        </Modal>
      )}
      {source && (
        <Modal
          title={"Source · " + source.label}
          wide
          onClose={() => setSource(null)}
        >
          <SourcePlayer asset={source} />
          <div className="modal-form row">
            <AssetIcon asset={source} />
            <span>{bytes(source.sizeBytes)}</span>
            <a className="button" href={source.url} download>
              <Download size={14} /> Télécharger
            </a>
            <button
              className="button primary"
              onClick={() => {
                const s = source;
                setSource(null);
                requestAdd(s);
              }}
            >
              Ajouter au montage
            </button>
          </div>
        </Modal>
      )}
      {add && (
        <AddClipModal
          asset={add.asset}
          project={p}
          frame={frame}
          initialTrack={add.track}
          initialStart={add.start}
          initialDuration={add.duration}
          initialIn={add.inFrame}
          onClose={() => setAdd(null)}
          onAdd={async (c, audio) => {
            const ok = await command("timeline.clip.add", { clip: c });
            if (!ok) return;
            if (audio) {
              const aTrack = p.timeline.tracks.find((t) => t.kind === "audio");
              if (aTrack)
                await command("timeline.clip.add", {
                  clip: {
                    ...c,
                    id: uid("clip"),
                    trackId: aTrack.id,
                    label: c.label + " · son",
                  },
                });
            }
            setAdd(null);
            setSelectedClipId(c.id);
            setInspector("clip");
            setFrame(c.startFrame);
            setView("montage");
          }}
        />
      )}
      {help && (
        <Modal title="Prendre le contrôle" onClose={() => setHelp(false)}>
          <div className="modal-form help">
            <h3>Un projet local, plusieurs outils.</h3>
            <p>
              Le montage contient les médias réels ; le plateau 3D prépare les
              axes, positions et mouvements. Les prises permettent de comparer
              les corrections cinéma à la source.
            </p>
            <dl className="metadata">
              <div>
                <dt>Espace</dt>
                <dd>Lire / pause</dd>
              </div>
              <div>
                <dt>← / →</dt>
                <dd>Une image en arrière / avant</dd>
              </div>
              <div>
                <dt>Maj + ← / →</dt>
                <dd>24 images</dd>
              </div>
              <div>
                <dt>Glisser un clip</dt>
                <dd>Déplacer dans sa piste</dd>
              </div>
              <div>
                <dt>Double-clic média</dt>
                <dd>Lire la source</dd>
              </div>
            </dl>
            <p>
              Les formulaires demandent « Enregistrer ». Chaque action crée une
              révision consultable dans Historique. Les missions peuvent être
              prises par Claude Code ou Codex après configuration du MCP local.
            </p>
            <div className="info-strip">
              Une maquette blanche ou un paquet de génération ne signifie pas
              que les plans cinéma sont corrigés. Contrôlez les fichiers avant
              de les retenir.
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}
