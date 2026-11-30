import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const workspace = '/workspace/scratch/7cb5457c53e6';
const dataPath = process.argv[2] || `${workspace}/angle_mort/delivery/v49_delivery_data.json`;
const outputDir = process.argv[3] || `${workspace}/outputs/angle_mort_v49`;
const data = JSON.parse(await fs.readFile(dataPath, 'utf8'));
if (data.exports?.length !== 2 || data.scenes?.length !== 10 || data.dialogues?.length !== 11) {
  throw new Error('V49 exige deux livraisons, dix scènes et onze fenêtres de dialogue.');
}
const yt = data.exports.find(x => x.platform === 'YouTube');
const tt = data.exports.find(x => x.platform === 'TikTok');
if (!yt || !tt) throw new Error('Les livraisons YouTube et TikTok sont requises.');
const date = new Date(`${data.date}T00:00:00Z`);
if (Number.isNaN(date.getTime())) throw new Error('Date de livraison invalide.');

const wb = Workbook.create();
const deliveries = wb.worksheets.add('Livraisons');
const montage = wb.worksheets.add('Montage');
const font = 'Arial';
const colors = { ink:'#202A35', navy:'#273849', line:'#C5CDD5', light:'#F1F4F7', amber:'#FFF3D8', warning:'#9A5A00', red:'#A52329', paleRed:'#FCE8E9', blue:'#1E5FA0' };
const unset = (v, fallback='À mesurer') => v === null || v === undefined || v === '' ? fallback : v;
const styleRange = (s, r, fill=colors.navy) => {
  s.getRange(r).format = {fill, font:{name:font,size:11,bold:true,color:'#FFFFFF'},verticalAlignment:'center',horizontalAlignment:'center'};
  s.getRange(r).format.rowHeight = 27;
};
const sourceLink = (s, cell, url, label) => {
  if (url) {
    const quote = x => String(x).replaceAll('"','""');
    s.getRange(cell).formulas = [[`=HYPERLINK("${quote(url)}","${quote(label)}")`]];
    s.getRange(cell).format.font = {name:font,size:11,color:colors.blue};
  } else s.getRange(cell).values = [['Lien à renseigner']];
};
const initialize = (s, used) => {
  s.showGridLines = false;
  s.getRange(used).format = {font:{name:font,size:11,color:colors.ink},verticalAlignment:'center',rowHeight:24};
};
const warnMissing = (s, range) => {
  const r = s.getRange(range);
  for (const term of ['À mesurer','À contrôler','À renseigner','à vérifier','en cours','restante']) {
    r.conditionalFormats.add('containsText',{text:term,format:{fill:colors.amber,font:{color:colors.warning}}});
  }
  for (const term of ['Bloqué','Non intégrée','À corriger']) {
    r.conditionalFormats.add('containsText',{text:term,format:{fill:colors.paleRed,font:{color:colors.red}}});
  }
};

initialize(deliveries,'A1:C46');
deliveries.tabColor = colors.navy;
deliveries.getRange('A1:A46').format.columnWidth = 35;
deliveries.getRange('B1:C46').format.columnWidth = 54;
deliveries.getRange('A1:C1').format.rowHeight = 12;
deliveries.getRange('A2').values = [['ANGLE MORT — EP01']];
deliveries.getRange('A2').format.font = {name:font,size:16,bold:true,color:colors.ink};
deliveries.getRange('A2:C2').format.rowHeight = 30;
deliveries.getRange('A3').values = [[`Avenant de livraison ${data.version}`]];
deliveries.getRange('B3').values = [[date]];
deliveries.getRange('B3').setNumberFormat('dd/mm/yyyy');
deliveries.getRange('A4:C4').format.borders = {bottom:{style:'thin',color:colors.line}};
deliveries.getRange('A4:C4').format.rowHeight = 9;
deliveries.getRange('A5:C5').values = [['Livrable','YouTube','TikTok']];
styleRange(deliveries,'A5:C5');

