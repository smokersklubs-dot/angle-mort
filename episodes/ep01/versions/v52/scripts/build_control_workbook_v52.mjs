import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const argument = (name, fallback) => {
  const index = process.argv.indexOf(name);
  return index < 0 ? fallback : process.argv[index + 1];
};
const projectRoot = argument('--project-root', '/workspace/scratch/4919db443c25/angle_mort');
const sourcePath = `${projectRoot}/outputs/ANGLE_MORT_CONTROLE_BOUCHE_CAMERAS_V51.xlsx`;
const outputDir = argument('--output-dir', '/workspace/scratch/4919db443c25/outputs/angle_mort_control_v52');
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(sourcePath));
await fs.mkdir(outputDir, { recursive: true });

const sourceSummary = await workbook.inspect({kind: 'workbook,sheet,table', maxChars: 6000, tableMaxRows: 5, tableMaxCols: 6, tableMaxCellChars: 100});
await fs.writeFile(`${outputDir}/source_inspection.ndjson`, sourceSummary.ndjson);

if (process.argv.includes('--inspect-only')) {
  console.log(sourceSummary.ndjson);
  const view = await workbook.render({sheetName: 'Essai_Marvin_V51', range: 'A1:D17', scale: 1.2, format: 'png'});
  await fs.writeFile(`${outputDir}/source_v51_preview.png`, new Uint8Array(await view.arrayBuffer()));
  const style = await workbook.inspect({kind: 'computedStyle', sheetId: 'Essai_Marvin_V51', range: 'A2:D9', maxChars: 3000});
  await fs.writeFile(`${outputDir}/source_style.ndjson`, style.ndjson);
  console.log(style.ndjson);
  process.exit(0);
}

const readJson = async relative => JSON.parse(await fs.readFile(`${projectRoot}/${relative}`, 'utf8'));
const edl = await readJson('v52/episode_v52_edl.json');
const archive = await readJson('analysis/github_archive_verification.json');
const carQa = await readJson('v52/qa_independent/QA_CAR_ALIGNED_SYNC_FINAL.json');
const alignedQa = await readJson('v52/qa_aligned/QA_ALIGNED_SYNC_V52.json');
const sourceRanges = {Bouche_et_raccords: 'A1:F40', Plan_3D: 'A1:H42', Essai_Marvin_V51: 'A1:D70'};
const before = Object.fromEntries(Object.entries(sourceRanges).map(([name, range]) => {
  const cells = workbook.worksheets.getItem(name).getRange(range);
  return [name, {range, values: cells.values, formulas: cells.formulas}];
}));
// Preserve the solid fills of imported historical conditional rules. The XLSX
// importer exposes the original colors, but an untouched round-trip omits the
// patternType attribute. Recreating the same rules through the public API
// restores that attribute without changing the predicates, scopes or priority.
const historicalRules = await workbook.inspect({select:'$.sheets[*].conditionalFormats[*]',include:['sheet','ranges','type','text','formulas','priority','format']});
for (const [name, range] of Object.entries(sourceRanges)) {
  const metadata = historicalRules.records.filter(r=>r.sheet===name).sort((a,b)=>a.priority-b.priority);
  const sheet = workbook.worksheets.getItem(name);
  for (const rule of metadata) if(rule.type!=='containsText'||rule.ranges.length!==1||rule.formulas.length!==0) throw new Error(`Unexpected historical conditional rule in ${name}`);
  sheet.getRange(range).conditionalFormats.deleteAll();
  for (const rule of metadata) {
    const format = {fill:rule.format.fillColor,font:{color:rule.format.fontColor}};
    if(rule.format.bold!==undefined) format.font.bold=rule.format.bold;
    if(rule.format.italic!==undefined) format.font.italic=rule.format.italic;
    sheet.getRange(rule.ranges[0]).conditionalFormats.add(rule.type,{text:rule.text,format});
  }
}
const updatePath = argument('--updates', `${projectRoot}/v52/control_workbook_updates.json`);
let updates = {};
try { updates = JSON.parse(await fs.readFile(updatePath, 'utf8')); }
catch (error) { if (error.code !== 'ENOENT') throw error; }

