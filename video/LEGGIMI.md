# Video tutorial per le famiglie

- `stage.html`: grafiche e animazioni del video (1920×1080), pilotate da `seek(t)`
- `registra.js`: cattura i fotogrammi con Playwright e monta l'MP4 con ffmpeg (voce + musica)
- `narrazione.py`: voce sintetica e `timeline.json` (tempi di scene e frasi, usati per sottotitoli e animazioni)
- `musica.py` / `musica.wav`: carillon originale generato da zero

Per rigenerare servono: la cartella del sito accanto (link `sito` → cartella del repository),
il font Rubik in `font/package/files` (`npm pack @fontsource/rubik@5.1.0`), un server statico sulla porta 8766.
La voce definitiva sarà registrata a mano: una traccia per scena, poi i tempi in `timeline.json` si ricavano dalle pause.

## Voce registrata

`miavoce.py` monta la voce registrata (10 file, uno per scena, non inclusi nel progetto) al posto di quella sintetica.
Allinea le frasi del copione ai tempi delle parole ricavati da una trascrizione automatica (`parole.json`) e
scrive `timeline.json` e `voce.wav`; poi si rigenera la musica (`musica.py`) e si registra il video (`registra.js`).
