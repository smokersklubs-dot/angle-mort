"""Provider handoffs with immutable inputs and explicit readiness.

No credentials are read from the repository. Building a packet never uploads,
spends credits or calls a provider. The official Higgsfield CLI is an optional
separate executable; its OAuth session belongs to the local user.
"""
from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

OFFICIAL_SOURCES = {
    "installation": "https://higgsfield.ai/CLI",
    "integration": "https://higgsfield.ai/enterprise-help-center/platform/integrations",
    "cli": "https://github.com/higgsfield-ai/cli",
    "modelSchemas": "https://github.com/higgsfield-ai/cli/blob/main/MODELS.md",
    "mcp": "https://mcp.higgsfield.ai/mcp",
}
CLI_VERIFIED_VERSION = "1.2.2"
VERIFIED_DATE = "2026-11-30"


def _asset_reference(asset, purpose, **extra):
    return {"assetId": asset["id"], "label": asset.get("label"), "purpose": purpose,
            "role": asset.get("role"), "characterId": asset.get("characterId"),
            "kind": asset.get("kind"), "sha256": asset.get("sha256"), "sizeBytes": asset.get("sizeBytes"),
            "localPath": asset.get("path"), "localUrl": asset.get("url"),
            "metadata": asset.get("metadata", {}), "accessibility": "local_vault_only",
            "uploadedToProvider": False, **extra}


