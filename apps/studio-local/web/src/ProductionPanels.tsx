import { useEffect, useState } from "react";
import {
  Mic,
  Plus,
  Download,
  Check,
  ClipboardList,
  Send,
  GitBranch,
  RotateCcw,
  FileJson,
  Film,
  Play,
  Square,
  LoaderCircle,
  Radio,
  Terminal,
  Plug,
  ShieldCheck,
  ArrowUpRight,
  AudioLines,
} from "lucide-react";
import { api } from "./api";
import {
  type Any,
  type Asset,
  type Project,
  type Command,
  type StartJob,
  uid,
  tc,
  download,
  titleStatus,
} from "./types";
import {
  Field,
  NumberField,
  SaveButton,
  Empty,
  Pill,
  Fold,
  JsonDetail,
  AssetIcon,
} from "./ui";
import { SourcePlayer } from "./MediaPlayer";
import { useDraft, type Dirty } from "./editors";

function DialogueEditor({
  line,
  index,
  shot,
  project,
  assets,
  command,
  onDirty,
  onPlace,
}: {
  line: Any;
  index: number;
  shot: Any;
  project: Project;
  assets: Asset[];
  command: Command;
  onDirty: Dirty;
  onPlace: (
    a: Asset,
    track?: string,
    start?: number,
    duration?: number,
  ) => void;
}) {
  const { draft: d, change, dirty, saved, reset } = useDraft(line, onDirty);
  const asset = assets.find((a) => a.id === d.audioAssetId);
  return (
    <form
      className="dialogue-card"
      onSubmit={async (e) => {
        e.preventDefault();
        const p = {
          text: d.text,
          startFrame: d.startFrame,
          endFrame: d.endFrame,
          speaker: d.speaker,
          voiceId: d.voiceId || null,
          audioAssetId: d.audioAssetId || null,
          notes: d.notes,
        };
        if (
          await command("dialogue.update", { shotId: shot.id, index, patch: p })
        )
          saved();
      }}
    >
      <header>
        <span className="avatar-letter">
          {d.speaker?.slice(0, 1).toUpperCase()}
        </span>
        <strong>
          {project.characters.find((c) => c.id === d.speaker)?.name ||
            d.speaker}
        </strong>
        <Pill>
          {line.status === "existing_approved_text"
            ? "Texte de référence"
            : line.status === "proposed"
              ? "Proposition"
              : "À contrôler"}
        </Pill>
      </header>
      <textarea
        aria-label="Texte de la réplique"
        value={d.text}
        onChange={(e) => change({ ...d, text: e.target.value })}
        rows={2}
      />
      <div className="dialogue-settings">
        <NumberField
          label="Début local (images)"
          value={d.startFrame}
          onChange={(v) => change({ ...d, startFrame: v })}
          min={0}
          max={shot.durationFrames - 1}
        />
        <NumberField
          label="Fin locale (images)"
          value={d.endFrame}
          onChange={(v) => change({ ...d, endFrame: v })}
          min={1}
          max={shot.durationFrames}
        />
        <Field label="Voix">
          <select
            value={d.voiceId || ""}
            onChange={(e) => change({ ...d, voiceId: e.target.value })}
          >
            <option value="">Voix de référence à associer</option>
            {project.voices
              .filter((v) => v.characterId === d.speaker)
              .map((v) => (
                <option key={v.id} value={v.id}>
                  {v.label} · {titleStatus[v.status] || v.status}
                </option>
              ))}
          </select>
        </Field>
        <Field label="Audio pour cette réplique">
          <select
            value={d.audioAssetId || ""}
            onChange={(e) => change({ ...d, audioAssetId: e.target.value })}
          >
            <option value="">Aucun fichier isolé</option>
            {assets
              .filter((a) => a.kind === "audio" || a.metadata?.hasAudio)
              .map((a) => (
                <option key={a.id} value={a.id}>
                  {a.label}
                </option>
              ))}
          </select>
        </Field>
      </div>
      {asset && (
        <div className="row wrap">
          <audio controls preload="none" src={asset.url} />
          <button
            type="button"
            className="button"
            onClick={() =>
              onPlace(
                asset,
                project.timeline.tracks.find((t) => t.kind === "audio")?.id,
                shot.startFrame + d.startFrame,
                d.endFrame - d.startFrame,
              )
            }
          >
            Placer cette réplique au montage
          </button>
        </div>
      )}
      <footer>
        <span className="subtle">
          Modifier le texte crée une proposition à revoir. La synchronisation
          phonème par phonème reste à contrôler sur la prise.
        </span>
        {dirty && (
          <button type="button" className="text-button" onClick={reset}>
            Annuler
          </button>
        )}
        <SaveButton dirty={dirty} />
      </footer>
    </form>
  );
}
function VoiceEditor({
  voice,
  project,
  assets,
  command,
  onDirty,
  onDone,
}: {
  voice: Any;
  project: Project;
  assets: Asset[];
  command: Command;
  onDirty: Dirty;
  onDone: () => void;
}) {
  const { draft: d, change, dirty, saved } = useDraft(voice, onDirty);
  const patch = (p: Any) => change({ ...d, ...p });
  return (
    <form
      className="voice-editor"
      onSubmit={async (e) => {
        e.preventDefault();
        if (await command("voice.upsert", { voice: d })) {
          saved();
          onDone();
        }
      }}
    >
      <h3>{voice.label || "Nouvelle voix"}</h3>
      <div className="two-cols">
        <Field label="Nom de la voix">
          <input
            required
            value={d.label || ""}
            onChange={(e) => patch({ label: e.target.value })}
          />
        </Field>
        <Field label="Personnage">
          <select
            value={d.characterId}
            onChange={(e) => patch({ characterId: e.target.value })}
          >
            {project.characters.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Fournisseur">
          <input
            placeholder="Fichier approuvé, ElevenLabs…"
            value={d.provider || ""}
            onChange={(e) => patch({ provider: e.target.value })}
          />
        </Field>
        <Field label="Identifiant de voix du fournisseur">
          <input
            value={d.providerVoiceId || ""}
            onChange={(e) => patch({ providerVoiceId: e.target.value })}
          />
        </Field>
        <Field label="Audio de référence">
          <select
            value={d.referenceAssetId || ""}
            onChange={(e) =>
              patch({ referenceAssetId: e.target.value || null })
            }
          >
            <option value="">À associer</option>
            {assets
              .filter((a) => a.kind === "audio" || a.metadata?.hasAudio)
              .map((a) => (
                <option key={a.id} value={a.id}>
                  {a.label}
                </option>
              ))}
          </select>
        </Field>
        <Field label="Statut éditorial">
          <select
            value={d.status || "draft"}
            onChange={(e) => patch({ status: e.target.value })}
          >
            <option value="draft">Proposée · à écouter</option>
            <option value="approved">Approuvée par moi après écoute</option>
          </select>
        </Field>
      </div>
      <Field label="Notes de direction">
        <textarea
          rows={2}
          value={d.notes || ""}
          onChange={(e) => patch({ notes: e.target.value })}
        />
      </Field>
      <SaveButton dirty={dirty} />
    </form>
  );
}
export function VoicesPanel({
  project,
  shot,
  assets,
  command,
  onDirty,
  onPlace,
}: {
  project: Project;
  shot: Any;
  assets: Asset[];
  command: Command;
  onDirty: Dirty;
  onPlace: (
    a: Asset,
    track?: string,
    start?: number,
    duration?: number,
  ) => void;
}) {
  const [voice, setVoice] = useState<Any | null>(null);
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">SON & DIALOGUES</span>
          <h2>Une voix, une continuité.</h2>
          <p>Références, direction et répliques du plan {shot.id}.</p>
        </div>
        <button
          className="button primary"
          onClick={() =>
            setVoice({
              id: uid("voice"),
              label: "",
              characterId: "marvin",
              provider: "local",
              status: "draft",
            })
          }
        >
          <Plus size={15} /> Référencer une voix
        </button>
      </header>
      <div className="voice-grid">
        {project.characters.map((c) => {
          const voices = project.voices.filter((v) => v.characterId === c.id);
          return (
            <section className="voice-card" key={c.id}>
              <div className={"character-badge " + c.id}>
                {c.name.slice(0, 1)}
              </div>
              <h3>{c.name}</h3>
              {voices.length ? (
                voices.map((v) => (
                  <button
                    className="voice-entry"
                    key={v.id}
                    onClick={() => setVoice(v)}
                  >
                    <span>{v.label}</span>
                    <Pill status={v.status} />
                  </button>
                ))
              ) : (
                <span className="subtle">Voix à référencer</span>
              )}
            </section>
          );
        })}
      </div>
      {voice && (
        <VoiceEditor
          key={voice.id}
          voice={voice}
          project={project}
          assets={assets}
          command={command}
          onDirty={onDirty}
          onDone={() => setVoice(null)}
        />
      )}
      <div className="section-title">
        <h3>Répliques du plan</h3>
        <span>{shot.dialogue.length} réplique(s)</span>
      </div>
      {shot.dialogue.length ? (
        shot.dialogue.map((line: Any, i: number) => (
          <DialogueEditor
            key={shot.id + "_" + i}
            line={line}
            index={i}
            shot={shot}
            project={project}
            assets={assets}
            command={command}
            onDirty={onDirty}
            onPlace={onPlace}
          />
        ))
      ) : (
        <Empty icon={<Mic size={28} />} heading="Plan sans dialogue">
          Les dialogues proposés pour la suite se trouvent dans les plans des
          chapitres 02 à 04. Les missions permettent de préparer leur
          réécriture.
        </Empty>
      )}
      <div className="info-strip">
        <AudioLines size={17} />
        <span>
          Référencer une voix ne lance aucune synthèse. Importez le résultat
          contrôlé, associez-le à sa réplique puis placez-le sur une piste
          audio.
        </span>
      </div>
    </div>
  );
}

