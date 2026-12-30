"""CastelSafe - Gestione emergenze (tester locale), con una copia di CastelSafe web in /CastelSafe/.

Avvio:  python server.py   ->  http://localhost:8100
Password COC: variabile d'ambiente COC_PASSWORD, altrimenti data/password_coc.txt (creata a caso al primo avvio).
Con una password sotto gli 8 caratteri il server ascolta solo su questo PC (localhost).
Solo libreria standard. Dati in data/gestore.json.
"""
import hashlib
import json
import math
import os
import re
import secrets
import socket
import sqlite3
import ssl
import threading
import time
import urllib.error
import urllib.request
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "gestore.json"
PORT = int(os.environ.get("PORT", 8100))
# account personali (PC_app/utenti.py): qui si leggono soltanto (unica scrittura: risolvi_origine). Se il file non c'è, resta il solo accesso con password e codici
UTENTI_DB = Path(os.environ.get("UTENTI_DB") or ROOT.parent / "PC_app" / "data" / "utenti.sqlite3")
PWD_FILE = ROOT / "data" / "password_coc.txt"
# HTTPS sulla rete locale: il browser apre la fotocamera dal vivo (lettura QR) e il GPS solo su pagine sicure
PAGES_ORIGIN = "https://newscastelfrancoveneto-lab.github.io"
HTTPS_PORT = int(os.environ.get("HTTPS_PORT", 8443))
CERT, KEY = ROOT / "data" / "https_cert.pem", ROOT / "data" / "https_key.pem"


def account(tok):
    """Sessione di un account personale o del super admin, riletta a ogni richiesta: una funzione tolta vale subito.
    None = token sconosciuto; ruolo None = account valido ma senza la funzione COC."""
    if not tok or not UTENTI_DB.exists():
        return None
    con = sqlite3.connect(f"{UTENTI_DB.resolve().as_uri()}?mode=ro", uri=True, timeout=2)
    try:
        r = con.execute("""SELECT s.tipo, u.nome, u.email, EXISTS(SELECT 1 FROM funzioni f WHERE f.utente_id = u.id AND f.funzione = 'coc')
                           FROM sessioni s LEFT JOIN utenti u ON u.id = s.utente_id
                           WHERE s.token_hash = ? AND s.scade > ? AND NOT COALESCE(u.bloccato, 0)""",
                        (hashlib.sha256(tok.encode()).hexdigest(), time.time())).fetchone()
    finally:
        con.close()
    if not r:
        return None
    tipo, nome, email, coc = r
    if tipo == "admin":
        return {"ruolo": "coc", "operatore": "Super admin"}
    return {"ruolo": "coc" if coc else None, "operatore": nome or email}


def risolvi_origine(sid):
    """Il COC ha risolto un'emergenza nata da una segnalazione di un cittadino: chiude anche quella, che sparisce dalla mappa pubblica."""
    if not sid or not UTENTI_DB.exists():
        return
    con = sqlite3.connect(f"{UTENTI_DB.resolve().as_uri()}?mode=rw", uri=True, timeout=2)
    try:
        with con:
            con.execute("UPDATE segnalazioni SET stato='risolta', aggiornata=? WHERE id=? AND stato IN ('nuova', 'confermata')", (time.time(), sid))
    finally:
        con.close()


def coc_password():
    if os.environ.get("COC_PASSWORD"):
        return os.environ["COC_PASSWORD"]
    if PWD_FILE.exists() and PWD_FILE.read_text(encoding="utf-8").strip():
        return PWD_FILE.read_text(encoding="utf-8").strip()
    pw = "-".join("".join(secrets.choice(CODE_CHARS) for _ in range(4)) for _ in range(3))  # es. K7MP-3QXA-9RTB
    PWD_FILE.parent.mkdir(exist_ok=True)
    PWD_FILE.write_text(pw + "\n", encoding="utf-8")
    return pw


COC_PASSWORD = None  # letta all'avvio (dopo CODE_CHARS)
SICURA = False
# sessioni: scadono dopo questo tempo dall'accesso
DURATA_SESSIONE = {"coc": 24 * 3600, "squadra": 7 * 24 * 3600}
# tentativi di accesso falliti per indirizzo: oltre MAX_ERRORI in FINESTRA secondi, blocco
MAX_ERRORI, FINESTRA = 5, 600
ERRORI = {}
# backend della web app: la copia locale lo chiama come /pi/... perché il Pi (CORS) accetta solo la pagina su GitHub
PI_API = os.environ.get("PI_API", "https://andrea.tail04be23.ts.net")
try:  # su Windows i certificati di sistema portano OpenSSL a una catena scaduta: certifi, se c'è, la evita
    import certifi
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CTX = None
CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # niente 0/O/1/I: si legge a voce
LOCK = threading.Lock()
RICHIESTA = threading.local()  # .operatore = chi, nel COC, sta facendo la richiesta: finisce nel diario
COC_PASSWORD = coc_password()
SICURA = len(COC_PASSWORD) >= 8

# sede e numeri della PC di Castelfranco: gli stessi della web app CastelSafe
COC_DEFAULT = {
    "sede_nome": "Sede Protezione Civile Castelfranco Veneto", "sede_indirizzo": "",
    "sede_lat": 45.670167, "sede_lon": 11.953020,
    "capo_nome": "", "capo_ruolo": "Responsabile COC", "capo_telefono": "", "capo_email": "",
    "gestore": "", "telefono": "", "radio": "", "note": "",
    "fdo_contatti": [],  # caserme e comandanti delle forze dell'ordine: li vede solo il COC
    "contatti": [
        {"nome": "PC locale · emergenza", "telefono": "329 299 3682"},
        {"nome": "PC locale · orario d'ufficio", "telefono": "0423 735 727"},
        {"nome": "PC locale · fuori orario", "telefono": "348 355 1489"},
        {"nome": "Polizia locale Castelfranco", "telefono": "0423 735 536"},
    ],
}
COC_TESTI = {"sede_nome": 120, "sede_indirizzo": 160, "capo_nome": 80, "capo_ruolo": 80, "capo_telefono": 30,
             "capo_email": 120, "gestore": 80, "telefono": 30, "radio": 120, "note": 600}


def coc_fields(b):
    def elenco(k):
        return [{"nome": txt(c.get("nome"), 60), "telefono": txt(c.get("telefono"), 30)}
                for c in (b.get(k) or [])[:20] if isinstance(c, dict) and txt(c.get("telefono"))]
    return {**{k: txt(b.get(k), n) for k, n in COC_TESTI.items()},
            "sede_lat": num(b["sede_lat"]), "sede_lon": num(b["sede_lon"]), "contatti": elenco("contatti"), "fdo_contatti": elenco("fdo_contatti")}