const colors = {ink: '#242E39', header: '#263B4C', stripe: '#F1F4F6', rule: '#C7D2DA', amber: '#FFF1D6', amberInk: '#8A5200', red: '#FCE8E9', redInk: '#A52329'};
const phase = updates.phase ?? 'Version de travail';
const episodeState = updates.episode_status ?? 'P01 et P06 : contrôle final en cours';
const trackedAt = updates.date ?? '2026-11-30';
const currentDate = new Date(`${trackedAt}T00:00:00.000Z`);
const created = {};

function baseSheet(name, title, columns, lastRow) {
  const sheet = workbook.worksheets.add(name);
  sheet.showGridLines = false;
  sheet.getRange(`A1:${columns.at(-1)[0]}${lastRow}`).format.font = {name: 'Arial', size: 11, color: colors.ink};
  sheet.getRange(`A1:${columns.at(-1)[0]}${lastRow}`).format.verticalAlignment = 'center';
  sheet.getRange(`A1:${columns.at(-1)[0]}${lastRow}`).format.rowHeight = 25;
  for (const [column, width] of columns) sheet.getRange(`${column}1:${column}${lastRow}`).format.columnWidth = width;
  sheet.getRange('A2').values = [[title]];
  sheet.getRange('A2').format.font = {name: 'Arial', size: 16, bold: true, color: colors.ink};
  sheet.getRange('A2').format.rowHeight = 34;
  sheet.getRange(`A3:${columns.at(-1)[0]}3`).format.borders = {bottom: {style: 'thin', color: colors.rule}};
  sheet.getRange('A4:B4').values = [['Suivi', currentDate]];
  sheet.getRange('B4').setNumberFormat('dd/mm/yyyy');
  sheet.getRange('A5').values = [[phase]];
  sheet.getRange('A5').format.font = {name: 'Arial', size: 11, bold: true, color: colors.ink};
  sheet.getRange('A6').values = [[episodeState]];
  sheet.getRange('A6').format.wrapText = false;
  sheet.getRange('A7').values = [['Les trois onglets V50/V51 restent historiques. La QA visible ne certifie pas chaque phonème.']];
  sheet.getRange('A7').format.font = {name: 'Arial', size: 11, italic: true, color: '#566575'};
  sheet.freezePanes.freezeRows(9);
  created[name] = sheet;
  return sheet;
}

function table(sheet, row, headers, rows, widths, bodyHeight = 64) {
  const last = String.fromCharCode(64 + headers.length);
  const end = row + rows.length;
  sheet.getRange(`A${row}:${last}${row}`).values = [headers];
  sheet.getRange(`A${row}:${last}${row}`).format = {
    fill: colors.header,
    font: {name: 'Arial', size: 11, bold: true, color: '#FFFFFF'},
    horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true,
  };
  sheet.getRange(`A${row}:${last}${row}`).format.rowHeight = 36;
  if (rows.length) sheet.getRange(`A${row + 1}:${last}${end}`).values = rows;
  sheet.getRange(`A${row + 1}:${last}${end}`).format.rowHeight = bodyHeight;
  sheet.getRange(`A${row + 1}:${last}${end}`).format.wrapText = true;
  sheet.getRange(`A${row + 1}:${last}${end}`).format.verticalAlignment = 'center';
  for (let r = row + 1; r <= end; r++) if ((r - row) % 2) sheet.getRange(`A${r}:${last}${r}`).format.fill = colors.stripe;
  sheet.getRange(`A${end}:${last}${end}`).format.borders = {bottom: {style: 'thin', color: colors.rule}};
  return end;
}

function statusFormatting(range) {
  range.dataValidation = {rule: {type: 'list', values: ['Conservé', 'Utilisable', 'Utilisable avec réserve', 'Retenu', 'Retenu avec réserve', 'Retenu (essai V51)', 'Prévu au montage', 'En calage', 'À vérifier', 'Rejeté', 'Livré', 'En attente', 'Vérifié']}};
  for (const text of ['En calage', 'À vérifier', 'En attente']) range.conditionalFormats.add('containsText', {text, format: {fill: colors.amber, font: {color: colors.amberInk}}});
  range.conditionalFormats.add('containsText', {text: 'Rejeté', format: {fill: colors.red, font: {color: colors.redInk, bold: true}}});
}