const checkLabels: Record<string, string> = {
  masterFace: "Visage MASTER reconnaissable",
  lipMotion: "Lèvres mobiles et articulation",
  lowerTeeth: "Dents du bas liées à la mâchoire",
  naturalGrillz: "Grillz présents, sans bloc doré figé",
  gaze: "Regard dirigé vers le partenaire",
  voice: "Voix approuvée et synchro",
  continuity: "Vêtements, positions et raccords",
};
function TakeReview({
  take,
  shotId,
  command,
  onDirty,
}: {
  take: Any;
  shotId: string;
  command: Command;
  onDirty: Dirty;
}) {
  const {
    draft: d,
    change,
    dirty,
    saved,
  } = useDraft({ notes: take.notes || "", checks: take.checks || {} }, onDirty);
  return (
    <form
      className="review-form"
      onSubmit={async (e) => {
        e.preventDefault();
        if (await command("take.update", { shotId, takeId: take.id, patch: d }))
          saved();
      }}
    >
      <h3>Contrôle de la prise B</h3>
      <div className="check-grid">
        {Object.entries(checkLabels).map(([k, label]) => (
          <label key={k} className="checkbox">
            <input
              type="checkbox"
              checked={!!d.checks[k]}
              onChange={(e) =>
                change({ ...d, checks: { ...d.checks, [k]: e.target.checked } })
              }
            />
            {label}
          </label>
        ))}
      </div>
      <Field label="Notes de contrôle">
        <textarea
          rows={2}
          value={d.notes}
          onChange={(e) => change({ ...d, notes: e.target.value })}
        />
      </Field>
      <SaveButton dirty={dirty} />
    </form>
  );
}
export function TakesPanel({
  shot,
  assets,
  project,
  command,
  onDirty,
  onPlace,
  onImport,
}: {
  shot: Any;
  assets: Asset[];
  project: Project;
  command: Command;
  onDirty: Dirty;
  onPlace: (
    a: Asset,
    track?: string,
    start?: number,
    duration?: number,
    inFrame?: number,
  ) => void;
  onImport: () => void;
}) {
  const takes = shot.takes || [];
  const [left, setLeft] = useState(takes[0]?.id || ""),
    [right, setRight] = useState(takes.at(-1)?.id || "");
  useEffect(() => {
    setLeft(takes[0]?.id || "");
    setRight(takes.at(-1)?.id || "");
  }, [shot.id, takes.length]);
  const a = takes.find((t: Any) => t.id === left),
    b = takes.find((t: Any) => t.id === right),
    assetA = assets.find((x) => x.id === a?.assetId),
    assetB = assets.find((x) => x.id === b?.assetId);
  const options = takes.map((t: Any, i: number) => (
    <option value={t.id} key={t.id}>
      Prise {i + 1} · {assets.find((x) => x.id === t.assetId)?.label || t.id}
    </option>
  ));
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">CONTRÔLE ARTISTIQUE</span>
          <h2>Comparer. Corriger. Retenir.</h2>
          <p>
            {shot.id} · {shot.action}
          </p>
        </div>
        <a
          className="button"
          href={"/api/package/" + encodeURIComponent(shot.id)}
          download={shot.id + "_handoff.json"}
        >
          <Download size={15} /> Paquet du plan
        </a>
      </header>
      {takes.length ? (
        <>
          <div className="comparison-grid">
            <section>
              <div className="comparison-label">
                <b>A</b>
                <span>Référence / avant</span>
              </div>
              <select
                aria-label="Prise de référence"
                value={left}
                onChange={(e) => setLeft(e.target.value)}
              >
                {options}
              </select>
              <SourcePlayer
                asset={assetA}
                inFrame={a?.inFrame || 0}
                fps={project.fps}
              />
            </section>
            <section>
              <div className="comparison-label">
                <b>B</b>
                <span>Prise à contrôler / après</span>
                {b?.id === shot.selectedTakeId && <Pill status="selected" />}
              </div>
              <select
                aria-label="Prise à comparer"
                value={right}
                onChange={(e) => setRight(e.target.value)}
              >
                {options}
              </select>
              <SourcePlayer
                asset={assetB}
                inFrame={b?.inFrame || 0}
                fps={project.fps}
              />
            </section>
          </div>
          {left === right && (
            <div className="info-strip">
              La même prise est sélectionnée des deux côtés. Importez une
              nouvelle version pour une comparaison avant / après.
            </div>
          )}
          {b && (
            <>
              <TakeReview
                key={b.id}
                take={b}
                shotId={shot.id}
                command={command}
                onDirty={onDirty}
              />
              <div className="row wrap">
                <button
                  className="button primary"
                  disabled={b.id === shot.selectedTakeId}
                  onClick={() =>
                    void command("take.select", {
                      shotId: shot.id,
                      takeId: b.id,
                    })
                  }
                >
                  <Check size={15} /> Retenir cette prise
                </button>
                <button
                  className="button"
                  disabled={!assetB}
                  onClick={() =>
                    assetB &&
                    onPlace(
                      assetB,
                      undefined,
                      shot.startFrame,
                      b.durationFrames || shot.durationFrames,
                      b.inFrame || 0,
                    )
                  }
                >
                  Ajouter au montage…
                </button>
                <span className="subtle">
                  Retenir une prise n’écrase aucun clip existant.
                </span>
              </div>
            </>
          )}
        </>
      ) : (
        <Empty
          icon={<Film size={30} />}
          heading="Aucune prise cinéma pour ce plan"
        >
          Importez un vrai média et associez-le à ce plan depuis la
          bibliothèque.
          <button className="button primary" onClick={onImport}>
            <Plus size={14} /> Importer une prise
          </button>
        </Empty>
      )}
      <section className="reference-rules">
        <h3>Priorité Marvin — bouche & grillz</h3>
        <p>
          Conserver le repos avant la phrase et la fermeture après. Les grillz
          suivent les lèvres et la mâchoire. La maquette 3D prépare les axes ;
          seule la prise cinéma permet de valider le visage et l’articulation.
        </p>
      </section>
    </div>
  );
}

