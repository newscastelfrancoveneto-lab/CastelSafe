// Grafica per iPhone, uguale all'app Android: barra in basso con Home, Sensori, Mappa, funzioni e Opzioni.
// La caricano index.html e account.html solo su iPhone (o con ?iphone, per provarla dal computer). Se non si carica resta il sito normale.
(function () {
  const FERMI = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const P = { // icone Material, le stesse dell'app
    home: 'M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z',
    sensori: 'M3.5 18.49l6-6.01 4 4L22 6.92l-1.41-1.41-7.09 7.97-4-4L2 16.99z',
    mappa: 'M20.5 3l-.16.03L15 5.1 9 3 3.36 4.9c-.21.07-.36.25-.36.48V20.5c0 .28.22.5.5.5l.16-.03L9 18.9l6 2.1 5.64-1.9c.21-.07.36-.25.36-.48V3.5c0-.28-.22-.5-.5-.5zM15 19l-6-2.11V5l6 2.11V19z',
    opzioni: 'M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z',
    persona: 'M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z',
    telefono: 'M20.01 15.38c-1.23 0-2.42-.2-3.53-.56-.35-.12-.74-.03-1.01.24l-1.57 1.97c-2.83-1.35-5.48-3.9-6.89-6.83l1.95-1.66c.27-.28.35-.67.24-1.02-.37-1.11-.56-2.3-.56-3.53 0-.54-.45-.99-.99-.99H4.19C3.65 3 3 3.24 3 3.99 3 13.28 10.73 21 20.01 21c.71 0 .99-.63.99-1.18v-3.45c0-.54-.45-.99-.99-.99z',
    pericolo: 'M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z',
    campana: 'M12 22c1.1 0 2-.9 2-2h-4c0 1.1.89 2 2 2zm6-6v-5c0-3.07-1.64-5.64-4.5-6.32V4c0-.83-.67-1.5-1.5-1.5s-1.5.67-1.5 1.5v.68C7.63 5.36 6 7.92 6 11v5l-2 2v1h16v-1l-2-2z',
    info: 'M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-6h2v6zm0-8h-2V7h2v2z',
    condividi: 'M18 16.08c-.76 0-1.44.3-1.96.77L8.91 12.7c.05-.23.09-.46.09-.7s-.04-.47-.09-.7l7.05-4.11c.54.5 1.25.81 2.04.81 1.66 0 3-1.34 3-3s-1.34-3-3-3-3 1.34-3 3c0 .24.04.47.09.7L8.04 9.81C7.5 9.31 6.79 9 6 9c-1.66 0-3 1.34-3 3s1.34 3 3 3c.79 0 1.5-.31 2.04-.81l7.12 4.16c-.05.21-.08.43-.08.65 0 1.61 1.31 2.92 2.92 2.92s2.92-1.31 2.92-2.92-1.31-2.92-2.92-2.92z',
    aggiorna: 'M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z',
    freccia: 'M10 6 8.59 7.41 13.17 12l-4.58 4.59L10 18l6-6z', indietro: 'M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z',
    pin: 'M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z',
  };
  const T = { // a tratto, dal gestionale delle emergenze
    coc: 'M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1zM4 22v-7',
    codice: 'M8 6l-6 6 6 6M16 6l6 6-6 6',
  };
  const ico = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true" style="${P[k] ? 'fill:currentColor;stroke:none' : 'fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round'}"><path d="${P[k] || T[k]}"/></svg>`;

  const stile = document.createElement('style');
  stile.textContent = `
  .iphone { --bg: #f4f2f3; --ink2: #1f1a1b; --mu: #5e5557; --linea: #ddd3d5; --barra: calc(64px + env(safe-area-inset-bottom)); --su: env(safe-area-inset-top); }
  .iphone body { background: var(--bg); }
  /* con l'app aggiunta alla Home l'ora di iOS è bianca: dietro resta il bordeaux */
  .iphone body::before { content: ''; position: fixed; inset: 0 0 auto; height: var(--su); background: #8d021f; z-index: 10003; }
  #ip-barra { position: fixed; inset: auto 0 0; z-index: 1200; height: var(--barra); padding: 0 4px env(safe-area-inset-bottom); display: flex; background: #f0ebec; }
  #ip-barra a { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; color: var(--mu); text-decoration: none; font: 500 .75rem/1.2 'Inter', -apple-system, system-ui, sans-serif; }
  #ip-barra span { display: grid; place-items: center; width: 100%; max-width: 58px; height: 30px; border-radius: 15px; } #ip-barra svg { width: 24px; height: 24px; }
  #ip-barra a.qui { color: var(--ink2); font-weight: 600; } #ip-barra a.qui span { background: #f2dfe2; }
  body.chart-fullscreen-active #ip-barra { display: none; }

  .ip { position: fixed; inset: 0 0 var(--barra); z-index: 250; display: none; overflow-y: auto; overscroll-behavior: contain; background: var(--bg); color: var(--ink2); padding: var(--su) 16px 24px; font: 1rem/1.4 'Inter', -apple-system, system-ui, sans-serif; }
  .ip.su { display: block; }
  .ip svg { width: 24px; height: 24px; flex: none; }
  .ip button, .ip a { font: inherit; color: inherit; text-decoration: none; } .ip button { background: none; border: 0; cursor: pointer; text-align: left; }
  .ip header { position: sticky; top: 0; z-index: 2; display: flex; align-items: center; background: var(--bg); margin: 0 -16px; padding: 10px 8px 10px 16px; min-height: 64px; }
  .ip header > div { flex: 1; min-width: 0; } .ip h1 { font-size: 1.4rem; line-height: 1.2; font-weight: 700; margin: 0; }
  .ip .tondo { position: relative; width: 46px; height: 46px; display: grid; place-items: center; flex: none; color: var(--mu); border-radius: 50%; } .ip .tondo.pr { color: var(--primary); }
  .ip .tondo:first-child { margin-left: -12px; }
  .ip .num { position: absolute; top: 3px; right: 2px; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 9px; background: #b3261e; color: #fff; font-size: .7rem; line-height: 18px; font-weight: 600; text-align: center; } .ip .num:empty { min-width: 11px; width: 11px; height: 11px; padding: 0; top: 7px; right: 7px; }
  .ip small, .ip .mu { font-size: .8rem; color: var(--mu); font-weight: 400; display: block; }
  .ip h2 { font-size: .8rem; letter-spacing: .06em; text-transform: uppercase; color: var(--mu); font-weight: 600; margin: 22px 4px 10px; }
  .ip .carta { display: block; width: 100%; background: #fff; border-radius: 16px; padding: 16px; margin-bottom: 12px; } .ip .lista { padding: 0; overflow: hidden; }
  .ip b { font-weight: 600; } .ip .fila { display: flex; align-items: center; gap: 14px; } .ip .fila > div { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .ip .tasto { display: flex; align-items: center; justify-content: center; gap: 8px; width: 100%; min-height: 46px; padding: 8px 16px; border-radius: 23px; background: #f2e4e6; color: #2a1b1e; font-weight: 500; font-size: .92rem; text-align: center; margin-bottom: 12px; }
  .ip .tasto.pieno, .ip .tasto.testo { width: auto; margin: 0; } .ip .tasto.pieno { background: var(--primary); color: #fff; } .ip .tasto.testo { background: none; color: var(--primary); } .ip .destra { display: flex; justify-content: flex-end; margin-top: 8px; }
  .ip .pal { width: 14px; height: 14px; border-radius: 50%; flex: none; display: inline-block; }
  .ip .allerta { border-radius: 20px; } .ip .allerta strong { display: block; font-size: 1.45rem; line-height: 1.25; font-weight: 700; margin-bottom: 10px; }
  .ip .griglia { display: grid; grid-template-columns: 24% repeat(7, 1fr); align-items: center; justify-items: center; row-gap: 10px; margin-bottom: 10px; } .ip .griglia b { justify-self: start; } .ip .griglia .pal { width: 18px; height: 18px; }
  .ip .griglia svg { width: 23px; height: 23px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
  .ip .riga { display: flex; align-items: center; border-top: 1px solid var(--linea); } .ip .riga:first-child { border-top: 0; }
  .ip .riga > .apri { flex: 1; min-width: 0; display: flex; align-items: center; gap: 10px; padding: 12px 16px 12px 0; min-height: 68px; } .ip .riga .apri > div:first-child { flex: 1; min-width: 0; }
  .ip .stella { width: 46px; height: 60px; font-size: 1.15rem; text-align: center; flex: none; color: var(--mu); } .ip .stella[aria-pressed=true] { color: var(--primary); }
  .ip .val { display: flex; align-items: center; gap: 8px; font-weight: 600; white-space: nowrap; } .ip .val .trend-ar { margin: 0; }
  .ip .punti { display: inline-flex; gap: 3px; margin-left: 8px; vertical-align: middle; } .ip .punti i { width: 5px; height: 5px; border-radius: 50%; background: var(--linea); } .ip .punti i.on { background: var(--primary); }
  .ip .salita { color: #b3261e; font-size: .8rem; font-weight: 600; }
  .ip .gira { animation: ip-su .3s ease-out; } @keyframes ip-su { from { opacity: 0; transform: translateY(8px); } }
  .ip .meteo svg { width: 54px; height: 54px; } .ip .gradi { font-size: 1.6rem; line-height: 1.1; font-weight: 700; text-align: right; } .ip .prob { font-size: 1.05rem; font-weight: 700; text-align: right; color: var(--mu); }
  .ip .misura { display: flex; align-items: center; gap: 8px; font-size: .9rem; margin-top: 6px; } .ip .misura span { flex: 1; color: var(--mu); } .ip .misura .pal { width: 10px; height: 10px; }
  .ip .arpav { width: 34px; height: 34px; border-radius: 50%; background: #0e8a8a; display: grid; place-items: center; flex: none; } .ip .arpav svg { width: 17px; height: 17px; }
  .ip .voce { display: flex; align-items: center; gap: 16px; width: 100%; padding: 12px 16px; min-height: 64px; position: relative; } .ip .voce + .voce::before { content: ''; position: absolute; top: 0; left: 72px; right: 16px; border-top: 1px solid #eee9ea; }
  .ip .voce > span { flex: 1; min-width: 0; font-weight: 500; overflow-wrap: anywhere; } .ip .voce > i { width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; flex: none; color: var(--c); background: color-mix(in srgb, var(--c) 16%, #fff); } .ip .voce > i svg { width: 22px; height: 22px; } .ip .voce > svg { color: var(--mu); }
  .ip .app { display: flex; align-items: center; gap: 16px; padding: 20px; margin-bottom: 14px; border-radius: 24px; color: #fff; background: linear-gradient(135deg, #8d021f, #0e8a8a); } .ip .app img { width: 64px; height: 64px; border-radius: 18px; } .ip .app b { font-size: 1.45rem; font-weight: 700; } .ip .app small { color: rgba(255,255,255,.9); }
  .ip h2.gr { text-transform: none; letter-spacing: 0; color: var(--primary); font-weight: 700; font-size: .9rem; margin: 16px 8px 8px; }
  .ip .stato { font-size: .7rem; font-weight: 700; color: #fff; background: #dc2626; border-radius: 99px; padding: 3px 9px; } .ip .stato.poi { background: #c2410c; }

  /* mappa: i pulsanti a sinistra stanno nella Home e nelle Opzioni */
  .iphone #map { bottom: var(--barra); } .iphone #allerta-bar, .iphone #server-bar, .iphone .fab-container > button, .iphone .top-left-tools > .fab-btn { display: none !important; }
  .iphone .leaflet-top { margin-top: calc(var(--su) + 4px) !important; } .iphone .leaflet-bottom { bottom: 10px !important; } .iphone .leaflet-control-attribution { bottom: calc(var(--barra) + 10px) !important; }
  .iphone #radar-timeline-bar { top: calc(var(--su) + 12px) !important; left: 12px !important; right: 72px !important; } .iphone #radar-opacity-bar { top: 170px !important; bottom: calc(var(--barra) + 60px) !important; left: 12px; }
  .iphone #install-banner, .iphone #ios-install-banner, .iphone #update-banner, .iphone #err-bar { bottom: calc(var(--barra) + 10px) !important; }
  /* finestre e pannelli: schermate intere sopra la barra, con la freccia indietro */
  .iphone .fab-container, .iphone .top-left-tools { z-index: 300 !important; }
  .iphone #panel { top: 0 !important; bottom: var(--barra); z-index: 300; background: var(--bg); box-shadow: none; } .iphone #panel-header { background: var(--bg) !important; color: var(--ink2); padding: calc(var(--su) + 10px) 16px 10px 4px; gap: 4px; } .iphone #panel-header-text .title { font-size: 1.25rem; }
  .iphone #refresh-badge { background: #e0f2f1; color: #096b6b; border-color: #b2dfdb; } .iphone #sensor-tabs { background: var(--bg); }
  .iphone .modal-overlay { bottom: var(--barra); background: var(--bg); backdrop-filter: none; -webkit-backdrop-filter: none; }
  .iphone .modal-overlay .modal-box { width: 100%; max-width: none; height: 100%; max-height: none; border-radius: 0; box-shadow: none; background: var(--bg); padding: calc(var(--su) + 64px) 16px 24px; animation: none; } .iphone .drag-handle { display: none; }
  .iphone #weather-modal .modal-box { padding: 0; max-width: none; max-height: none; } .iphone .weather-hero { padding-top: calc(var(--su) + 60px); } .iphone .weather-body { flex: 1; }
  .iphone .modal-box h2 { font-size: 1.4rem; } .iphone .modal-help-btn { left: auto; right: 16px; top: calc(var(--su) + 14px); }
  .iphone .modal-close-btn { left: 6px; right: auto; top: calc(var(--su) + 10px); width: 44px; height: 44px; background: none; } .iphone .modal-close-btn, .iphone #btn-close-panel { font-size: 0; color: var(--ink2); } .iphone #btn-close-panel { order: -1; background: none; width: 44px; height: 44px; }
  .iphone .modal-close-btn::before, .iphone #btn-close-panel::before { content: ''; width: 24px; height: 24px; background: currentColor; -webkit-mask: var(--fr) center/contain no-repeat; mask: var(--fr) center/contain no-repeat; }
  .iphone { --fr: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='${P.indietro}'/%3E%3C/svg%3E"); }
  .iphone .contacts-menu { position: fixed; inset: 0 0 var(--barra); width: auto; max-height: none; border: 0; border-radius: 0; box-shadow: none; background: var(--bg); padding: calc(var(--su) + 14px) 16px 24px; }
  .iphone .side-panel { top: 0; bottom: var(--barra); height: auto; width: 100%; right: -100%; visibility: hidden; box-shadow: none; background: var(--bg); } .iphone .side-panel.open { right: 0; visibility: visible; } .iphone .side-panel-header { background: var(--bg); color: var(--ink2); padding: calc(var(--su) + 14px) 16px 14px; } .iphone .close-side-panel, .iphone .btn-clear-notifs { color: var(--ink2) !important; border-color: var(--linea) !important; min-width: 44px; min-height: 44px; } .iphone .side-panel button { font-family: inherit; }

  /* account.html */
  .iphone body > header { background: var(--bg); color: var(--ink2); padding-top: calc(var(--su) + 10px); } .iphone body > header a { color: var(--ink2); } .iphone body > header :focus-visible { outline-color: var(--primary); }
  .iphone main { padding-bottom: calc(var(--barra) + 24px); } .iphone .scrivi { bottom: var(--barra); background: var(--bg); padding-bottom: 12px; }`;
  document.head.appendChild(stile);
  const vp = document.querySelector('meta[name=viewport]');
  if (vp) vp.content = 'width=device-width, initial-scale=1, viewport-fit=cover'; // senza, iOS non dice quanto sono alte la tacca e la barra dei gesti

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', avvia); else avvia();

  function avvia() {
    const casa = !!document.getElementById('map'), qui = casa ? '' : './';
    const barra = document.createElement('nav');
    barra.id = 'ip-barra'; barra.setAttribute('aria-label', 'Sezioni');
    document.body.appendChild(barra);
    const scheda = () => location.hash.slice(1);

    function disegnaBarra() {
      let conto = null, admin = null;
      try { conto = JSON.parse(localStorage.getItem('castelsafe-account')); admin = sessionStorage.getItem('closure_admin_token'); } catch (e) {}
      const f = conto?.funzioni || [], attiva = casa ? ({ sensori: 'sensori', mappa: 'mappa', opzioni: 'opzioni' }[scheda()] || 'home') : 'opzioni';
      barra.innerHTML = [['home', 'Home', qui + '#home'], ['sensori', 'Sensori', qui + '#sensori'], ['mappa', 'Mappa', qui + '#mappa'],
        (admin || f.includes('coc')) && ['coc', 'COC', 'squadre/static/'],
        ['opzioni', 'Opzioni', qui + '#opzioni'],
      ].filter(Boolean).map(([k, n, h]) => `<a href="${h}"${k === attiva ? ' class="qui" aria-current="page"' : ''}><span>${ico(k)}</span>${n}</a>`).join('');
      return conto || admin;
    }
    if (casa) applicazione(barra, disegnaBarra, scheda);
    else { disegnaBarra(); addEventListener('hashchange', disegnaBarra); new MutationObserver(disegnaBarra).observe(document.getElementById('pagina'), { childList: true }); } // la pagina si ridisegna a ogni accesso e uscita
    document.documentElement.classList.add('pronto');
  }

  // ---------- index.html ----------
  function applicazione(barra, disegnaBarra, scheda) {
    const $ = (id) => document.getElementById(id), esc = (v) => escapeHtml(String(v ?? ''));
    const memo = (k, v) => { try { if (v === undefined) return JSON.parse(localStorage.getItem(k)); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } };
    const LIV = ['VERDE', 'GIALLO', 'ARANCIONE', 'ROSSO'], COL = { VERDE: '#16a34a', GIALLO: '#eab308', ARANCIONE: '#f97316', ROSSO: '#dc2626' };
    const pal = (l) => `<i class="pal" style="background:${COL[l] || '#94a3b8'}" role="img" aria-label="${l ? l.toLowerCase() : 'dato assente'}"></i>`;
    const principale = { 292: 'LIVIDRO', 653: 'LIVIDRO', 102: 'PRECCUM24' }, ordine = [292, 653, 102, 554];
    const nomi = { ...NP_SENSORI_LABEL, TARIA: 'Temperatura aria', UMID: 'Umidità relativa', UREL: 'Umidità relativa', RADGLOB: 'Radiazione solare' };
    const chiave = (id) => String(id).padStart(4, '0');
    const livello = (id, t, v) => { const s = NP_STAZIONI.find((x) => x.id === chiave(id))?.soglie[t]; return s && v != null ? LIV[s.filter((x) => v >= x).length] : ''; };
    const numero = (l) => l?.valore == null ? 'n.d.' : `${l.valore.toLocaleString('it-IT', { maximumFractionDigits: 2 })} ${esc(l.unita)}`.trim();

    let monitor = memo('ip-monitor'), monitorErr = false, chiusure = readLocalClosureAlerts(), allerta = readAllertaCache(), nonOra = false, giro = 0;
    const serie = {}; // id stazione → sensori con lo storico, per le tendenze

    const vista = (id, html) => { const s = document.createElement('section'); s.className = 'ip'; s.id = 'ip-' + id; s.innerHTML = html; $('app').appendChild(s); return s; };
    const testa = (t, sotto, azioni = '', prima = '') => `<header>${prima}<div><h1>${t}</h1><small>${sotto}</small></div>${azioni}</header>`;
    vista('home', testa('CastelSafe', 'Castelfranco Veneto', `<a class="tondo" href="#avvisi" id="ip-tri"></a><button class="tondo pr" data-a="contatti" aria-label="Numeri di emergenza">${ico('telefono')}</button><a class="tondo" id="ip-io"></a>`)
      + `<div id="ip-notif"></div><button class="carta allerta" data-a="allerta" id="ip-allerta"></button>
      <a class="tasto" href="account.html#segnala">${ico('pericolo')}Segnala strade allagate, alberi caduti…</a>
      <h2>Sensori ARPAV</h2><div class="carta lista" id="ip-sens"></div><div id="ip-meteo"></div>
      <h2>Avvisi e chiusure</h2><a class="carta" href="#avvisi" id="ip-chi"></a>
      <button class="tasto" data-a="guida">${ico('info')}Cosa fare in caso di allerta</button>`);
    vista('sensori', testa('Sensori ARPAV', 'Livelli, pioggia e meteo in tempo reale', `<button class="tondo" data-a="aggiorna" aria-label="Aggiorna">${ico('aggiorna')}</button>`) + '<div id="ip-staz"></div>');
    vista('avvisi', testa('Avvisi', 'Chiusure, divieti e notifiche ricevute', '', `<a class="tondo" data-indietro href="#home" aria-label="Indietro">${ico('indietro')}</a>`) + `<button class="tasto" data-a="notifiche">${ico('campana')}Notifiche ricevute</button><div id="ip-avv"></div>`);
    const voce = (a, i, c, t, s, id = '') => `<button class="voce" data-a="${a}"><i style="--c:${c}">${ico(i)}</i><span>${t}<small${id && ` id="${id}" role="status"`}>${s}</small></span>${ico('freccia')}</button>`;
    vista('opzioni', testa('Opzioni', '') + `<div class="app"><img src="icon-192.png" alt=""><div><b>CastelSafe</b><small>Protezione civile di Castelfranco Veneto · senza pubblicità</small></div></div>
      <div class="carta lista"><a class="voce" href="account.html"><i style="--c:#2563eb">${ico('persona')}</i><span><span id="ip-nome"></span><small>Account, segnalazioni, squadre, dati e privacy</small></span>${ico('freccia')}</a></div>
      <div class="carta lista">${voce('notifiche', 'campana', '#dc2626', 'Notifiche', 'Attivale e rivedi quelle ricevute')}${voce('preferenze', 'opzioni', '#7c3aed', 'Personalizza notifiche', 'Cosa ricevere, e se con suono, muto o allarme')}</div>
      <h2 class="gr">Assistenza</h2><div class="carta lista">${voce('intro', 'info', '#0e8a8a', 'Introduzione all\'app', 'Cosa puoi fare e quali notifiche ricevere')}${voce('diagnosi', 'sensori', '#0e8a8a', 'Verifica connessione', 'Controlla i servizi della mappa e i dati salvati')}</div>
      <h2 class="gr">Informazioni</h2><div class="carta lista">${voce('versione', 'aggiorna', '#8d021f', 'Aggiornamenti', 'Tocca per controllare', 'ip-ver')}${voce('condividi', 'condividi', '#8d021f', 'Condividi CastelSafe', 'Invia l\'app ad amici e familiari')}${voce('info', 'info', '#8d021f', 'Informazioni e privacy', 'Fonti dei dati, aree di protezione civile, note')}
      <a class="voce" href="https://github.com/newscastelfrancoveneto-lab/CastelSafe" target="_blank" rel="noopener"><i style="--c:#8d021f">${ico('codice')}</i><span>Codice sorgente<small>github.com/newscastelfrancoveneto-lab/CastelSafe</small></span>${ico('freccia')}</a></div>
      <p class="mu" style="margin:12px 8px">Allerte: Protezione Civile Regione Veneto. Sensori e previsioni: ARPAV Veneto. Radar: Dipartimento della Protezione Civile. Mappe © contributori di OpenStreetMap.<br>CastelSafe è uno strumento informativo: in emergenza segui sempre le indicazioni ufficiali.</p>`);
    const comeSiUsa = $('info-uso'); // il testo del sito parla dei pulsanti attorno alla mappa
    if (comeSiUsa) comeSiUsa.textContent = 'Nella Home trovi allerta, sensori, meteo e chiusure, con i numeri di emergenza e il tuo account in alto a destra. In Sensori ci sono tutti i dati ARPAV con i grafici. Nella Mappa vedi aree di protezione civile, corsi d\'acqua, chiusure e segnalazioni: a destra ci sono i livelli, l\'aggiornamento, la tua posizione e il meteo. Notifiche, condivisione e informazioni sono nelle Opzioni.';

    // ---------- pezzi della Home ----------
    function disegnaAllerta() {
      const a = allerta, el = $('ip-allerta');
      if (!a) { el.innerHTML = `<strong>${$('server-bar').classList.contains('visible') ? 'Bollettino non disponibile' : 'Caricamento…'}</strong><small>Tocca per riprovare</small>`; el.style.background = ''; return; }
      const chiavi = ['idra', 'idro', 'temp', 'vent', 'calo', 'neve', 'gelo'], ieri = getAllertaGiorno(a) === a.domani, giorni = [[ieri ? 'Ieri' : 'Oggi', a.oggi], [ieri ? 'Oggi' : 'Domani', a.domani]];
      const max = LIV[Math.max(...giorni.slice(ieri ? 1 : 0).flatMap(([, g]) => chiavi.map((k) => LIV.indexOf(g?.[k]))))], agg = a.aggiornamento || {};
      el.style.background = max ? COL[max] + '26' : '';
      el.innerHTML = `<strong>${!max ? 'Bollettino senza livelli' : max === 'VERDE' ? 'Nessuna allerta' : 'Allerta ' + { GIALLO: 'gialla', ARANCIONE: 'arancione', ROSSO: 'rossa' }[max]}</strong>
        <div class="griglia"><span></span>${[...document.querySelectorAll('#allerta-bar .allerta-ico')].map((s) => s.outerHTML).join('')}${giorni.map(([n, g]) => `<b>${n}</b>${chiavi.map((k) => pal(g?.[k])).join('')}`).join('')}</div>
        <small>Zona ${esc(a.zona || 'E1')} · bollettino ${esc(agg.num_boll || '—')} del ${esc(agg.data_compilazione || '—')} ${esc((agg.ora_compilazione || '').slice(0, 5))}</small>`;
    }

    const visibili = (id) => Object.entries(monitor?.[chiave(id)]?.sensori || {}).filter(([t, l]) => t !== 'PRECCUM24_DRY' && t !== 'DVENTO' && l.valore != null);
    const conStorico = (id, t) => serie[id]?.find((s) => s.type === t);
    function disegnaSensori() {
      const el = $('ip-sens');
      if (!monitor) { el.innerHTML = `<p style="padding:16px">${monitorErr ? 'Sensori non disponibili: controlla la connessione.' : 'Caricamento…'}</p>`; return; }
      const pref = memo('ip-preferite') || [], righe = ordine.filter((id) => principale[id]).sort((a, b) => pref.includes(b) - pref.includes(a));
      el.innerHTML = righe.map((id) => {
        // come nell'app: scorrono tutti i dati, ma se uno supera la soglia o sale in fretta si vedono solo quelli
        const l = visibili(id).sort(([a], [b]) => (b === principale[id]) - (a === principale[id])), rapido = (t) => { const s = conStorico(id, t); return s && trendInfo(s).rapida; };
        const caldi = l.filter(([t, x]) => rapido(t) || LIV.indexOf(livello(id, t, x.valore)) > 0), giri = caldi.length ? caldi : l;
        const n = giri.length ? giro % giri.length : 0, [t, x] = giri[n] || [principale[id], null], s = conStorico(id, t), liv = livello(id, t, x?.valore), stn = STATIONS.find((q) => q.id === id), st = monitor[chiave(id)], su = pref.includes(id), anima = giri.length > 1 && !FERMI ? ' class="gira"' : '';
        return `<div class="riga"><button class="stella" data-a="stella" data-id="${id}" aria-pressed="${su}" aria-label="Metti ${esc(stn.name)} in cima">${su ? '★' : '☆'}</button><button class="apri" data-a="stazione" data-id="${id}" data-t="${t}">
          <div>${esc(stn.name)}${giri.length > 1 ? `<span class="punti">${giri.map((_, k) => `<i${k === n ? ' class="on"' : ''}></i>`).join('')}</span>` : ''}<div${anima}><small>${esc(nomi[t] || t)} · ${!x ? 'dato assente' : st.stale ? 'dato non aggiornato' : 'ore ' + esc(x.istante || '—')}</small>${rapido(t) ? `<span class="salita">${trendNoteHtml(s).replace(/<[^>]+>/g, '')}</span>` : ''}</div></div>
          <div${anima}><span class="val">${s ? trendArrowHtml(s) : ''}${numero(x)}${liv ? pal(liv) : ''}</span></div></button></div>`;
      }).join('');
    }
    function disegnaStazioni() {
      $('ip-staz').innerHTML = (monitorErr ? '<div class="carta">Dati non aggiornati: server non raggiungibile.</div>' : '') + ordine.map((id) => {
        const stn = STATIONS.find((q) => q.id === id), st = monitor?.[chiave(id)];
        return `<button class="carta" data-a="stazione" data-id="${id}"><div class="fila"><span class="arpav">${ARPA_SVG}</span><div><b>${esc(stn.name)}</b><small>${esc(stn.subtitle)}${!principale[id] ? ' · solo consultazione' : !st ? '' : st.stale ? ' · dato non aggiornato' : ` · aggiornato ${st.eta_minuti ?? '?'} min fa`}</small></div></div>
          ${principale[id] ? visibili(id).map(([t, l]) => { const v = livello(id, t, l.valore); return `<div class="misura"><span>${esc(nomi[t] || t)}</span>${t === principale[id] ? `<b>${numero(l)}</b>` : numero(l)}${v ? pal(v) : ''}</div>`; }).join('') : '<small style="margin-top:6px">Stazione a monte sul Muson: utile per vedere in anticipo la piena. Tocca per il grafico.</small>'}</button>`;
      }).join('') + '<p class="mu">Dati ARPAV Veneto (CC BY 4.0) pubblicati senza validazione preventiva. I pallini indicano la fascia rispetto alle soglie di attenzione usate per le notifiche.</p>';
    }
    async function leggiMonitor() {
      try { const r = await apiFetch('/api/monitor/stato', { cache: 'no-store' }); if (!r.ok) throw new Error('HTTP ' + r.status); monitor = await r.json(); monitorErr = false; memo('ip-monitor', monitor); }
      catch (e) { monitorErr = true; for (const k in monitor) monitor[k].stale = true; } // quelli salvati si vedono, ma segnati come vecchi
      disegnaSensori(); disegnaStazioni();
    }
    function disegnaMeteo() {
      const s = weatherState?.scadenze?.length && weatherUpcomingScadenze()[0];
      if (!s) return;
      const quando = s.data ? s.data.toLocaleDateString('it-IT', { weekday: 'short', day: 'numeric', month: 'long' }) : s.dataLabel || '', t = s.temp;
      $('ip-meteo').innerHTML = `<h2>Meteo</h2><button class="carta meteo" data-a="meteo"><div class="fila">${weatherIconSvg(nightAwareCategory(weatherIconCategory(s.cielo, s.precipitazioni)), s.probabilita)}<div><small>${esc(quando.charAt(0).toUpperCase() + quando.slice(1))} ${esc(s.fascia || '')}${isWeatherStale() ? ' · dato non aggiornato' : ''}</small><b>${esc(s.cielo || 'Previsioni')}</b></div>
        <span>${t ? `<div class="gradi" style="color:${t.tipo === 'max' ? '#c2410c' : '#2563eb'}">${esc(t.lo)}${t.hi !== t.lo ? '–' + esc(t.hi) : ''}°</div>` : ''}${s.probabilita != null ? `<div class="prob"${s.probabilita >= 40 ? ' style="color:#2563eb"' : ''}>💧 ${esc(s.probabilita)}%</div>` : ''}</span></div></button>`;
    }
    const dataIt = (d, o) => esc(`${String(d || '—').replace(/^(\d{4})-(\d\d)-(\d\d)$/, '$3/$2/$1')} ${o || ''}`.trim());
    const attive = () => (chiusure?.features || []).map((f) => ({ f, p: f.properties || {}, st: getClosureAlertStatus(f.properties || {}) })).filter((c) => c.st !== 'ended').sort((a, b) => (a.st === 'upcoming') - (b.st === 'upcoming') || String(a.p.startDate).localeCompare(String(b.p.startDate)));
    function disegnaChiusure() {
      const l = attive(), ora = l.filter((c) => c.st !== 'upcoming').length, poi = l.length - ora;
      $('ip-tri').innerHTML = ico('pericolo') + (ora ? `<span class="num">${ora}</span>` : ''); $('ip-tri').setAttribute('aria-label', ora ? `Avvisi, in corso: ${ora}` : 'Avvisi');
      $('ip-chi').innerHTML = `<b>${!chiusure ? 'Caricamento…' : !l.length ? 'Nessun avviso attivo' : `${ora} in corso${poi ? ` · ${poi} programmati` : ''}`}</b>${l.slice(0, 3).map(({ p }) => `<small>• ${esc(p.title)}${p.description ? ' — ' + esc(p.description) : ''}</small>`).join('')}`;
      $('ip-avv').innerHTML = l.map(({ p, st }, i) => `<div class="carta"><div class="fila" style="gap:8px"><span class="stato${st === 'upcoming' ? ' poi' : ''}">${st === 'upcoming' ? 'PROGRAMMATO' : 'IN CORSO'}</span><div><small>dal ${dataIt(p.startDate, p.startTime)} al ${dataIt(p.endDate, p.endTime)}${p.daily ? ', solo in quell\'orario ogni giorno' : ''}</small></div></div><b style="display:block;margin-top:8px">${esc(p.title)}</b>${esc(p.description)}<div class="destra"><button class="tasto testo" data-a="vedi" data-id="${i}">${ico('pin')}Vedi sulla mappa</button></div></div>`).join('')
        || `<div class="carta"><b>${chiusure ? 'Nessuna chiusura o divieto in corso' : 'Caricamento…'}</b><small>Quando il Comune pubblica un avviso lo trovi qui e sulla mappa.</small></div>`;
    }
    function disegnaNotifiche() {
      const serve = !nonOra && (IS_IOS && !IS_STANDALONE || SUPPORTS_PUSH && 'Notification' in window && Notification.permission === 'default'), installa = IS_IOS && !IS_STANDALONE;
      $('ip-notif').innerHTML = !serve ? '' : `<div class="carta"><div class="fila"><span style="color:var(--primary)">${ico('campana')}</span><div><b>Attiva le notifiche</b><small>${installa ? 'Su iPhone arrivano solo con CastelSafe nella schermata Home: ti mostriamo come fare.' : 'Per sapere subito di allerte, fiumi oltre soglia e chiusure.'}</small></div></div><div class="destra"><button class="tasto testo" data-a="nonora">Non ora</button><button class="tasto pieno" data-a="${installa ? 'intro' : 'attiva'}">${installa ? 'Come si fa' : 'Attiva'}</button></div></div>`;
    }
    function disegnaAccount() {
      const dentro = disegnaBarra(), b = $('btn-account'), io = $('ip-io');
      io.href = b.getAttribute('href'); io.classList.toggle('pr', !!dentro); io.innerHTML = ico('persona') + (b.classList.contains('nuovi') ? '<span class="num"></span>' : ''); io.setAttribute('aria-label', b.classList.contains('nuovi') ? 'Il tuo account, messaggi nuovi' : dentro ? 'Il tuo account' : 'Entra o crea un account');
      $('ip-nome').textContent = !dentro ? 'Entra o crea un account' : dentro.email ? dentro.nome || dentro.email : 'Super admin';
    }

    // ---------- collegamento ai dati che il sito carica già ----------
    const dopo = (nome, fai) => { const vecchia = window[nome]; window[nome] = function (...a) { const r = vecchia.apply(this, a); if (r?.then) r.then(() => fai(...a), () => {}); else fai(...a); return r; }; };
    dopo('renderAllerta', (d) => { if (d) { allerta = d; disegnaAllerta(); } });
    dopo('loadAllerta', () => disegnaAllerta());
    dopo('updateStationTrend', (stn, s) => { serie[stn.id] = s; disegnaSensori(); });
    dopo('renderWeatherButton', disegnaMeteo);
    dopo('renderClosureAlerts', (g) => { chiusure = g; disegnaChiusure(); });
    dopo('aggiornaAccount', disegnaAccount);

    // ---------- navigazione ----------
    function chiudiTutto() {
      document.querySelectorAll('.modal-overlay.open').forEach((m) => m.classList.remove('open'));
      $('notifications-menu').classList.remove('open'); toggleContactsMenu(false);
      if (currentId !== null) closePanel();
    }
    function mostra() {
      chiudiTutto();
      const k = ['sensori', 'mappa', 'opzioni', 'avvisi'].includes(scheda()) ? scheda() : 'home';
      document.querySelectorAll('.ip').forEach((v) => { v.classList.toggle('su', v.id === 'ip-' + k); });
      if (k === 'mappa') map.invalidateSize(); else $('ip-' + k).scrollTop = 0;
      disegnaAccount();
    }
    const vai = (k) => { if (scheda() === k) mostra(); else location.hash = k; };
    barra.addEventListener('click', (e) => { const a = e.target.closest('a.qui'); if (a) { e.preventDefault(); mostra(); } }); // di nuovo sulla scheda aperta: torna all'inizio
    addEventListener('hashchange', mostra);
    addEventListener('guida-chiusa', () => { disegnaSensori(); disegnaNotifiche(); }); // nella guida si scelgono le ★ e si attivano le notifiche

    const AZIONI = {
      contatti: () => toggleContactsMenu(true), guida: () => $('allerta-help-modal').classList.add('open'), meteo: () => openWeatherModal(),
      allerta: () => { if (allerta) $('allerta-modal').classList.add('open'); else loadAllerta(); },
      notifiche: () => toggleNotificationsMenu(), preferenze: () => openNotifPrefs(), intro: () => avviaWizard('intro'), diagnosi: () => openOsmDiagPanel(), condividi: () => shareCastelSafe(), info: () => $('info-modal').classList.add('open'),
      nonora: () => { nonOra = true; disegnaNotifiche(); }, attiva: async () => { await subscribeUser(); disegnaNotifiche(); },
      versione: async () => { $('ip-ver').textContent = 'Controllo in corso…'; await checkForAppUpdate(); $('ip-ver').textContent = $('update-check-status').textContent; },
      aggiorna: (b) => { b.disabled = true; return leggiMonitor().finally(() => { b.disabled = false; }); },
      stella: (b) => { const id = +b.dataset.id, l = memo('ip-preferite') || []; memo('ip-preferite', l.includes(id) ? l.filter((x) => x !== id) : [...l, id]); disegnaSensori(); $('ip-sens').querySelector(`.stella[data-id="${id}"]`).focus(); },
      stazione: async (b) => {
        const stn = STATIONS.find((s) => s.id === +b.dataset.id), t = b.dataset.t;
        const carica = loadStation(stn); openPanel(); await carica;
        if (!t || currentStnRef?.id !== stn.id) return;
        const i = currentSensors.findIndex((s) => s.type === t || (t === 'VVENTO' && s.isWindCombined) || (t.startsWith('PREC') && trendIsPrec(s)));
        if (i > 0) switchTab(i);
      },
      vedi: (b) => { const c = attive()[+b.dataset.id]; if (!c) return; vai('mappa'); map.fitBounds(L.geoJSON(c.f).getBounds(), { maxZoom: 16, padding: [40, 40], animate: false }); },
    };
    $('app').addEventListener('click', (e) => {
      const b = e.target.closest('.ip [data-a]'); if (!b) return;
      e.stopPropagation(); // il menu dei contatti si chiude a ogni tocco fuori
      AZIONI[b.dataset.a](b);
    });
    $('radar-toggle-btn').addEventListener('click', () => { if (radarActive) vai('mappa'); }); // il radar si vede sulla mappa

    disegnaAllerta(); disegnaSensori(); disegnaStazioni(); disegnaMeteo(); disegnaChiusure(); disegnaNotifiche(); mostra();
    leggiMonitor(); loadWeather().catch(() => {}); aggiornaAccount();
    setInterval(() => { if (!document.hidden) leggiMonitor(); }, 120000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) { leggiMonitor(); disegnaNotifiche(); } });
    if (!FERMI) setInterval(() => { // il giro si ferma se la riga ha il focus: ridisegnarla lo farebbe perdere
      if (document.hidden || !$('ip-home').classList.contains('su') || currentId !== null || $('ip-sens').contains(document.activeElement)) return;
      giro++; disegnaSensori();
    }, 3500);
  }
})();
