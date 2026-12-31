# Portale Gestione emergenze (COC / squadre)

Server Python (solo libreria standard): `python server.py` (HTTP 8100, HTTPS 8443).
Prova automatica: `python test_server.py` (usa una porta e dati temporanei).

Chi entra e come:
- **COC:** con l'account personale di CastelSafe, se l'amministratore ha attivato la funzione COC.
- **Squadre:** con il QR o il codice della squadra, senza account.

I segreti NON sono nel repo e restano solo sul Raspberry Pi:
- password COC: variabile `COC_PASSWORD` oppure `data/password_coc.txt`
- account personali con la funzione COC: letti da `../PC_app/data/utenti.sqlite3` (altro percorso: variabile `UTENTI_DB`); quando il COC risolve un'emergenza nata da una segnalazione di un cittadino, lì viene chiusa anche quella
- codici squadra, sessioni, archivio, certificato HTTPS: cartella `data/`

`static/CastelSafe/` è una copia della web app: va copiata dalla radice del repo.
