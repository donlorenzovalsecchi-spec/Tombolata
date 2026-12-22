import json, subprocess, wave, re, sys, os
S = os.path.dirname(os.path.abspath(__file__))
M = S + '/../voce/it_IT-paola-medium.onnx'
SCENE = [
 ('intro', ["Benvenuti alla tombolata di Natale!", "In pochi minuti vi spieghiamo come giocare da casa e come farci sapere se avete vinto."]),
 ('cose', ["Vi servono tre cose:", "la vostra cartella di carta, che trovate in sagrestia;", "un telefono o un computer collegato a internet;", "e questa diretta, dove estraiamo i numeri."]),
 ('cartella', ["Guardate la vostra cartella.", "In alto c'è il suo numero: è l'unica cosa che vi serve per giocare dal sito.", "Durante la diretta, segnate a penna i numeri estratti."]),
 ('sito', ["Aprite il sito della tombolata:", "l'indirizzo è scritto in alto sullo schermo e anche sulla cartella."]),
 ('diretta', ["Sul sito potete guardare anche la diretta.", "In cima alla pagina toccate \"Guarda la diretta qui\".", "Con il pulsante \"Finestrella\" il video resta in un angolo dello schermo: così guardate e giocate insieme.", "E se le scritte sono piccole, toccate \"A+ Testo grande\"."]),
 ('chi', ["Per prima cosa, nel riquadro \"Chi gioca?\"", "scrivete il numero della cartella, nome e cognome,", "scegliete da dove giocate, Luino o Gorgonzola, e toccate \"Salva\".", "Se avete più cartelle, scrivete tutti i numeri separati da uno spazio.", "Se vincete, il vostro nome comparirà nella classifica dei premi.", "E durante la diretta teniamo il conto: vediamo chi vince più premi, Luino o Gorgonzola!"]),
 ('premi', ["I premi sono terno, quaterno e cinquina, sempre sulla stessa riga,", "e la tombola, quando escono tutti i quindici numeri.", "Attenzione: ogni riga vince un solo premio.", "Dove avete fatto terno non vale il quaterno,", "ma le altre righe della cartella restano valide."]),
 ('segnala', ["Avete fatto un premio?", "Toccate \"Ho fatto un premio!\", sempre in fondo allo schermo: si apre una finestra dove scrivete il numero della cartella;", "e toccate il pulsante grande del premio, per esempio \"Ho fatto terno\".", "Controllate il numero e toccate \"Sì, invia\".", "Il controllo è automatico.", "Se il premio è valido vedrete un riquadro verde: complimenti!", "Se è rosso, controllate bene i numeri.", "Se è giallo, il premio era già stato assegnato a chi ha segnalato prima di voi.", "Nell'elenco \"Le mie segnalazioni\" trovate sempre l'esito, anche se la regia lo aggiorna.", "Chiudete la finestra: nella pagina, il riquadro \"I miei premi\" mostra i premi che avete vinto."]),
 ('foto', ["Volete farvi vedere mentre giocate?", "Toccate \"Invia una foto\", in fondo allo schermo, e scrivete il vostro nome;", "scegliete o scattate la foto e toccate \"Invia la foto\".", "Dopo un rapido controllo, la vostra foto comparirà in diretta!"]),
 ('fine', ["Due consigli.", "Segnalate subito, perché vince chi arriva per primo.", "E non preoccupatevi se la diretta ha qualche secondo di ritardo:", "il sistema registra con quale numero avete completato il premio,", "e se due famiglie lo completano con lo stesso numero valutiamo il pari merito.", "Buon Natale e buona fortuna a tutti!"]),
]
PRON = {'WhatsApp': 'uòtsap', 'link': 'linc', 'A+': 'A più'}
LEAD, GAP, TAIL = 0.7, 0.35, 0.9
RATE = 22050
def tts(text, out):
    t = text
    for k, v in PRON.items(): t = t.replace(k, v)
    subprocess.run([sys.executable, '-m', 'piper', '-m', M, '--length-scale', '1.12', '-f', out], input=t.encode(), check=True, capture_output=True)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()
tl, t, pezzi = [], 0.0, []
for i, (chiave, frasi) in enumerate(SCENE):
    sc = {'start': t, 'chiave': chiave, 'frasi': []}
    t += LEAD
    for j, f in enumerate(frasi):
        out = f'{S}/audio/s{i+1}_{j+1}.wav'
        d = tts(f, out)
        sc['frasi'].append({'testo': f, 'start': round(t, 3), 'end': round(t + d, 3)})
        pezzi.append((t, out)); t += d + GAP
    t += TAIL - GAP
    if i == 0: t += 1.0
    sc['end'] = round(t, 3); sc['start'] = round(sc['start'], 3); tl.append(sc)
t += 2.0; tl[-1]['end'] = round(t, 3)
json.dump({'durata': round(t, 3), 'scene': tl}, open(f'{S}/timeline.json', 'w'), ensure_ascii=False, indent=1)
# monta la voce
import array
tot = array.array('h', [0]) * int(t * RATE + RATE)
for st, f in pezzi:
    with wave.open(f) as w:
        a = array.array('h', w.readframes(w.getnframes()))
    o = int(st * RATE)
    tot[o:o+len(a)] = a
with wave.open(f'{S}/voce.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(tot.tobytes())
print('durata', round(t, 1), [ (round(s['start'],1), round(s['end'],1)) for s in tl])