const audio = e => e.audio_codec == null && e.audio_sample_rate_hz == null && e.audio_channels == null
  ? 'À mesurer'
  : [unset(e.audio_codec), e.audio_sample_rate_hz == null ? 'fréquence à mesurer' : `${e.audio_sample_rate_hz} Hz`, e.audio_channels == null ? 'canaux à mesurer' : `${e.audio_channels} ${e.audio_channels===1?'canal':'canaux'}`].join(' · ');
const checkTimes = e => e.qa?.times_checked_seconds?.length ? e.qa.times_checked_seconds.map(x => Number(x).toFixed(2)).join(', ') : 'À renseigner';
const metrics = [
  ['Fichier', e=>unset(e.filename,'À renseigner')],
  ['Lien vidéo', ()=>null],
  ['État de la livraison', e=>unset(e.status,'À renseigner')],
  ['Format demandé', e=>e.target_aspect],
  ['Durée prévue (s)', e=>e.target_duration_seconds],
  ['Largeur mesurée (px)', e=>unset(e.width)],
  ['Hauteur mesurée (px)', e=>unset(e.height)],
  ['Durée mesurée (s)', e=>unset(e.duration_seconds)],
  ['Cadence (images/s)', e=>unset(e.fps)],
  ['Nombre d’images', e=>unset(e.frame_count)],
  ['Codec vidéo', e=>unset(e.video_codec)],
  ['Audio', audio],
  ['Langue et sous-titres', e=>`${e.language || 'Français'} · ${unset(e.subtitles,'À renseigner')}`],
  ['Niveau intégré (LUFS-I)', e=>unset(e.loudness_lufs_i)],
  ['Crête vraie (dBTP)', e=>unset(e.true_peak_dbtp)],
  ['Dynamique (LU)', e=>unset(e.loudness_range_lu)],
  ['Poids du fichier (octets)', e=>unset(e.file_size_bytes)],
  ['Décodage intégral', e=>unset(e.decode_status,'À contrôler')],
  ['Voix / traitement du son', e=>unset(e.audio_integrity,'À contrôler')],
  ['Cadrage', e=>unset(e.framing,'À contrôler')],
  ['Images examinées (nombre)', e=>unset(e.qa?.frames_checked)],
  ['Instants examinés (s)', checkTimes],
  ['Observations image', e=>unset(e.qa?.image_findings,'À renseigner')],
  ['Synchronisme des lèvres', e=>unset(e.qa?.lipsync_status,'À contrôler')],
  ['Grillz de Marvin', e=>unset(e.qa?.grillz_status,'À contrôler')]
];
deliveries.getRange(`A6:C${5+metrics.length}`).values = metrics.map(([label,get])=>[label,get(yt),get(tt)]);
sourceLink(deliveries,'B7',yt.url,'Ouvrir la vidéo YouTube');
sourceLink(deliveries,'C7',tt.url,'Ouvrir la vidéo TikTok');
deliveries.getRange('A6:A30').format.font = {name:font,size:11,color:colors.ink,bold:true};
deliveries.getRange('A6:C30').format.wrapText = true;
for (let r=6;r<=30;r++) {
  if (r%2===0) deliveries.getRange(`A${r}:C${r}`).format.fill = colors.light;
}
for (const row of [6,8,17,18,24,25,28,29,30]) deliveries.getRange(`A${row}:C${row}`).format.rowHeight = row===28 ? 66 : 42;
for (let r=6;r<=30;r++) {
  const texts=[metrics[r-6][1](yt),metrics[r-6][1](tt)].map(v=>v==null?'':String(v));
  const lines=Math.max(...texts.map(t=>t.split('\n').reduce((n,line)=>n+Math.max(1,Math.ceil(line.length/57)),0)));
  if(lines>2) deliveries.getRange(`A${r}:C${r}`).format.rowHeight=Math.max(42,lines*16+10);
}
deliveries.getRange('A27:C27').format.rowHeight = Math.max(44,Math.ceil(Math.max(checkTimes(yt).length,checkTimes(tt).length)/57)*16+10);
deliveries.getRange('B10:C15').setNumberFormat('#,##0.000');
deliveries.getRange('B10:C12').setNumberFormat('#,##0');
deliveries.getRange('B15:C15').setNumberFormat('#,##0');
deliveries.getRange('B14:C14').setNumberFormat('0');
deliveries.getRange('B19:C21').setNumberFormat('0.00');
deliveries.getRange('B22:C22').setNumberFormat('#,##0');
deliveries.getRange('B26:C26').setNumberFormat('#,##0');
deliveries.getRange('B10:C15').format.horizontalAlignment = 'right';
deliveries.getRange('B19:C22').format.horizontalAlignment = 'right';
deliveries.getRange('B26:C26').format.horizontalAlignment = 'right';
warnMissing(deliveries,'B6:C30');

