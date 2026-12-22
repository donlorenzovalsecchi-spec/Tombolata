# Doppiaggio con la voce registrata: allinea le frasi del copione ai tempi delle parole (trascrizione) e monta voce.wav
import json, re, subprocess, difflib, wave, array, os
S = os.path.dirname(os.path.abspath(__file__)); V = S + '/../miavoce'
src = open(S + '/narrazione.py').read(); ns = {}
exec(src[src.index('SCENE = ['):src.index('PRON')], ns); SCENE = ns['SCENE']
PAROLE = json.load(open(V + '/parole.json'))
# sottotitoli fedeli a quanto letto, dove la lettura differisce dal copione
SOTTO = {(2, 1): "la vostra cartella di carta, che avete trovato in sagrestia;"}
norm = lambda w: re.sub(r'[^a-zàèéìòù0-9]', '', w.lower())
LEAD, TAIL, RATE = 0.7, 0.9, 48000
tl, t, pezzi = [], 0.0, []
for i, (chiave, frasi) in enumerate(SCENE):
    n = i + 1; W = PAROLE[str(n)]
    hw = [norm(w['w']) for w in W]
    sw, inizio_frase = [], []
    for f in frasi:
        inizio_frase.append(len(sw)); sw += [norm(x) for x in f.split() if norm(x)]
    m = {}
    for a, b, k in difflib.SequenceMatcher(None, sw, hw, autojunk=False).get_matching_blocks():
        for j in range(k): m[a + j] = b + j
    def tempo(idx, fine=False):
        # prima parola allineata dalla posizione idx in poi
        for j in (range(idx, len(sw)) if not fine else range(idx, -1, -1)):
            if j in m: return W[m[j]]['e' if fine else 's']
        return None
    p0 = max(0, W[0]['s'] - 0.15); p1 = W[-1]['e'] + 0.25
    sc = {'start': round(t, 3), 'chiave': chiave, 'frasi': []}
    base = t + LEAD - p0          # tempo nel video = base + tempo nel file
    for j, f in enumerate(frasi):
        st = tempo(inizio_frase[j]); en = tempo((inizio_frase[j + 1] if j + 1 < len(frasi) else len(sw)) - 1, fine=True)
        sc['frasi'].append({'testo': SOTTO.get((n, j), f), 'start': round(base + st, 3), 'end': round(base + en, 3)})
    pezzi.append((t + LEAD, p0, p1, f'{V}/s{n}.wav'))
    t += LEAD + (p1 - p0) + TAIL
    if i == 0: t += 1.0
    sc['end'] = round(t, 3); tl.append(sc)
    print(chiave, [round(x['start'] - sc['start'], 1) for x in sc['frasi']], round(sc['end'] - sc['start'], 1))
t += 2.0; tl[-1]['end'] = round(t, 3)
json.dump({'durata': round(t, 3), 'scene': tl}, open(S + '/timeline.json', 'w'), ensure_ascii=False, indent=1)
# ogni pezzo: filtro passa-alto, livello uniforme; poi montaggio
tot = array.array('h', [0]) * int(t * RATE + RATE)
for st, p0, p1, f in pezzi:
    tmp = f + '.pulito.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(p0), '-to', str(p1), '-i', f, '-af',
                    'highpass=f=80,afade=t=in:d=0.05,afade=t=out:st=%.3f:d=0.15,loudnorm=I=-17:TP=-2:LRA=9' % (p1 - p0 - 0.15),
                    '-ar', str(RATE), '-ac', '1', tmp], check=True)
    with wave.open(tmp) as w: a = array.array('h', w.readframes(w.getnframes()))
    o = int(st * RATE); tot[o:o + len(a)] = a
with wave.open(S + '/voce.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(tot.tobytes())
print('durata', round(t, 1))