const durations = {};
for (const seg of edl.segments) durations[seg.input] = (durations[seg.input] ?? 0) + seg.frames / edl.fps;
const takeRows = [
  {id:'V49 conservé', camera:'Plans existants', duration:durations.ORIGINAL_YT, status:'Conservé', source:'YouTube V49 / TikTok V49', mouth:'Aucune anomalie manifeste sur les instants contrôlés.', continuity:'0–42,875 s et 83,041667–98 s. Cadres et signal audio contrôlés.', reference:'v52/qa_independent/QA_V49_KEPT_PARTS.json'},
  {id:'DYLAN', camera:'Voiture / Dylan', duration:durations.DYLAN, status:'Utilisable', source:'v52/synced/DYLAN_ALIGNED_SYNC_V52.mp4', mouth:'Voix 0,925–2,685 s. Ouverture vers 0,917 s, repos vers 2,75–2,833 s.', continuity:'Visage, coiffure, vêtement et habitacle cohérents. Deux portions utilisées.', reference:'v52/qa_independent/QA_CAR_ALIGNED_SYNC_FINAL.json'},
  {id:'WATCH', camera:'Insert montre', duration:durations.WATCH, status:'Utilisable', source:'qa_v52/WATCH_SOURCE_CROP_UTILITAIRE_V52.mp4', mouth:'Sans dialogue visible.', continuity:'Vertical : crop x100, 405×720. Le cadran reste entier sur les instants contrôlés.', reference:'v52/qa_independent/QA_EDL_WATCH_CROP.json'},
  {id:'JI', camera:'Voiture / Ji', duration:durations.JI, status:'Utilisable', source:'v52/synced/JI_ALIGNED_SYNC_V52.mp4', mouth:'Voix 5,258–8,146 s. Ouverture vers 5,25 s, repos vers 8,33–8,417 s.', continuity:'Visage, lunettes, vêtement et habitacle cohérents. Pas de parole fantôme tardive.', reference:'v52/qa_independent/QA_CAR_ALIGNED_SYNC_FINAL.json'},
  {id:'S06', camera:'Insert console', duration:durations.S06, status:'Prévu au montage', source:edl.inputs.S06, mouth:'Sans dialogue visible.', continuity:'Prise finale de console prévue dans le découpage. Verdict final à renseigner.', reference:'v52/episode_v52_edl.json'},
  {id:'P01', camera:'A / duo', duration:durations.P01, status:'En calage', source:'Prise HD avec référence grillz : sélection finale en cours', mouth:'Version 720p : rythme amélioré, dents trop pâles. La reprise HD reste à contrôler.', continuity:'Marvin à gauche, Carla à droite. Tenues et caméra A à maintenir.', reference:'v52/p01_hd_material_trial.json ; v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'},
  {id:'P02', camera:'M / Marvin', duration:durations.P02, status:'Retenu (essai V51)', source:edl.inputs.P02, mouth:'« Même par les petites rues ? » Lèvres mobiles et fermeture après la phrase dans l’essai V51.', continuity:'Essai de 2,5 s retenu dans le montage préparé. Mix original conservé.', reference:'Essai_Marvin_V51 ; v52/episode_v52_edl.json'},
  {id:'P03', camera:'C / Carla', duration:durations.P03, status:'Utilisable', source:edl.inputs.P03, mouth:'Voix 0,728–1,422 s. Articulation vers 0,75–1,5 s, fermée vers 1,583 s.', continuity:'L’ancienne articulation tardive a disparu. Regard et tenue cohérents.', reference:'v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'},
  {id:'P04', camera:'M / Marvin', duration:durations.P04, status:'Utilisable avec réserve', source:edl.inputs.P04, mouth:'« On coupe par les petites rues… » Or distinct, deux rangées perceptibles et occlusion au repos.', continuity:'Enveloppe cohérente. Yeux très plissés/fermés sur des périodes prolongées.', reference:'v52/qa_independent/QA_SYNC_P04_AND_P06_GOLD_PROTOTYPE.json'},
  {id:'P05', camera:'C / Carla', duration:durations.P05, status:'Utilisable', source:edl.inputs.P05, mouth:'Voix 1,136–3,706 s. Préparation vers 1 s, fermeture vers 3,75 s.', continuity:'Repos continu après la réplique. Pas de nouvelle entrée ou changement d’axe.', reference:'v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'},
  {id:'P06', camera:'M / Marvin', duration:durations.P06, status:'En calage', source:'v52/selected/P06_HD_MASTER_ALIGNED_V52.mp4', mouth:'Prise HD : deux rangées dorées. Recalage sur voix effectué, contrôle final attendu.', continuity:'Visage et tenue cohérents dans le brut HD. Liaison dents/mâchoire à confirmer sur la prise recalée.', reference:'v52/m6_hd_selected_remap_result.json ; v52/qa_aligned/QA_P06_HD_MASTER_RAW_V52.json'},
  {id:'P07', camera:'C / Carla', duration:durations.P07, status:'Utilisable avec réserve', source:edl.inputs.P07, mouth:'Voix 0,771–2,873 s. Préparation ~0,19–0,23 s avant, fermeture ~0,21–0,25 s après.', continuity:'Repos continu ensuite. Les marges restent à apprécier avec la voix.', reference:'v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'},
  {id:'P08', camera:'A / duo', duration:durations.P08, status:'Utilisable', source:edl.inputs.P08, mouth:'Carla : voix 2,713–3,956 s. Fermeture vers 4–4,083 s. Marvin écoute bouche fermée.', continuity:'Longue queue silencieuse contrôlée. Positions et tenues cohérentes.', reference:'v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'},
].map(row => ({...row, ...(updates.takes?.[row.id] ?? {})}));