deliveries.getRange('A32:C32').values = [['Voix et sources','État','Détail']];
styleRange(deliveries,'A32:C32');
deliveries.getRange('A33:C35').values = [
  ['Carla dans les livrables',data.voices.carla_delivered,'Cinq interventions de S08 à S10'],
  ['Carla STUDIO',data.voices.carla_studio_status,data.voices.carla_studio_reason],
  ['Dylan, Ji et Marvin','Voix existantes',data.voices.other_voices]
];
deliveries.getRange('A33:C35').format.wrapText = true;
deliveries.getRange('A33:C35').format.rowHeight = 46;
warnMissing(deliveries,'B33:C35');
deliveries.getRange('A37').values = [['Bible source']];
sourceLink(deliveries,'B37',data.source.bible_url,'Bible V48');
deliveries.getRange('C37').values = [[data.source.timeline_reference]];
deliveries.getRange('C37').format.wrapText = true;
deliveries.getRange('A37:C37').format.rowHeight = 40;
deliveries.getRange('A38').values = [['Vidéo source']];
sourceLink(deliveries,'B38',data.source.video_url,'Épisode V48');
deliveries.getRange('C38').values = [['Montage et visages MASTER conservés']];
deliveries.getRange('C38').format.wrapText = true;
deliveries.getRange('A38:C38').format.rowHeight = 32;
deliveries.getRange('A39').values = [['Sous-titres séparés']];
sourceLink(deliveries,'B39',data.subtitle_url,'Télécharger le fichier SRT français');
deliveries.getRange('C39').values = [['11 entrées pour la version YouTube']];
deliveries.getRange('A39:C39').format.rowHeight = 30;