def load():
    if DATA.exists():
        db = json.loads(DATA.read_text(encoding="utf-8"))
        db["coc"] = {**COC_DEFAULT, **db.get("coc", {})}
        for p in db["postazioni"]:  # basi create prima di colori/icone
            p.setdefault("colore", "#1565c0")
            p["icona"] = EMOJI_VECCHIE.get(p.get("icona"), p.get("icona") or "casa")
        for k in ("diario", "messaggi", "richieste", "presenze", "segnalazioni"):
            db.setdefault(k, [])
        db.setdefault("evento", {"aperto": True, "nome": "", "inizio": None})  # dati esistenti: si considera l'emergenza già in corso
        for sq in db["squadre"]:
            sq.setdefault("stato", "disponibile")
            sq.setdefault("aggiornata", None)
            sq.setdefault("gps", None)
            sq.setdefault("archiviata", None)
            sq.setdefault("codice_id", "")
            sq.setdefault("tipologia", "")
            sq.setdefault("partenza_id", None)
            if sq.get("capo") and sq["capo"] not in sq["membri"]:
                sq["membri"].insert(0, sq["capo"])
        return db
    return {"coc": dict(COC_DEFAULT), "postazioni": [], "squadre": [], "sessioni": {}, "evento": {"aperto": True, "nome": "", "inizio": None},
            "diario": [], "messaggi": [], "richieste": [], "presenze": [], "segnalazioni": []}