export function MissionsPanel({
  project,
  shot,
  revision,
  command,
  onDirty,
}: {
  project: Project;
  shot: Any;
  revision: number;
  command: Command;
  onDirty: Dirty;
}) {
  const {
    draft: d,
    change,
    dirty,
    saved,
  } = useDraft({ text: "", assignedTo: "any", scope: "shot" }, onDirty);
  const [filter, setFilter] = useState("all");
  const missions = (project.missions || []).filter(
    (m) => filter === "all" || m.status === filter,
  );
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">DIRECTION PAR LES AGENTS</span>
          <h2>Votre intention, dans le studio.</h2>
          <p>
            Des missions versionnées que Claude Code et Codex peuvent lire et
            exécuter via le MCP local.
          </p>
        </div>
        <Terminal size={30} />
      </header>
      <form
        className="mission-compose"
        onSubmit={async (e) => {
          e.preventDefault();
          if (
            await command("mission.add", {
              mission: {
                id: uid("mission"),
                text: d.text,
                assignedTo: d.assignedTo,
                shotIds: d.scope === "shot" ? [shot.id] : [],
                baseRevision: revision,
              },
            })
          ) {
            change({ ...d, text: "" });
            saved();
          }
        }}
      >
        <Field label="Qu’est-ce qu’on change ?">
          <textarea
            required
            minLength={5}
            rows={4}
            placeholder="Marvin : garder la voix approuvée. Préparer une prise de 2,5 s sur « Même par les petites rues ? », repos avant, fermeture naturelle après, regard vers Carla. Comparer à la source avant de réintégrer."
            value={d.text}
            onChange={(e) => change({ ...d, text: e.target.value })}
          />
        </Field>
        <div className="row wrap">
          <Field label="Responsable">
            <select
              value={d.assignedTo}
              onChange={(e) => change({ ...d, assignedTo: e.target.value })}
            >
              <option value="any">Claude ou Codex</option>
              <option value="claude">Claude Code</option>
              <option value="codex">Codex</option>
            </select>
          </Field>
          <Field label="Périmètre">
            <select
              value={d.scope}
              onChange={(e) => change({ ...d, scope: e.target.value })}
            >
              <option value="shot">Plan {shot.id}</option>
              <option value="project">Projet entier</option>
            </select>
          </Field>
          <button className="button primary" disabled={!d.text.trim()}>
            <Send size={14} /> Ajouter à la file
          </button>
        </div>
        <p className="subtle">
          L’agent doit être lancé et connecté au MCP local pour prendre la
          mission. L’ajouter à la file ne démarre aucune génération payante.
        </p>
      </form>
      <div className="section-title">
        <h3>File des missions</h3>
        <select
          aria-label="Filtrer les missions"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        >
          <option value="all">Tous les statuts</option>
          {["queued", "working", "review", "done", "failed"].map((s) => (
            <option key={s} value={s}>
              {titleStatus[s]}
            </option>
          ))}
        </select>
      </div>
      {missions.length ? (
        missions
          .slice()
          .reverse()
          .map((m) => (
            <article className="mission-card" key={m.id}>
              <header>
                <Pill status={m.status} />
                <span>
                  {m.assignedTo === "any" ? "Claude / Codex" : m.assignedTo}
                </span>
                <span>{m.shotIds?.join(", ") || "Projet"}</span>
                <span>r{m.baseRevision}</span>
              </header>
              <p>{m.text}</p>
              {m.result && (
                <pre className="mission-result">
                  {typeof m.result === "string"
                    ? m.result
                    : JSON.stringify(m.result, null, 2)}
                </pre>
              )}
              <footer>
                <small>{new Date(m.createdAt).toLocaleString("fr-FR")}</small>
                <label className="row">
                  Statut{" "}
                  <select
                    aria-label="Statut de la mission"
                    value={m.status}
                    onChange={(e) =>
                      void command("mission.update", {
                        missionId: m.id,
                        patch: { status: e.target.value },
                      })
                    }
                  >
                    {["queued", "working", "review", "done", "failed"].map(
                      (s) => (
                        <option key={s} value={s}>
                          {titleStatus[s]}
                        </option>
                      ),
                    )}
                  </select>
                </label>
              </footer>
            </article>
          ))
      ) : (
        <Empty
          icon={<ClipboardList size={28} />}
          heading="Votre prochaine direction commence ici"
        >
          Les missions conservent le texte, les plans concernés, le responsable
          et la révision de départ.
        </Empty>
      )}
    </div>
  );
}

