// Genera bacino.json: Avenale e Muson a monte di Castelfranco con affluenti e canali collegati (dati OpenStreetMap, ODbL).
// Uso: node tools/bacino.js [risposta-overpass.json]   (senza file scarica da Overpass)
// Poi copiare bacino.json anche in CastelSafe-APK/app/src/main/assets/seed/corsi_acqua_v5.txt
const fs = require('fs'), path = require('path'), assert = require('assert');
const radice = path.join(__dirname, '..');
const QUERY = `[out:json][timeout:120][bbox:45.55,11.62,45.96,12.12];
(
  way["waterway"~"^(river|stream|canal|drain|ditch)$"];
  node["waterway"~"^(lock_gate|sluice_gate)$"];
  way["natural"="water"]["water"!~"^(river|stream|canal|ditch|drain)$"];
);
out geom qt;`;
const MIRROR = ['https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
const SEMI = /^(torrente avenale|muson dei sassi|fiume muson|torrente muson)$/i;
const FERMA = /^fiume (brenta|piave)$/i; // ci si arriva dalle prese dei canali irrigui: non sono affluenti
const SUD = 45.613;                      // bordo sud del comune: chi entra nel Muson più in basso non è a monte
const TAG = ['waterway', 'name', 'ref', 'tunnel', 'covered', 'layer', 'natural', 'water'];

async function scarica() {
  for (const u of MIRROR) try {
    const r = await fetch(u, { method: 'POST', body: new URLSearchParams({ data: QUERY }), headers: { 'User-Agent': 'osm-water-extract/1.0' }, signal: AbortSignal.timeout(150000) });
    const d = await r.json();
    if (d.elements?.length > 4000 && !d.remark) return d;
  } catch (e) { console.warn(u, e.message); }
  throw new Error('nessun mirror Overpass ha risposto');
}

(async () => {
  // stessa funzione dell'app, così il file contiene proprio quello che l'app sa collegare
  const html = fs.readFileSync(path.join(radice, 'index.html'), 'utf8');
  const flussoAcqua = eval('(' + html.slice(html.indexOf('function flussoAcqua('), html.indexOf('function spezzaSottoPonti(')).trim() + ')');
  const { elements } = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) : await scarica();
  const coord = e => e.geometry.map(p => [p.lon, p.lat]);
  const vie = elements.filter(e => e.type === 'way' && e.tags?.waterway && e.geometry?.length > 1 && !FERMA.test(e.tags.name || ''));
  const aree = elements.filter(e => e.type === 'way' && e.tags?.natural === 'water' && !e.tags.waterway && e.geometry?.length > 3 && e.geometry[0].lat === e.geometry.at(-1).lat && e.geometry[0].lon === e.geometry.at(-1).lon);
  const linee = vie.map(e => { const c = coord(e); while (c.length > 2 && c.at(-1)[1] < SUD) c.pop(); return c; });
  const anelli = aree.map(coord), dentro = new Set();
  vie.forEach((e, i) => {
    if (!SEMI.test(e.tags.name || '')) return;
    dentro.add(e);
    const { monte, areeMonte } = flussoAcqua(linee, i, anelli);
    monte.forEach((_, j) => dentro.add(vie[j]));
    areeMonte.forEach(n => dentro.add(aree[n]));
  });
  const punti = new Set([...dentro].flatMap(e => e.geometry.map(p => p.lat + ',' + p.lon)));
  const chiuse = elements.filter(e => e.type === 'node' && punti.has(e.lat + ',' + e.lon));

  const nomi = new Set([...dentro].map(e => e.tags.name));
  for (const n of ['Torrente Avenale', 'Muson dei Sassi', 'torrente Muson di Monfumo', 'torrente Muson di Castelcucco']) assert(nomi.has(n), 'manca ' + n);
  assert(dentro.size > 500 && dentro.size < 2500, 'numero di tratti sospetto: ' + dentro.size);

  const tags = t => Object.fromEntries(TAG.filter(k => t[k]).map(k => [k, t[k]]));
  const out = [...dentro].map(e => ({ type: 'way', id: e.id, tags: tags(e.tags), geometry: e.geometry })).concat(chiuse.map(e => ({ type: 'node', id: e.id, lat: e.lat, lon: e.lon, tags: tags(e.tags) })));
  fs.writeFileSync(path.join(radice, 'bacino.json'), '{"elements":[\n' + out.map(e => JSON.stringify(e)).join(',\n') + '\n]}\n');
  const lon = out.flatMap(e => e.geometry || []).map(p => p.lon), lat = out.flatMap(e => e.geometry || []).map(p => p.lat);
  console.log(`${dentro.size} tratti e specchi d'acqua, ${chiuse.length} chiuse; lat ${Math.min(...lat)}-${Math.max(...lat)}, lon ${Math.min(...lon)}-${Math.max(...lon)}`);
})();
