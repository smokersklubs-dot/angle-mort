import { useEffect, useRef, useState } from "react";
import {
  Orbit,
  Camera,
  Map,
  Move,
  Grid3X3,
  Download,
  Scan,
  Box,
  Clapperboard,
  Route,
  Plus,
  LoaderCircle,
} from "lucide-react";
import {
  type Any,
  type Asset,
  type Project,
  type Command,
  type StartJob,
  cameraPatch,
  movePosition,
  download,
  uid,
  tc,
} from "./types";
import { IconButton, Field, Pill } from "./ui";
type StageApi = Any;
export default function StageWorkspace({
  shot,
  project,
  assets,
  frame,
  aspect,
  selected,
  setSelected,
  command,
  startJob,
  onError,
  onCapture,
}: {
  shot: Any;
  project: Project;
  assets: Asset[];
  frame: number;
  aspect: number;
  selected: string;
  setSelected: (id: string) => void;
  command: Command;
  startJob: StartJob;
  onError: (s: string) => void;
  onCapture?: () => void;
}) {
  const host = useRef<HTMLDivElement>(null),
    stage = useRef<StageApi | null>(null),
    latest = useRef({ shot, assets, command, onError, setSelected, frame });
  latest.current = { shot, assets, command, onError, setSelected, frame };
  const [mode, setMode] = useState("camera"),
    [move, setMove] = useState(false),
    [guides, setGuides] = useState(true),
    [status, setStatus] = useState<Any>({}),
    [loading, setLoading] = useState(true),
    [preset, setPreset] = useState("drone_reveal"),
    [adding, setAdding] = useState(false),
    [propType, setPropType] = useState("vehicle"),
    [propAsset, setPropAsset] = useState(""),
    [propName, setPropName] = useState("Véhicule de placement");
  useEffect(() => {
    let alive = true;
    import("./viewer/stage.js")
      .then(async (mod) => {
        if (!alive || !host.current) return;
        const instance = await mod.createStage(host.current, {
          onStatus: (s: Any) => alive && setStatus(s),
          onLoading: (v: boolean) => alive && setLoading(v),
          assetUrl: (id: string) =>
            latest.current.assets.find((a) => a.id === id)?.url,
          onPick: (id: string) => latest.current.setSelected(id),
          onPickProp: (id: string) => latest.current.setSelected(id),
          onActorMove: (id: string, pos: number[]) => {
            const s = latest.current.shot;
            void latest.current.command("shot.update", {
              shotId: s.id,
              patch: {
                actors: s.actors.map((a: Any) =>
                  a.id === id ? movePosition(a, pos) : a,
                ),
              },
            });
          },
          onPropMove: (id: string, pos: number[]) => {
            const s = latest.current.shot,
              p = s.props.find((x: Any) => x.id === id);
            if (p)
              void latest.current.command("scene.prop.upsert", {
                shotId: s.id,
                prop: movePosition(p, pos),
              });
          },
        });
        if (!alive) {
          instance.dispose();
          return;
        }
        stage.current = instance;
        instance.setMode("camera");
        instance.setAspect(aspect);
        await instance.setShot(
          latest.current.shot,
          Math.max(0, latest.current.frame - latest.current.shot.startFrame),
        );
        setLoading(false);
      })
      .catch((e) => {
        if (alive) {
          setLoading(false);
          onError("Plateau 3D : " + e.message);
        }
      });
    return () => {
      alive = false;
      stage.current?.dispose();
      stage.current = null;
    };
  }, []);
  useEffect(() => {
    if (stage.current)
      void stage.current.setShot(shot, Math.max(0, frame - shot.startFrame));
  }, [shot]);
  useEffect(() => {
    stage.current?.setFrame(
      Math.max(0, Math.min(shot.durationFrames - 1, frame - shot.startFrame)),
    );
  }, [frame, shot.startFrame, shot.durationFrames]);
  useEffect(() => stage.current?.setMode(mode), [mode]);
  useEffect(() => stage.current?.setAspect(aspect), [aspect]);
  useEffect(() => stage.current?.setMoveMode(move), [move]);
  useEffect(() => stage.current?.setGuides(guides), [guides]);
  useEffect(() => stage.current?.setSelected(selected), [selected]);
  const saveCamera = (c: Any) =>
    c &&
    void command("shot.update", {
      shotId: shot.id,
      patch: { camera: cameraPatch(shot.camera, c) },
    });
  return (
    <div className="stage-workspace">
      <div className="stage-toolbar">
        <div className="segmented">
          <button
            onClick={() => setMode("orbit")}
            className={mode === "orbit" ? "active" : ""}
          >
            <Orbit size={14} /> Vue libre
          </button>
          <button
            onClick={() => setMode("camera")}
            className={mode === "camera" ? "active" : ""}
          >
            <Camera size={14} /> Caméra
          </button>
          <button
            onClick={() => setMode("map")}
            className={mode === "map" ? "active" : ""}
          >
            <Map size={14} /> Carte blanche
          </button>
        </div>
        <div className="row">
          <IconButton
            title="Déplacer les personnages et objets"
            active={move}
            disabled={mode === "camera"}
            onClick={() => setMove(!move)}
          >
            <Move size={16} />
          </IconButton>
          <IconButton
            title="Repères et trajectoires"
            active={guides}
            onClick={() => setGuides(!guides)}
          >
            <Grid3X3 size={16} />
          </IconButton>
          <IconButton
            title="Cadrer les personnages avec la caméra"
            onClick={() => saveCamera(stage.current?.fitActors())}
          >
            <Scan size={16} />
          </IconButton>
          <IconButton
            title="Exporter une image du cadrage"
            onClick={async () => {
              try {
                const blob = await stage.current?.capture();
                if (blob) {
                  download(blob, shot.id + "_maquette.png", "image/png");
                  onCapture?.();
                }
              } catch (e) {
                onError(String(e));
              }
            }}
          >
            <Download size={16} />
          </IconButton>
        </div>
      </div>
      <div className="stage-host" ref={host}>
        <div className="stage-label">
          <span className="eyebrow">PRÉVISUALISATION 3D</span>
          <strong>{project.sets.find((s) => s.id === shot.setId)?.name}</strong>
          <span>
            {shot.id} · {shot.camera.focalMm} mm ·{" "}
            {tc(Math.max(0, frame - shot.startFrame), project.fps)}
          </span>
        </div>
        {loading && (
          <div className="stage-loading">
            <LoaderCircle className="spin" /> Chargement du plateau…
          </div>
        )}
        <div className="stage-bottom-label">
          <span>{status.webgl || "Initialisation Three.js"}</span>
          <span>
            {mode === "map"
              ? "Vue de dessus · mètres"
              : mode === "orbit"
                ? "Tourner · glisser | Zoom · molette"
                : "Caméra enregistrée"}
          </span>
        </div>
      </div>
      <div className="stage-direction">
        <div className="row wrap">
          <Route size={16} />
          <select
            aria-label="Mouvement caméra"
            value={preset}
            onChange={(e) => setPreset(e.target.value)}
          >
            <option value="locked">Caméra fixe</option>
            <option value="drone_reveal">Drone · révélation</option>
            <option value="drone_orbit">Drone · orbite</option>
            <option value="dolly_in">Travelling avant</option>
            <option value="follow_vehicle">Suivi de véhicule</option>
          </select>
          <button
            className="button"
            onClick={() =>
              void command("camera.preset", { shotId: shot.id, preset })
            }
          >
            Appliquer au plan
          </button>
          <button
            className="button"
            disabled={mode !== "orbit"}
            onClick={() => saveCamera(stage.current?.cameraFromView())}
          >
            <Camera size={13} /> Garder cette vue
          </button>
          <button className="button" onClick={() => setAdding(!adding)}>
            <Plus size={13} /> Objet / véhicule
          </button>
        </div>
        {adding && (
          <form
            className="prop-add"
            onSubmit={async (e) => {
              e.preventDefault();
              const p = {
                id: uid("prop"),
                label: propName,
                type: propType,
                position: [0, 0, 0],
                rotation: [0, 0, 0],
                scale: [1, 1, 1],
                ...(propAsset ? { assetId: propAsset } : {}),
              };
              if (
                await command("scene.prop.upsert", { shotId: shot.id, prop: p })
              ) {
                setSelected(p.id);
                setAdding(false);
              }
            }}
          >
            <Field label="Nom">
              <input
                required
                value={propName}
                onChange={(e) => setPropName(e.target.value)}
              />
            </Field>
            <Field label="Type">
              <select
                value={propType}
                onChange={(e) => setPropType(e.target.value)}
              >
                <option value="vehicle">Véhicule</option>
                <option value="prop">Accessoire</option>
                <option value="set">Décor</option>
              </select>
            </Field>
            <Field label="Modèle">
              <select
                value={propAsset}
                onChange={(e) => setPropAsset(e.target.value)}
              >
                <option value="">Volume blanc de placement</option>
                {assets
                  .filter(
                    (a) =>
                      /glb|gltf/i.test(a.label) ||
                      a.mime === "model/gltf-binary",
                  )
                  .map((a) => (
                    <option key={a.id} value={a.id}>
                      {a.label}
                    </option>
                  ))}
              </select>
            </Field>
            <button className="button primary">Placer dans la scène</button>
          </form>
        )}
        <div className="stage-note">
          <Box size={14} />
          <span>
            Maquette blanche de mise en scène · personnages de contrôle, pas
            visages MASTER ni rendu cinéma.
          </span>
          {status.fallbacks?.length > 0 && (
            <Pill status="failed">
              {status.fallbacks.length} modèle(s) de remplacement
            </Pill>
          )}
          <button
            className="text-button"
            onClick={() =>
              void startJob("blender_frame", {
                shotId: shot.id,
                frame: Math.max(0, frame - shot.startFrame),
                width: aspect > 1 ? 960 : 540,
                height: aspect > 1 ? 540 : 960,
              })
            }
          >
            <Clapperboard size={13} /> Rendu Blender
          </button>
        </div>
      </div>
    </div>
  );
}