export function HistoryPanel({
  revisions,
  revision,
  command,
  onError,
}: {
  revisions: Any[];
  revision: number;
  command: Command;
  onError: (s: string) => void;
}) {
  const [selected, setSelected] = useState<Any | null>(null),
    [busy, setBusy] = useState(false);
  const inspect = async (n: number) => {
    setBusy(true);
    try {
      setSelected(await api("/api/revisions/" + n));
    } catch (e) {
      onError(String(e));
    }
    setBusy(false);
  };
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">HISTORIQUE LOCAL</span>
          <h2>Reprendre, à n’importe quel moment.</h2>
          <p>
            Chaque action manuelle ou agent crée une révision. Restaurer produit
            une nouvelle version.
          </p>
        </div>
        <a
          className="button"
          href="/api/files/project"
          download="angle-mort-project.json"
        >
          <FileJson size={15} /> Projet JSON
        </a>
      </header>
      <div className="history-layout">
        <div className="revision-list">
          {revisions.map((r) => (
            <button
              className={
                "revision-item " +
                (selected?.revision === r.revision ? "selected" : "")
              }
              key={r.revision}
              onClick={() => void inspect(r.revision)}
            >
              <span className="revision-number">{r.revision}</span>
              <div>
                <strong>
                  {r.type || r.commandType || r.command_type || "État initial"}
                </strong>
                <span>
                  {r.actor || "studio"} ·{" "}
                  {new Date(r.createdAt || r.created_at).toLocaleString(
                    "fr-FR",
                  )}
                </span>
              </div>
              {r.revision === revision && <Pill>Actuelle</Pill>}
            </button>
          ))}
        </div>
        <div className="revision-preview">
          {busy ? (
            <LoaderCircle className="spin" />
          ) : selected ? (
            <>
              <h3>Révision {selected.revision}</h3>
              <p>{selected.project.title}</p>
              <dl className="metadata">
                <div>
                  <dt>Plans</dt>
                  <dd>{selected.project.shots.length}</dd>
                </div>
                <div>
                  <dt>Clips au montage</dt>
                  <dd>{selected.project.timeline.clips.length}</dd>
                </div>
                <div>
                  <dt>Missions</dt>
                  <dd>{selected.project.missions?.length || 0}</dd>
                </div>
              </dl>
              <button
                className="button"
                onClick={() =>
                  download(
                    JSON.stringify(selected.project, null, 2),
                    "angle-mort-r" + selected.revision + ".json",
                  )
                }
              >
                <Download size={14} /> Télécharger cet état
              </button>
              <button
                className="button primary"
                disabled={selected.revision === revision}
                onClick={() => {
                  if (
                    window.confirm(
                      "Restaurer la révision " +
                        selected.revision +
                        " ? Votre état actuel restera dans l’historique.",
                    )
                  )
                    void command("revision.restore", {
                      revision: selected.revision,
                    });
                }}
              >
                <RotateCcw size={14} /> Restaurer en nouvelle révision
              </button>
              <JsonDetail value={selected.project} />
            </>
          ) : (
            <Empty
              icon={<GitBranch size={28} />}
              heading="Choisissez une révision"
            >
              Consultez son contenu avant de la restaurer.
            </Empty>
          )}
        </div>
      </div>
    </div>
  );
}