def build_shot_package(project, shot_id, assets, revision=0):
    shot = next((s for s in project.get("shots", []) if s["id"] == shot_id), None)
    if shot is None:
        raise ValueError("Shot not found: " + str(shot_id))
    asset_list = list(assets.values()) if isinstance(assets, dict) else list(assets or [])
    by_id = {a["id"]: a for a in asset_list}
    fps = project.get("fps", 24)
    actor_ids = {a["id"] for a in shot.get("actors", [])}
    characters = [c for c in project.get("characters", []) if c["id"] in actor_ids]
    references, missing, voices = [], [], []
    seen = set()

    def add(asset_id, purpose, **extra):
        asset = by_id.get(asset_id)
        if asset is None:
            missing.append({"type": "missing_asset", "assetId": asset_id, "purpose": purpose})
            return
        key = (asset_id, purpose)
        if key not in seen:
            seen.add(key)
            references.append(_asset_reference(asset, purpose, **extra))

    for character in characters:
        ids = list(character.get("referenceAssetIds", []))
        ids += [a["id"] for a in asset_list if a.get("characterId") == character["id"] and a.get("role") in {"master", "reference"}]
        if not ids:
            missing.append({"type": "character_reference", "characterId": character["id"]})
        for asset_id in dict.fromkeys(ids):
            add(asset_id, "character_master" if by_id.get(asset_id, {}).get("role") == "master" else "continuity_reference")
        if not any(by_id.get(i, {}).get("role") == "master" for i in ids):
            missing.append({"type": "master_not_identified", "characterId": character["id"],
                            "note": "An existing continuity frame is not a newly approved MASTER."})
    for prop in shot.get("props", []):
        if prop.get("assetId"):
            add(prop["assetId"], "scene_asset", propId=prop["id"])
    selected = next((t for t in shot.get("takes", []) if t["id"] == shot.get("selectedTakeId")), None)
    if selected:
        add(selected["assetId"], "existing_take", inFrame=selected.get("inFrame", 0), durationFrames=shot["durationFrames"])
    source_edit = next((a for a in asset_list if a.get("role") == "reference_edit"), None)
    if source_edit and shot.get("mediaRef"):
        add(source_edit["id"], "approved_edit_window", inFrame=shot.get("mediaInFrame", shot["startFrame"]),
            outFrame=shot.get("mediaOutFrame", shot["endFrame"]),
            extractionRequired=True, note="Extract this window locally before any provider upload; do not send the whole episode by default.")
    for index, line in enumerate(shot.get("dialogue", [])):
        speaker = line.get("speaker", line.get("speakerId", line.get("characterId")))
        voice = next((v for v in project.get("voices", []) if v.get("characterId") == speaker and v.get("status") == "approved"), None)
        asset_id = line.get("audioAssetId") or line.get("voiceAssetId") or (voice or {}).get("referenceAssetId")
        item = {"dialogueIndex": index, "characterId": speaker, "text": line.get("text", ""),
                "startFrame": line.get("startFrame", 0), "endFrame": line.get("endFrame", shot["durationFrames"]),
                "textStatus": line.get("status", "draft"), "voiceRecord": copy.deepcopy(voice),
                "assetId": asset_id, "status": "unbound", "audioSource": line.get("audioSource")}
        if asset_id in by_id:
            add(asset_id, "dialogue_audio", dialogueIndex=index)
            item["status"] = "approved_voice_reference" if voice else "attached_audio_needs_approval"
        elif source_edit and line.get("audioSource") == shot.get("mediaRef"):
            item.update(status="approved_edit_audio_requires_extraction", sourceAssetId=source_edit["id"],
                        sourceInFrame=shot.get("mediaInFrame", shot["startFrame"]),
                        sourceDurationFrames=shot["durationFrames"],
                        note="The retained edit contains the approved voice plus its mix. A clean speech stem has not been verified by this packet.")
            missing.append({"type": "isolated_dialogue_audio", "dialogueIndex": index, "recoverableFromEdit": True})
        else:
            missing.append({"type": "dialogue_audio", "dialogueIndex": index, "characterId": speaker})
        voices.append(item)
    constraints = [
        "Conserver les visages MASTER, les vêtements et les accessoires de référence.",
        "Conserver les dialogues et les voix approuvées; ne pas les recréer par défaut.",
        "Respecter les placements, regards et raccords de l’axe caméra.",
        "La caméra et la maquette 3D servent à préparer le plan; leur reproduction exacte par un modèle vidéo doit être contrôlée.",
        "Une prise reçue doit être revue avant d’être sélectionnée dans le montage.",
    ]
    if "marvin" in actor_ids:
        constraints += ["Grillz or haut et bas présents, exposition naturelle pendant la parole.",
                        "Lèvres mobiles; dents du bas solidaires de la mâchoire; aucun bloc doré figé.",
                        "Bouche au repos avant la réplique et fermeture naturelle après; regard vers le partenaire prévu."]
    for character in characters:
        constraints += [character["id"] + " : " + str(rule) for rule in character.get("visualRules", [])]
    camera = shot["camera"]
    timings = {"fps": fps, "startFrame": shot["startFrame"], "endFrame": shot["endFrame"],
               "durationFrames": shot["durationFrames"], "editDurationSeconds": shot["durationFrames"]/fps,
               "frameConvention": "half_open_timeline; camera/dialogue/keyframe frames local to shot",
               "generatedDurationSeconds": None, "generatedDurationStatus": "resolve_against_live_model_schema"}
    generated_prompt = "\n\n".join([
        f"ANGLE MORT — {shot_id}. Durée utile {shot['durationFrames']/fps:.3f} s à {fps} images/seconde.",
        "Action : " + shot.get("action", ""),
        f"Décor {shot.get('setId')}. Caméra {camera.get('movement', 'locked')}, focale {camera.get('focalMm')} mm, position {camera.get('position')}, cible {camera.get('target')}.",
        "Placement et jeu : " + json.dumps(shot.get("actors", []), ensure_ascii=False),
        "Dialogues exacts : " + " / ".join(f"{v['characterId']} : « {v['text']} » ({v['startFrame']/fps:.3f}–{v['endFrame']/fps:.3f} s)" for v in voices),
        "Contraintes :\n" + "\n".join("- " + c for c in constraints),
        str(shot.get("userNotes", "")),
    ]).strip()
    prompt = shot.get("prompt") or generated_prompt
    budget = copy.deepcopy(project.get("settings", {}).get("providerBudget", {}))
    budget.setdefault("budgetLimitCredits", project.get("settings", {}).get("generationBudgetCredits"))
    budget.update({"currency": "workspace_credits", "estimatedCredits": None,
                   "approved": False, "generationAllowed": False,
                   "reason": "A live model schema, selected workspace, exact quote and authorized allocation are required."})
    snapshot = {"projectId": project["id"], "revision": revision, "shot": shot,
                "references": references, "voices": voices, "constraints": constraints}
    digest = hashlib.sha256(json.dumps(snapshot, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()
    camera_json = {"coordinateSystem": "right_handed_y_up_metres; Blender(x,-z,y)", "shotId": shot_id,
                   "camera": camera, "actors": shot.get("actors", []), "props": shot.get("props", []), "timing": timings}
    package = {"schemaVersion": "2.0", "projectId": project["id"], "shotId": shot_id,
               "revision": revision, "snapshotSha256": digest,
               "createdAt": datetime.now(timezone.utc).isoformat(), "prompt": prompt,
               "promptSource": "custom" if shot.get("prompt") else "generated", "constraints": constraints,
               "camera": copy.deepcopy(camera), "actors": copy.deepcopy(shot.get("actors", [])),
               "props": copy.deepcopy(shot.get("props", [])), "dialogue": copy.deepcopy(shot.get("dialogue", [])),
               "voices": voices, "references": references, "sourceRefs": copy.deepcopy(shot.get("sourceRefs", [])),
               "timing": timings, "missingInputs": missing, "budget": budget,
               "provider": {"name": "higgsfield", "preferredModel": "MAGI-2 (availability and quality to verify)",
                            "selectedModel": None, "status": "local_packet_ready_not_submitted", "officialSources": OFFICIAL_SOURCES},
               "handoff": {"mode": "local_agent_cli_or_mcp", "connected": False,
                           "note": "Le paquet local ne prouve pas une connexion Higgsfield. Connecter la CLI officielle ou le MCP externe, choisir le modèle réel et vérifier son coût avant soumission."},
               "review": {"automaticTechnicalChecks": ["duration", "decodability", "audio_presence", "source_hashes"],
                          "manualChecks": ["MASTER likeness", "clothing and props", "gaze and continuity", "lip-sync and natural closure", "lower grillz attached to jaw", "no frozen gold block"],
                          "artisticApproved": False}}
    package["files"] = {"shotJson": json.dumps(snapshot, indent=2, ensure_ascii=False),
                        "cameraJson": json.dumps(camera_json, indent=2, ensure_ascii=False),
                        "promptMarkdown": "# " + shot_id + "\n\n" + prompt + "\n\n## Contraintes conservées\n\n" + "\n".join("- " + c for c in constraints) + "\n"}
    return package


def write_shot_package(package, destination):
    """Export JSON/Markdown only. Media stays in the vault until deliberately used."""
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "shot.json", "camera.json", "prompt.md"):
        if (destination/name).exists():
            raise ValueError("Choose a new packet directory; existing packets are immutable")
    (destination/"package.json").write_text(json.dumps(package, indent=2, ensure_ascii=False), encoding="utf-8")
    for name, key in [("shot.json", "shotJson"), ("camera.json", "cameraJson"), ("prompt.md", "promptMarkdown")]:
        (destination/name).write_text(package["files"][key], encoding="utf-8")
    return str(destination)


class HiggsfieldCLI:
    """Bounded read-only helper around documented 1.2.2 CLI subcommands.

    There is deliberately no auth-token printing or unattended login. Generation
    is performed by the user's connected agent using the reviewed CLI plan.
    """
    def __init__(self, executable=None):
        self.executable = executable or os.environ.get("ANGLE_MORT_HIGGSFIELD") or shutil.which("higgsfield")

    def _run(self, args):
        if not self.executable:
            return {"ok": False, "status": "not_installed", "nextStep": "npm i -g @higgsfield/cli"}
        try:
            process = subprocess.run([self.executable, *args], capture_output=True, text=True, timeout=30, shell=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return {"ok": False, "status": "unavailable", "error": str(exc)}
        if process.returncode:
            return {"ok": False, "status": "requires_user_connection", "exitCode": process.returncode,
                    "error": process.stderr.strip()[:3000],
                    "nextStep": "higgsfield auth login; then higgsfield workspace list and higgsfield workspace set <id>"}
        try:
            data = json.loads(process.stdout)
        except json.JSONDecodeError:
            data = process.stdout.strip()[:200000]
        return {"ok": True, "data": data}

    def status(self):
        # Account success, not binary presence, establishes an authenticated connection.
        result = self._run(["account", "status", "--json"])
        result["authenticated"] = result["ok"]
        return result

    def catalog(self):
        return self._run(["model", "list", "--json"])

    def model(self, model):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", model):
            raise ValueError("Invalid model ID")
        return self._run(["model", "get", model, "--json"])

    def job(self, job_id):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,150}", job_id):
            raise ValueError("Invalid provider job ID")
        return self._run(["generate", "get", job_id, "--json"])


def build_cli_generation_plan(package, model, parameters, media, workspace, assets):
    """Prepare documented argv, without executing or uploading.

    The checked profiles are intentionally small. Other models (including any
    future MAGI-2 entry) need their live schema verified by the connected agent.
    ``media`` maps documented CLI media flags to immutable asset IDs. Whole edit
    references are excluded: extract the desired shot/voice first.
    """
    profiles = {
        "kling3_0": {"aspect_ratio": {"16:9", "9:16", "1:1"}, "mode": {"std", "pro", "4k"}, "sound": {"on", "off"}, "duration": None},
        "seedance_2_0": {"aspect_ratio": {"16:9", "9:16", "4:3", "3:4", "1:1", "21:9", "auto"}, "mode": {"std", "fast"}, "resolution": {"480p", "720p", "1080p", "4k"}, "generate_audio": {True, False}, "duration": None},
    }
    if model not in profiles:
        raise ValueError("Model profile not verified in this adapter. Inspect the live Higgsfield model schema; no command was generated.")
    if not isinstance(parameters, dict) or set(parameters)-set(profiles[model]):
        raise ValueError("Unsupported model parameter")
    if not isinstance(media, dict):
        raise ValueError("media must map CLI media names to asset ID lists")
    for key, value in parameters.items():
        if key == "duration":
            if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 30:
                raise ValueError("Duration must be a whole number between 1 and 30; the live schema may constrain it further")
        elif value not in profiles[model][key]:
            raise ValueError("Unsupported value for " + key)
    if model == "seedance_2_0" and parameters.get("mode") == "fast" and parameters.get("resolution") in {"1080p", "4k"}:
        raise ValueError("Seedance fast mode supports only 480p/720p")
    allowed_media = {"start-image", "end-image"} if model == "kling3_0" else {"start-image", "end-image", "image-references", "video-references", "audio-references"}
    if set(media)-allowed_media:
        raise ValueError("Media input unsupported by this model")
    workspace = Path(workspace).resolve()
    by_id = {a["id"]: a for a in (assets.values() if isinstance(assets, dict) else assets)}
    flags = ["--prompt", package["prompt"] + "\n\n" + "\n".join(package["constraints"])]
    for key, value in parameters.items():
        flags += ["--" + key, str(value).lower() if isinstance(value, bool) else str(value)]
    input_assets = []
    for media_flag, ids in media.items():
        if not isinstance(ids, list) or not ids or len(ids) > 12:
            raise ValueError("Media values must be nonempty bounded lists of asset IDs")
        if media_flag in {"start-image", "end-image"} and len(ids) != 1:
            raise ValueError(media_flag + " accepts one asset")
        for asset_id in ids:
            asset = by_id.get(asset_id)
            if not asset or asset.get("role") == "reference_edit":
                raise ValueError("Import a specific reference or extract the shot window before preparing a provider upload")
            expected_kind = "audio" if media_flag == "audio-references" else "video" if media_flag == "video-references" else "image"
            if asset.get("kind") != expected_kind:
                raise ValueError("Wrong media kind for " + media_flag)
            path = (workspace / asset["path"]).resolve()
            if not path.is_relative_to(workspace/"media") or not path.is_file():
                raise ValueError("Reference must exist in the managed local vault")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != asset.get("sha256"):
                raise ValueError("Reference hash changed: " + asset_id)
            flags += ["--" + media_flag, str(path)]
            input_assets.append({"assetId": asset_id, "sha256": digest, "flag": media_flag})
    if model == "seedance_2_0":
        counts = {key: len(ids) for key,ids in media.items()}
        if sum(counts.values()) > 12 or counts.get("audio-references", 0) > 3 or counts.get("video-references", 0) > 3 or sum(counts.get(k, 0) for k in ("start-image", "end-image", "image-references")) > 9:
            raise ValueError("Too many media references for Seedance 2.0")
        if counts.get("audio-references") and not any(counts.get(k) for k in ("start-image", "end-image", "image-references", "video-references")):
            raise ValueError("An audio reference requires an image or video reference")
    return {"provider": "higgsfield", "model": model, "sourceRevision": package["revision"],
            "snapshotSha256": package["snapshotSha256"], "inputAssets": input_assets,
            "catalogCheckCommand": ["higgsfield", "model", "get", model, "--json"],
            "accountCheckCommand": ["higgsfield", "account", "status", "--json"],
            "costCommand": ["higgsfield", "generate", "cost", model, *flags, "--json"],
            "submitCommand": ["higgsfield", "generate", "create", model, *flags, "--json"],
            "executed": False, "estimatedCredits": None, "authorizedCredits": None,
            "warning": "Cost commands with local media auto-upload those files. Run only after account, selected workspace, live parameters and intended uploads are checked. Execute submit only with an exact quote and authorized budget.",
            "verifiedCLI": CLI_VERIFIED_VERSION, "verifiedDate": VERIFIED_DATE,
            "officialSources": OFFICIAL_SOURCES}
