// Configurazione e funzioni comuni a tutte le pagine
const SB_URL = 'https://nxbcvvgsbvddbnfkayoj.supabase.co';
const SB_KEY = 'sb_publishable_XpEAYJbEIdde3wmd6G057Q_AshEJUsT';

const TIPI = ['ambo', 'terno', 'quaterno', 'cinquina', 'tombola'];
const NOME_TIPO = { ambo: 'Ambo', terno: 'Terno', quaterno: 'Quaterno', cinquina: 'Cinquina', tombola: 'Tombola' };

async function rpc(fn, args = {}) {
  let r;
  try {
    r = await fetch(`${SB_URL}/rest/v1/rpc/${fn}`, {
      method: 'POST',
      headers: { apikey: SB_KEY, 'Content-Type': 'application/json' },
      body: JSON.stringify(args)
    });
  } catch (e) {
    throw new Error('Connessione assente: controlla internet e riprova');
  }
  const t = await r.text();
  let j = null;
  try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  if (!r.ok) throw new Error((j && j.message) || ('Errore del server (' + r.status + ')'));
  return j;
}

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

// Disegna una cartella: numeri = 27 celle (0 = vuota)
function cartellaHTML(c, opz = {}) {
  const estr = opz.estratti || new Set();
  const seg = opz.segnati || new Set();
  let celle = '';
  for (let i = 0; i < 27; i++) {
    const n = c.numeri[i];
    if (!n) { celle += '<div class="cl vuota"></div>'; continue; }
    const cls = ['cl'];
    if (seg.has(n)) cls.push('segnato');
    else if (opz.evidenzia && estr.has(n)) cls.push('estratto');
    celle += `<div class="${cls.join(' ')}" data-n="${n}">${n}</div>`;
  }
  return `<div class="cartella">
    <div class="ct-testa"><span>Cartella <b>N° ${esc(c.id)}</b></span>${opz.codice ? `<span>Codice <b class="cod">${esc(c.codice)}</b></span>` : ''}</div>
    <div class="griglia">${celle}</div>
    ${opz.piede ? `<div class="ct-piede">${opz.piede}</div>` : ''}
  </div>`;
}

// Miglior risultato raggiunto da una cartella dato un insieme di numeri
function risultato(numeri, set) {
  let tot = 0, maxRiga = 0;
  for (let r = 0; r < 3; r++) {
    let k = 0;
    for (let c = 0; c < 9; c++) { const n = numeri[r * 9 + c]; if (n && set.has(n)) k++; }
    tot += k; maxRiga = Math.max(maxRiga, k);
  }
  if (tot === 15) return 'tombola';
  return ['', '', 'ambo', 'terno', 'quaterno', 'cinquina'][maxRiga] || '';
}

function toast(msg, tipo = '') {
  let t = document.getElementById('toast');
  if (!t) { t = document.createElement('div'); t.id = 'toast'; t.setAttribute('role', 'status'); document.body.appendChild(t); }
  t.textContent = msg; t.className = 'mostra ' + tipo;
  clearTimeout(t._h); t._h = setTimeout(() => t.className = '', 4500);
}

// ===== foto delle famiglie =====
const urlFoto = path => `${SB_URL}/storage/v1/object/public/foto/${path}`;

// Ridimensiona la foto (lato lungo max 1600 px) e la converte in JPEG
async function preparaFoto(file, lato = 1600) {
  let img;
  try { img = await createImageBitmap(file, { imageOrientation: 'from-image' }); }
  catch {
    img = await new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ko(new Error('Formato della foto non supportato')); i.src = URL.createObjectURL(file); });
  }
  const s = Math.min(1, lato / Math.max(img.width, img.height));
  const c = document.createElement('canvas');
  c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  return new Promise((ok, ko) => c.toBlob(b => b ? ok(b) : ko(new Error('Impossibile preparare la foto')), 'image/jpeg', .85));
}

async function caricaFoto(blob) {
  const id = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random()).replace(/[^a-zA-Z0-9]/g, '');
  const path = `in/${id}.jpg`;
  let r;
  try {
    r = await fetch(`${SB_URL}/storage/v1/object/foto/${path}`, { method: 'POST', headers: { apikey: SB_KEY, 'Content-Type': 'image/jpeg' }, body: blob });
  } catch { throw new Error('Connessione assente: riprova'); }
  if (!r.ok) throw new Error('Invio della foto non riuscito (' + r.status + ')');
  return path;
}
