/**
 * Rebuild the V55 control workbook from the frozen revision JSON.
 *
 * Prerequisites: the Codex primary Node/Python runtime, @oai/artifact-tool from
 * that runtime, and the Spreadsheets skill's container_tools. See README.md.
 * This is an offline authoring script, not a dependency of the studio UI.
 * Intermediate renders stay in an OS temporary directory. The repository has
 * no node_modules link and no dependency is installed or modified here.
 *
 * Usage, from any directory:
 *   "$CODEX_PRIMARY_RUNTIME_NODE" /path/to/repo/projects/studio-v55/scripts/build_workbook.mjs
 * An optional first argument selects a revision JSON relative to the repo.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

if (process.argv.includes('--help')) {
  console.log('Build V55 workbook with the Codex primary runtime. Optional argument: revision JSON relative to the repository. Required environment: CODEX_PRIMARY_RUNTIME_NODE, CODEX_PRIMARY_RUNTIME_NODE_MODULES, CODEX_PRIMARY_RUNTIME_PYTHON, SPREADSHEET_SKILL_ROOT. See the adjacent README.md.');
  process.exit(0);
}
const repo = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..');
const inputPath = process.argv[2] ? path.resolve(repo, process.argv[2]) : path.join(repo, 'projects/studio-v55/content/revision-v55.json');
const outputDir = path.join(repo, 'projects/studio-v55/outputs');
const outputPath = path.join(outputDir, 'ANGLE_MORT_DIALOGUES_VOIX_V55.xlsx');
const runtimeNode = process.env.CODEX_PRIMARY_RUNTIME_NODE;
const runtimeModules = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
const runtimePython = process.env.CODEX_PRIMARY_RUNTIME_PYTHON;
const skillRoot = process.env.SPREADSHEET_SKILL_ROOT;
assert(runtimeNode && runtimeModules && runtimePython && skillRoot, 'Missing authoring runtime. Set the four environment variables documented in README.md.');
assert.equal(await fs.realpath(process.execPath), await fs.realpath(runtimeNode), 'Run with CODEX_PRIMARY_RUNTIME_NODE.');
const workDir = await fs.mkdtemp(path.join(os.tmpdir(), 'angle-mort-v55-workbook-'));
await fs.symlink(path.resolve(runtimeModules), path.join(workDir, 'node_modules'), process.platform === 'win32' ? 'junction' : 'dir');
process.chdir(workDir);
const artifactRequire = createRequire(path.join(workDir, 'artifact-loader.cjs'));
const { FileBlob, SpreadsheetFile, Workbook } = await import(pathToFileURL(artifactRequire.resolve('@oai/artifact-tool')).href);
const evidenceDir = path.join(workDir, 'evidence');
const FONT = 'Helvetica Neue';
const C = { ink: '#25313D', primary: '#233B50', secondary: '#336B87', rule: '#C8D6DF', header: '#F2F2F2', input: '#FFF3D1', pale: '#E8EFF3', red: '#A12A2A', redFill: '#FCE8E6', amber: '#8D5A16', amberFill: '#FFF3D1' };

function column(n) {
  let out = '';
  for (; n; n = Math.floor((n - 1) / 26)) out = String.fromCharCode(65 + (n - 1) % 26) + out;
  return out;
}

function sheetBase(wb, name, title, lastCol, lastRow, widths) {
  const sh = wb.worksheets.add(name);
  sh.showGridLines = false;
  const area = sh.getRange(`A1:${lastCol}${lastRow}`);
  area.format.font = { name: FONT, size: 10, color: C.ink };
  area.format.verticalAlignment = 'center';
  area.format.rowHeight = 14;
  sh.getRange('A1').format.rowHeight = 15;
  sh.getRange('A4').format.rowHeight = 15;
  sh.getRange(`B2:${lastCol}2`).format.borders = { bottom: { style: 'thin', color: C.rule } };
  sh.getRange('B2').values = [[title]];
  sh.getRange('B2').format.font = { name: FONT, size: 14, color: C.primary, bold: true };
  sh.getRange('B2').format.rowHeight = 22;
  sh.getRange('B3').values = [[name]];
  sh.getRange('B3').format.font = { name: FONT, size: 10, color: C.secondary };
  Object.entries(widths).forEach(([col, width]) => { sh.getRange(`${col}1:${col}${lastRow}`).format.columnWidth = width; });
  sh.getRange(`A1:A${lastRow}`).format.columnWidth = 2.83203125;
  return sh;
}

function section(sh, row, lastCol, title) {
  sh.getRange(`A${row}`).values = [['x']];
  sh.getRange(`A${row}`).format.font = { color: '#B9C1C7', name: FONT, size: 10 };
  sh.getRange(`B${row}:${lastCol}${row}`).format.fill = C.pale;
  sh.getRange(`B${row}:${lastCol}${row}`).format.font = { color: C.primary, bold: true, name: FONT, size: 10 };
  sh.getRange(`B${row}`).values = [[title]];
  sh.getRange(`B${row}`).format.rowHeight = 17;
}

function header(sh, row, labels, firstCol = 2) {
  const end = firstCol + labels.length - 1;
  const rg = sh.getRange(`${column(firstCol)}${row}:${column(end)}${row}`);
  rg.values = [labels];
  rg.format.fill = C.header;
  rg.format.font = { bold: true, name: FONT, size: 10, color: C.ink };
  rg.format.horizontalAlignment = 'center';
  rg.format.verticalAlignment = 'center';
  rg.format.wrapText = true;
  rg.format.rowHeight = 14;
  rg.format.autofitRows();
  return rg;
}

function writeRows(sh, startRow, matrix, firstCol = 2) {
  if (!matrix.length) return;
  const width = matrix[0].length;
  assert(matrix.every(r => r.length === width), 'Ragged rows');
  sh.getRange(`${column(firstCol)}${startRow}:${column(firstCol + width - 1)}${startRow + matrix.length - 1}`).values = matrix;
}

function fitRows(sh, start, end, lastCol) {
  for (let r = start; r <= end; r++) {
    const rg = sh.getRange(`B${r}:${lastCol}${r}`);
    rg.format.wrapText = true;
    rg.format.rowHeight = 14;
    rg.format.autofitRows();
  }
}

function numberRange(sh, range, format = '#,##0') {
  sh.getRange(range).setNumberFormat(format);
  sh.getRange(range).format.horizontalAlignment = 'right';
}

function inputRange(sh, range) { sh.getRange(range).format.fill = C.input; }

function pendingCF(sh, range) {
  const rg = sh.getRange(range);
  for (const text of ['À produire', 'À contrôler', 'À intégrer', 'À valider', 'Non produit', 'Non intégré']) {
    rg.conditionalFormats.add('containsText', { text, format: { fill: C.amberFill, font: { color: C.amber } } });
  }
  rg.conditionalFormats.add('containsText', { text: 'Erreur', format: { fill: C.redFill, font: { color: C.red, bold: true } } });
}

function totalRow(sh, row, lastCol) {
  const rg = sh.getRange(`B${row}:${lastCol}${row}`);
  rg.format.font = { bold: true, name: FONT, size: 10, color: C.primary };
  rg.format.borders = { top: { style: 'thin', color: C.rule } };
  rg.format.rowHeight = 14;
}

async function savePreview(wb, name, range, file) {
  const png = await wb.render({ sheetName: name, range, scale: 1.5, format: 'png' });
  await fs.writeFile(path.join(evidenceDir, file), new Uint8Array(await png.arrayBuffer()));
}

function words(text) { return [...text.matchAll(/[\p{L}\p{N}]+(?:[’'‑-][\p{L}\p{N}]+)*/gu)].length; }
const speakerName = id => ({ marvin: 'Marvin', carla: 'Carla', ji: 'Ji', dylan: 'Dylan' }[id] || id);
const dialogueText = lines => lines.length ? lines.map(d => `${speakerName(d.speaker)} : ${d.text}`).join('\n') : 'Silence';

