import { useEffect, useId, useState } from "react";
import {
  Scissors,
  Trash2,
  SlidersHorizontal,
  ExternalLink,
  Plus,
} from "lucide-react";
import {
  type Any,
  type Asset,
  type Clip,
  type Project,
  type Command,
  type StartJob,
  tc,
  bytes,
  seconds,
  cameraPatch,
  movePosition,
  uid,
} from "./types";
import { clipPatch } from "./editorLogic";
import {
  Field,
  NumberField,
  Vector,
  SaveButton,
  Fold,
  Empty,
  AssetIcon,
  Pill,
} from "./ui";
export type Dirty = (id: string, value: boolean) => void;
export function useDraft<T>(value: T, onDirty: Dirty) {
  const [draft, setDraft] = useState<T>(() => structuredClone(value));
  const [dirty, setDirty] = useState(false);
  const id = useId();
  const fingerprint = JSON.stringify(value);
  useEffect(() => {
    if (!dirty) setDraft(structuredClone(value));
  }, [fingerprint, dirty]);
  useEffect(() => {
    onDirty(id, dirty);
    return () => onDirty(id, false);
  }, [id, dirty, onDirty]);
  const change = (v: T) => {
    setDraft(v);
    setDirty(true);
  };
  return {
    draft,
    change,
    dirty,
    saved: () => setDirty(false),
    reset: () => {
      setDraft(structuredClone(value));
      setDirty(false);
    },
  };
}
export function ClipInspector({
  clip,
  asset,
  project,
  command,
  frame,
  setFrame,
  onDirty,
}: {
  clip: Clip;
  asset?: Asset;
  project: Project;
  command: Command;
  frame: number;
  setFrame: (f: number) => void;
  onDirty: Dirty;
}) {
  const { draft: d, change, dirty, saved, reset } = useDraft(clip, onDirty);
  const [busy, setBusy] = useState(false);
  const patch = (p: Any) => change({ ...d, ...p });
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        if (
          await command("timeline.clip.update", {
            clipId: clip.id,
            patch: clipPatch(d),
          })
        )
          saved();
        setBusy(false);
      }}
    >
      <div className="inspector-heading">
        <AssetIcon asset={asset} />
        <div>
          <h3>{clip.label}</h3>
          <span>
            {tc(clip.durationFrames, project.fps)} · {asset?.kind}
          </span>
        </div>
      </div>
      <Fold title="Montage">
        <Field label="Nom du clip">
          <input
            value={d.label}
            onChange={(e) => patch({ label: e.target.value })}
          />
        </Field>
        <Field label="Piste">
          <select
            value={d.trackId}
            onChange={(e) => patch({ trackId: e.target.value })}
          >
            {project.timeline.tracks
              .filter(
                (t) =>
                  t.kind ===
                  project.timeline.tracks.find((x) => x.id === clip.trackId)
                    ?.kind,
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
            value={d.startFrame}
            onChange={(v) => patch({ startFrame: v })}
            min={0}
          />
          <NumberField
            label="Entrée source (images)"
            value={d.inFrame}
            onChange={(v) => patch({ inFrame: v })}
            min={0}
          />
          <NumberField
            label="Durée (images)"
            value={d.durationFrames}
            onChange={(v) => patch({ durationFrames: v })}
            min={1}
          />
          <NumberField
            label="Vitesse ×"
            value={d.speed}
            onChange={(v) => patch({ speed: v })}
            min={0.25}
            max={4}
            step={0.05}
          />
        </div>
        <p className="subtle">
          Entrée {seconds(d.inFrame, project.fps)} s · durée{" "}
          {seconds(d.durationFrames, project.fps)} s. Les réglages sont
          appliqués au rendu FFmpeg.
        </p>
        <div className="row wrap">
          <button
            type="button"
            className="button"
            onClick={() => setFrame(clip.startFrame)}
          >
            Aller au début
          </button>
          <button
            type="button"
            className="button"
            disabled={
              frame <= clip.startFrame ||
              frame >= clip.startFrame + clip.durationFrames
            }
            onClick={() =>
              void command("timeline.clip.split", { clipId: clip.id, frame })
            }
          >
            <Scissors size={13} /> Découper
          </button>
        </div>
      </Fold>
      <Fold title="Image & son">
        <NumberField
          label="Gain du clip (dB)"
          value={d.gainDb || 0}
          onChange={(v) => patch({ gainDb: v })}
          min={-60}
          max={24}
          step={0.5}
        />
        <div className="two-cols">
          <NumberField
            label="Fondu entrée (images)"
            value={d.fadeInFrames || 0}
            onChange={(v) => patch({ fadeInFrames: v })}
            min={0}
            max={d.durationFrames}
          />
          <NumberField
            label="Fondu sortie (images)"
            value={d.fadeOutFrames || 0}
            onChange={(v) => patch({ fadeOutFrames: v })}
            min={0}
            max={d.durationFrames}
          />
        </div>
        <Field label="Cadrage">
          <select
            value={d.crop?.mode || "fit"}
            onChange={(e) =>
              patch({ crop: { ...d.crop, mode: e.target.value } })
            }
          >
            <option value="fit">Image entière · bandes si nécessaire</option>
            <option value="fill">Plein écran · recadrage</option>
          </select>
        </Field>
        {d.crop?.mode === "fill" && (
          <div className="two-cols">
            <NumberField
              label="Centre horizontal (0–1)"
              value={d.crop?.x ?? 0.5}
              onChange={(v) => patch({ crop: { ...d.crop, x: v } })}
              min={0}
              max={1}
              step={0.05}
            />
            <NumberField
              label="Centre vertical (0–1)"
              value={d.crop?.y ?? 0.5}
              onChange={(v) => patch({ crop: { ...d.crop, y: v } })}
              min={0}
              max={1}
              step={0.05}
            />
          </div>
        )}
        <label className="checkbox">
          <input
            type="checkbox"
            checked={!!d.muted}
            onChange={(e) => patch({ muted: e.target.checked })}
          />{" "}
          Désactiver ce clip
        </label>
      </Fold>
      <div className="inspector-actions">
        <SaveButton dirty={dirty} busy={busy} />
        {dirty && (
          <button type="button" className="text-button" onClick={reset}>
            Annuler les modifications du formulaire
          </button>
        )}
        <button
          type="button"
          className="text-button danger"
          onClick={() =>
            void command("timeline.clip.remove", { clipId: clip.id })
          }
        >
          <Trash2 size={13} /> Retirer de la timeline
        </button>
      </div>
    </form>
  );
}
export function AssetInspector({
  asset,
  startJob,
  onAdd,
  onTake,
}: {
  asset: Asset;
  startJob: StartJob;
  onAdd: () => void;
  onTake: () => void;
}) {
  return (
    <>
      <div className="inspector-heading">
        <AssetIcon asset={asset} />
        <div>
          <h3>{asset.label}</h3>
          <span>
            {asset.kind} · {bytes(asset.sizeBytes)}
          </span>
        </div>
      </div>
      {asset.thumbnailUrl && (
        <img
          className="asset-inspector-thumb"
          src={asset.thumbnailUrl}
          alt={asset.label}
        />
      )}
      <div className="inspector-pad">
        <dl className="metadata">
          {Object.entries(asset.metadata || {})
            .filter(([, v]) => typeof v !== "object")
            .map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{String(v)}</dd>
              </div>
            ))}
        </dl>
        <Field label="Empreinte SHA-256">
          <code className="hash">{asset.sha256 || "En cours"}</code>
        </Field>
        <div className="stack">
          <button
            className="button primary"
            onClick={onAdd}
            disabled={!["video", "audio", "image"].includes(asset.kind)}
            title="Les pistes de montage acceptent les vidéos, images et sons. Les modèles se placent dans le plateau 3D."
          >
            <Plus size={14} /> Ajouter au montage
          </button>
          <button className="button" onClick={onTake}>
            Enregistrer comme prise du plan
          </button>
          {asset.kind === "video" && (
            <button
              className="button"
              onClick={() => void startJob("proxy", { assetId: asset.id })}
            >
              Créer un proxy local
            </button>
          )}
          {(asset.kind === "audio" || asset.metadata?.hasAudio) && (
            <>
              <button
                className="button"
                onClick={() => void startJob("waveform", { assetId: asset.id })}
              >
                Calculer la forme d’onde
              </button>
              <button
                className="button"
                onClick={() =>
                  void startJob("audio_normalize", { assetId: asset.id })
                }
              >
                Normaliser le son · nouvelle version
              </button>
            </>
          )}
          <a className="button" href={asset.url} download>
            <ExternalLink size={14} /> Télécharger la source
          </a>
        </div>
      </div>
    </>
  );
}
export function ShotInspector({
  shot,
  project,
  command,
  onDirty,
  stageSelection,
  setStageSelection,
}: {
  shot: Any;
  project: Project;
  command: Command;
  onDirty: Dirty;
  stageSelection: string;
  setStageSelection: (id: string) => void;
}) {
  const { draft: d, change, dirty, saved, reset } = useDraft(shot, onDirty);
  const [busy, setBusy] = useState(false);
  const patch = (p: Any) => change({ ...d, ...p });
  const actor = d.actors?.find((a: Any) => a.id === stageSelection);
  const prop = d.props?.find((a: Any) => a.id === stageSelection);
  const updateActor = (p: Any) =>
    patch({
      actors: d.actors.map((a: Any) =>
        a.id === actor.id ? { ...a, ...p } : a,
      ),
    });
  const updateProp = (p: Any) =>
    patch({
      props: d.props.map((a: Any) => (a.id === prop.id ? { ...a, ...p } : a)),
    });
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        if (
          await command("shot.update", {
            shotId: shot.id,
            patch: {
              action: d.action,
              camera: d.camera,
              actors: d.actors,
              props: d.props,
              setId: d.setId,
              continuityNotes: d.continuityNotes,
            },
          })
        )
          saved();
        setBusy(false);
      }}
    >
      <div className="inspector-heading">
        <SlidersHorizontal size={18} />
        <div>
          <h3>{shot.id}</h3>
          <span>
            {tc(shot.startFrame, project.fps)} →{" "}
            {tc(shot.endFrame, project.fps)}
          </span>
        </div>
      </div>
      <Fold title="Intention du plan">
        <Pill status={shot.status} />
        <Field label="Action / direction">
          <textarea
            rows={3}
            value={d.action || ""}
            onChange={(e) => patch({ action: e.target.value })}
          />
        </Field>
        <Field label="Décor">
          <select
            value={d.setId}
            onChange={(e) => patch({ setId: e.target.value })}
          >
            {project.sets.map((s) => (
              <option key={s.id} value={s.id}>
                {s.name}
              </option>
            ))}
          </select>
        </Field>
        <p className="subtle">
          Maquette de mise en scène. Les sources cinéma et les MASTER restent
          les références.
        </p>
      </Fold>
      <Fold
        title="Caméra"
        badge={<span className="count">{d.camera.focalMm} mm</span>}
      >
        <NumberField
          label="Focale (mm)"
          value={d.camera.focalMm}
          onChange={(v) =>
            patch({ camera: cameraPatch(d.camera, { focalMm: v }) })
          }
          min={12}
          max={200}
        />
        <Vector
          label="Position (m)"
          value={d.camera.position}
          onChange={(v) =>
            patch({ camera: cameraPatch(d.camera, { position: v }) })
          }
        />
        <Vector
          label="Point visé (m)"
          value={d.camera.target}
          onChange={(v) =>
            patch({ camera: cameraPatch(d.camera, { target: v }) })
          }
        />
        <p className="subtle">
          {d.camera.keyframes?.length || 0} images clés. Déplacer la caméra
          décale sa trajectoire.
        </p>
      </Fold>
      <Fold title="Personnages & objets">
        <Field label="Élément du plateau">
          <select
            value={stageSelection}
            onChange={(e) => setStageSelection(e.target.value)}
          >
            <option value="">Sélectionner un élément</option>
            {d.actors?.map((a: Any) => (
              <option key={a.id} value={a.id}>
                {project.characters.find((c) => c.id === a.id)?.name || a.id}
              </option>
            ))}
            {d.props?.map((p: Any) => (
              <option key={p.id} value={p.id}>
                {p.label}
              </option>
            ))}
          </select>
        </Field>
        {actor && (
          <>
            <Vector
              label="Position (m)"
              value={actor.position}
              onChange={(v) => updateActor(movePosition(actor, v))}
            />
            <NumberField
              label="Orientation (degrés)"
              value={((actor.yaw || 0) * 180) / Math.PI}
              onChange={(v) => updateActor({ yaw: (v * Math.PI) / 180 })}
              step={5}
            />
            <Field label="Regard vers">
              <select
                value={actor.gaze?.targetActorId || ""}
                onChange={(e) =>
                  updateActor({
                    gaze: { ...actor.gaze, targetActorId: e.target.value },
                  })
                }
              >
                <option value="">Libre</option>
                {d.actors
                  ?.filter((a: Any) => a.id !== actor.id)
                  .map((a: Any) => (
                    <option key={a.id} value={a.id}>
                      {a.id}
                    </option>
                  ))}
              </select>
            </Field>
            <Field label="Pose">
              <select
                value={actor.pose || "standing"}
                onChange={(e) => updateActor({ pose: e.target.value })}
              >
                <option value="standing">Debout</option>
                <option value="seated">Assis</option>
              </select>
            </Field>
            <Field label="Mouvement">
              <select
                value={actor.motion || "idle"}
                onChange={(e) => updateActor({ motion: e.target.value })}
              >
                <option value="idle">Repos</option>
                <option value="walk">Marche</option>
              </select>
            </Field>
          </>
        )}
        {prop && (
          <>
            <Field label="Nom">
              <input
                value={prop.label}
                onChange={(e) => updateProp({ label: e.target.value })}
              />
            </Field>
            <Vector
              label="Position (m)"
              value={prop.position}
              onChange={(v) => updateProp(movePosition(prop, v))}
            />
            <Vector
              label="Rotation (radians)"
              value={prop.rotation}
              onChange={(v) => updateProp({ rotation: v })}
            />
            <Vector
              label="Échelle"
              value={prop.scale}
              onChange={(v) => updateProp({ scale: v })}
            />
            <button
              type="button"
              className="text-button danger"
              onClick={() =>
                void command("scene.prop.remove", {
                  shotId: shot.id,
                  propId: prop.id,
                })
              }
            >
              Retirer cet objet
            </button>
          </>
        )}
        {!actor && !prop && (
          <p className="subtle">
            Sélectionnez un personnage ou un objet. En mode déplacement,
            faites-le glisser dans la carte blanche.
          </p>
        )}
      </Fold>
      <Fold title="Raccords & continuité" open={false}>
        {shot.continuityNotes?.map((n: string, i: number) => (
          <p key={i} className="subtle">
            {n}
          </p>
        ))}
        <p className="subtle">
          Conserver les visages MASTER, les voix approuvées et les grillz de
          Marvin. Les dents du bas suivent la mâchoire.
        </p>
      </Fold>
      <div className="inspector-actions">
        <SaveButton dirty={dirty} busy={busy} />
        {dirty && (
          <button type="button" className="text-button" onClick={reset}>
            Annuler les modifications du formulaire
          </button>
        )}
      </div>
    </form>
  );
}
export function NoInspector() {
  return (
    <Empty icon={<SlidersHorizontal />} heading="À vous de cadrer">
      Sélectionnez un clip, un plan ou un média pour modifier ses paramètres.
    </Empty>
  );
}
