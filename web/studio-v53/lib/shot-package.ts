import type { StudioProject, StudioShot } from "./project-schema";

export type ShotPackage = {
  schemaVersion: "1.0";
  projectId: string;
  shotId: string;
  prompt: string;
  promptSource: "generated" | "custom";
  constraints: string[];
  camera: StudioShot["camera"];
  actors: StudioShot["actors"];
  dialogue: StudioShot["dialogue"];
  references: unknown[];
  timing: { fps: number; startFrame: number; endFrame: number; durationFrames: number; editDurationSeconds: number };
  files: { shotJson: string; cameraJson: string; promptMarkdown: string };
  handoff: { mode: "agent_mcp"; connected: false; note: string };
};

/** Pure browser/Worker builder. Exporting a package never submits a paid job. */
export function getShotPackage(project: StudioProject, shot: StudioShot): ShotPackage {
  const duration = shot.durationFrames / project.fps;
  const actorIds = new Set(shot.actors.map((actor) => actor.id));
  const characterRules = Array.isArray(project.characters)
    ? project.characters.flatMap((entry: unknown) => {
      if (!entry || typeof entry !== "object") return [];
      const character = entry as { id?: unknown; visualRules?: unknown };
      if (typeof character.id !== "string" || !actorIds.has(character.id) || !Array.isArray(character.visualRules)) return [];
      return character.visualRules.filter((rule): rule is string => typeof rule === "string").map((rule) => `${character.id} : ${rule}`);
    }) : [];
  const constraints = [
    "Préserver les visages MASTER, les vêtements, accessoires et positions de référence.",
    "Respecter la caméra et l’axe de dialogue. Le JSON caméra décrit la mise en scène ; il ne constitue pas une entrée 3D garantie du modèle vidéo.",
    "Les timecodes, placements et réglages actuels sont dans shot.json et camera.json. Réconcilier toute ancienne valeur d’un prompt édité avant la génération.",
    "Conserver les voix approuvées au montage. Un dialogue proposé ou sans audio associé reste à enregistrer et à valider.",
    ...(actorIds.has("marvin") ? ["Pour Marvin : lèvres mobiles, grillz présents avec exposition naturelle, dents du bas suivant la mâchoire, repos avant la réplique et fermeture naturelle après."] : []),
    ...characterRules,
    "Diriger le regard vers le partenaire indiqué. Contrôler les mains, contacts, accessoires et raccords sur la vidéo produite.",
    "Une prise reçue reste à contrôler ; ni la fin d’une génération ni son enregistrement ne valent validation artistique.",
    "Pour MAGI-2 : durée générée entière de 4 à 30 s ; images début/fin OU références image/vidéo/audio, sans combiner ces deux modes.",
  ];
  const actors = shot.actors.map((actor) => `${actor.id}: position [${actor.position.join(", ")}], rotation ${actor.yaw.toFixed(3)} rad, ${actor.motion}${actor.gaze?.targetActorId ? `, regard vers ${actor.gaze.targetActorId}` : ""}`).join("\n");
  const dialogue = shot.dialogue.length
    ? shot.dialogue.map((line) => `${line.speaker} (${(line.startFrame / project.fps).toFixed(2)}–${(line.endFrame / project.fps).toFixed(2)} s, ${line.status}) : « ${line.text} »${line.audioUrl ? ` [audio : ${line.audioUrl}]` : " [audio à fournir]"}`).join("\n")
    : "Aucun dialogue prévu dans ce plan.";
  const generatedPrompt = [
    `ANGLE MORT — ${shot.id} — préparation de plan cinéma`,
    `Durée utile : ${duration.toFixed(2)} secondes, ${project.fps} images/seconde. Scène ${shot.sceneId}, décor ${shot.setId}.`,
    `Action : ${shot.action}`,
    `Caméra ${shot.camera.id}, focale ${shot.camera.focalMm} mm, capteur vertical ${shot.camera.sensorHeightMm} mm. Position [${shot.camera.position.join(", ")}], cible [${shot.camera.target.join(", ")}].`,
    `Placement et jeu :\n${actors}`,
    `Dialogue et son :\n${dialogue}`,
    shot.userNotes ? `Notes de préparation :\n${shot.userNotes}` : "",
    `Contraintes à contrôler :\n${constraints.map((value) => `- ${value}`).join("\n")}`,
  ].filter(Boolean).join("\n\n");
  // The editor edits the entire displayed prompt. Treat its saved value as a
  // complete authored prompt, rather than embedding another full prompt in it.
  const prompt = shot.prompt || generatedPrompt;
  const promptSource = shot.prompt ? "custom" as const : "generated" as const;
  const timing = { fps: project.fps, startFrame: shot.startFrame, endFrame: shot.endFrame, durationFrames: shot.durationFrames, editDurationSeconds: duration };
  const projectId = project.id ?? "angle-mort-s1";
  const handoff = {
    mode: "agent_mcp" as const,
    connected: false as const,
    note: "Paquet préparé pour l’agent connecté à Higgsfield. Ce studio ne dispose pas d’un appel de génération Higgsfield intégré. Vérifier le catalogue et le coût avant toute soumission.",
  };
  const referencedSourceIds = new Set(shot.sourceRefs.filter((ref): ref is string => typeof ref === "string").map((ref) => ref.split(":")[0]));
  const sources = Array.isArray(project.sources) ? project.sources.filter((source: unknown) => source !== null && typeof source === "object" && referencedSourceIds.has(String((source as Record<string, unknown>).id))) : [];
  const masterPaths: Record<string, string> = {
    marvin: "/legacy/assets/MARVIN_MASTER_APPROUVE.png",
    carla: "/legacy/assets/CARLA_REFERENCE_APPROUVEE.png",
  };
  const masters = shot.actors.flatMap((actor) => masterPaths[actor.id] ? [{ role: "character_master", actorId: actor.id, sitePath: masterPaths[actor.id], accessibility: "private_site_asset" }] : []);
  const existingFrameNames: Record<string, string> = { dylan: "DYLAN_UTILITAIRE_V52_720.jpg", ji: "JI_UTILITAIRE_V52_720.jpg" };
  const existingFrames = shot.actors.flatMap((actor) => existingFrameNames[actor.id] ? [{ role: "existing_frame", referenceStatus: "EXISTING_FRAME_V52", actorId: actor.id, sitePath: `/references/${existingFrameNames[actor.id]}`, repositoryPath: `episodes/ep01/versions/v52/references/${existingFrameNames[actor.id]}`, sourceCommit: "66199c9a5066c21c521cfe571ed6f41809fa4cd9", accessibility: "private_site_asset", note: "Image de l’épisode V52 ; ne constitue pas un nouveau MASTER approuvé." }] : []);
  const references = [...shot.sourceRefs, ...sources, ...masters, ...existingFrames];
  const shotJson = JSON.stringify({ schemaVersion: "1.0", projectId, shot, timing, constraints, references, handoff }, null, 2);
  const cameraJson = JSON.stringify({ shotId: shot.id, coordinateSystem: project.coordinateSystem, camera: shot.camera, actors: shot.actors, timing }, null, 2);
  const extraConstraints = promptSource === "custom" ? `\n\n## Contraintes du projet\n\n${constraints.map((value) => `- ${value}`).join("\n")}` : "";
  const promptMarkdown = `# ${shot.id}\n\n${prompt}${extraConstraints}\n\n## Références du plan\n\n\`\`\`json\n${JSON.stringify(references, null, 2)}\n\`\`\`\n\n${handoff.note}\n`;
  return { schemaVersion: "1.0", projectId, shotId: shot.id, prompt, promptSource, constraints, camera: shot.camera, actors: shot.actors, dialogue: shot.dialogue, references, timing, files: { shotJson, cameraJson, promptMarkdown }, handoff };
}
