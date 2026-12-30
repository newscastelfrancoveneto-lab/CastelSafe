"""Self-check: python test_server.py (avvia il server su una porta e un file dati temporanei)."""
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

PORT = 8199
tmp = Path(tempfile.mkdtemp())
src = Path(__file__).parent
(tmp / "static").mkdir()
(tmp / "server.py").write_text((src / "server.py").read_text(encoding="utf-8"), encoding="utf-8")
proc = subprocess.Popen([sys.executable, str(tmp / "server.py")], env={**os.environ, "PORT": str(PORT), "HTTPS_PORT": str(PORT + 1), "COC_PASSWORD": "pw", "UTENTI_DB": str(tmp / "utenti.sqlite3")})


def call(method, path, body=None, tok=None, ip=None):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api/{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok or ''}",
                                          **({"X-Forwarded-For": ip} if ip else {})})
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


try:
    time.sleep(1)
    assert call("POST", "login", {"password": "x"})[0] == 401
    coc = call("POST", "login", {"password": "pw"})[1]["token"]
    assert call("GET", "stato")[0] == 401
    p = call("POST", "postazioni", {"nome": "Piazza", "lat": 45.67, "lon": 11.92}, coc)[1]
    s1 = call("POST", "squadre", {"nome": "A", "postazione_id": p["id"], "membri": ["Mario", " ", "Anna"]}, coc)[1]
    assert s1["membri"] == ["Mario", "Anna"] and len(s1["codice"]) == 6
    s2 = call("POST", "squadre", {"nome": "B"}, coc)[1]
    assert call("POST", "squadre", {"postazione_id": "nope"}, coc)[0] == 400
    s3 = call("POST", "squadre", {"tipologia": "ANC", "provenienza": "Castelfranco", "codice_id": "12"}, coc)[1]
    assert s3["nome"] == "ANC Castelfranco 12" and s3["codice_id"] == "12" and s3["tipologia"] == "ANC"  # il nome si compone da solo
    assert call("PUT", "squadre/nope", {}, coc)[0] == 400

    sq = call("POST", "login", {"codice": s1["codice"].lower()}, None)[1]["token"]
    st = call("GET", "stato", tok=sq)[1]
    assert [s["id"] for s in st["squadre"]] == [s1["id"]]
    assert "codice" not in st["altre"][0] and "telefono" not in st["altre"][0]
    assert call("POST", "postazioni", {"lat": 1, "lon": 1}, sq)[0] == 403
    assert call("PUT", f"squadre/{s2['id']}", {"nome": "hack"}, sq)[0] == 403
    assert call("PUT", "mia-squadra", {"nome": "A", "mezzi": ["Pickup"]}, sq)[1]["mezzi"] == ["Pickup"]

    assert p["colore"] == "#1565c0" and p["icona"] == "casa"
    assert call("PUT", f"postazioni/{p['id']}", {"colore": "#C62828", "icona": "mezzi"}, coc)[1]["colore"] == "#c62828"
    assert call("PUT", f"postazioni/{p['id']}", {"colore": "red"}, coc)[0] == 400
    assert call("PUT", f"postazioni/{p['id']}", {"icona": "<script>"}, coc)[0] == 400
    assert s1["stato"] == "disponibile"
    assert call("PUT", f"squadre/{s1['id']}", {"stato": "impegnata"}, coc)[1]["stato"] == "impegnata"
    assert call("PUT", f"squadre/{s1['id']}", {"stato": "boh"}, coc)[0] == 400
    c = call("PUT", "coc", {"capo_nome": "Rossi", "contatti": [{"nome": "X", "telefono": "1"}, {"nome": "vuoto"}]}, coc)[1]
    assert c["capo_nome"] == "Rossi" and c["contatti"] == [{"nome": "X", "telefono": "1"}] and c["sede_lat"] == 45.670167
    c = call("PUT", "coc", {"sede_lat": 45.6, "sede_lon": 11.9}, coc)[1]
    assert c["capo_nome"] == "Rossi" and c["sede_lat"] == 45.6
    assert call("PUT", "coc", {"sede_lat": "x"}, coc)[0] == 400
    assert call("PUT", "coc", {"capo_nome": "hack"}, sq)[0] == 403
    # spostare una squadra non deve cancellarne i dati
    moved = call("PUT", f"squadre/{s1['id']}", {"postazione_id": None}, coc)[1]
    assert moved["postazione_id"] is None and moved["membri"] == ["Mario", "Anna"] and moved["mezzi"] == ["Pickup"]
    assert call("PUT", f"squadre/{s1['id']}", {"capo": "Luca"}, coc)[1]["membri"] == ["Luca", "Mario", "Anna"]  # capo sempre in squadra
    assert call("PUT", f"squadre/{s1['id']}", {"capo": "Mario"}, coc)[1]["membri"] == ["Luca", "Mario", "Anna"]  # niente doppioni
    assert call("PUT", f"squadre/{s2['id']}", {"postazione_id": "coc"}, coc)[1]["postazione_id"] == "coc"  # sede COC come postazione

    # la squadra non si sposta da sola: chiede (con motivo), il COC conferma o rifiuta
    mia_p = lambda: call("GET", "stato", tok=sq)[1]["squadre"][0]["postazione_id"]
    assert call("PUT", "mia-squadra", {"postazione_id": p["id"]}, sq)[0] == 400  # manca il motivo
    assert call("PUT", "mia-squadra", {"postazione_id": p["id"], "motivo": "zona allagata"}, sq)[0] == 200 and mia_p() is None
    rp = next(r for r in call("GET", "stato", tok=coc)[1]["richieste"] if r["tipo"] == "postazione")
    assert rp["testo"] == "zona allagata" and call("PUT", "mia-squadra", {"postazione_id": p["id"], "motivo": "x"}, sq)[0] == 400  # già in attesa
    assert call("POST", "richieste", {"tipo": "postazione"}, sq)[0] == 400
    assert call("PUT", f"richieste/{rp['id']}", {"esito": "confermata"}, sq)[0] == 403
    assert call("PUT", f"richieste/{rp['id']}", {}, coc)[0] == 400
    assert call("PUT", f"richieste/{rp['id']}", {"esito": "rifiutata"}, coc)[1]["esito"] == "rifiutata" and mia_p() is None
    call("PUT", "mia-squadra", {"postazione_id": p["id"], "motivo": "riprovo"}, sq)
    rp = [r for r in call("GET", "stato", tok=coc)[1]["richieste"] if r["tipo"] == "postazione"][-1]
    assert call("PUT", f"richieste/{rp['id']}", {"esito": "confermata"}, coc)[1]["esito"] == "confermata" and mia_p() == p["id"]

    # diario, messaggi, richieste, posizione, presenze
    st = call("GET", "stato", tok=coc)[1]
    assert any("In intervento" in d["testo"] for d in st["diario"]) and st["visto"][s1["id"]] > 0
    msg = call("POST", "messaggi", {"testo": "Rientrate", "a": None}, coc)[1]
    assert call("POST", "messaggi", {"testo": " "}, coc)[0] == 400
    assert call("POST", "messaggi", {"testo": "x"}, sq)[0] == 403
    assert call("GET", "stato", tok=sq)[1]["messaggi"][-1]["letto"] is None
    call("POST", f"messaggi/{msg['id']}/letto", {}, sq)
    sst = call("GET", "stato", tok=sq)[1]
    assert sst["messaggi"][-1]["letto"] and "letti" not in sst["messaggi"][-1] and "diario" not in sst
    assert call("POST", "richieste", {"tipo": "boh"}, sq)[0] == 400
    r = call("POST", "richieste", {"tipo": "rinforzi", "testo": "2 persone"}, sq)[1]
    assert call("PUT", f"richieste/{r['id']}", {}, sq)[0] == 403
    assert call("PUT", f"richieste/{r['id']}", {}, coc)[1]["gestita"]
    assert call("POST", "posizione", {"lat": 45.6, "lon": 11.9, "acc": 12}, sq)[1]["acc"] == 12
    assert call("POST", "posizione", {"lat": "x", "lon": 1}, sq)[0] == 400
    assert "gps" not in call("GET", "stato", tok=sq)[1]["altre"][0]
    sq_stato = lambda sid: next(s for s in call("GET", "stato", tok=coc)[1]["squadre"] if s["id"] == sid)["stato"]
    ap = lambda sid: [x for x in call("GET", "stato", tok=coc)[1]["presenze"] if x["sid"] == sid and not x["uscita"]]
    assert len(ap(s1["id"])) == 2  # squadra attiva: tutti in servizio dalla creazione
    assert call("POST", "presenze", {"nome": "Anna", "azione": "entra"}, sq)[0] == 400  # già in servizio
    assert call("POST", "presenze", {"nome": "Sconosciuto", "azione": "entra"}, sq)[0] == 400
    assert call("POST", "presenze", {"nome": "Anna", "azione": "esce"}, sq)[0] == 200 and sq_stato(s1["id"]) != "fuori"
    assert call("POST", "presenze", {"sid": s1["id"], "nome": "*", "azione": "esce"}, coc)[0] == 200
    assert not ap(s1["id"]) and sq_stato(s1["id"]) == "fuori"  # l'ultimo è uscito: fuori servizio
    pr = call("GET", "stato", tok=coc)[1]["presenze"]
    assert len(pr) == 2 and all(x["uscita"] for x in pr)
    # fuori servizio = fine servizio per tutti; una squadra creata fuori servizio non ha presenze
    sz = call("POST", "squadre", {"nome": "Z", "membri": ["X", "Y"], "stato": "trasferimento"}, coc)[1]
    assert len(ap(sz["id"])) == 2
    assert next(s for s in call("GET", "stato", tok=coc)[1]["squadre"] if s["id"] == sz["id"])["postazione_id"] == "coc"
    call("PUT", f"squadre/{sz['id']}", {"stato": "fuori"}, coc)
    assert not ap(sz["id"])
    assert next(s for s in call("GET", "stato", tok=coc)[1]["squadre"] if s["id"] == sz["id"])["postazione_id"] is None  # fuori servizio: senza postazione
    call("POST", "presenze", {"sid": sz["id"], "nome": "X", "azione": "entra"}, coc)  # una persona basta: torna disponibile
    assert sq_stato(sz["id"]) == "disponibile" and len(ap(sz["id"])) == 1
    sf = call("POST", "squadre", {"nome": "F", "membri": ["X"], "stato": "fuori"}, coc)[1]
    assert not ap(sf["id"]) and sf["postazione_id"] is None  # creata fuori servizio: senza postazione
    assert call("PUT", f"squadre/{sf['id']}", {"postazione_id": p["id"]}, coc)[0] == 400  # fuori servizio: niente postazione
    tf = call("POST", "login", {"codice": sf["codice"]}, None)[1]["token"]
    assert call("PUT", "mia-squadra", {"postazione_id": p["id"], "motivo": "x"}, tf)[0] == 400
    call("PUT", f"squadre/{sf['id']}", {"stato": "disponibile"}, coc)  # torna attiva: tutti in servizio
    assert len(ap(sf["id"])) == 1
    # ricevuta una postazione la squadra disponibile va in trasferimento; il GPS vicino alla postazione la mette in intervento
    p2 = call("POST", "postazioni", {"nome": "Seconda", "lat": 45.7, "lon": 11.9}, coc)[1]
    sg = call("POST", "squadre", {"nome": "G"}, coc)[1]
    call("PUT", f"squadre/{sg['id']}", {"postazione_id": p2["id"]}, coc)
    assert call("PUT", f"squadre/{sg['id']}", {"postazione_id": p["id"]}, coc)[1]["partenza_id"] == "coc"  # cambio di destinazione in viaggio: A resta la partenza
    call("PUT", f"squadre/{sg['id']}", {"stato": "disponibile", "postazione_id": "coc"}, coc)
    assert call("PUT", f"squadre/{sg['id']}", {"postazione_id": p["id"]}, coc)[1]["stato"] == "trasferimento"
    tg = call("POST", "login", {"codice": sg["codice"]}, None)[1]["token"]
    call("POST", "posizione", {"lat": p["lat"] + 0.01, "lon": p["lon"]}, tg)  # ~1 km
    assert sq_stato(sg["id"]) == "trasferimento"
    call("POST", "posizione", {"lat": p["lat"] + 0.0003, "lon": p["lon"]}, tg)  # ~33 m
    assert sq_stato(sg["id"]) == "impegnata"

    # archiviare (anche con il vecchio DELETE) toglie la squadra dalle attive senza perderla, e si può ripristinare
    sq2 = call("POST", "login", {"codice": s2["codice"]}, None)[1]["token"]
    a = call("DELETE", f"squadre/{s2['id']}", None, coc)
    assert a[0] == 200 and a[1]["archiviata"] and a[1]["postazione_id"] is None and a[1]["nome"] == "B"
    st = call("GET", "stato", tok=coc)[1]
    assert s2["id"] not in [s["id"] for s in st["squadre"]] and [s["id"] for s in st["archiviate"]] == [s2["id"]]
    assert st["diario"][-1]["testo"] == "Squadra archiviata"
    assert call("GET", "stato", tok=sq2)[0] == 401  # la sua sessione è chiusa
    assert call("POST", "login", {"codice": s2["codice"]}, None)[0] == 403  # e non può rientrare
    assert all(x["nome"] != "B" for x in call("GET", "stato", tok=sq)[1]["altre"])
    assert call("POST", f"squadre/{s2['id']}/archivia", None, sq)[0] == 403
    assert call("POST", f"squadre/{s2['id']}/archivia", None, coc)[1]["archiviata"] == a[1]["archiviata"]  # già archiviata
    rp = call("POST", f"squadre/{s2['id']}/ripristina", None, coc)[1]
    assert rp["archiviata"] is None and rp["codice"] == s2["codice"]
    st = call("GET", "stato", tok=coc)[1]
    assert s2["id"] in [s["id"] for s in st["squadre"]] and not st["archiviate"]
    assert call("POST", "login", {"codice": s2["codice"]}, None)[0] == 200

    call("POST", f"squadre/{s1['id']}/nuovo-codice", None, coc)
    assert call("GET", "stato", tok=sq)[0] == 401  # vecchia sessione revocata
    call("DELETE", f"postazioni/{p['id']}", None, coc)
    assert all(s["postazione_id"] != p["id"] for s in call("GET", "stato", tok=coc)[1]["squadre"])
    assert call("PUT", f"squadre/{s1['id']}", {"posizione": "Via Roma 12, argine"}, coc)[0] == 200  # (la sessione squadra qui è già revocata)
    assert call("GET", "stato", tok=coc)[1]["diario"][-1]["testo"] == "Posizione attuale: Via Roma 12, argine"
    assert call("POST", "evento/concludi", {}, coc)[0] == 400  # serve la conferma
    assert call("POST", "evento/concludi", {"conferma": "CONCLUDI"}, None)[0] == 401  # senza accesso
    r = call("POST", "evento/concludi", {"conferma": "CONCLUDI"}, coc)
    assert r[0] == 200 and (tmp / "data" / "archivio" / r[1]["archivio"]).exists()
    st = call("GET", "stato", tok=coc)[1]
    assert len(st["diario"]) == 1 and not st["messaggi"] and not st["richieste"] and not st["presenze"]
    # fine evento: squadre tutte in archivio (fuori servizio, senza postazione), postazioni eliminate, il COC resta
    assert not st["squadre"] and st["archiviate"] and not st["postazioni"] and st["coc"]
    assert all(s["stato"] == "fuori" and s["postazione_id"] is None and s["archiviata"] for s in st["archiviate"])
    # apertura/chiusura emergenza: chiusa dopo concludi, si riapre col nome; le passate si rileggono
    assert st["evento"]["aperto"] is False
    assert call("POST", "evento/concludi", {"conferma": "CONCLUDI"}, coc)[0] == 400  # già chiusa
    assert call("POST", "evento/apri", {"nome": ""}, coc)[0] == 400 and call("POST", "evento/apri", {"nome": "X"}, None)[0] == 401
    lista = call("GET", "eventi", tok=coc)[1]
    assert lista[0]["file"] == r[1]["archivio"] and lista[0]["n"] >= 1
    assert call("GET", "eventi/" + r[1]["archivio"], tok=coc)[1]["diario"]
    assert call("GET", "eventi/..%2Fdata.json", tok=coc)[0] == 400 and call("GET", "eventi", tok=None)[0] == 401
    assert call("POST", "evento/apri", {"nome": "Alluvione prova"}, coc)[0] == 200
    assert call("POST", "evento/apri", {"nome": "Altra"}, coc)[0] == 400  # una sola alla volta
    st = call("GET", "stato", tok=coc)[1]
    assert st["evento"]["aperto"] and st["evento"]["nome"] == "Alluvione prova" and len(st["diario"]) == 1
    # segnalazioni dei cittadini: solo il COC le gestisce, e una segnalazione aperta è una destinazione come una postazione
    sg = {"tipo": "allagamento", "gravita": "rosso", "testo": "Cantina allagata", "indirizzo": "Via Brenta 1", "lat": 45.68, "lon": 11.92,
          "contatto": {"nome": "Anna Finta", "telefono": "340 000 0000"}}
    assert call("POST", "segnalazioni", {**sg, "gravita": "viola"}, coc)[0] == 400
    assert call("POST", "segnalazioni", {**sg, "tipo": "boh"}, coc)[0] == 400
    assert call("POST", "segnalazioni", {**sg, "lat": 999}, coc)[0] == 400
    g = call("POST", "segnalazioni", sg, coc)[1]
    pompa = call("POST", "squadre", {"nome": "Pompieri", "attrezzi": ["Motopompa", "Generatore"], "mezzi": ["Pickup 4x4"], "stato": "disponibile"}, coc)[1]
    vuota = call("POST", "squadre", {"nome": "Vuota", "stato": "disponibile"}, coc)[1]
    fuori = call("POST", "squadre", {"nome": "Fuori", "attrezzi": ["Motopompa"], "stato": "fuori"}, coc)[1]
    sug = next(x for x in call("GET", "stato", tok=coc)[1]["segnalazioni"] if x["id"] == g["id"])["suggerimenti"]
    assert sug[0]["sid"] == pompa["id"] and "motopompa" in sug[0]["motivo"] and "km" in sug[0]["motivo"]  # attrezzi giusti in testa, con il motivo
    assert fuori["id"] not in [x["sid"] for x in sug]  # fuori servizio mai consigliata
    # assegnata: parte in trasferimento dalla sede COC, come per una postazione
    r = call("PUT", f"squadre/{pompa['id']}", {"postazione_id": g["id"]}, coc)[1]
    assert r["stato"] == "trasferimento" and r["partenza_id"] == "coc" and r["postazione_id"] == g["id"]
    assert call("PUT", f"squadre/{vuota['id']}", {"postazione_id": "inesistente"}, coc)[0] == 400
    # il telefono del cittadino lo vede solo la squadra assegnata
    tp = call("POST", "login", {"codice": pompa["codice"]})[1]["token"]
    tv = call("POST", "login", {"codice": vuota["codice"]})[1]["token"]
    assert call("POST", "segnalazioni", sg, tv)[0] == 403 and call("PUT", f"segnalazioni/{g['id']}", {"gravita": "verde"}, tv)[0] == 403
    assert call("GET", "stato", tok=tp)[1]["segnalazioni"][0]["contatto"]["telefono"] == "340 000 0000"
    assert call("GET", "stato", tok=tv)[1]["segnalazioni"][0]["contatto"]["telefono"] == ""
    # GPS vicino: arrivata, in intervento
    assert call("POST", "posizione", {"lat": 45.68, "lon": 11.92}, tp)[0] == 200
    assert next(x for x in call("GET", "stato", tok=coc)[1]["squadre"] if x["id"] == pompa["id"])["stato"] == "impegnata"
    # la squadra può chiedere di andarci (richiesta al COC, come il cambio postazione)
    assert call("PUT", "mia-squadra", {"postazione_id": g["id"], "motivo": "siamo vicini"}, tv)[0] == 200
    rq = next(x for x in call("GET", "stato", tok=coc)[1]["richieste"] if x["dest"] == g["id"])
    assert call("PUT", f"richieste/{rq['id']}", {"esito": "confermata"}, coc)[1]["esito"] == "confermata"
    assert next(x for x in call("GET", "stato", tok=coc)[1]["squadre"] if x["id"] == vuota["id"])["stato"] == "trasferimento"
    # risolta: chi era lì torna alla sede COC in trasferimento; da risolta non si modifica più
    # la squadra dice di aver concluso: il COC decide dove mandarla (qui: da una segnalazione a un'altra)
    g2 = call("POST", "segnalazioni", {**sg, "tipo": "frana", "indirizzo": "Via Frana 2"}, coc)[1]
    assert call("POST", "richieste", {"tipo": "rientro"}, tp)[0] == 200
    rq = next(x for x in call("GET", "stato", tok=coc)[1]["richieste"] if x["tipo"] == "rientro" and not x["gestita"])
    assert call("PUT", f"richieste/{rq['id']}", {"dest": "inesistente"}, coc)[0] == 400
    ok = call("PUT", f"richieste/{rq['id']}", {"dest": g2["id"]}, coc)[1]
    assert ok["esito"] == "inviata" and ok["dest"] == g2["id"] and ok["gestita"]
    qp = next(x for x in call("GET", "stato", tok=coc)[1]["squadre"] if x["id"] == pompa["id"])
    assert qp["postazione_id"] == g2["id"] and qp["stato"] == "trasferimento"
    assert any("Intervento concluso" in d["testo"] for d in call("GET", "diario", tok=coc)[1])
    assert call("PUT", f"squadre/{pompa['id']}", {"postazione_id": g["id"]}, coc)[0] == 200  # torna dov'era, per il resto della prova
    call("DELETE", f"segnalazioni/{g2['id']}", None, coc)
    assert call("PUT", f"segnalazioni/{g['id']}", {"gravita": "giallo"}, coc)[1]["gravita"] == "giallo"
    assert call("PUT", f"segnalazioni/{g['id']}", {"stato": "risolta"}, coc)[1]["stato"] == "risolta"
    for q in call("GET", "stato", tok=coc)[1]["squadre"]:
        if q["id"] in (pompa["id"], vuota["id"]):
            assert q["postazione_id"] == "coc" and q["stato"] == "trasferimento", q
    assert call("PUT", f"segnalazioni/{g['id']}", {"gravita": "rosso"}, coc)[0] == 400
    assert call("PUT", f"squadre/{vuota['id']}", {"postazione_id": g["id"]}, coc)[0] == 400  # risolta: non è più una destinazione
    assert any("Segnalazione risolta" in d["testo"] for d in call("GET", "diario", tok=coc)[1])
    assert call("DELETE", f"segnalazioni/{g['id']}", None, coc)[0] == 200
    # ogni tipo ha le sue parole chiave: per un argine conta chi ha sacchi e pale
    ar = call("POST", "segnalazioni", {**sg, "tipo": "argine"}, coc)[1]
    sug = next(x for x in call("GET", "stato", tok=coc)[1]["segnalazioni"] if x["id"] == ar["id"])["suggerimenti"]
    assert sug[0]["sid"] == pompa["id"] and "motopompa" in sug[0]["motivo"]
    for tipo in ("isolati", "strada", "frana", "albero", "blackout", "altro", "persona"):
        assert call("POST", "segnalazioni", {**sg, "tipo": tipo}, coc)[0] == 200, tipo

    # forze dell'ordine: contatti solo al COC, postazione presidiata, emergenza passata (= chiusa per il COC)
    assert call("PUT", "coc", {"fdo_contatti": [{"nome": "Carabinieri Castelfranco", "telefono": "0423 1"}]}, coc)[0] == 200
    assert call("GET", "stato", tok=coc)[1]["coc"]["fdo_contatti"][0]["telefono"] == "0423 1"
    assert "fdo_contatti" not in call("GET", "stato", tok=tp)[1]["coc"]
    pf = call("POST", "postazioni", {"nome": "Posto di blocco", "lat": 45.67, "lon": 11.93, "colore": "#1565c0", "icona": "casa", "fdo": "Carabinieri"}, coc)[1]
    assert pf["fdo"] == "Carabinieri" and call("PUT", f"postazioni/{pf['id']}", {"fdo": "Pinco"}, coc)[0] == 400
    assert call("PUT", f"postazioni/{pf['id']}", {"fdo": ""}, coc)[1]["fdo"] == ""  # sostituiti da una squadra PC: si toglie
    ge = call("POST", "segnalazioni", {**sg, "tipo": "strada"}, coc)[1]
    assert call("PUT", f"segnalazioni/{ge['id']}", {"stato": "risolta", "affidata": "Pinco"}, coc)[0] == 400
    r = call("PUT", f"segnalazioni/{ge['id']}", {"stato": "risolta", "affidata": "Carabinieri"}, coc)[1]
    assert r["stato"] == "risolta" and r["affidata"] == "Carabinieri"
    assert any("passata a Carabinieri" in d["testo"] for d in call("GET", "diario", tok=coc)[1])

    # turno: inizio/fine solo dal COC; la sostituta fa rientrare la squadra a fine turno SOLO quando arriva
    qs = lambda i: next(x for x in call("GET", "stato", tok=coc)[1]["squadre"] if x["id"] == i)
    assert call("PUT", f"squadre/{pompa['id']}", {"turno_inizio": 2000, "turno_fine": 1000}, coc)[0] == 400
    assert call("PUT", f"squadre/{pompa['id']}", {"turno_inizio": 1000, "turno_fine": 2000}, coc)[1]["turno_fine"] == 2000
    assert call("PUT", f"squadre/{pompa['id']}", {"postazione_id": pf["id"]}, coc)[0] == 200
    assert call("PUT", f"squadre/{pompa['id']}", {"stato": "impegnata"}, coc)[0] == 200
    assert call("PUT", "mia-squadra", {"turno_fine": 5}, tp)[0] == 200 and qs(pompa["id"])["turno_fine"] == 2000  # il campo, se inviato da una squadra, è ignorato
    assert call("PUT", f"squadre/{vuota['id']}", {"postazione_id": pf["id"], "sostituisce": "xx"}, coc)[0] == 400
    assert call("PUT", f"squadre/{vuota['id']}", {"postazione_id": pf["id"], "sostituisce": pompa["id"]}, coc)[0] == 200
    assert qs(vuota["id"])["stato"] == "trasferimento" and qs(pompa["id"])["postazione_id"] == pf["id"]  # finché non arriva, la vecchia resta
    assert call("PUT", f"squadre/{vuota['id']}", {"stato": "impegnata"}, coc)[0] == 200
    assert qs(pompa["id"])["postazione_id"] == "coc" and qs(pompa["id"])["stato"] == "trasferimento" and qs(vuota["id"])["sostituisce"] is None
    assert any("Cambio turno" in d["testo"] for d in call("GET", "diario", tok=coc)[1])
    # se la sostituta si mette fuori servizio prima di arrivare, il cambio decade (niente avviso «sta arrivando» fantasma)
    assert call("PUT", f"squadre/{vuota['id']}", {"postazione_id": pf["id"], "sostituisce": pompa["id"], "stato": "trasferimento"}, coc)[0] == 200
    assert qs(vuota["id"])["sostituisce"] == pompa["id"]
    assert call("PUT", f"squadre/{vuota['id']}", {"stato": "fuori"}, coc)[0] == 200 and qs(vuota["id"])["sostituisce"] is None
    # giorni di impiego letti dal modulo (senza ore): validati, e una squadra non li cambia da sola
    assert call("PUT", f"squadre/{vuota['id']}", {"impiego_dal": "10/12/2026"}, coc)[0] == 400
    assert call("PUT", f"squadre/{vuota['id']}", {"impiego_dal": "2026-12-10", "impiego_al": "2026-12-10"}, coc)[1]["impiego_dal"] == "2026-12-10"
    assert call("PUT", "mia-squadra", {"impiego_dal": "2020-01-01"}, tp)[0] == 200 and qs(vuota["id"])["impiego_dal"] == "2026-12-10"

    # un telefono che si ferma a metà richiesta non blocca gli altri
    import socket
    fermo = socket.create_connection(("127.0.0.1", PORT))
    fermo.sendall(b"POST /api/posizione HTTP/1.1\r\nHost: x\r\nContent-Length: 100\r\n\r\n{")
    time.sleep(0.3)
    t0 = time.time()
    assert call("GET", "stato", tok=coc)[0] == 200 and time.time() - t0 < 2
    fermo.close()
    # blocco dopo 5 tentativi sbagliati: poi anche la password giusta è rifiutata per 10 minuti
    for _ in range(5):
        assert call("POST", "login", {"codice": "ZZZZZZ"})[0] == 401
    assert call("POST", "login", {"password": "pw"})[0] == 429
    # dietro il proxy (tailscale) conta l'indirizzo vero: l'ultimo di X-Forwarded-For, quello aggiunto dal proxy
    for _ in range(5):
        assert call("POST", "login", {"codice": "ZZZZZZ"}, ip="1.1.1.1, 9.9.9.9")[0] == 401
    assert call("POST", "login", {"password": "pw"}, ip="5.5.5.5, 9.9.9.9")[0] == 429  # falsificare il primo non basta
    assert call("POST", "login", {"password": "pw"}, ip="8.8.8.8")[0] == 200  # gli altri entrano
    assert call("GET", "stato", tok=coc)[0] == 200  # le sessioni già aperte restano valide
    # account personali: stesse tabelle di PC_app/utenti.py, lette a ogni richiesta
    assert call("GET", "stato", tok="t-anna")[0] == 401  # database assente: valgono solo password e codici
    udb = sqlite3.connect(tmp / "utenti.sqlite3")
    udb.executescript("""PRAGMA journal_mode=WAL;
        CREATE TABLE utenti (id TEXT PRIMARY KEY, email TEXT, nome TEXT, bloccato INTEGER DEFAULT 0);
        CREATE TABLE funzioni (utente_id TEXT, funzione TEXT);
        CREATE TABLE sessioni (token_hash TEXT PRIMARY KEY, tipo TEXT, utente_id TEXT, scade REAL);
        INSERT INTO utenti(id, email, nome) VALUES ('a', 'anna@example.org', 'Anna'), ('b', 'bruno@example.org', '');""")
    for t, tipo, u, scade in (("t-anna", "utente", "a", 1e11), ("t-bruno", "utente", "b", 1e11), ("t-vecchio", "utente", "a", 1), ("t-admin", "admin", None, 1e11)):
        udb.execute("INSERT INTO sessioni VALUES (?,?,?,?)", (hashlib.sha256(t.encode()).hexdigest(), tipo, u, scade))
    udb.commit()
    def udo(sql):
        udb.execute(sql); udb.commit()
    prova = lambda t: call("GET", "stato", tok=t)[0]
    assert [prova(t) for t in ("t-anna", "t-vecchio", "t-boh", "t-admin")] == [403, 401, 401, 200]
    udo("INSERT INTO funzioni VALUES ('a', 'coc'), ('b', 'coc')")
    st = call("GET", "stato", tok="t-anna")[1]
    assert st["ruolo"] == "coc" and "diario" in st
    def ultimo(t):
        assert call("POST", "messaggi", {"testo": "prova"}, t)[0] == 200
        return call("GET", "diario", tok=coc)[1][-1]
    assert [ultimo(t).get("operatore") for t in ("t-anna", "t-bruno", "t-admin", coc)] == ["Anna", "bruno@example.org", "Super admin", None]
    assert ultimo("t-anna")["chi"] == "coc"  # le app attuali leggono questo campo
    # nata da una segnalazione di un cittadino: risolta dal COC si chiude anche quella; passata alle forze dell'ordine o già chiusa, no
    udb.execute("CREATE TABLE IF NOT EXISTS segnalazioni (id TEXT PRIMARY KEY, stato TEXT, aggiornata REAL)")
    udb.executemany("INSERT INTO segnalazioni VALUES (?,?,1)", [("c1", "confermata"), ("c2", "confermata"), ("c3", "scartata"), ("c4", "nuova"), ("c5", "confermata")])
    udb.commit()
    for o, altro in (("c1", {}), ("c2", {"affidata": "Carabinieri"}), ("c3", {}), ("c4", {}), (None, {})):
        go = call("POST", "segnalazioni", {**sg, "origine": o}, coc)[1]
        assert call("PUT", f"segnalazioni/{go['id']}", {"gravita": "rosso"}, coc)[1]["origine"] == (o or "")
        assert call("PUT", f"segnalazioni/{go['id']}", {"stato": "risolta", **altro}, coc)[0] == 200
    assert dict(udb.execute("SELECT id, stato FROM segnalazioni")) == {"c1": "risolta", "c2": "confermata", "c3": "scartata", "c4": "risolta", "c5": "confermata"}
    gr = call("POST", "segnalazioni", {**sg, "origine": "c5"}, coc)[1]
    udo("DELETE FROM funzioni WHERE utente_id = 'a'")
    udo("UPDATE utenti SET bloccato = 1 WHERE id = 'b'")
    assert [prova(t) for t in ("t-anna", "t-bruno", coc)] == [403, 401, 200]  # revoca immediata, la password condivisa resta
    udo("INSERT INTO funzioni VALUES ('a', 'coc')")
    udb.close()  # ultimo collegamento chiuso (server_app fermo): si legge lo stesso
    assert prova("t-anna") == 200
    (tmp / "utenti.sqlite3").write_bytes(b"rotto" * 500)
    assert [prova("t-anna"), prova(coc)] == [503, 200]
    assert call("PUT", f"segnalazioni/{gr['id']}", {"stato": "risolta"}, coc)[0] == 503  # non si perde la chiusura del cittadino: il COC riprova
    assert next(x for x in call("GET", "stato", tok=coc)[1]["segnalazioni"] if x["id"] == gr["id"])["stato"] == "aperta"
    # versione HTTPS (certificato autofirmato creato al primo avvio): stessa API
    import ssl
    nv = ssl.create_default_context(); nv.check_hostname = False; nv.verify_mode = ssl.CERT_NONE
    try:
        urllib.request.urlopen(f"https://127.0.0.1:{PORT + 1}/api/stato", context=nv)
        assert False, "senza sessione deve dare 401"
    except urllib.error.HTTPError as e:
        assert e.code == 401, e.code
    assert (tmp / "data" / "https_cert.pem").exists()
    print("OK")
finally:
    proc.terminate()
