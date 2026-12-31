<div align="center">

<img src="icon-192.png" alt="CastelSafe" width="96" height="96">

# CastelSafe

**Allerte meteo, sensori dei fiumi e chiusure stradali di Castelfranco Veneto, in tempo reale.**

[![Apri l'app](https://img.shields.io/badge/Apri_l'app-PWA-8d021f?style=for-the-badge)](https://newscastelfrancoveneto-lab.github.io/CastelSafe/)
[![App Android](https://img.shields.io/github/v/release/newscastelfrancoveneto-lab/CastelSafe-APK?label=App%20Android&style=for-the-badge&color=0e8a8a)](https://github.com/newscastelfrancoveneto-lab/CastelSafe-APK/releases/latest)

![PWA](https://img.shields.io/badge/PWA-installabile-5a0fc8?style=flat-square)
![Notifiche push](https://img.shields.io/badge/notifiche-push-0e8a8a?style=flat-square)
![Dati aperti](https://img.shields.io/badge/dati-ARPAV%20CC%20BY%204.0-2563eb?style=flat-square)
![Lingua](https://img.shields.io/badge/lingua-italiano-16a34a?style=flat-square)

</div>

---

CastelSafe è un progetto civico per i cittadini di Castelfranco Veneto. Riunisce in un'unica app le informazioni di protezione civile che altrimenti sono sparse tra più siti ufficiali: il bollettino di allerta regionale, i livelli dei corsi d'acqua, le piogge, il radar e le strade chiuse. Quando la situazione cambia, avvisa con una notifica.

<div align="center">

| Mappa e allerta | Bollettino regionale | Cosa fare in caso di allerta |
|:---:|:---:|:---:|
| <img src="docs/screenshots/01-mappa.jpg" width="250" alt="Mappa con barra dell'allerta e pulsanti per account e segnalazioni"> | <img src="docs/screenshots/02-bollettino.png" width="250" alt="Bollettino di allerta regionale per la zona E1, con i sette rischi"> | <img src="docs/screenshots/03-guida.png" width="250" alt="Guida rapida con le azioni da fare in caso di alluvione"> |

| iPhone: Home | iPhone: Sensori | iPhone: Opzioni |
|:---:|:---:|:---:|
| <img src="docs/screenshots/04-iphone-home.png" width="250" alt="Home su iPhone con allerta, pulsante per segnalare e sensori"> | <img src="docs/screenshots/05-iphone-sensori.png" width="250" alt="Elenco dei sensori ARPAV su iPhone"> | <img src="docs/screenshots/06-iphone-opzioni.png" width="250" alt="Opzioni su iPhone con account, notifiche e introduzione"> |

</div>

## Cosa fa

| | |
|---|---|
| **Allerta regionale** | Il bollettino della Protezione Civile del Veneto per la zona **E1**, per oggi e domani, su sette rischi: idraulico, idrogeologico, temporali, vento, ondate di calore, neve e ghiaccio al suolo. Ogni rischio ha il suo colore (verde, giallo, arancione, rosso). |
| **Sensori ARPAV** | Livelli idrometrici, portata, pioggia (istantanea e cumulata sulle 24 ore), vento, temperatura, umidità e radiazione solare dalle stazioni di Castelfranco e del Muson, con grafici interattivi e soglie di attenzione. |
| **Mappa** | Strade e aree chiuse, divieti e pericoli segnalati dal Comune, aree di protezione civile e corsi d'acqua su mappa OpenStreetMap, con navigazione verso la destinazione. Toccando un corso d'acqua si vede da dove viene (monte) e dove va (valle). |
| **Radar e previsioni** | Radar delle precipitazioni del Dipartimento della Protezione Civile e previsioni meteo ARPAV. |
| **Notifiche** | Avvisi push per nuovi bollettini, soglie dei sensori superate e nuove chiusure, personalizzabili per tipo (anche temporali) e per livello, con ore di quiete. |
| **Segnalazioni** | Con un account si segnalano strade allagate, alberi caduti, buche, ostacoli e frane, anche con una foto. Chi le gestisce le controlla e può scrivere in chat a chi le ha inviate: solo quelle confermate vanno sulla mappa, senza nomi né foto. **Non servono a chiedere soccorso: per quello c'è il 112.** |
| **Gestione emergenze** | Area riservata al COC (con il proprio account) e alle squadre di volontari (con QR o codice): apertura e chiusura dell'emergenza, segnalazioni, postazioni, squadre, diario ed emergenze del passato (`squadre/`). |
| **Cosa fare** | Una guida pratica per ogni rischio (alluvione, temporali, vento forte, neve e ghiaccio, caldo, terremoto, rischio industriale) con le azioni da fare prima, durante e dopo, e i numeri utili a portata di tocco. |

## Provala

### Dal browser, senza installare nulla
Apri **<https://newscastelfrancoveneto-lab.github.io/CastelSafe/>**.

### Come app sul telefono (consigliato)
È una Progressive Web App: si installa dal browser e si comporta come un'app, con la sua icona, a schermo intero e con le notifiche.

- **Android (Chrome):** menu ⋮ → *Installa app* (oppure il banner che compare in pagina).
- **iPhone (Safari):** pulsante *Condividi* (in basso al centro; se non c'è, è nel menu ••• a destra dell'indirizzo) → *Aggiungi alla schermata Home*. Le notifiche funzionano dall'app aggiunta alla Home.

Alla prima apertura una guida mostra le funzioni principali e aiuta a scegliere le notifiche. Su iPhone si rivede da *Opzioni › Introduzione all'app*.

### App Android nativa
Per Android esiste anche un'app nativa, con widget e notifiche più affidabili: **[scarica l'ultima versione](https://github.com/newscastelfrancoveneto-lab/CastelSafe-APK/releases/latest)**. Il codice è nella repo [CastelSafe-APK](https://github.com/newscastelfrancoveneto-lab/CastelSafe-APK).

## Account e privacy

Mappa, sensori, allerte e notifiche si usano **senza account**. L'account serve per inviare segnalazioni e, a chi è autorizzato, per le funzioni riservate. Si crea con mail e password; un codice inviato via mail conferma l'indirizzo e permette di cambiare la password dimenticata.

Le funzioni riservate le attiva l'amministratore, una per una, su ogni account:

| Funzione | A cosa serve |
|---|---|
| **COC** | Gestire le emergenze e le squadre |
| **Chiusure** | Pubblicare chiusure, divieti e pericoli sulla mappa |
| **Messaggi** | Inviare comunicazioni agli utenti |
| **Segnalazioni** | Controllare quelle dei cittadini, confermarle, scartarle o passarle al COC |

- Sul server restano mail, nome, password cifrata, data dell'ultimo accesso e funzioni attive (per chi ne ha, anche cosa modifica o invia con quelle). L'account si cancella quando si vuole dalla pagina *Account*.
- Nome, mail, telefono e foto di una segnalazione li vede solo chi la gestisce. Se passa al COC, nome e telefono restano anche nel registro dell'emergenza.
- Foto, telefono, chat e segnalazioni chiuse si cancellano 90 giorni dopo l'ultima modifica.

## Da dove arrivano i dati

CastelSafe non produce dati propri: li legge dalle fonti ufficiali e li presenta in modo leggibile.

| Dato | Fonte |
|---|---|
| Bollettino di allerta | Regione del Veneto, Protezione Civile |
| Livelli, portate, piogge, vento, temperatura | ARPAV, rete di monitoraggio (licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it)) |
| Previsioni meteo | ARPAV |
| Radar delle precipitazioni | Dipartimento della Protezione Civile |
| Cartografia | © contributori di [OpenStreetMap](https://www.openstreetmap.org/copyright) |
| Chiusure e avvisi | Inseriti dagli operatori autorizzati, più le segnalazioni dei cittadini confermate |

> I dati ARPAV sono pubblicati senza validazione preventiva e possono essere corretti in un secondo momento.

## Come è fatto

- **Front end:** pagine statiche (HTML, CSS e JavaScript senza framework) pubblicate con GitHub Pages. Su iPhone la grafica è quella dell'app Android; altrove si parte dalla mappa.
- **Offline e aggiornamenti:** un *service worker* tiene in cache la pagina per un avvio istantaneo e avvisa quando è disponibile una nuova versione.
- **Notifiche:** Web Push standard, con sottoscrizione volontaria.
- **Librerie:** [Leaflet](https://leafletjs.com/) per la mappa e [Chart.js](https://www.chartjs.org/) per i grafici.
- **Dati e avvisi:** un servizio dedicato raccoglie i dati ufficiali, li verifica e invia le notifiche. È tenuto fuori da questa repo.

```
.
├── index.html       l'app
├── iphone.js        grafica per iPhone, uguale all'app Android (dal computer si vede con `?iphone`)
├── indietro.js      "indietro" riporta alla pagina da cui si è partiti
├── sw.js            service worker: cache, aggiornamenti, notifiche
├── manifest.json    metadati per l'installazione come app
├── account.html     account, segnalazioni e funzioni riservate (unico punto di accesso)
├── admin.html       chiusure, messaggi e diagnostica (si apre da account.html)
├── scarica.html     pagina per scaricare l'app Android
├── bacino.json      corsi d'acqua a monte di Castelfranco (OpenStreetMap), generato da tools/bacino.js
├── squadre/         gestionale emergenze del COC e delle squadre (server e pagina)
└── icon-*.png       icone
```

## Sviluppo

Non c'è nessuna fase di build: i file sono serviti così come sono.

```bash
git clone https://github.com/newscastelfrancoveneto-lab/CastelSafe.git
cd CastelSafe
python -m http.server 8080      # poi apri http://localhost:8080
```

Dalla copia locale l'app mostra l'interfaccia, ma i dati in tempo reale e le notifiche richiedono il servizio dedicato.

**Pubblicare una modifica.** GitHub Pages pubblica dal ramo `main`. A ogni modifica a `index.html`, `iphone.js` o `indietro.js` va cambiata la stringa `APP_VERSION` in `sw.js`: è ciò che permette al browser di accorgersi della nuova versione e mostrare agli utenti il pulsante *Aggiorna*.

## Avvertenza

CastelSafe è uno strumento informativo e **non sostituisce i canali ufficiali** né il giudizio sul posto. In caso di pericolo immediato chiama il **112**. Per le comunicazioni ufficiali consulta il sito della Protezione Civile e le indicazioni del Comune.

## Contributi e segnalazioni

Hai trovato un errore o hai un'idea? Apri una [segnalazione](https://github.com/newscastelfrancoveneto-lab/CastelSafe/issues). Per segnalare un problema di sicurezza, non pubblicarlo in una issue: contatta direttamente i gestori del progetto.

---

<div align="center">
<sub>Progetto civico per Castelfranco Veneto · Dati ARPAV Veneto (CC BY 4.0) · © contributori di OpenStreetMap</sub>
</div>
