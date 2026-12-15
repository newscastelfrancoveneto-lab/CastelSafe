# Portale Gestione emergenze (COC / squadre)

Server Python (solo libreria standard): `python server.py` (HTTP 8100, HTTPS 8443).

I segreti NON sono nel repo e restano solo sul Raspberry Pi:
- password COC: variabile `COC_PASSWORD` oppure `data/password_coc.txt`
- codici squadra, sessioni, archivio, certificato HTTPS: cartella `data/`

`static/CastelSafe/` è una copia della web app: va copiata dalla radice del repo.
