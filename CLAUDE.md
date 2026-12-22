# Voce Viva — contesto progetto

App per l'analisi e l'esercizio della voce, sviluppata per una logopedista che
segue pazienti con **malattia di Parkinson** (disartria ipocinetica).
Autore: Sergio Moro. Non è un dispositivo medico diagnostico: è uno strumento di
monitoraggio ed esercizio.

## Due app, due repository

| App | Repository | Indirizzo | Destinatario |
|---|---|---|---|
| Clinica | `voce-viva-studio` | https://smacc8.github.io/voce-viva-studio/ | logopedista |
| Esercizi | `voce-viva-esercizi` | https://smacc8.github.io/voce-viva-esercizi/ | paziente, in autonomia |

## I nomi — fissati il 21/12/2026, non cambiarli

Il progetto si chiamava **Park&Speech**, nome inventato perché suonava bene.
Abbandonato prima della pubblicazione: per un italiano «Park» è un parcheggio,
la `&` non è ammessa nei package ID Android e rompe nomi di file e URL, e il
rimando al Parkinson restringeva l'app a un pubblico che non è il suo.

| | Paziente | Clinica |
|---|---|---|
| Repo | `voce-viva-esercizi` | `voce-viva-studio` |
| Package ID | `io.github.smacc8.voceviva.esercizi` | `io.github.smacc8.voceviva.studio` |
| Nome su Play | Voce Viva Esercizi | Voce Viva Studio |
| `short_name` | Voce Viva | VV Studio |
| Cache del SW | `voceviva-eserc-vN` | `voceviva-studio-vN` |

Il **package ID è permanente**: Google non consente di cambiarlo né di riusarlo.
L'indirizzo del sito è altrettanto vincolante, perché la app sullo store è un
guscio che carica quell'URL.

**Il Parkinson non compare nel nome.** Gli esercizi (durata della fonazione,
intensità, estensione di tono) servono anche in altre disartrie, nelle disfonie
e nella voce che invecchia: il Parkinson è il motivo per cui l'app è nata, non
il suo confine. Resta nominato nella descrizione dello store e dentro l'app,
dove è vero e dove aiuta chi lo cerca a trovarla.

Entrambe: **PWA vanilla**, un unico `index.html` autosufficiente (HTML+CSS+JS
inline, nessun framework, nessun build), più `sw.js`, `manifest.json`,
`icon-192.png`, `icon-512.png` nella radice del repo. Pubblicate con GitHub Pages
(branch `main`, root).

Le due app condividono lo stesso "motore" audio duplicato nei due file:
**ogni modifica al motore va riportata su entrambi.**

## Differenze fra le due

**Clinica**: menu con Test singolo · Test in serie · Cronometro · Storico ·
Dettato · QR paziente · Impostazioni e info. Storico su `localStorage`, export
CSV, invio via email, anagrafica paziente chiesta **al salvataggio** (non prima).

**Paziente**: 3 esercizi (Intensità massima, Forte e lungo, Cambio di tono)
+ Esercizi in serie + Cronometro + Dettato + check distanza. Esclusa "Normale e
lungo" perché puramente valutativa.

**Nessuna impostazione e nessun dato anagrafico**: non chiede mai nome, cognome
o codice paziente. Nel dispositivo restano solo `voce_settings` (impostazioni e
calibrazione) e `voce_lsvt_ultimi` (gli ultimi 20 esiti degli Esercizi in serie:
date, secondi, hertz — nessun nome). Nessun export, nessun invio.

Dal 20/12/2026 il file paziente **non contiene più** il codice della clinica
(viste riepilogo/storico/impostazioni/stanze, CSV, mailto): erano 536 righe
irraggiungibili, tolte prima della pubblicazione sullo store perché
contraddicevano l'informativa privacy. I due `index.html` restano gemelli solo
sul **motore audio**, non sull'interfaccia.

## I test

1. **Intensità massima** — voce fortissima, anche liste di parole (contare 1-10).
   Registrazione **continua**.
2. **Forte e lungo** — /a/ forte tenuta in un fiato. MPT, intensità, tenuta.
3. **Normale e lungo (MPT)** — solo app clinica.
4. **Cambio di tono** — il paziente deve **mantenere** la voce dentro fasce di
   frequenza per un tempo dato. Fasce configurabili (fino a 5, con colore
   verde/azzurro/rosa), grafico alto con scala Y adattiva al min/max impostato.

