# Musica originale: carillon natalizio leggero (I-vi-IV-V in Re maggiore), generata da zero
import numpy as np, wave, json, os
S = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(S + '/timeline.json'))['durata']
R = 44100; n = int(D * R); out = np.zeros(n)
def f(m): return 440 * 2 ** ((m - 69) / 12)
def campana(m, t0, amp, dur=2.2):
    i = int(t0 * R); L = min(int(dur * R), n - i)
    if L <= 0: return
    t = np.arange(L) / R
    env = np.exp(-t * 3.2) * np.minimum(1, t * 400)
    s = np.sin(2*np.pi*f(m)*t) + .35*np.sin(2*np.pi*f(m)*2.0*t)*np.exp(-t*5) + .12*np.sin(2*np.pi*f(m)*3.01*t)*np.exp(-t*8)
    out[i:i+L] += amp * env * s
def pad(ms, t0, dur, amp):
    i = int(t0 * R); L = min(int(dur * R), n - i)
    if L <= 0: return
    t = np.arange(L) / R
    env = np.minimum(1, t / .8) * np.minimum(1, (dur - t) / .8)
    out[i:i+L] += amp * env * sum(np.sin(2*np.pi*f(m)*t) * (1 + .002*np.sin(2*np.pi*.3*t)) for m in ms) / len(ms)
bpm = 76; b = 60 / bpm
accordi = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]   # D, Bm, G, A
melodie = [[74, 73, 74, 76, 78, 76, 74, 69], [71, 73, 74, 71, 66, 69, 71, 73],
           [74, 71, 67, 71, 74, 76, 74, 71], [73, 76, 73, 69, 73, 76, 81, 76]]
t = 0.0; k = 0
while t < D:
    ac = accordi[k % 4]; mel = melodie[k % 4] if (k // 4) % 2 == 0 else [m - 0 for m in melodie[(k + 2) % 4]]
    pad([a - 12 for a in ac], t, 4 * b + .6, .05)
    campana(ac[0] - 12, t, .10, 3.5)
    for j, m in enumerate(mel):
        campana(m, t + j * b / 2, .07 if j % 2 else .09)
    t += 4 * b; k += 1
# volume: piena in apertura e chiusura, bassa sotto la voce
tt = np.arange(n) / R
vol = np.full(n, .32)
vol[tt < 1.2] = 1.0
fade_in = (tt >= 1.2) & (tt < 2.2); vol[fade_in] = 1 - .68 * (tt[fade_in] - 1.2)
fine = D - 3.0; m = tt > fine; vol[m] = .32 + .68 * np.minimum(1, (tt[m] - fine) / 1.0)
vol *= np.minimum(1, (D - tt) / 1.5)  # dissolvenza finale
out = out * vol
out = out / np.max(np.abs(out)) * .5
with wave.open(S + '/musica.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print('ok', D)