const takes = baseSheet('V52_Prises', 'ANGLE MORT — Prises cinéma V52', [['A',17],['B',20],['C',13],['D',29],['E',52],['F',72],['G',69],['H',70]], 30);
takes.tabColor = colors.header;
table(takes, 9, ['Plan','Caméra / rôle','Durée utile (s)','État','Fichier ou prise','Bouche et matière','Continuité / réserve','Référence / empreinte'], takeRows.map(r => [r.id,r.camera,r.duration,r.status,r.source,r.mouth,r.continuity,r.reference+(r.sha256 ? `\nSHA256 : ${r.sha256}` : '')]), null, 78);
takes.getRange(`C10:C${9+takeRows.length}`).setNumberFormat('0.000');
takes.getRange(`C10:C${9+takeRows.length}`).format.horizontalAlignment = 'right';
statusFormatting(takes.getRange(`D10:D${9+takeRows.length}`));
takes.getRange('D4:E4').values = [['Prises en calage', null]];
takes.getRange('E4').formulas = [[`=COUNTIFS(D10:D${9+takeRows.length},"En calage")`]];
takes.getRange('A25').values = [['Les fichiers bruts et essais rejetés restent archivés. Seule la prise sélectionnée doit alimenter le montage.']];

const edit = baseSheet('V52_EDL', 'ANGLE MORT — Découpage V52 à 24 i/s', [['A',8],['B',29],['C',16],['D',13],['E',13],['F',12],['G',15],['H',15],['I',13],['J',15],['K',44],['L',65]], 30);
edit.getRange('A4:F4').values = [['i/s',24,'Images',null,'Durée (s)',null]];
edit.getRange('D4').formulas = [['=SUM(F10:F24)']];
edit.getRange('F4').formulas = [['=D4/B4']];
edit.getRange('B4').setNumberFormat('0');
edit.getRange('D4').setNumberFormat('0');
edit.getRange('F4').setNumberFormat('0.000');
const selectedSources = Object.fromEntries(takeRows.map(r => [r.id, r.source]));
const editRows = edl.segments.map((s,i) => {
  const crop = s.tiktok.mode === 'original_vertical' ? 'Source verticale V49 conservée' : s.tiktok.parts.map(p => `${p.start_frame}:${p.end_frame} → x${p.x}`).join(' ; ')+' / 405×720 exact';
  const selected = (updates.input_overrides?.[s.input]) ?? (['DYLAN','JI','P01','P06'].includes(s.input) ? selectedSources[s.input] : edl.inputs[s.input]);
  return [i+1,s.id,s.input,s.source_start_frame,s.source_end_frame,null,null,null,null,s.camera,crop,selected];
});
table(edit, 9, ['Ordre','Segment','Source','Entrée source (image)','Sortie source (image)','Images','Début montage (image)','Fin montage (image)','Durée (s)','Caméra','Traitement TikTok','Fichier source / sélection'], editRows, null, 54);
for (let i=0;i<editRows.length;i++) {
  const r=10+i;
  edit.getRange(`F${r}:I${r}`).formulas = [[`=E${r}-D${r}`,i===0?'=0':`=H${r-1}`,`=G${r}+F${r}`,`=F${r}/$B$4`]];
}
edit.getRange('D10:H24').setNumberFormat('0');
edit.getRange('I10:I24').setNumberFormat('0.000');
edit.getRange('A26').values = [['TOTAL']];
edit.getRange('F26').formulas = [['=SUM(F10:F24)']];
edit.getRange('I26').formulas = [['=SUM(I10:I24)']];
edit.getRange('A26:L26').format.font = {name:'Arial',size:11,bold:true,color:colors.ink};
edit.getRange('I26').setNumberFormat('0.000');
edit.getRange('A28').values = [['Intervalles : première image incluse, dernière exclue. Référence : v52/episode_v52_edl.json.']];
edit.getRange('A29').values = [['Les chemins de travail ne constituent pas un verdict artistique. Les sélections finales sont consignées dans V52_Prises.']];