export function ExportsPanel({
  project,
  jobs,
  revision,
  startJob,
  cancelJob,
}: {
  project: Project;
  jobs: Any[];
  revision: number;
  startJob: StartJob;
  cancelJob: (id: string) => void;
}) {
  const [profile, setProfile] = useState("preview"),
    [range, setRange] = useState("media"),
    [start, setStart] = useState(0),
    [end, setEnd] = useState(240);
  const maxMedia = Math.max(
    0,
    ...project.timeline.clips.map((c) => c.startFrame + c.durationFrames),
  );
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">RENDU & LIVRAISON</span>
          <h2>Sortir un vrai fichier.</h2>
          <p>
            FFmpeg assemble les médias de la timeline. Chaque tâche garde l’état
            exact de la révision utilisée.
          </p>
        </div>
        <span className="pill">Révision {revision}</span>
      </header>
      <form
        className="export-form"
        onSubmit={(e) => {
          e.preventDefault();
          void startJob("export", {
            profile,
            ...(range === "custom" ? { startFrame: start, endFrame: end } : {}),
          });
        }}
      >
        <div className="export-profiles">
          {[
            {
              id: "preview",
              ratio: "16:9",
              name: "Aperçu de contrôle",
              detail: "10 secondes · 640 × 360",
            },
            {
              id: "youtube",
              ratio: "16:9",
              name: "YouTube",
              detail: "1920 × 1080 · MP4 H.264",
            },
            {
              id: "tiktok",
              ratio: "9:16",
              name: "TikTok / vertical",
              detail: "1080 × 1920 · MP4 H.264",
            },
          ].map((p) => (
            <button
              type="button"
              className={
                "export-profile " + (profile === p.id ? "selected" : "")
              }
              key={p.id}
              onClick={() => setProfile(p.id)}
            >
              <span
                className={
                  "aspect-icon " + (p.ratio === "9:16" ? "vertical" : "")
                }
              >
                {p.ratio}
              </span>
              <strong>{p.name}</strong>
              <small>{p.detail}</small>
              {profile === p.id && <Check size={15} />}
            </button>
          ))}
        </div>
        <div className="export-range">
          <Field label="Plage de rendu">
            <select value={range} onChange={(e) => setRange(e.target.value)}>
              <option value="media">
                {profile === "preview"
                  ? "10 premières secondes"
                  : "Jusqu’au dernier clip réel"}
              </option>
              <option value="custom">
                Images de début et fin personnalisées
              </option>
            </select>
          </Field>
          {range === "custom" && (
            <>
              <NumberField
                label="Début (images)"
                value={start}
                onChange={setStart}
                min={0}
                max={project.totalFrames - 1}
              />
              <NumberField
                label="Fin exclue (images)"
                value={end}
                onChange={setEnd}
                min={start + 1}
                max={project.totalFrames}
              />
            </>
          )}
          <button
            className="button primary"
            disabled={!project.timeline.clips.length}
          >
            <Play size={14} /> Lancer le rendu local
          </button>
        </div>
        <p className="subtle">
          Médias montés jusqu’à {tc(maxMedia, project.fps)}. Conducteur préparé
          sur {tc(project.totalFrames, project.fps)}. Les espaces vides sont
          rendus noirs et silencieux. Le recadrage de chaque clip règle le plein
          écran vertical.
        </p>
      </form>
      <div className="row wrap download-links">
        <a
          className="button"
          href="/api/files/subtitles"
          download="angle-mort.srt"
        >
          <Download size={14} /> Sous-titres SRT
        </a>
        <a
          className="button"
          href="/api/files/project"
          download="angle-mort-project.json"
        >
          <FileJson size={14} /> Projet JSON
        </a>
        <button
          className="button"
          onClick={() => void startJob("blender_project", {})}
        >
          Construire le projet Blender
        </button>
      </div>
      <div className="section-title">
        <h3>Tâches locales</h3>
        <span>
          {jobs.filter((j) => ["running", "queued"].includes(j.status)).length}{" "}
          active(s)
        </span>
      </div>
      <JobList jobs={jobs} cancelJob={cancelJob} />
    </div>
  );
}
export function JobList({
  jobs,
  cancelJob,
}: {
  jobs: Any[];
  cancelJob: (id: string) => void;
}) {
  return jobs.length ? (
    <div className="job-list">
      {jobs.map((j) => (
        <article key={j.id} className="job-card">
          <header>
            <div className="row">
              {j.status === "running" ? (
                <LoaderCircle className="spin" size={17} />
              ) : (
                <Film size={17} />
              )}
              <strong>
                {(
                  {
                    export: "Export vidéo",
                    proxy: "Proxy de lecture",
                    waveform: "Forme d’onde",
                    audio_normalize: "Normalisation audio",
                    blender_frame: "Image Blender",
                    blender_project: "Projet Blender",
                  } as Any
                )[j.type] || j.type}
              </strong>
              <span>{j.params?.profile || j.params?.shotId || ""}</span>
            </div>
            <Pill status={j.status} />
          </header>
          <progress
            max="100"
            value={
              j.progress > 0 && j.progress <= 1
                ? j.progress * 100
                : j.progress || 0
            }
          />
          {j.error && <p className="error-text">{j.error}</p>}
          <footer>
            <span>{new Date(j.createdAt).toLocaleString("fr-FR")}</span>
            {["running", "queued"].includes(j.status) && (
              <button
                className="text-button danger"
                onClick={() => cancelJob(j.id)}
              >
                <Square size={12} /> Annuler la tâche
              </button>
            )}
            {j.outputAssets?.map((a: Any) => (
              <a
                key={a.id || a}
                className="button"
                href={a.url || "/media/" + a.id}
                download={a.label}
              >
                <Download size={13} />
                {a.label || "Résultat"}
              </a>
            ))}
          </footer>
          {j.logTail && (
            <details>
              <summary>Journal du traitement</summary>
              <pre>
                {Array.isArray(j.logTail) ? j.logTail.join("\n") : j.logTail}
              </pre>
            </details>
          )}
        </article>
      ))}
    </div>
  ) : (
    <Empty icon={<Film size={27} />} heading="Aucune tâche lancée">
      Les exports, proxies, formes d’onde et rendus Blender apparaîtront ici
      avec leur progression réelle.
    </Empty>
  );
}

