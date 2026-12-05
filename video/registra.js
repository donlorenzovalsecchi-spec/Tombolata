const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const S = __dirname;
const TL = JSON.parse(fs.readFileSync(S + '/timeline.json'));
const FPS = 25;
const anteprima = process.argv[2] === 'anteprima' ? process.argv.slice(3).map(Number) : null;
const CART = { ok: true, id: 27, codice: 'K4F7P', famiglia: 'Famiglia Bianchi', numeri: [3,0,24,0,45,0,62,0,88, 0,15,0,37,0,59,0,74,90, 7,0,28,0,46,0,67,79,0] };
let mock = { esito: 'valida', estratti: [12, 45, 3] };
const MSG = {
  valida: { esito: 'valida', msg: 'Complimenti! Terno valido sulla riga 1: premio assegnato alla cartella 27.', premio: 'Primo terno' },
  non_valida: { esito: 'non_valida', msg: 'Controlla bene: con i numeri estratti finora questa cartella non ha terno.' },
  esaurito: { esito: 'esaurito', msg: 'Il terno è valido, ma i premi di questo tipo sono già tutti assegnati o chiusi.' }
};
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, locale: 'it-IT' });
  await ctx.route('**/rest/v1/rpc/**', async r => {
    const fn = r.request().url().split('/').pop();
    let body = {};
    if (fn === 'numeri_estratti') body = { numeri: mock.estratti || [12, 45, 3], titolo: 'Tombolata di Natale' };
    else if (fn === 'vedi_cartella') body = CART;
    else if (fn === 'segnala') body = MSG[mock.esito];
    else if (fn === 'registra_giocatore') body = { ok: true, msg: 'Cartella 27 registrata a nome di Maria Bianchi (Luino).' };
    else if (fn === 'invia_foto') body = { ok: true, msg: 'Grazie! La foto comparirà in diretta dopo un rapido controllo degli organizzatori.' };
    await r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(body) });
  });
  await ctx.route('**/storage/v1/object/foto/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"Key":"foto/in/demo.jpg"}' }));
  const p = await ctx.newPage();
  p.on('pageerror', e => console.error('ERR', e.message));
  await p.exposeFunction('setMock', m => { mock = { ...mock, ...m }; });
  await p.addInitScript(tl => { window.TIMELINE = tl; }, TL);
  await p.goto('http://localhost:8766/stage.html');
  await p.evaluate(() => document.fonts.ready);
  if (anteprima) {
    for (const t of anteprima) { await p.evaluate(t => seek(t), t); await p.waitForTimeout(150); await p.screenshot({ path: `${S}/prev_${t}.jpg`, quality: 70 }); }
    await b.close(); return;
  }
  const N = Math.ceil(TL.durata * FPS);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-i', S + '/voce.wav', '-i', S + '/musica.wav',
    '-filter_complex', '[1:a]aresample=44100,volume=1.5[v];[2:a]volume=0.6[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-16:TP=-1.5[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', S + '/tombolata_tutorial.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < N; i++) {
    await p.evaluate(t => seek(t), i / FPS);
    const img = await p.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(img)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 250 === 0) console.log(`frame ${i}/${N}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('fatto');
})();