const qa = baseSheet('V52_QA', 'ANGLE MORT — Contrôle V52', [['A',35],['B',29],['C',92],['D',65],['E',82]], 40);
const qaRows = [
  ['Durée du montage','Vérifié','15 segments YouTube, 17 pièces verticales après recadrages. Total attendu : 3 600 images à 24 i/s.','Conserver le découpage et les trims exacts.','v52/episode_v52_edl.json ; v52/qa_independent/QA_EDL_WATCH_CROP.json'],
  ['P01 : grillz et articulation', takeRows.find(x=>x.id==='P01').status, takeRows.find(x=>x.id==='P01').mouth, takeRows.find(x=>x.id==='P01').continuity, takeRows.find(x=>x.id==='P01').reference],
  ['P06 : grillz et fermeture', takeRows.find(x=>x.id==='P06').status, takeRows.find(x=>x.id==='P06').mouth, takeRows.find(x=>x.id==='P06').continuity, takeRows.find(x=>x.id==='P06').reference],
  ['Dylan et Ji','Utilisable','Fenêtres de parole rétablies. Repos avant et après, continuité du visage et de l’habitacle.','Contrôler la lecture avec le mix original dans les exports.','v52/qa_independent/QA_CAR_ALIGNED_SYNC_FINAL.json'],
  ['Carla P03 / P05 / P07 / P08','Utilisable avec réserve','Les grandes articulations tardives ont disparu. P07 garde une marge de préparation/fermeture autour de la voix.','Ne pas qualifier le synchronisme fin de parfait.','v52/qa_aligned/QA_ALIGNED_SYNC_V52.json'],
  ['P04 : or et regard','Utilisable avec réserve','Dents dorées distinctes et masquage au repos. Yeux fermés ou très plissés par périodes prolongées.','Revoir cette réserve dans la lecture du bloc final.','v52/qa_independent/QA_SYNC_P04_AND_P06_GOLD_PROTOTYPE.json'],
  ['Passages V49 conservés','Conservé','21 instants contrôlés dans chaque format. Pas de déformation, bande ajoutée ou cadre noir manifeste.','Revue ciblée, pas certification artistique intégrale.','v52/qa_independent/QA_V49_KEPT_PARTS.json'],
  ['Montre verticale','Vérifié','x470 écartait le cadran sur la source déjà agrandie. x100 conserve le cadran aux instants contrôlés.','Appliquer crop 405×720 exact=1, puis 1080×1920.','v52/qa_independent/QA_EDL_WATCH_CROP.json'],
  ['Audio approuvé','Prévu au montage','Le master V49 AAC 48 kHz stéréo est la source du mix final. Les audios des nouvelles prises sont ignorés.','Copier les paquets et vérifier leurs empreintes et horodatages après mux.','v52/scripts/build_episode_v52.py ; v52/episode_v52_edl.json'],
  ['Lecture et son des exports','En attente','Les deux fichiers finaux et leur rapport de lecture ne sont pas encore fournis à ce classeur.','Compléter avec le rapport technique, les tailles et SHA256.','ANGLE_MORT_EP01_QA_V52.json attendu'],
  ['Archive GitHub historique','Vérifié',`${archive.summary.verified_records}/${archive.summary.expected_records} entrées vérifiées : 1 033 chemins Git et 1 pièce de release. Aucun écart.`, 'V52 est suivi séparément de ces chiffres historiques.','analysis/github_archive_verification.json'],
];
for (const [key,value] of Object.entries(updates.qa ?? {})) {
  const row=qaRows.find(x=>x[0]===key);
  if (row) Object.entries(value).forEach(([field,v]) => {const col={status:1,finding:2,next:3,reference:4}[field];if(col!==undefined)row[col]=v;});
}
table(qa,9,['Contrôle','État','Constat','Suite / limite','Preuve'],qaRows,null,72);
statusFormatting(qa.getRange(`B10:B${9+qaRows.length}`));
qa.getRange('A23').values = [['Contrôle arithmétique indépendant']];
qa.getRange('A23').format.font = {name:'Arial',size:11,bold:true,color:colors.ink};
qa.getRange('A24:B26').values = [['Écart d’images',null],['Écart de durée (s)',null],['Sources de voix modifiées',updates.audio_status ?? 'Non — mix original V49 prévu']];
qa.getRange('B24').formulas = [["='V52_EDL'!F26-3600"]];
qa.getRange('B25').formulas = [["='V52_EDL'!I26-150"]];
qa.getRange('B24:B25').setNumberFormat('0.000');
qa.getRange('B24:B25').conditionalFormats.add('cellIs',{operator:'notEqual',formula:0,format:{fill:colors.red,font:{color:colors.redInk,bold:true}}});