export function ConnectionsPanel({
  diagnostics,
  onRefresh,
}: {
  diagnostics: Any;
  onRefresh: () => void;
}) {
  const programs = diagnostics.programs || {};
  return (
    <div className="content-page">
      <header className="page-heading">
        <div>
          <span className="eyebrow">ATELIER LOCAL</span>
          <h2>Vos outils, reliés au projet.</h2>
          <p>
            Le studio travaille sur cette machine. L’authentification des
            fournisseurs se fait dans leur propre outil.
          </p>
        </div>
        <button className="button" onClick={onRefresh}>
          <RotateCcw size={14} /> Vérifier à nouveau
        </button>
      </header>
      <div className="connection-grid">
        {Object.entries(programs).map(([id, raw]) => {
          const p = raw as Any;
          return (
            <section key={id} className="connection-card">
              <header>
                <Terminal size={21} />
                <Pill status={p.available ? "completed" : "queued"}>
                  {p.available ? "Programme détecté" : "À installer"}
                </Pill>
              </header>
              <h3>
                {id === "ffmpeg"
                  ? "FFmpeg"
                  : id === "blender"
                    ? "Blender"
                    : id === "claude"
                      ? "Claude Code"
                      : id === "codex"
                        ? "Codex"
                        : id === "higgsfield"
                          ? "Higgsfield"
                          : id}
              </h3>
              <p>
                {id === "higgsfield"
                  ? "CLI détectée ≠ compte authentifié. Génération payante désactivée tant que compte, modèle et coût ne sont pas validés."
                  : ["claude", "codex"].includes(id)
                    ? "Connectez le serveur MCP local depuis votre client pour lire les missions et piloter le studio."
                    : id === "blender"
                      ? "Rendus et scènes .blend à partir des caméras, personnages et objets du projet."
                      : "Traitement local des médias ; aucun téléversement externe."}
              </p>
              {p.path && <code>{p.path}</code>}
            </section>
          );
        })}
      </div>
      <section className="integration-note">
        <ShieldCheck size={22} />
        <div>
          <h3>Même projet, mêmes commandes, même historique.</h3>
          <p>
            Le serveur MCP stdio fourni expose les plans, les médias, les
            commandes, les jobs et les missions. Configurez-le dans Claude Code
            ou Codex avec le lanceur du dossier <code>apps/studio-local</code>.
            Aucune session connectée dans ChatGPT n’est transférée
            automatiquement.
          </p>
          <code className="command-line">python studio.py mcp</code>
        </div>
      </section>
      <div className="section-title">
        <h3>Ressources du studio</h3>
      </div>
      <div className="resource-list">
        {Object.entries(diagnostics.resources || {}).map(([k, raw]) => {
          const r = raw as Any;
          return (
            <div key={k}>
              <span>{k}</span>
              <Pill status={r.available ? "completed" : "failed"}>
                {r.available ? "Disponible" : "Manquante"}
              </Pill>
            </div>
          );
        })}
      </div>
      <JsonDetail value={diagnostics} />
    </div>
  );
}