Metriche: MPT, intensità media/picco, trend di intensità (regressione lineare
→ "calante" è il decay tipico del Parkinson), F0 e sua deviazione standard,
jitter/shimmer/HNR (stime frame-level, non ciclo-per-ciclo come Praat: valide
come trend, non come valori clinici assoluti).

## Vincoli tecnici — NON REGREDIRE SU QUESTI

Sono tutti nati da bug reali costati settimane. Prima di toccarli, capire perché ci sono.

1. **AGC off.** `getUserMedia` con `autoGainControl:false, echoCancellation:false,
   noiseSuppression:false`. Senza, qualsiasi misura di intensità è inutilizzabile.

2. **Rilascio del microfono (`releaseMic`).** Lo stream audio va **chiuso** prima
   di avviare il riconoscimento vocale: su Android il microfono non si condivide.
   Tenerlo aperto causava: dettatura che non parte, che funziona solo con la bocca
   attaccata al telefono, e che ripete le prime parole. È stato il bug più grave.

3. **Registrazione continua** su "Intensità massima" e "Cambio di tono"
   (`CUR_CONT`): non si ferma alle pause e prosegue **finché l'utente preme
   "Ferma ora"** (tetto di sicurezza 5 min). Serve per liste di parole e vocalizzi
   in serie. Non reintrodurre timer che la interrompono.

4. **Rilevamento del tono permissivo.** Soglie basse (rms 0.0025, clarity 0.30) e
   linea che "scavalca" i buchi brevi. Scelta deliberata: per l'esercizio conta la
   fluidità del tracciato più della precisione. L'analisi pass/fail delle fasce
   resta invece filtrata.

5. **Dettato Android-safe.** Su Android: `continuous=false` (lì è mal supportato e
   ri-emette i risultati), risultati **indicizzati** (`finals[i]=...`, una
   ri-emissione sovrascrive invece di duplicare), riavvio ritardato, e
   de-duplicazione per sovrapposizione che ignora punteggiatura e maiuscole.

6. **Intensità mostrata come "Livello 0–100"** se non c'è calibrazione: è
   derivata dal dBFS e non è confrontabile con i 65/75 dB attesi dalla
   logopedista. Con la **calibrazione SPL** attiva (vedi sotto) l'app mostra
   invece **dB SPL** ovunque. Nel CSV restano i dBFS reali.

7. **CSV per Excel italiano**: separatore `;`, virgola decimale, BOM UTF-8, CRLF.

8. **Service worker network-first**, con versione cache da incrementare ad ogni
   rilascio (`voceviva-studio-vN` e `voceviva-eserc-vN`), altrimenti i telefoni servono la versione
   vecchia. Se una PWA è già installata, spesso serve disinstallare + hard refresh.

## Impostazioni (solo app clinica)

Temi (5), visualizzazione dB/Livello, orientamento comandi (paziente / medico
capovolto), soglie di avvio voce normale e forte **legate fra loro** (la normale
non può superare la forte), gestore stanze (il nome stanza finisce nel CSV; utile
per tracciare anche il setup, es. "Studio 1 · VM10"), schema del Cambio di tono,
schema del Test in serie (attivazione, ordine, ripetizioni), email del medico,
cancella cronologia (doppia conferma).

## Preferenze dell'autore

Risposte brevi e diritte, franche anche quando critiche. Sergio **non è un
programmatore**: spiegare codice e informatica in modo semplice ma corretto.
Chiedere prima di scelte importanti; sulle cose di routine procedere.
Testa su Mac desktop, Android (telefono e tablet), laptop Linux Mint; va comunque
verificata la compatibilità iOS.

## Calibrazione SPL

Fatta (app paziente, 18/09/2026). Taratura **a due punti** con fonometro esterno:
si misura 3 s a voce normale e 3 s a voce forte, si digitano i dB letti sul
fonometro, l'app calcola la retta `SPL = a·dBFS + b` (la pendenza corregge anche
il guadagno del microfono, non solo l'offset) e la salva in `SET.cal`.

- Accesso **nascosto**: pressione lunga ~1,8 s sul logo → schermata `vCal`.
  Il gesto apre la calibrazione al **rilascio** del dito, non allo scadere del
  timer: `getUserMedia` vuole un gesto utente fresco.
- La media delle misure è una **media di potenza** sui frame sopra la soglia di
  voce, non una media di dB (che falserebbe il risultato).
- Controlli di plausibilità: i due punti devono distare ≥ 6 dBFS, il fonometro
  deve leggerli fra 30 e 130 dB e in ordine crescente, la pendenza deve stare
  fra 0,4 e 2,5. Fuori da lì la calibrazione viene rifiutata con il motivo.