initialize(montage,'A1:F36');
montage.tabColor = '#768697';
const widths = {A:10,B:12,C:14,D:14,E:32,F:61};
for (const [col,width] of Object.entries(widths)) montage.getRange(`${col}1:${col}36`).format.columnWidth = width;
montage.getRange('A1:F1').format.rowHeight = 12;
montage.getRange('A2').values = [['Montage de l’épisode 1']];
montage.getRange('A2').format.font = {name:font,size:16,bold:true,color:colors.ink};
montage.getRange('A2:F2').format.rowHeight = 30;
montage.getRange('A3').values = [['10 scènes, 11 fenêtres de dialogue. Temps depuis le début du film.']];
montage.getRange('A3').format.font = {name:font,size:11,italic:true,color:colors.ink};
montage.getRange('A4:F4').format.borders = {bottom:{style:'thin',color:colors.line}};
montage.getRange('A4:F4').format.rowHeight = 9;
montage.getRange('A5:F5').values = [['Scène','Début (s)','Fin (s)','Durée (s)','Action','Cadrage vertical appliqué']];
styleRange(montage,'A5:F5');
montage.getRange('A6:F15').values = data.scenes.map(s=>[s.id,s.start,s.end,null,s.action,unset(s.framing_9_16,'À renseigner')]);
montage.getRange('D6').formulas = [['=C6-B6']];
montage.getRange('D6:D15').fillDown();
montage.getRange('B6:D16').setNumberFormat('0.00"  "');
montage.getRange('B6:D16').format.horizontalAlignment = 'right';
montage.getRange('E6:F15').format.wrapText = true;
montage.getRange('A6:F15').format.rowHeight = 38;
for(let r=6;r<=15;r++) if(r%2===0) montage.getRange(`A${r}:F${r}`).format.fill=colors.light;
montage.getRange('A16').values = [['Total']];
montage.getRange('D16').formulas = [['=SUM(D6:D15)']];
montage.getRange('A16:F16').format.borders = {top:{style:'thin',color:colors.line}};
montage.getRange('A16:F16').format.font = {name:font,size:11,bold:true,color:colors.ink};
warnMissing(montage,'F6:F15');
montage.getRange('A18').values = [['Dialogues conservés']];
montage.getRange('A18').format.font = {name:font,size:14,bold:true,color:colors.ink};
montage.getRange('A18:F18').format.rowHeight=28;
montage.getRange('A19').values = [['Fenêtres de découpe audio. Elles ne constituent pas une mesure phonème par phonème.']];
montage.getRange('A19').format.font={name:font,size:11,italic:true,color:colors.ink};
montage.getRange('A20:F20').values=[['N°','Scène','Personnage','Début (s)','Fin (s)','Texte / repère source']];
styleRange(montage,'A20:F20');
montage.getRange('A21:F31').values=data.dialogues.map((d,i)=>[i+1,d.scene,d.speaker,d.start,d.end,d.text]);
montage.getRange('D21:E31').setNumberFormat('0.0000"  "');
montage.getRange('A21:A31').setNumberFormat('0"  "');
montage.getRange('D21:E31').format.horizontalAlignment='right';
montage.getRange('F21:F31').format.wrapText=true;
montage.getRange('A21:F31').format.rowHeight=39;
for(let r=21;r<=31;r++) if(r%2===0) montage.getRange(`A${r}:F${r}`).format.fill=colors.light;
montage.getRange('A33').values=[['Source']];
sourceLink(montage,'B33',data.source.bible_url,'Bible V48');
montage.getRange('F33').values=[[data.source.dialogues_reference || data.source.timeline_reference]];
montage.getRange('F33').format.wrapText=true;
montage.getRange('A33:F33').format.rowHeight=40;
montage.freezePanes.freezeRows(5);

wb.recalculate();
await fs.mkdir(outputDir,{recursive:true});
const inspections = [];
for (const req of [
  {kind:'sheet',include:'id,name'},
  {kind:'table',range:'Livraisons!A5:C30',include:'values,formulas',tableMaxRows:30,tableMaxCols:3,maxChars:7000},
  {kind:'table',range:'Montage!A5:F16',include:'values,formulas',tableMaxRows:12,tableMaxCols:6,maxChars:4000},
  {kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},summary:'Erreur de formule'}
]) inspections.push((await wb.inspect(req)).ndjson);
const checkPath=path.join(outputDir,'v49_workbook_checks.ndjson');
await fs.writeFile(checkPath,inspections.join('\n')+'\n');
for(const [sheet,range,file] of [
  ['Livraisons','A1:C39','v49_livraisons_preview.png'],
  ['Montage','A1:F33','v49_montage_preview.png']
]) {
  const blob=await wb.render({sheetName:sheet,range,scale:1.3,format:'png'});
  await fs.writeFile(path.join(outputDir,file),new Uint8Array(await blob.arrayBuffer()));
}
const xlsx=await SpreadsheetFile.exportXlsx(wb);
const outPath=path.join(outputDir,`ANGLE_MORT_EP01_LIVRAISONS_${data.version}.xlsx`);
await xlsx.save(outPath);
console.log(JSON.stringify({xlsx:outPath,data:dataPath,checks:checkPath,previews:['v49_livraisons_preview.png','v49_montage_preview.png'],sceneDuration:montage.getRange('D16').values},null,2));