def save(db):
    DATA.parent.mkdir(exist_ok=True)
    tmp = DATA.with_suffix(".tmp")
    tmp.write_text(json.dumps(db, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(DATA)  # scrittura atomica: niente file a metà se si spegne


def new_code(db):
    used = {s["codice"] for s in db["squadre"]}
    while True:
        c = "".join(secrets.choice(CODE_CHARS) for _ in range(6))
        if c not in used:
            return c


def clean_list(v):
    if not isinstance(v, list):
        return []
    return [str(x).strip()[:120] for x in v if str(x).strip()][:100]


def txt(v, n=200):
    return str(v or "").strip()[:n]


def num(v):
    f = float(v)
    if f != f or abs(f) > 180:
        raise ValueError
    return f


# chiavi delle icone SVG disegnate dalla pagina (static/index.html, ICON_SVG)
ICONE = ["casa", "comando", "tenda", "raccolta", "mezzi", "sanitario", "protezione", "attrezzi",
         "radio", "acqua", "ristoro", "fuoco", "energia", "cantiere", "pericolo", "parcheggio"]
EMOJI_VECCHIE = {"🏠": "casa", "⛺": "tenda", "🚒": "mezzi", "🚑": "sanitario", "🏥": "sanitario",
                 "⛑️": "protezione", "🔧": "attrezzi", "📡": "radio", "💧": "acqua", "🍲": "ristoro",
                 "⚠️": "pericolo", "🅿️": "parcheggio", "🚧": "cantiere", "⚡": "energia"}


FDO = ("Carabinieri", "Polizia Locale", "Polizia di Stato", "Guardia di Finanza", "Altre forze dell'ordine")  # chi presidia una postazione o prende in carico un'emergenza


def base_fields(b, old=None):
    old = old or {"nome": "Base", "note": "", "colore": "#1565c0", "icona": "casa", "fdo": ""}
    b = {**old, **b}
    colore = str(b.get("colore") or "")
    if not (len(colore) == 7 and colore[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in colore[1:])):
        raise ValueError("colore non valido")
    if b.get("icona") not in ICONE:
        raise ValueError("icona non valida")
    if b.get("fdo") and b["fdo"] not in FDO:
        raise ValueError("forza dell'ordine non valida")
    return {"nome": txt(b.get("nome"), 80) or old["nome"], "note": txt(b.get("note"), 300), "fdo": b.get("fdo") or "",
            "lat": num(b["lat"]), "lon": num(b["lon"]), "colore": colore.lower(), "icona": b["icona"]}


STATI = ("disponibile", "impegnata", "trasferimento", "fuori")
STATI_NOMI = {"disponibile": "Disponibile", "impegnata": "In intervento", "trasferimento": "In trasferimento",
              "fuori": "Fuori servizio"}
CAMPI_NOMI = {"nome": "nome", "codice_id": "codice identificativo", "tipologia": "tipologia", "provenienza": "provenienza", "capo": "caposquadra", "telefono": "telefono",
              "membri": "persone", "mezzi": "mezzi", "attrezzi": "attrezzi"}
RICHIESTE = {"rinforzi": "Servono rinforzi", "materiale": "Serve materiale", "sanitario": "Serve un sanitario",
             "rientro": "Rientriamo", "altro": "Messaggio", "postazione": "Cambio postazione"}
# segnalazioni dei cittadini: le inserisce solo il COC. Scala di gravità come i colori dell'allerta (verde, giallo, arancione, rosso)
GRAVITA = ("verde", "giallo", "arancione", "rosso")
TIPI_SEGN = {"persona": "Persona in difficoltà", "isolati": "Persone isolate o da evacuare", "allagamento": "Allagamento", "strada": "Strada allagata o interrotta",
             "argine": "Argine o corso d'acqua", "frana": "Frana o smottamento", "albero": "Albero o ramo caduto", "blackout": "Blackout", "altro": "Altro"}
# parole chiave (minuscole) di mezzi/attrezzi utili per tipo: il consiglio le cerca nel testo libero delle squadre
SERVE = {"persona": ("barella", "sanitario", "4x4"), "isolati": ("4x4", "camion", "gommone", "barca"),
         "allagamento": ("motopompa", "idrovora", "sacchi", "generatore"), "strada": ("transenn", "cartell", "coni", "torre faro"),
         "argine": ("sacchi", "pale", "motopompa", "torre faro"), "frana": ("pale", "motosega", "escavatore", "4x4"),
         "albero": ("motosega", "pale", "4x4"), "blackout": ("generatore", "torre faro"), "altro": ()}
VISTO = {}  # id squadra -> ultimo contatto della sua app; solo in memoria, per non scrivere su disco ogni 5 s


def now():
    return int(time.time())


def log(db, s, testo, chi, **extra):
    """Diario degli eventi: una riga per ogni cosa successa, con ora e autore.
    extra: post={"da","a"} se cambia la postazione, arrivo=id se la squadra la raggiunge: alimentano il registro di ogni postazione."""
    op = getattr(RICHIESTA, "operatore", None)
    db["diario"].append({"t": now(), "sid": s["id"] if s else None, "squadra": s["nome"] if s else "",
                         "testo": testo, "chi": chi, **({"operatore": op} if op else {}), **extra})
    del db["diario"][:-5000]


def luogo(db, pid):
    """Dove può stare una squadra: sede COC, postazione o segnalazione (anche risolta, per i nomi nel diario)."""
    if pid == "coc":
        return {"nome": "Sede COC", "lat": db["coc"]["sede_lat"], "lon": db["coc"]["sede_lon"]}
    p = next((x for x in db["postazioni"] if x["id"] == pid), None)
    if p:
        return p
    g = next((x for x in db["segnalazioni"] if x["id"] == pid), None)
    return {**g, "nome": f"{TIPI_SEGN[g['tipo']]} · {g['indirizzo'] or 'senza indirizzo'}"} if g else None


def nome_post(db, pid):
    if not pid:
        return "nessuna postazione"
    return (luogo(db, pid) or {"nome": "?"})["nome"]


def aggiorna(db, s, nuovi, chi):
    """Applica i nuovi dati e scrive nel diario cosa è cambiato."""
    righe = []
    if s.get("stato") == "fuori" == nuovi["stato"] and nuovi["postazione_id"] != s.get("postazione_id"):
        raise ValueError("la squadra è fuori servizio: non può essere assegnata a una postazione")
    if nuovi["stato"] == "fuori":  # fuori servizio = senza postazione e senza GPS
        nuovi.update(postazione_id=None, partenza_id=None)
        s["gps"] = None
    if s.get("stato") == "fuori" and nuovi["stato"] != "fuori" and nuovi["postazione_id"] == s.get("postazione_id"):
        nuovi["postazione_id"] = "coc"  # dopo il fuori servizio si riparte dalla sede COC
    if nuovi["postazione_id"] != s.get("postazione_id") and s.get("stato") != "trasferimento":
        # il punto A della linea in mappa: non cambia finché la squadra, in viaggio, non dice di essere arrivata
        nuovi["partenza_id"] = s.get("postazione_id")
    if nuovi["postazione_id"] and nuovi["postazione_id"] != s.get("postazione_id") and nuovi["stato"] == s.get("stato") in ("disponibile", "impegnata"):
        nuovi["stato"] = "trasferimento"  # assegnata a un'altra postazione: la squadra si mette in viaggio
    if nuovi["stato"] != s.get("stato"):
        righe.append(f"Stato: {STATI_NOMI.get(s.get('stato'), '?')} → {STATI_NOMI[nuovi['stato']]}")
        if nuovi["stato"] == "fuori":  # fuori servizio = fine servizio per tutti
            chiusi = [p for p in db["presenze"] if p["sid"] == s["id"] and not p["uscita"]]
            for p in chiusi:
                p["uscita"] = now()
            if chiusi:
                righe.append("fine servizio per tutti")
        elif s.get("stato") == "fuori":  # di nuovo attiva = inizio servizio per tutti
            for n in s["membri"]:
                if not any(p["sid"] == s["id"] and p["nome"] == n and not p["uscita"] for p in db["presenze"]):
                    db["presenze"].append({"id": uuid.uuid4().hex[:8], "sid": s["id"], "nome": n, "entrata": now(), "uscita": None})
            if s["membri"]:
                righe.append("inizio servizio per tutti")
    if nuovi["postazione_id"] != s.get("postazione_id"):
        righe.append(f"Postazione: {nome_post(db, s.get('postazione_id'))} → {nome_post(db, nuovi['postazione_id'])}")
    if nuovi["posizione"] != s.get("posizione", ""):
        righe.append(f"Posizione attuale: {nuovi['posizione'] or '—'}")
    altri = [n for k, n in CAMPI_NOMI.items() if nuovi[k] != s.get(k)]
    if altri:
        righe.append("Aggiornati: " + ", ".join(altri))
    extra = {}
    if nuovi["postazione_id"] != s.get("postazione_id"):
        extra["post"] = {"da": s.get("postazione_id"), "a": nuovi["postazione_id"]}
    elif s.get("stato") == "trasferimento" and nuovi["stato"] not in ("trasferimento", "fuori") and nuovi["postazione_id"]:
        extra["arrivo"] = nuovi["postazione_id"]  # in viaggio -> non più: la squadra ha raggiunto la destinazione
    s.update(nuovi)
    if righe:
        s["aggiornata"] = now()
        log(db, s, " · ".join(righe), chi, **extra)
    if extra.get("arrivo") and s.get("sostituisce"):  # la sostituta è arrivata: solo ora la squadra a fine turno rientra
        vecchia = next((x for x in db["squadre"] if x["id"] == s["sostituisce"]), None)
        s["sostituisce"] = None
        if vecchia and vecchia["stato"] != "fuori" and vecchia.get("postazione_id") == s["postazione_id"]:
            log(db, vecchia, f"Cambio turno: {s['nome']} è arrivata, la squadra rientra alla sede COC", chi)
            aggiorna(db, vecchia, squadra_fields({"postazione_id": "coc"}, db, vecchia), chi)


ARRIVO_M = 100  # entro quanti metri dalla postazione il GPS la considera raggiunta


def metri(la1, lo1, la2, lo2):
    dx, dy = math.radians(lo2 - lo1) * math.cos(math.radians(la1)), math.radians(la2 - la1)
    return math.hypot(dx, dy) * 6371000


def arrivata(db, s, g):
    """Squadra in trasferimento il cui GPS è vicino alla destinazione assegnata (postazione o segnalazione)."""
    p = luogo(db, s.get("postazione_id"))
    if not p or s.get("stato") != "trasferimento":
        return False
    return metri(p["lat"], p["lon"], g["lat"], g["lon"]) <= ARRIVO_M


def suggerisci(db, g):
    """Le 3 squadre più adatte a una segnalazione: attrezzi giusti, disponibilità, vicinanza. È solo un consiglio."""
    chiavi, out = SERVE[g["tipo"]], []
    for s in db["squadre"]:
        if s.get("archiviata") or s["stato"] == "fuori" or s["postazione_id"] == g["id"]:
            continue
        trovati = [x for x in s["attrezzi"] + s["mezzi"] if any(k in x.lower() for k in chiavi)]
        gps = s.get("gps")
        pos = gps if gps and now() - gps["t"] < 600 else luogo(db, s["postazione_id"])
        km = metri(pos["lat"], pos["lon"], g["lat"], g["lon"]) / 1000 if pos else None
        punti = 10 * len(trovati) + {"disponibile": 5, "trasferimento": -3, "impegnata": -8}[s["stato"]] - (km or 0)
        motivo = [("ha " + ", ".join(x.lower() for x in trovati)) if trovati else ("senza attrezzi specifici" if chiavi else ""),
                  f"a {km:.1f} km".replace(".", ",") if km is not None else "", STATI_NOMI[s["stato"]].lower()]
        out.append({"sid": s["id"], "nome": s["nome"], "punti": round(punti, 1), "motivo": " · ".join(x for x in motivo if x)})
    return sorted(out, key=lambda x: -x["punti"])[:3]


def segn_fields(b, old=None):
    b = {**(old or {}), **b}
    if b.get("tipo") not in TIPI_SEGN:
        raise ValueError("tipo di segnalazione non valido")
    if b.get("gravita") not in GRAVITA:
        raise ValueError("gravità non valida")
    c = b.get("contatto") or {}
    return {"tipo": b["tipo"], "gravita": b["gravita"], "testo": txt(b.get("testo"), 400), "indirizzo": txt(b.get("indirizzo"), 120),
            "lat": num(b["lat"]), "lon": num(b["lon"]), "contatto": {"nome": txt(c.get("nome"), 80), "telefono": txt(c.get("telefono"), 30)}}


def chiudi_segn(db, g, chi):
    """Le squadre che erano lì tornano alla sede COC, con gli stessi automatismi di ogni cambio di postazione."""
    for s in db["squadre"]:
        if s["postazione_id"] == g["id"]:
            aggiorna(db, s, squadra_fields({"postazione_id": "coc"}, db, s), chi)


def durata(sec):
    h, m = divmod(int(sec) // 60, 60)
    return f"{h}h {m:02d}m"


def presenze(db, s, nome, azione, chi):
    """Entrata/uscita di una persona della squadra (nome "*" = tutta la squadra)."""
    if azione not in ("entra", "esce"):
        raise ValueError("azione non valida")
    pid0 = s.get("postazione_id")
    nomi = s["membri"] if nome == "*" else [nome]
    if not nomi or any(n not in s["membri"] for n in nomi):
        raise ValueError("persona non presente nella squadra")
    fatti = []
    for n in nomi:
        aperta = next((p for p in db["presenze"] if p["sid"] == s["id"] and p["nome"] == n and not p["uscita"]), None)
        if azione == "entra" and not aperta:
            db["presenze"].append({"id": uuid.uuid4().hex[:8], "sid": s["id"], "nome": n, "entrata": now(), "uscita": None})
            fatti.append(f"{n}: inizio servizio")
        elif azione == "esce" and aperta:
            aperta["uscita"] = now()
            fatti.append(f"{n}: fine servizio ({durata(aperta['uscita'] - aperta['entrata'])})")
    if not fatti:
        raise ValueError("già in servizio" if azione == "entra" else "non è in servizio")
    if azione == "esce" and s.get("stato") != "fuori" and not any(p["sid"] == s["id"] and not p["uscita"] for p in db["presenze"]):
        s.update(stato="fuori", postazione_id=None, partenza_id=None, gps=None)  # l'ultimo è uscito: la squadra è fuori servizio, senza postazione
        fatti.append("tutti a fine servizio: squadra fuori servizio")
    if azione == "entra" and s.get("stato") == "fuori":
        s["stato"] = "disponibile"  # basta una persona in servizio: la squadra è di nuovo disponibile, alla sede COC
        if s.get("postazione_id") != "coc":
            s["partenza_id"], s["postazione_id"] = s.get("postazione_id"), "coc"
        fatti.append("squadra di nuovo disponibile alla sede COC")
    s["aggiornata"] = now()
    log(db, s, " · ".join(fatti), chi, **({"post": {"da": pid0, "a": s.get("postazione_id")}} if s.get("postazione_id") != pid0 else {}))


def squadra_fields(body, db, old=None):
    inviati = body
    body = {**(old or {}), **body}  # aggiornamento parziale: i campi non inviati restano
    stato = body.get("stato") or "disponibile"
    if stato not in STATI:
        raise ValueError("stato non valido")
    pid = body.get("postazione_id") or None
    if pid and pid != "coc" and not any(p["id"] == pid for p in db["postazioni"]) \
            and not any(g["id"] == pid and g["stato"] == "aperta" for g in db["segnalazioni"]):  # "coc" = sede COC; anche una segnalazione aperta è una destinazione
        raise ValueError("postazione inesistente")
    ti, tf = (int(body[k]) if body.get(k) not in (None, "") else None for k in ("turno_inizio", "turno_fine"))
    if ti and tf and tf <= ti:
        raise ValueError("la fine del turno deve essere dopo l'inizio")
    impiego = [txt(body.get(k), 10) for k in ("impiego_dal", "impiego_al")]  # giorni letti dal modulo regionale (senza ore): gli orari li imposta il COC
    if any(x and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) for x in impiego):
        raise ValueError("data di impiego non valida")
    sost = body.get("sostituisce") or None  # darà il cambio a questa squadra quando arriva; se cambia destinazione il cambio decade
    if stato == "fuori" or ("sostituisce" not in inviati and old and pid != old.get("postazione_id")):
        sost = None
    if sost and not any(x["id"] == sost for x in db["squadre"]):
        raise ValueError("squadra da sostituire inesistente")
    capo = txt(body.get("capo"), 80)
    codice_id, tipologia, provenienza = txt(body.get("codice_id"), 40), txt(body.get("tipologia"), 60), txt(body.get("provenienza"), 80)
    membri = clean_list(body.get("membri"))
    if capo and capo not in membri:  # il caposquadra fa sempre parte della squadra
        membri.insert(0, capo)
    return {
        "nome": txt(body.get("nome"), 80) or " ".join(x for x in (tipologia, provenienza, codice_id) if x),
        "codice_id": codice_id,
        "tipologia": tipologia,
        "stato": stato,
        "provenienza": provenienza,
        "capo": capo,
        "telefono": txt(body.get("telefono"), 30),
        "postazione_id": pid,
        "posizione": txt(body.get("posizione"), 120),  # dove si trova adesso la squadra, in parole (utile al COC)
        "membri": membri,
        "mezzi": clean_list(body.get("mezzi")),
        "attrezzi": clean_list(body.get("attrezzi")),
        "turno_inizio": ti, "turno_fine": tf, "sostituisce": sost, "impiego_dal": impiego[0], "impiego_al": impiego[1],
    }


class Handler(SimpleHTTPRequestHandler):
    timeout = 30  # connessioni ferme (rete persa a metà richiesta) chiuse dopo 30 s

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT / "static"), **kw)

    def log_message(self, *a):
        pass

    def end_headers(self):
        if self.headers.get("Origin") == PAGES_ORIGIN and self.path.startswith("/api/"):  # pagina su GitHub Pages, come admin.html
            self.send_header("Access-Control-Allow-Origin", PAGES_ORIGIN)
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
            self.send_header("Vary", "Origin")
        self.send_header("X-Frame-Options", "SAMEORIGIN")  # niente pagina dentro siti altrui (clickjacking)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        super().end_headers()

    # --- helpers ---
    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        return self._body  # letto in api() prima di prendere LOCK

    def ip(self):
        ip = self.client_address[0]
        if ip in ("127.0.0.1", "::1"):  # dietro tailscale serve/funnel tutti arrivano da qui: l'indirizzo vero lo aggiunge il proxy in coda
            ip = (self.headers.get("X-Forwarded-For") or ip).split(",")[-1].strip()
        return ip

    def session(self, db):
        tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
        s = db["sessioni"].get(tok)
        if not s:
            return account(tok)
        # sessioni vecchie (senza ora d'accesso) o scadute: va rifatto l'accesso
        if s and now() - s.get("creata", 0) > DURATA_SESSIONE[s["ruolo"]]:
            return None
        return s

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/pi/"):
            return self.proxy("GET")
        if self.path.startswith("/api/"):
            return self.api("GET")
        super().do_GET()

    def do_POST(self):
        self.proxy("POST") if self.path.startswith("/pi/") else self.api("POST")

    def do_PUT(self):
        self.proxy("PUT") if self.path.startswith("/pi/") else self.api("PUT")

    def do_DELETE(self):
        self.proxy("DELETE") if self.path.startswith("/pi/") else self.api("DELETE")

    def proxy(self, method):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 1_000_000:
            return self.send_json(413, {"errore": "richiesta troppo grande"})
        heads = {k: v for k in ("Content-Type", "Authorization", "Accept") if (v := self.headers.get(k))}
        req = urllib.request.Request(PI_API + self.path[3:], data=self.rfile.read(n) if n else None, method=method, headers=heads)
        try:
            r = urllib.request.urlopen(req, timeout=25, context=SSL_CTX)
        except urllib.error.HTTPError as e:
            r = e
        except OSError as e:
            return self.send_json(502, {"errore": f"backend CastelSafe non raggiungibile: {e}"})
        with r:
            body = r.read()
            self.send_response(r.status)
            self.send_header("Content-Type", r.headers.get("Content-Type") or "application/octet-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    # --- API ---
    def api(self, method):
        parts = self.path.split("?")[0].strip("/").split("/")[1:]  # dopo "api"
        try:
            # il corpo si legge fuori da LOCK: un telefono con la rete lenta non deve bloccare tutti gli altri
            n = int(self.headers.get("Content-Length") or 0)
            if not 0 <= n <= 200_000:
                raise ValueError("richiesta troppo grande")
            self._body = json.loads(self.rfile.read(n) or b"{}")
            RICHIESTA.operatore = None  # il thread può servire più richieste
            with LOCK:
                db = load()
                code, out, dirty = self.route(method, parts, db)
                if dirty:
                    save(db)
            self.send_json(code, out)
        except (ValueError, KeyError, TypeError, IndexError, StopIteration) as e:
            self.send_json(400, {"errore": str(e) or "dati non validi"})
        except sqlite3.Error:  # non 401: l'app butterebbe via una sessione ancora buona
            self.send_json(503, {"errore": "Account non verificabili in questo momento: riprova"})

    def route(self, m, parts, db):
        if parts == ["login"] and m == "POST":
            ip, t0 = self.ip(), now()
            ERRORI[ip] = [x for x in ERRORI.get(ip, []) if t0 - x < FINESTRA]
            if len(ERRORI[ip]) >= MAX_ERRORI:
                attesa = (FINESTRA - (t0 - ERRORI[ip][0])) // 60 + 1
                return 429, {"errore": f"Troppi tentativi sbagliati: riprova tra {attesa} minuti"}, False
            b = self.body()
            if b.get("password") is not None:
                if not secrets.compare_digest(str(b["password"]).encode(), COC_PASSWORD.encode()):
                    ERRORI[ip].append(t0)
                    return 401, {"errore": "Password errata"}, False
                sess = {"ruolo": "coc"}
            else:
                code = txt(b.get("codice")).upper().replace(" ", "").replace("-", "")
                sq = next((s for s in db["squadre"] if s["codice"] == code), None)
                if not sq:
                    ERRORI[ip].append(t0)
                    return 401, {"errore": "Codice squadra non valido"}, False
                if sq.get("archiviata"):
                    return 403, {"errore": "Squadra archiviata: chiedi alla sala operativa"}, False
                if not db["evento"]["aperto"]:
                    return 403, {"errore": "Nessuna emergenza in corso"}, False
                sess = {"ruolo": "squadra", "squadra_id": sq["id"]}
            ERRORI.pop(ip, None)
            tok = secrets.token_urlsafe(24)
            # via le sessioni scadute, poi la nuova con l'ora d'accesso
            db["sessioni"] = {k: v for k, v in db["sessioni"].items() if t0 - v.get("creata", 0) <= DURATA_SESSIONE[v["ruolo"]]}
            db["sessioni"][tok] = {**sess, "creata": t0}
            return 200, {"token": tok, **sess}, True

        sess = self.session(db)
        if not sess:
            return 401, {"errore": "Accesso richiesto"}, False
        if not sess["ruolo"]:
            return 403, {"errore": "Il tuo account non ha la funzione COC: chiedi all'amministratore"}, False
        RICHIESTA.operatore = sess.get("operatore")
        coc = sess["ruolo"] == "coc"

        mia = None if coc else next(s for s in db["squadre"] if s["id"] == sess["squadra_id"])
        chi = "coc" if coc else "squadra"

        if parts == ["stato"] and m == "GET":
            if mia:
                VISTO[mia["id"]] = now()
            attive = [s for s in db["squadre"] if not s.get("archiviata")]
            squadre = attive if coc else [mia]
            # le altre squadre: solo nome e postazione, senza codici né telefoni
            altre = [] if coc else [
                {"nome": s["nome"], "provenienza": s["provenienza"], "postazione_id": s["postazione_id"],
                 "stato": s["stato"], "mezzi": s["mezzi"],
                 "n_membri": len(s["membri"])}
                for s in attive if s["id"] != sess["squadra_id"]]
            if coc:
                extra = {"archiviate": [s for s in db["squadre"] if s.get("archiviata")], "diario": db["diario"][-500:], "messaggi": db["messaggi"][-200:], "richieste": db["richieste"][-300:],
                         "presenze": db["presenze"], "visto": VISTO, "ora": now()}
            else:  # la squadra vede solo le sue cose
                sid = mia["id"]
                extra = {"messaggi": [{**{k: v for k, v in x.items() if k != "letti"}, "letto": x["letti"].get(sid)}
                                      for x in db["messaggi"] if x["a"] in (None, sid)][-50:],
                         "richieste": [r for r in db["richieste"] if r["sid"] == sid][-50:],
                         "presenze": [p for p in db["presenze"] if p["sid"] == sid], "ora": now()}
            if coc:
                segn = [{**g, "suggerimenti": suggerisci(db, g) if g["stato"] == "aperta" else []} for g in db["segnalazioni"][-300:]]
            else:  # la squadra vede le segnalazioni aperte; nome e telefono del cittadino solo se la sua destinazione è quella
                segn = [g if mia["postazione_id"] == g["id"] else {**g, "contatto": {"nome": "", "telefono": ""}}
                        for g in db["segnalazioni"] if g["stato"] == "aperta"]
            return 200, {"ruolo": sess["ruolo"], "icone": ICONE, "coc": db["coc"] if coc else {k: v for k, v in db["coc"].items() if k != "fdo_contatti"}, "postazioni": db["postazioni"],
                         "squadre": squadre, "altre": altre, "segnalazioni": segn, "evento": db["evento"], **extra}, False

        if parts == ["logout"] and m == "POST":
            tok = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
            db["sessioni"].pop(tok, None)
            return 200, {}, True

        # la squadra modifica solo se stessa
        if parts == ["mia-squadra"] and m == "PUT" and not coc:
            b = {k: v for k, v in self.body().items() if k not in ("turno_inizio", "turno_fine", "sostituisce", "impiego_dal", "impiego_al")}  # turno e cambi li decide il COC
            nuovi = squadra_fields(b, db, mia)
            if nuovi["postazione_id"] != mia["postazione_id"]:  # la postazione la decide il COC: la squadra può solo chiederla
                if mia["stato"] == "fuori":
                    raise ValueError("sei fuori servizio: non puoi chiedere una postazione")
                motivo = txt(b.get("motivo"), 300)
                if not motivo:
                    raise ValueError("scrivi il motivo del cambio di postazione")
                if any(r["sid"] == mia["id"] and r["tipo"] == "postazione" and not r["gestita"] for r in db["richieste"]):
                    raise ValueError("c'è già una richiesta di cambio postazione in attesa del COC")
                r = {"id": uuid.uuid4().hex[:8], "t": now(), "sid": mia["id"], "squadra": mia["nome"], "tipo": "postazione",
                     "testo": motivo, "dest": nuovi["postazione_id"], "gestita": None, "esito": None}
                db["richieste"].append(r)
                log(db, mia, f"Chiede di cambiare postazione: {nome_post(db, mia['postazione_id'])} → {nome_post(db, r['dest'])} — {motivo}", chi)
                nuovi["postazione_id"] = mia["postazione_id"]
            aggiorna(db, mia, nuovi, chi)
            return 200, mia, True

        if parts[:1] == ["messaggi"] and parts[2:] == ["letto"] and m == "POST" and not coc:
            msg = next(x for x in db["messaggi"] if x["id"] == parts[1] and x["a"] in (None, mia["id"]))
            if mia["id"] not in msg["letti"]:
                msg["letti"][mia["id"]] = now()
                mia["aggiornata"] = now()
                log(db, mia, f"Messaggio ricevuto: «{msg['testo'][:80]}»", chi)
            return 200, {}, True

        if parts == ["richieste"] and m == "POST" and not coc:
            b = self.body()
            if b.get("tipo") not in RICHIESTE or b["tipo"] == "postazione":  # quest'ultima nasce solo da /mia-squadra
                raise ValueError("tipo di richiesta non valido")
            r = {"id": uuid.uuid4().hex[:8], "t": now(), "sid": mia["id"], "squadra": mia["nome"], "tipo": b["tipo"],
                 "testo": txt(b.get("testo"), 300), "gestita": None}
            db["richieste"].append(r)
            mia["aggiornata"] = now()
            log(db, mia, f"Richiesta: {RICHIESTE[r['tipo']]}" + (f" — {r['testo']}" if r["testo"] else ""), chi)
            return 200, r, True

        if parts == ["posizione"] and not coc:
            if m == "DELETE":
                mia["gps"] = None
                return 200, {}, True
            if m == "POST":
                b = self.body()
                mia["gps"] = {"lat": num(b["lat"]), "lon": num(b["lon"]), "acc": round(abs(num(b.get("acc") or 0))), "t": now()}
                if arrivata(db, mia, mia["gps"]):
                    aggiorna(db, mia, squadra_fields({"stato": "impegnata"}, db, mia), "gps")
                return 200, mia["gps"], True

        if parts == ["presenze"] and m == "POST":
            b = self.body()
            s = mia or next(x for x in db["squadre"] if x["id"] == b.get("sid"))
            presenze(db, s, txt(b.get("nome"), 120), b.get("azione"), chi)
            return 200, {}, True

        if not coc:
            return 403, {"errore": "Solo il COC"}, False

        if parts == ["coc"] and m == "PUT":
            db["coc"] = coc_fields({**db["coc"], **self.body()})  # parziale: i campi non inviati restano
            return 200, db["coc"], True

        if parts == ["diario"] and m == "GET":  # diario completo, per il report di fine evento
            return 200, db["diario"], False

        arch = ROOT / "data" / "archivio"
        if parts == ["evento", "apri"] and m == "POST":
            nome = txt(self.body().get("nome"), 80)
            if db["evento"]["aperto"]:
                raise ValueError("c'è già un'emergenza aperta")
            if not nome:
                raise ValueError("scrivi il nome dell'emergenza")
            db["evento"] = {"aperto": True, "nome": nome, "inizio": now()}
            db["diario"] = []  # il diario riparte da zero: quello vecchio è nell'archivio
            log(db, None, f"Emergenza aperta: {nome}", "coc")
            return 200, db["evento"], True

        if parts == ["eventi"] and m == "GET":  # emergenze passate, dalla più recente
            out = []
            for f in sorted(arch.glob("evento-*.json"), reverse=True):
                try:
                    d = json.loads(f.read_text(encoding="utf-8"))
                except ValueError:
                    continue
                ev = d.get("evento") or {}
                out.append({"file": f.name, "nome": ev.get("nome") or "", "inizio": ev.get("inizio"),
                            "fine": ev.get("fine") or int(f.stat().st_mtime), "n": len(d.get("diario", []))})
            return 200, out, False

        if parts[:1] == ["eventi"] and len(parts) == 2 and m == "GET":  # log di un'emergenza passata (non esce altro dall'archivio)
            if not re.fullmatch(r"evento-\d{8}-\d{6}\.json", parts[1]) or not (arch / parts[1]).exists():
                raise ValueError("emergenza non trovata")
            d = json.loads((arch / parts[1]).read_text(encoding="utf-8"))
            return 200, {"evento": d.get("evento") or {}, "diario": d.get("diario", [])}, False

        if parts == ["evento", "concludi"] and m == "POST":
            if self.body().get("conferma") != "CONCLUDI":
                raise ValueError("conferma mancante")
            if not db["evento"]["aperto"]:
                raise ValueError("nessuna emergenza aperta")
            # prima una copia completa in data/archivio, poi si azzerano diario e registri
            arch.mkdir(parents=True, exist_ok=True)
            nome = time.strftime("evento-%Y%m%d-%H%M%S.json")
            (arch / nome).write_text(json.dumps({**{k: db[k] for k in ("diario", "messaggi", "richieste", "presenze", "squadre", "postazioni", "coc", "segnalazioni")},
                                                 "evento": {**db["evento"], "fine": now()}}, ensure_ascii=False, indent=1), encoding="utf-8")
            db["evento"] = {"aperto": False, "nome": "", "inizio": None}
            for k in ("diario", "messaggi", "richieste", "presenze", "segnalazioni"):
                db[k] = []
            # fine evento: tutte le squadre in archivio (fuori servizio, senza postazione) e postazioni eliminate; il COC e' fisso
            db["postazioni"] = []
            for s in db["squadre"]:
                if not s.get("archiviata"):
                    s["archiviata"] = now()
                s.update(stato="fuori", postazione_id=None, partenza_id=None, gps=None)
            db["sessioni"] = {k: v for k, v in db["sessioni"].items() if not v.get("squadra_id")}  # le squadre non entrano piu'
            log(db, None, "Evento concluso: squadre archiviate, postazioni eliminate, diario e registri azzerati (copia in data/archivio/" + nome + ")", "coc")
            return 200, {"archivio": nome}, True

        if parts == ["messaggi"] and m == "POST":
            b = self.body()
            testo, a = txt(b.get("testo"), 500), b.get("a") or None
            if not testo:
                raise ValueError("scrivi il messaggio")
            dest = next(x for x in db["squadre"] if x["id"] == a) if a else None
            msg = {"id": uuid.uuid4().hex[:8], "t": now(), "a": a, "testo": testo, "letti": {}}
            db["messaggi"].append(msg)
            del db["messaggi"][:-1000]
            log(db, dest, f"Messaggio del COC {'' if dest else 'a tutte le squadre '}«{testo[:80]}»", chi)
            return 200, msg, True

        if parts[:1] == ["richieste"] and len(parts) == 2 and m == "PUT":
            r = next(x for x in db["richieste"] if x["id"] == parts[1])
            sq = next((x for x in db["squadre"] if x["id"] == r["sid"]), None)
            if not r["gestita"]:
                if r["tipo"] == "postazione":
                    esito = self.body().get("esito")
                    if esito not in ("confermata", "rifiutata"):
                        raise ValueError("conferma o rifiuta la richiesta")
                    if esito == "confermata" and sq:
                        aggiorna(db, sq, squadra_fields({"postazione_id": r["dest"]}, db, sq), chi)
                    r["esito"] = esito
                    log(db, sq, f"Cambio postazione {esito} dal COC: {nome_post(db, r['dest'])}", chi)
                elif r["tipo"] == "rientro" and self.body().get("dest"):  # la squadra ha concluso: il COC decide dove mandarla
                    dest = self.body()["dest"]
                    if sq:
                        aggiorna(db, sq, squadra_fields({"postazione_id": dest}, db, sq), chi)
                    r["dest"], r["esito"] = dest, "inviata"
                    log(db, sq, f"Intervento concluso: il COC la manda a {nome_post(db, dest)}", chi)
                else:
                    log(db, sq, f"Richiesta gestita dal COC: {RICHIESTE[r['tipo']]}", chi)
                r["gestita"] = now()
            return 200, r, True

        if parts[:1] == ["segnalazioni"]:
            if m == "POST" and len(parts) == 1:
                g = {"id": uuid.uuid4().hex[:8], "t": now(), **segn_fields(self.body()), "stato": "aperta", "t_chiusa": None,
                     "origine": txt(self.body().get("origine"), 40)}  # id della segnalazione del cittadino da cui nasce, se c'è
                db["segnalazioni"].append(g)
                del db["segnalazioni"][:-2000]
                log(db, None, f"Nuova segnalazione {g['gravita']}: {TIPI_SEGN[g['tipo']]} · {g['indirizzo'] or 'senza indirizzo'}", chi)
                return 200, g, True
            g = next(x for x in db["segnalazioni"] if x["id"] == parts[1])
            if m == "PUT":
                if g["stato"] == "risolta":
                    raise ValueError("segnalazione già risolta")
                b = self.body()
                nuovi = segn_fields(b, g)
                if nuovi["gravita"] != g["gravita"]:
                    log(db, None, f"Gravità {g['gravita']} → {nuovi['gravita']}: {TIPI_SEGN[g['tipo']]} · {g['indirizzo'] or 'senza indirizzo'}", chi)
                g.update(nuovi)
                if b.get("stato") == "risolta":
                    if b.get("affidata") and b["affidata"] not in FDO:
                        raise ValueError("forza dell'ordine non valida")
                    g.update(stato="risolta", t_chiusa=now(), affidata=b.get("affidata") or "")  # affidata = passata alle forze dell'ordine: per il COC è chiusa
                    log(db, None, f"Segnalazione {'passata a ' + g['affidata'] if g['affidata'] else 'risolta'}: {TIPI_SEGN[g['tipo']]} · {g['indirizzo'] or 'senza indirizzo'}", chi)
                    chiudi_segn(db, g, chi)
                    if not g["affidata"]:  # passata alle forze dell'ordine: sulla strada il problema c'è ancora
                        risolvi_origine(g.get("origine"))
                return 200, g, True
            if m == "DELETE":  # solo per un errore di inserimento
                chiudi_segn(db, g, chi)
                db["segnalazioni"].remove(g)
                return 200, {}, True

        if parts[:1] == ["postazioni"]:
            if m == "POST" and len(parts) == 1:
                p = {"id": uuid.uuid4().hex[:8], **base_fields(self.body())}
                db["postazioni"].append(p)
                return 200, p, True
            p = next(x for x in db["postazioni"] if x["id"] == parts[1])
            if m == "PUT":
                p.update(base_fields(self.body(), p))
                return 200, p, True
            if m == "DELETE":
                db["postazioni"].remove(p)
                for s in db["squadre"]:
                    if s["postazione_id"] == p["id"]:
                        s["postazione_id"] = None
                return 200, {}, True

        if parts[:1] == ["squadre"]:
            if m == "POST" and len(parts) == 1:
                # una squadra nuova parte sempre dalla sede COC, salvo diversa indicazione
                s = {"id": uuid.uuid4().hex[:8], "codice": new_code(db), **squadra_fields({"postazione_id": "coc", **self.body()}, db)}
                s["nome"] = s["nome"] or "Nuova squadra"
                s.update(aggiornata=now(), gps=None)
                if s["stato"] == "fuori":
                    s["postazione_id"] = None
                db["squadre"].append(s)
                log(db, s, f"Squadra creata · {STATI_NOMI[s['stato']]} · {nome_post(db, s['postazione_id'])}", chi,
                    **({"post": {"da": None, "a": s["postazione_id"]}} if s["postazione_id"] else {}))
                if s["stato"] != "fuori" and s["membri"]:  # squadra attiva: tutti in servizio dall'inizio
                    presenze(db, s, "*", "entra", chi)
                return 200, s, True
            s = next(x for x in db["squadre"] if x["id"] == parts[1])
            if m == "PUT":
                aggiorna(db, s, squadra_fields(self.body(), db, s), chi)
                return 200, s, True
            # una squadra non si elimina: si archivia (anche le app vecchie che chiedono DELETE) e si può ripristinare
            if m == "DELETE" or (m == "POST" and parts[2:] == ["archivia"]):
                if not s.get("archiviata"):
                    for p in db["presenze"]:  # chi era ancora in servizio esce adesso
                        if p["sid"] == s["id"] and not p["uscita"]:
                            p["uscita"] = now()
                    pid0 = s.get("postazione_id")
                    s.update(archiviata=now(), postazione_id=None, gps=None)
                    log(db, s, "Squadra archiviata", chi, **({"post": {"da": pid0, "a": None}} if pid0 else {}))
                    db["sessioni"] = {k: v for k, v in db["sessioni"].items() if v.get("squadra_id") != s["id"]}
                return 200, s, True
            if m == "POST" and parts[2:] == ["ripristina"]:
                if s.get("archiviata"):
                    s.update(archiviata=None, aggiornata=now())
                    log(db, s, "Squadra ripristinata dall'archivio", chi)
                return 200, s, True
            if m == "POST" and parts[2:] == ["nuovo-codice"]:
                s["codice"] = new_code(db)
                log(db, s, "Nuovo codice d'accesso: la squadra deve rientrare", chi)
                db["sessioni"] = {k: v for k, v in db["sessioni"].items() if v.get("squadra_id") != s["id"]}
                return 200, s, True

        return 404, {"errore": "Non trovato"}, False


def ip_locale():
    try:  # nessun pacchetto parte: serve solo a sapere quale scheda di rete esce verso la LAN
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as so:
            so.connect(("10.255.255.255", 1))
            return so.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def certificato():
    """Certificato autofirmato, creato una volta: il telefono mostra un avviso la prima volta, poi lo ricorda."""
    if CERT.exists() and KEY.exists():
        return True
    try:
        import datetime, ipaddress
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.x509.oid import NameOID
    except ImportError:
        return False
    chiave = ec.generate_private_key(ec.SECP256R1())
    nome = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Gestione emergenze")])
    ips = {ipaddress.ip_address("127.0.0.1"), ipaddress.ip_address(ip_locale())}
    ora = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(nome).issuer_name(nome).public_key(chiave.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(ora - datetime.timedelta(days=1))
            .not_valid_after(ora + datetime.timedelta(days=825))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName("localhost"), *map(x509.IPAddress, ips)]), critical=False)
            .sign(chiave, hashes.SHA256()))
    KEY.parent.mkdir(exist_ok=True)
    KEY.write_bytes(chiave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    CERT.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    return True


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0" if SICURA else "127.0.0.1", PORT), Handler)
    try:
        if not HTTPS_PORT:
            raise RuntimeError("disattivata (HTTPS_PORT=0): ci pensa il proxy, es. tailscale serve")
        if not certificato():
            raise RuntimeError("manca il pacchetto Python 'cryptography' (pip install cryptography)")
        srv_s = ThreadingHTTPServer(("0.0.0.0" if SICURA else "127.0.0.1", HTTPS_PORT), Handler)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(CERT, KEY)
        srv_s.socket = ctx.wrap_socket(srv_s.socket, server_side=True, do_handshake_on_connect=False)  # handshake nel thread della richiesta
        threading.Thread(target=srv_s.serve_forever, daemon=True).start()
        print(f"Versione sicura (fotocamera QR, GPS) su https://{ip_locale()}:{HTTPS_PORT}")
    except Exception as e:  # senza HTTPS il resto funziona: solo QR dal vivo e GPS restano bloccati dal browser
        print(f"HTTPS non attivo: {e}")
    print(f"Gestione emergenze su http://localhost:{PORT}  ·  CastelSafe web su http://localhost:{PORT}/CastelSafe/")
    print("Password COC: " + ("variabile COC_PASSWORD" if os.environ.get("COC_PASSWORD") else str(PWD_FILE)))
    if not SICURA:
        print("ATTENZIONE: password COC sotto gli 8 caratteri: accesso solo da questo PC, non dalla rete.")
    srv.serve_forever()