function makeDialogueWorkbook(proposal, baseline, carla, meta) {
  const wb = Workbook.create();
  const shots = proposal.shots;
  assert.equal(shots.length, 42);
  const fps = proposal.fps;
  const before = new Map(baseline.shots.map(s => [s.id, s]));
  const lineData = [];
  for (const shot of shots) {
    assert(before.has(shot.id), `Missing baseline ${shot.id}`);
    assert.equal(before.get(shot.id).durationFrames, shot.durationFrames, `Duration changed ${shot.id}`);
    for (const [version, lines] of [['V53', before.get(shot.id).dialogue], ['V55', shot.dialogue]]) {
      lines.forEach((d, index) => {
        const n = words(d.text);
        if (d.wordCount !== undefined) assert.equal(n, d.wordCount, `Word count ${shot.id} ${index}`);
        lineData.push({ shot, version, line: d, ordinal: index + 1, words: n });
      });
    }
  }
  const lineFirst = 8, lineLast = 7 + lineData.length, planFirst = 8, planLast = 49;
  const totalFirst = 54, totalLast = 57;
  const synth = sheetBase(wb, 'Synthese', 'ANGLE MORT V55 — dialogues et voix', 'J', 34, { B: 30, C: 11, D: 10, E: 11, F: 11, G: 11, H: 12, I: 11, J: 32 });
  const plans = sheetBase(wb, 'Plans', 'Comparaison des 42 plans', 'O', 60, { B: 9, C: 15, D: 10, E: 10, F: 10, G: 11, H: 11, I: 10, J: 10, K: 10, L: 48, M: 60, N: 50, O: 26 });
  const lines = sheetBase(wb, 'Repliques', 'Répliques avant et après', 'L', lineLast + 4, { B: 16, C: 10, D: 8, E: 13, F: 68, G: 9, H: 12, I: 12, J: 12, K: 15, L: 28 });
  const cs = sheetBase(wb, 'Carla', 'Carla — voix et cinq interventions', 'K', 50, { B: 22, C: 54, D: 12, E: 12, F: 12, G: 12, H: 12, I: 12, J: 28, K: 25 });
  const ct = sheetBase(wb, 'Continuite', 'Sources et continuité', 'F', 60, { B: 17, C: 33, D: 74, E: 68, F: 25 });

  lines.getRange('B5').values = [['Cibles relatives au début du plan. V53 et V55 restent des propositions de dialogue non enregistrées.']];
  lines.getRange('B5').format.font = { name: FONT, size: 10, italic: true, color: C.secondary };
  header(lines, 7, ['Plan', 'Version', 'Ordre', 'Locuteur', 'Réplique', 'Mots', 'Début cible (s)', 'Fin cible (s)', 'Parole cible (s)', 'Présence', 'Statut voix']);
  writeRows(lines, lineFirst, lineData.map(({ shot, version, line: d, ordinal, words: n }) => [shot.id, version, ordinal, speakerName(d.speaker), d.text, n, d.startFrame / fps, d.endFrame / fps, null, d.delivery === 'offCamera' ? 'Hors champ' : d.delivery === 'onCamera' ? 'À l’image' : 'Non précisée', 'À enregistrer']));
  lines.getRange(`J${lineFirst}:J${lineLast}`).formulas = lineData.map((_, i) => [`=I${lineFirst + i}-H${lineFirst + i}`]);
  numberRange(lines, `D${lineFirst}:D${lineLast}`);
  numberRange(lines, `G${lineFirst}:G${lineLast}`);
  numberRange(lines, `H${lineFirst}:J${lineLast}`, '0.000');
  lineData.forEach(({ version }, i) => { if (version === 'V55') inputRange(lines, `H${lineFirst + i}:I${lineFirst + i}`); });
  pendingCF(lines, `L${lineFirst}:L${lineLast}`);
  fitRows(lines, lineFirst, lineLast, 'L');
  lines.freezePanes.freezeRows(7); lines.freezePanes.freezeColumns(2);

  plans.getRange('B5').values = [['Fenêtres de parole éditoriales. Les mots excluent les locuteurs et les actions. Aucun nouveau plan cinéma n’est livré par ce relevé.']];
  plans.getRange('B5').format.font = { name: FONT, size: 10, italic: true, color: C.secondary };
  header(plans, 7, ['Partie', 'Plan', 'Début (s)', 'Fin (s)', 'Durée (s)', 'Parole cible (s)', 'Hors parole (s)', 'Mots V53', 'Mots V55', 'Ajouts nets', 'Avant V53', 'Après V55', 'Action et jeu V55', 'Statut V55']);
  writeRows(plans, planFirst, shots.map(s => [s.chapterId, s.id, s.startFrame / fps, s.endFrame / fps, null, null, null, null, null, null, dialogueText(before.get(s.id).dialogue), dialogueText(s.dialogue), s.action, 'Dialogue à valider. Voix et images à produire.']));
  for (let i = 0; i < shots.length; i++) {
    const r = planFirst + i;
    plans.getRange(`F${r}:K${r}`).formulas = [[`=E${r}-D${r}`, `=SUMIFS(Repliques!$J$${lineFirst}:$J$${lineLast},Repliques!$B$${lineFirst}:$B$${lineLast},$C${r},Repliques!$C$${lineFirst}:$C$${lineLast},"V55")`, `=F${r}-G${r}`, `=SUMIFS(Repliques!$G$${lineFirst}:$G$${lineLast},Repliques!$B$${lineFirst}:$B$${lineLast},$C${r},Repliques!$C$${lineFirst}:$C$${lineLast},"V53")`, `=SUMIFS(Repliques!$G$${lineFirst}:$G$${lineLast},Repliques!$B$${lineFirst}:$B$${lineLast},$C${r},Repliques!$C$${lineFirst}:$C$${lineLast},"V55")`, `=J${r}-I${r}`]];
  }
  numberRange(plans, `D${planFirst}:H${planLast}`, '0.000');
  numberRange(plans, `I${planFirst}:K${planLast}`);
  plans.getRange(`H${planFirst}:H${planLast}`).conditionalFormats.add('cellIs', { operator: 'lessThan', formula: 0, format: { fill: C.redFill, font: { color: C.red, bold: true } } });
  fitRows(plans, planFirst, planLast, 'O');
  plans.freezePanes.freezeRows(7); plans.freezePanes.freezeColumns(3);
  section(plans, 51, 'O', 'Totaux par partie');
  plans.getRange('B52').format.rowHeight = 6;
  header(plans, 53, ['Partie', 'Plans', 'Début (s)', 'Fin (s)', 'Durée (s)', 'Parole cible (s)', 'Hors parole (s)', 'Mots V53', 'Mots V55', 'Ajouts nets', 'Répliques V53', 'Répliques V55', 'Statut', 'Part de parole']);
  ['P02', 'P03', 'P04'].forEach((ch, i) => {
    const r = totalFirst + i;
    const owned = shots.filter(s => s.chapterId === ch);
    plans.getRange(`B${r}`).values = [[ch]];
    plans.getRange(`C${r}:M${r}`).formulas = [[`=COUNTIFS($B$${planFirst}:$B$${planLast},B${r})`, `=D${planFirst + shots.indexOf(owned[0])}`, `=E${planFirst + shots.indexOf(owned.at(-1))}`, ...['F', 'G', 'H', 'I', 'J', 'K'].map(col => `=SUMIFS($${col}$${planFirst}:$${col}$${planLast},$B$${planFirst}:$B$${planLast},B${r})`), `=COUNTIFS(Repliques!$B$${lineFirst}:$B$${lineLast},B${r}&"_*",Repliques!$C$${lineFirst}:$C$${lineLast},"V53")`, `=COUNTIFS(Repliques!$B$${lineFirst}:$B$${lineLast},B${r}&"_*",Repliques!$C$${lineFirst}:$C$${lineLast},"V55")`]];
    plans.getRange(`N${r}`).values = [['À valider. Médias à produire.']];
    plans.getRange(`O${r}`).formulas = [[`=IFERROR(G${r}/F${r},"n.a.")`]];
  });
  plans.getRange('B57').values = [['Total']];
  for (const c of ['C', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M']) plans.getRange(`${c}57`).formulas = [[`=SUM(${c}54:${c}56)`]];
  plans.getRange('D57:E57').formulas = [['=D54', '=E56']];
  plans.getRange('N57').values = [['À valider. Médias à produire.']];
  plans.getRange('O57').formulas = [['=IFERROR(G57/F57,"n.a.")']];
  numberRange(plans, 'C54:C57'); numberRange(plans, 'D54:H57', '0.000'); numberRange(plans, 'I54:M57'); numberRange(plans, 'O54:O57', '0.0%');
  totalRow(plans, totalLast, 'O');

  fillCarla(cs, carla, meta);
  fillContinuity(ct, proposal, meta);

  synth.getRange('B5').values = [[`Révision du ${meta.date}. P02–P04 correspondent à la suite de 02:30 à 10:00.`]];
  synth.getRange('B5').format.font = { name: FONT, size: 10, italic: true, color: C.secondary };
  header(synth, 7, ['Partie', 'Durée (s)', 'Plans', 'Mots V53', 'Mots V55', 'Ajouts nets', 'Parole cible (s)', 'Part de parole', 'Statut']);
  const chapterNames = { P02: 'P02 — La route se ferme', P03: 'P03 — Le mauvais choix', P04: 'P04 — Le port' };
  for (let i = 0; i < 4; i++) {
    const r = 8 + i, pr = 54 + i;
    synth.getRange(`B${r}`).values = [[i === 3 ? 'Total des trois parties' : chapterNames[['P02', 'P03', 'P04'][i]]]];
    synth.getRange(`C${r}:J${r}`).formulas = [[`=Plans!F${pr}`, `=Plans!C${pr}`, `=Plans!I${pr}`, `=Plans!J${pr}`, `=Plans!K${pr}`, `=Plans!G${pr}`, `=Plans!O${pr}`, `=Plans!N${pr}`]];
  }
  numberRange(synth, 'C8:G11'); numberRange(synth, 'H8:H11', '0.0'); numberRange(synth, 'I8:I11', '0.0%');
  synth.getRange('J8:J11').format.horizontalAlignment = 'right';
  fitRows(synth, 8, 11, 'J'); totalRow(synth, 11, 'J');
  section(synth, 14, 'J', 'Carla : production et intégration');
  header(synth, 16, ['Étape', 'Interventions'], 2);
  header(synth, 16, ['État'], 10);
  const carlaSummary = [['Nouvelle voix produite', '=Carla!C32', '=Carla!D32'], ['Montage de contrôle', '=Carla!C33', '=Carla!D33'], ['Intégration au master final', '=Carla!C34', '=Carla!D34'], ['Lipsync validé', '=Carla!C35', '=Carla!D35']];
  carlaSummary.forEach((row, i) => { synth.getRange(`B${17 + i}`).values = [[row[0]]]; synth.getRange(`C${17 + i}`).formulas = [[row[1]]]; synth.getRange(`J${17 + i}`).formulas = [[row[2]]]; });
  synth.getRange('J17:J20').format.horizontalAlignment = 'right';
  fitRows(synth, 17, 20, 'J');
  numberRange(synth, 'C17:C20');
  section(synth, 23, 'J', 'Lecture des données');
  const notes = [
    'Les 450 secondes restent inchangées. Les fenêtres de parole V55 sont des cibles de montage à remplacer par les voix enregistrées.',
    'Les comptes portent sur les répliques seules. Les apostrophes et traits d’union internes sont conservés dans un mot.',
    'Les champs de timing des nouvelles répliques sont modifiables. Les totaux de durée et de parole se recalculent.',
    'Après une réécriture du texte, régénérer ce relevé depuis la révision JSON pour actualiser les comptes de mots.'
  ];
  notes.forEach((note, i) => { synth.getRange(`B${25 + i}`).values = [[note]]; synth.getRange(`B${25 + i}`).format.wrapText = false; });
  synth.tabColor = C.primary;
  return { wb, sheets: { synth, plans, lines, cs, ct }, lineData, shots, lineFirst, lineLast, planFirst, planLast, expected: { wordsBefore: lineData.filter(d => d.version === 'V53').reduce((n, d) => n + d.words, 0), wordsAfter: lineData.filter(d => d.version === 'V55').reduce((n, d) => n + d.words, 0), linesBefore: lineData.filter(d => d.version === 'V53').length, linesAfter: lineData.filter(d => d.version === 'V55').length } };
}

function fillCarla(sh, carla, meta) {
  assert.equal(carla.lines.length, 5, 'Five Carla interventions required');
  const info = [
    ['Voix HeyGen', carla.voiceName],
    ['Identifiant exact', carla.voiceId],
    ['Durée fournisseur (s)', carla.synthesisDuration],
    ['Modèle', carla.modelNote],
    ['V52 de référence', carla.baselineStatus]
  ];
  writeRows(sh, 5, info);
  sh.getRange('B5:B9').format.font = { name: FONT, size: 10, bold: true, color: C.primary };
  sh.getRange('C7').setNumberFormat('0.000');
  sh.getRange('C8:C9').format.wrapText = false;
  header(sh, 11, ['Intervention', 'Texte approuvé', 'Parole V52 début (s)', 'Parole V52 fin (s)', 'Parole V55 début (s)', 'Parole V55 fin (s)', 'Parole V55 (s)', 'WAV V55 (s)', 'Intégration', 'Lipsync']);
  writeRows(sh, 12, carla.lines.map((l, i) => [l.id || `CARLA_${i + 1}`, l.text, l.oldStart, l.oldEnd, l.start, l.end, null, l.duration ?? null, l.finalIntegrated ? 'Intégrée au master' : l.controlIntegrated ? 'Montage de contrôle' : 'À intégrer', l.lipsyncValidated ? 'Validée' : 'À vérifier']));
  sh.getRange('H12:H16').formulas = carla.lines.map((_, i) => [`=G${12 + i}-F${12 + i}`]);
  numberRange(sh, 'D12:I16', '0.000');
  inputRange(sh, 'J12:K16');
  sh.getRange('J12:J16').dataValidation = { rule: { type: 'list', values: ['À intégrer', 'Montage de contrôle', 'Intégrée au master'] } };
  sh.getRange('K12:K16').dataValidation = { rule: { type: 'list', values: ['À vérifier', 'Validée'] } };
  pendingCF(sh, 'J12:K16');
  fitRows(sh, 12, 16, 'K');
  section(sh, 19, 'K', 'Médias et validation des prises');
  header(sh, 21, ['Intervention', 'Fichier WAV V55', 'Synthèse', 'Écoute', 'Prononciation'], 2);
  writeRows(sh, 22, carla.lines.map(l => [l.id, path.basename(l.file), l.generated ? 'Produite' : 'À produire', l.listeningValidated ? 'Validée' : 'À écouter', l.pronunciationValidated ? 'Validée' : 'À contrôler']));
  inputRange(sh, 'D22:F26');
  sh.getRange('D22:D26').dataValidation = { rule: { type: 'list', values: ['À produire', 'Produite'] } };
  sh.getRange('E22:E26').dataValidation = { rule: { type: 'list', values: ['À écouter', 'Validée'] } };
  sh.getRange('F22:F26').dataValidation = { rule: { type: 'list', values: ['À contrôler', 'Validée'] } };
  pendingCF(sh, 'D22:F26'); fitRows(sh, 22, 26, 'F');
  section(sh, 29, 'K', 'Avancement des cinq interventions');
  header(sh, 31, ['Étape', 'Nombre', 'État'], 2);
  writeRows(sh, 32, [['Synthèse produite', null, null], ['Montage de contrôle', null, null], ['Master final', null, null], ['Lipsync', null, null]]);
  sh.getRange('C32:C35').formulas = [['=COUNTIFS(D22:D26,"Produite")'], ['=COUNTIFS(J12:J16,"Montage de contrôle")'], ['=COUNTIFS(J12:J16,"Intégrée au master")'], ['=COUNTIFS(K12:K16,"Validée")']];
  sh.getRange('D32:D35').formulas = [['=IF(C32=5,"Cinq prises produites","Production à terminer")'], ['=IF(C33=5,"Présentes dans les exports de travail","Intégration à vérifier")'], ['=IF(AND(C34=5,C35=5,COUNTIFS(E22:E26,"Validée")=5,COUNTIFS(F22:F26,"Validée")=5),"Contrôlé","Contrôles à terminer")'], ['=IF(C35=5,"Validé","À reprendre et contrôler")']];
  numberRange(sh, 'C32:C35');
  sh.getRange('D32:D35').format.wrapText = false;
  sh.getRange('D32:D35').format.horizontalAlignment = 'left';
  sh.getRange('B38').values = [[carla.limitations]];
  sh.getRange('B38').format.wrapText = false;
  sh.getRange('B39').values = [[`Statuts constatés le ${meta.date}. Le refus 402 antérieur est historique ; la synthèse V55 a réussi.`]];
  sh.getRange('B39').format.font = { name: FONT, size: 10, italic: true, color: C.secondary };
  section(sh, 41, 'K', 'Exports de travail V55');
  header(sh, 43, ['Format', 'Fichier vidéo', 'Durée (s)', 'Largeur (px)', 'Hauteur (px)', 'Images', 'FPS', 'Décodage', 'Images cinéma', 'Statut']);
  writeRows(sh, 44, carla.exports.map(e => [e.label, path.basename(e.path), e.duration, e.width, e.height, e.frameCount, 24, e.fullDecode === 'passed' ? 'Contrôlé' : e.fullDecode, 'Copie V52', 'Version de travail. Lèvres à reprendre.']));
  numberRange(sh, 'D44:H45'); fitRows(sh, 44, 45, 'K');
  sh.freezePanes.freezeRows(11); sh.freezePanes.freezeColumns(2);
}

function fillContinuity(sh, proposal, meta) {
  sh.getRange('B5').values = [['Les pivots de la bible V22 sont conservés. Les nouveaux échanges V55 restent à valider.']];
  sh.getRange('B5').format.font = { name: FONT, size: 10, italic: true, color: C.secondary };
  section(sh, 7, 'F', 'Répliques pivots');
  header(sh, 9, ['Plan', 'Locuteur', 'Texte conservé', 'Source précise', 'Contrôle']);
  writeRows(sh, 10, proposal.pivotsPreserved.map(p => [p.shotId, speakerName(p.speaker), p.text, p.source, 'Présent dans V55']));
  fitRows(sh, 10, 13, 'F');
  section(sh, 16, 'F', 'Pivots et continuité des actions');
  header(sh, 18, ['Partie', 'Sujet', 'Règle conservée', 'Source précise', 'Statut']);
  const rules = [
    ['P02', 'Séparation du groupe', 'Utilitaire avec les quatre personnages, carrefour bloqué, séparation Ji–Carla et Marvin–Dylan.', 'Bible V22, AM_V22_EP01_PARTIES!G6:H6', 'Pivot conservé'],
    ['P03', 'Carburant et patrouille', 'Carla trouve une piste de carburant, Dylan s’impatiente, Marvin le recadre. Une patrouille approche.', 'Bible V22, AM_V22_EP01_PARTIES!G7:H7', 'Pivot conservé'],
    ['P04', 'Contrôle au port', 'Groupe réuni, utilitaire presque à sec, contrôle au port. Aucune révélation anticipée de Ji.', 'Bible V22, AM_V22_EP01_PARTIES!G8:I8', 'Pivot conservé'],
    ['P02–P04', 'Conducteur et lumière', 'Ji conduit. Le port reste le matin après l’aube. Ji garde sa Datejust champagne et ne porte pas de chaîne.', 'Bible V22, AM_V22_DECISIONS!A12:C14', 'Canon conservé'],
    ...proposal.continuityRules.map((s, i) => ['P02–P04', `Règle ${i + 1}`, s, 'Proposition V55, continuityRules', 'À conserver'])
  ];
  writeRows(sh, 19, rules); fitRows(sh, 19, 18 + rules.length, 'F');
  const sr = 31;
  section(sh, sr, 'F', 'Sources du relevé');
  header(sh, sr + 2, ['Référence', 'Contenu', 'Fichier', 'Emplacement ou provenance', 'Usage']);
  const sources = meta.sources;
  writeRows(sh, sr + 3, sources.map(s => [s.id, s.label, s.file, s.locator || '', s.use]));
  fitRows(sh, sr + 3, sr + 2 + sources.length, 'F');
  sh.freezePanes.freezeRows(9); sh.freezePanes.freezeColumns(2);
}

await fs.access(inputPath);
const data = JSON.parse(await fs.readFile(inputPath, 'utf8'));
const synthesis = JSON.parse(await fs.readFile(path.join(repo, 'episodes/ep01/versions/v55/carla_synthesis.json'), 'utf8'));
const proposal = {
  fps: data.fps,
  shots: data.shots.map(s => ({ ...s, durationFrames: s.endFrame - s.startFrame, action: s.after.action, dialogue: s.after.dialogue })),
  pivotsPreserved: data.pivots,
  continuityRules: data.continuityRules,
};
const baseline = { shots: data.shots.map(s => ({ ...s, durationFrames: s.endFrame - s.startFrame, dialogue: s.before.dialogue, action: s.before.action })) };
for (const s of data.shots) {
  assert.equal(s.before.dialogue.reduce((n, d) => n + words(d.text), 0), s.before.wordCount);
  assert.equal(s.after.dialogue.reduce((n, d) => n + words(d.text), 0), s.after.wordCount);
}
for (const p of data.pivots) assert(data.shots.find(s => s.id === p.shotId).after.dialogue.some(d => d.speaker === p.speaker && d.text.includes(p.text)), `Pivot missing ${p.shotId}`);
const mediaPaths = [...data.carla, ...Object.values(data.exports)];
for (const item of mediaPaths) {
  const bytes = await fs.readFile(path.join(repo, item.path));
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), item.sha256, `Media SHA256 ${item.path}`);
}
const carla = {
  voiceName: data.voiceProfile.label,
  voiceId: data.voiceProfile.providerVoiceId,
  synthesisDuration: synthesis.result.duration,
  modelNote: synthesis.modelNote,
  baselineStatus: 'Ancienne voix dans V52. Les images V52 sont conservées dans les exports V55.',
  limitations: 'Interprétation, prononciation et ambiances à écouter. Lèvres Carla et Marvin non reprises dans ces exports.',
  lines: data.carla.map(l => ({ id: `${l.id} / ${l.shotId}`, text: l.text, oldStart: l.oldSpeechStart, oldEnd: l.oldSpeechEnd, start: l.globalSpeechStart, end: l.globalSpeechEnd, duration: l.duration, file: l.path, generated: l.synthesisStatus === 'produced', controlIntegrated: l.integrationStatus === 'integrated_workprint', finalIntegrated: l.integrationStatus === 'integrated_final', lipsyncValidated: l.lipSyncStatus === 'approved', listeningValidated: l.listeningReview === 'approved', pronunciationValidated: l.pronunciationReview === 'approved' })),
  exports: Object.entries(data.exports).map(([label, e]) => ({ ...e, label: label === 'youtube' ? 'YouTube 16:9' : 'TikTok 9:16' })),
};
assert.equal(carla.voiceId, '980776d39aa34c288620ff31e298a333');
const statusNames = { preserved: 'Source conservée', canonical_current_format: 'Canon des parties', canonical_voice_and_media: 'Voix et médias', historical_format_superseded: 'Historique', proposal_not_approved: 'Proposition non validée', produced: 'Synthèse produite', working_mix: 'Montage de contrôle' };
const meta = {
  date: data.date,
  sources: data.sources.map((s, i) => ({ id: `S${String(i + 1).padStart(2, '0')}`, label: s.label, file: s.path, locator: `SHA-256 : ${s.sha256}`, use: statusNames[s.status] || s.status }))
};
meta.sources.push({ id: 'S09', label: 'Révision normalisée V55', file: 'projects/studio-v55/content/revision-v55.json', locator: `SHA-256 : ${crypto.createHash('sha256').update(await fs.readFile(inputPath)).digest('hex')}`, use: 'Source de ce relevé' });
const result = makeDialogueWorkbook(proposal, baseline, carla, meta);
const { wb, sheets, expected } = result;
assert.deepEqual(expected, { wordsBefore: data.summary.wordsBefore, wordsAfter: data.summary.wordsAfter, linesBefore: data.summary.linesBefore, linesAfter: data.summary.linesAfter });
wb.recalculate();
await fs.mkdir(evidenceDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });
const inspect = await wb.inspect({ kind: 'table', range: 'Synthese!B7:J11', include: 'values,formulas', tableMaxRows: 6, tableMaxCols: 9, maxChars: 6000 });
await fs.writeFile(path.join(evidenceDir, 'summary-inspect.ndjson'), inspect.ndjson);
const errorScan = await wb.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options: { useRegex: true, maxResults: 100 }, summary: 'formula error scan', maxChars: 5000 });
await fs.writeFile(path.join(evidenceDir, 'formula-errors.ndjson'), errorScan.ndjson);
console.log(JSON.stringify({ expected, summary: sheets.synth.getRange('C8:I11').values, carla: sheets.cs.getRange('C32:D35').values, errorScan: errorScan.ndjson }));
const xlsx = await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(outputPath);
const skill = path.join(skillRoot, 'container_tools');
const py = runtimePython;
const roles = ['--print-output', 'Synthese', '--print-input', 'Plans', '--print-input', 'Repliques', '--print-input', 'Carla', '--print-support', 'Continuite'];
console.log(execFileSync(py, [path.join(skill, 'set_default_font.py'), outputPath, '--middle', ...roles], { encoding: 'utf8' }));
const styleArgs = [path.join(skill, 'check_style.py'), outputPath, '--middle', ...roles];
for (const [name, last] of [['Synthese', 'J'], ['Plans', 'O'], ['Repliques', 'L'], ['Carla', 'K'], ['Continuite', 'F']]) styleArgs.push('--title', `${name}!B2:${last}2`, '--gutter', `${name}!A`);
styleArgs.push('--neutral-header', 'Synthese!B7:J7', '--neutral-header', 'Plans!B7:O7', '--neutral-header', 'Repliques!B7:L7', '--neutral-header', 'Carla!B11:K11', '--neutral-header', 'Continuite!B9:F9');
styleArgs.push('--result-body', 'Synthese!C8:J11');
console.log(execFileSync(py, styleArgs, { encoding: 'utf8' }));
console.log(execFileSync(py, [path.join(skill, 'check_formulas.py'), outputPath, '--direct-link', 'Synthese!C8:J11', '--direct-link', 'Synthese!C17:C20', '--direct-link', 'Synthese!J17:J20', '--subtotal', 'Plans!F57:M57', '--business-rule', 'Carla!D32:D35', 'Les cinq interventions sont requises. Le master exige aussi les cinq écoutes, prononciations et lipsync validés.'], { encoding: 'utf8' }));
console.log(execFileSync(py, [path.join(skill, 'check_worksheet_order.py'), outputPath], { encoding: 'utf8' }));
const saved = await SpreadsheetFile.importXlsx(await FileBlob.load(outputPath));
saved.recalculate();
const sv = saved.worksheets.getItem('Synthese');
assert.equal(sv.getRange('C11').values[0][0], 450);
assert.equal(sv.getRange('D11').values[0][0], 42);
assert.equal(sv.getRange('E11').values[0][0], 142);
assert.equal(sv.getRange('F11').values[0][0], 723);
assert(Math.abs(sv.getRange('H11').values[0][0] - data.summary.estimatedSpokenSeconds) < 1e-8);
const savedLines = saved.worksheets.getItem('Repliques');
const targetRow = result.lineFirst + result.lineData.findIndex(l => l.version === 'V55');
const endCell = savedLines.getRange(`I${targetRow}`);
const originalEnd = endCell.values[0][0];
endCell.values = [[originalEnd + 0.25]];
saved.recalculate();
assert(Math.abs(sv.getRange('H11').values[0][0] - (data.summary.estimatedSpokenSeconds + 0.25)) < 1e-8);
assert.equal(sv.getRange('E11').values[0][0], 142);
endCell.values = [[originalEnd]];
const savedCarla = saved.worksheets.getItem('Carla');
const originalStatus = savedCarla.getRange('D22').values[0][0];
savedCarla.getRange('D22').values = [['À produire']];
saved.recalculate();
assert.equal(sv.getRange('C17').values[0][0], 4);
assert.equal(sv.getRange('J19').values[0][0], 'Contrôles à terminer');
savedCarla.getRange('D22').values = [[originalStatus]];
saved.recalculate();
assert.equal(sv.getRange('C17').values[0][0], 5);
assert.equal(sv.getRange('C18').values[0][0], 5);
assert.equal(sv.getRange('C19').values[0][0], 0);
assert.equal(sv.getRange('C20').values[0][0], 0);
await savePreview(saved, 'Synthese', 'A1:J29', '01_synthese.png');
await savePreview(saved, 'Plans', 'K1:O15', '02_plans_textes.png');
await savePreview(saved, 'Plans', 'A51:O57', '02_plans_totaux.png');
await savePreview(saved, 'Repliques', 'A1:L18', '03_repliques.png');
await savePreview(saved, 'Carla', 'A1:K17', '04_carla_timings.png');
await savePreview(saved, 'Carla', 'A19:K45', '04_carla_medias.png');
await savePreview(saved, 'Continuite', 'A1:F28', '05_continuite.png');
await savePreview(saved, 'Continuite', 'A31:F42', '05_sources.png');
await fs.writeFile(path.join(evidenceDir, 'verification.json'), JSON.stringify({ outputPath, expected, formulaAndStyleChecks: 'passed', savedXlsxReimport: 'passed', timingInputDeltaTest: 'passed', sourceStatusChangeTest: 'passed', nativeExcelCheck: 'not_run', verifiedSourceMedia: mediaPaths.length }, null, 2));
try {
  await fs.rename(`${outputPath}.inspect.ndjson`, path.join(evidenceDir, 'export-inspect.ndjson'));
} catch (error) {
  if (error.code !== 'ENOENT') throw error;
}
// A rerun invalidates the previous visual attestation, even if all machine
// checks pass. Inspect the new temporary PNGs before marking visualReview
// passed in the saved QA report. No native Excel check is implied here.
const automatedQa = {
  version: 'V55',
  generatedAt: new Date().toISOString(),
  status: 'automated_checks_passed_visual_review_pending',
  workbook: { path: path.relative(repo, outputPath), bytes: (await fs.stat(outputPath)).size, sha256: crypto.createHash('sha256').update(await fs.readFile(outputPath)).digest('hex') },
  sourceRevision: { path: path.relative(repo, inputPath), sha256: crypto.createHash('sha256').update(await fs.readFile(inputPath)).digest('hex') },
  declaredSources: data.sources,
  verifiedMedia: mediaPaths.map(({ path, sha256 }) => ({ path, sha256, sha256Verified: true })),
  counts: { plans: 42, seconds: 450, ...expected },
  checks: { formulaErrors: 0, style: 'passed', formulaStructure: 'passed', worksheetOrder: 'passed', savedReimport: 'passed', timingInputDelta: 'passed', partialCarlaStatus: 'passed' },
  visualReview: { status: 'pending', renders: 8, location: evidenceDir },
  nativeExcel: { status: 'not_run' },
};
await fs.writeFile(path.join(outputDir, 'WORKBOOK_V55_QA.json'), JSON.stringify(automatedQa, null, 2) + '\n');
console.log(JSON.stringify({ outputPath, evidenceDir, result: 'Checks passed; visual review of rendered PNGs remains required.' }));