const delivery = baseSheet('V52_Livraisons','ANGLE MORT — Livraisons V52',[['A',20],['B',59],['C',22],['D',15],['E',25],['F',18],['G',70],['H',65],['I',44]],36);
delivery.tabColor = colors.header;
const exportDefaults = [
  {format:'YouTube 16:9',filename:edl.formats.youtube.filename,geometry:'1280×720 / 24 i/s',duration:150,status:'En attente',size_bytes:null,sha256:null,check:'Export final et rapport de lecture attendus',url:null},
  {format:'TikTok 9:16',filename:edl.formats.tiktok.filename,geometry:'1080×1920 / 24 i/s',duration:150,status:'En attente',size_bytes:null,sha256:null,check:'Plein écran et son à vérifier sur le fichier final',url:null},
];
const exports = exportDefaults.map((row,i)=>({...row,...(updates.exports?.[i]??{})}));
table(delivery,9,['Format','Fichier','Image','Durée (s)','État','Taille (octets)','SHA256','Lecture / son','Accès'],exports.map(r=>[r.format,r.filename,r.geometry,r.duration,r.status,r.size_bytes,r.sha256,r.check,r.url]),null,80);
delivery.getRange('D10:D11').setNumberFormat('0.000');
delivery.getRange('F10:F11').setNumberFormat('#,##0');
statusFormatting(delivery.getRange('E10:E11'));
delivery.getRange('A12').values = [[updates.export_report ? `Rapport technique : ${updates.export_report}` : 'Rapport technique final en attente.']];
delivery.getRange('A14').values = [['Archive des sources antérieures à V52']];
delivery.getRange('A14').format.font = {name:'Arial',size:14,bold:true,color:colors.ink};
const release = archive.records.find(x=>x.destination_type==='release_asset');
const archiveRows = [
  ['Dépôt','smokersklubs-dot/angle-mort','https://github.com/smokersklubs-dot/angle-mort'],
  ['État','Vérifié', 'analysis/github_archive_verification.json'],
  ['Entrées vérifiées',archive.summary.verified_records,'1 033 chemins Git + 1 pièce de release'],
  ['Sources inventoriées',archive.summary.source_records,`${archive.summary.source_unique_sha256} contenus SHA256 uniques`],
  ['Sources Three.js V50',archive.summary.records_by_category.site_v50,'Commit source 4655023af2a6724852926ed6ce980b422eb3c1b3'],
  ['Rapports et inventaires',archive.summary.records_by_category.audit,'État de l’archive avant production finale V52'],
  ['Écarts constatés',archive.summary.failures,'Tailles et empreintes vérifiées'],
  ['Commit de restitution',archive.verified_commit,'Source effectivement comparée aux empreintes locales'],
  ['Rapport publié','29a756110b3ff37a3afbad7133fbee33532988a4','production/manifests/archive_2026-11-30/verification.json'],
  ['Archive V47',release.release_asset_name,release.download_url],
  ['Archive V47 (octets)',release.size_bytes,'Archive originale conservée en release'],
  ['Archive V47 SHA256',release.sha256,'Empreinte vérifiée du ZIP natif'],
];
table(delivery,16,['Élément','Valeur','Référence / accès'],archiveRows,null,52);
delivery.getRange('B19:B22').setNumberFormat('#,##0');
delivery.getRange('B27').setNumberFormat('#,##0');
delivery.getRange('C17').formulas = [['=HYPERLINK("https://github.com/smokersklubs-dot/angle-mort","Ouvrir le dépôt")']];
delivery.getRange('C24').formulas = [[`=HYPERLINK("https://github.com/smokersklubs-dot/angle-mort/commit/${archive.verified_commit}","Voir le commit vérifié")`]];
delivery.getRange('C25').formulas = [['=HYPERLINK("https://github.com/smokersklubs-dot/angle-mort/blob/29a756110b3ff37a3afbad7133fbee33532988a4/production/manifests/archive_2026-11-30/verification.json","Ouvrir le rapport publié")']];
delivery.getRange('C26').formulas = [[`=HYPERLINK("${release.download_url}","Télécharger le ZIP V47")`]];
delivery.getRange('A31').values = [['Les comptes d’archive ci-dessus couvrent V49/V50/V51 et l’historique. Les livraisons V52 sont listées séparément.']];
delivery.getRange('A32').values = [['Classeur de contrôle final : ANGLE_MORT_CONTROLE_BOUCHE_CAMERAS_V52.xlsx.']];