- Con `SET.cal.on` l'app mostra **dB SPL** al posto del Livello 0–100 ovunque
  (live, risultati, riepilogo, referto). Senza, tutto torna come prima.
  **Nel CSV restano sempre i dBFS.**
- Vale per quel telefono a quella distanza: cambiando l'uno o l'altra va rifatta.
- **Da portare sull'app clinica** (`voce-viva-studio`): stessa cosa, ma lì la
  schermata può stare dentro Impostazioni invece che dietro la pressione lunga.

## Pubblicazione sugli store

In corso da dicembre 2026, prima l'app paziente poi quella clinica. Impacchettate
come **TWA** (guscio Android attorno al sito) con PWABuilder: sul Mac non ci sono
né Node né un JDK, quindi Bubblewrap in locale non è praticabile. Il microfono
nella TWA è stato provato su Android e **funziona**.

- Informativa privacy: `privacy.html`, pubblicata su
  https://smacc8.github.io/voce-viva-esercizi/privacy.html e linkata nel menu
  (Google la pretende sulla scheda **e** dentro l'app).
- Nella **Sicurezza dei dati** di Play il Dettato va dichiarato: la Web Speech
  API manda l'audio ai server di Google, quindi è dato che lascia il dispositivo.
  Dichiarare "nessun dato raccolto" è il modo più rapido per farsi bocciare.
- Account personale: servono **12 tester opted-in per 14 giorni consecutivi**
  prima di poter chiedere l'accesso alla produzione (~7 giorni di revisione).
- `assetlinks.json` va in `SMACC8.github.io/.well-known/`, con il SHA-256 preso
  da Play Console **dopo** il primo caricamento, e conterrà le voci di entrambe
  le app perché condividono il dominio.
- Da valutare prima di pubblicare: inquadramento sanitario (policy Play sulle
  app mediche, ed eventuale MDR in UE). Non è un dispositivo diagnostico e la
  descrizione dello store deve restare coerente.

## Il rifiuto di Google e il riposizionamento (22/12/2026)

Il primo invio è stato **respinto**. Motivo: Google richiede un **account
aziendale** per quattro tipi di app — finanziarie, **sanitarie**, VPN e
governative. L'account aziendale richiede un numero **D-U-N-S**, che richiede
una forma giuridica. Sergio è un privato e Google «non concede deroghe».

Avevano fatto scattare la regola la categoria **Medicina** e la dichiarazione
**Fisioterapia e riabilitazione** (che nel modulo di Play sta sotto Medicina).

Scelta fatta: **non ricorrere**, e presentare l'app per quello che la sua
funzione è davvero — esercizio della voce con misure, come un'app che conta le
ripetizioni in palestra. La funzione non è clinica: non diagnostica, non cura,
non gestisce dati sanitari. È il contesto di nascita a esserlo.

**L'app non è stata modificata.** Sono cambiati l'intestazione, la descrizione
del manifest, quattro frasi dell'informativa e la scheda dello store.

Parole da **non** rimettere nei testi rivolti allo store o visibili nell'app:
Parkinson, logopedista, logopedia, paziente, riabilitazione, terapia, clinico.
Non perché false, ma perché riportano l'app nella categoria che richiede
l'account aziendale.

**L'app clinica incontrerà lo stesso muro, peggio.** È fatta per una
professionista, tiene uno storico, esporta CSV, chiede l'anagrafica: è senza
ambiguità un'app sanitaria. Lì il riposizionamento non è praticabile. O si
passa da un account aziendale (anche della logopedista), o si distribuisce come
PWA dal sito, senza store.

## Aperto / da fare

- Valutare se il Dettato regge sul campo; l'alternativa affidabile sarebbe una STT
  cloud (a pagamento) o un'app nativa con riconoscimento Android nativo.
- Eventuale guida fase-per-fase in tempo reale nel Cambio di tono (oggi la
  valutazione è a posteriori su tutta la registrazione).

## Storia dei feedback clinici (sintesi)

La logopedista usa l'app in ambulatorio. Ha chiesto e ottenuto: registrazione che
non si ferma alle pause, grafico del tono più facile da tracciare (confronto con
"Voice Tools"), rimozione di "Normale e lungo" dalla versione paziente, e il
Dettato (ispirato a Voice Notebook). Ha segnalato il problema dei permessi
microfono: il permesso va dato **al browser per quel sito**, non all'app Google —
ora le istruzioni sono dentro l'app.