workbook.recalculate();
const totals={frames:edit.getRange('F26').values[0][0],seconds:edit.getRange('I26').values[0][0],frame_difference:qa.getRange('B24').values[0][0],duration_difference:qa.getRange('B25').values[0][0]};
if (totals.frames!==3600 || Math.abs(totals.seconds-150)>1e-9 || totals.frame_difference!==0 || Math.abs(totals.duration_difference)>1e-9) throw new Error(`EDL totals differ: ${JSON.stringify(totals)}`);
const errors = await workbook.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:4000,summary:'V52 formula error scan'});
await fs.writeFile(`${outputDir}/formula_scan.ndjson`,errors.ndjson);
for (const [name,range] of [['V52_Prises','A1:H25'],['V52_EDL','A1:L29'],['V52_QA','A1:E26'],['V52_Livraisons','A1:I32']]) {
  const preview=await workbook.render({sheetName:name,range,scale:1,format:'png'});
  await fs.writeFile(`${outputDir}/${name}_preview.png`,new Uint8Array(await preview.arrayBuffer()));
}
const outputPath=`${outputDir}/ANGLE_MORT_CONTROLE_BOUCHE_CAMERAS_V52.xlsx`;
await (await SpreadsheetFile.exportXlsx(workbook)).save(outputPath);
const reopened=await SpreadsheetFile.importXlsx(await FileBlob.load(outputPath));
const preservation=[];
for (const [name,snapshot] of Object.entries(before)) {
  const range=reopened.worksheets.getItem(name).getRange(snapshot.range);
  const valuesEqual=JSON.stringify(snapshot.values)===JSON.stringify(range.values);
  const formulasEqual=JSON.stringify(snapshot.formulas)===JSON.stringify(range.formulas);
  preservation.push({sheet:name,values_unchanged:valuesEqual,formulas_unchanged:formulasEqual});
  if(!valuesEqual||!formulasEqual) throw new Error(`Historical content changed in ${name}`);
}
await fs.writeFile(`${outputDir}/workbook_build_verification.json`,JSON.stringify({status:'draft_exported',source:sourcePath,output:outputPath,phase,totals,preservation,updates_path:updatePath,publication:'not_performed',formula_scan:errors.ndjson,archive_verified_commit:archive.verified_commit},null,2)+'\n');
console.log(JSON.stringify({output:outputPath,phase,totals,preservation,publication:'not_performed'}));
