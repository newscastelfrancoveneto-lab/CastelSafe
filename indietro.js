// "Indietro" riporta sempre da dove si è partiti. Vale per index.html, account.html e admin.html:
// - i link con data-indietro tornano alla pagina precedente; il loro href serve solo se non ce n'è una di CastelSafe;
// - nella pagina principale il tasto o il gesto indietro del telefono chiude la finestra aperta, invece di uscire.
(function () {
  const ricorda = (n) => { try { if (n === undefined) return +sessionStorage.getItem('passo') || 0; sessionStorage.setItem('passo', n); } catch (e) { return 0; } };
  // ogni voce della cronologia sa quante pagine di CastelSafe ha prima di sé
  function segna(interna) {
    const n = history.state?.passo ?? (interna ? ricorda() + 1 : 0);
    if (history.state?.passo == null) history.replaceState({ ...history.state, passo: n }, '');
    ricorda(n);
  }
  segna(history.length > 1 && document.referrer.startsWith(location.origin + '/')); // in una scheda nuova non c'è niente prima
  window.sostituisciPagina = (url) => { ricorda((history.state?.passo ?? ricorda()) - 1); location.replace(url); }; // la nuova pagina prende il posto di questa
  addEventListener('hashchange', () => segna(true));
  addEventListener('popstate', () => { if (history.state?.passo != null) ricorda(history.state.passo); });
  addEventListener('pageshow', (e) => { if (e.persisted) segna(true); });

  document.addEventListener('click', (e) => {
    const a = e.target.closest?.('a[data-indietro]');
    if (!a || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || !(history.state?.passo ?? ricorda())) return;
    e.preventDefault(); history.back();
  });

  // ---------- finestre della pagina principale ----------
  document.addEventListener('DOMContentLoaded', () => {
    if (!document.getElementById('map') || !document.getElementById('panel')) return;
    const aperta = (el) => el.id === 'panel' ? !el.classList.contains('hidden-desktop') : el.classList.contains('open');
    const chiudi = (el) => { if (el.id === 'panel') closePanel(); else if (el.id === 'contacts-menu') toggleContactsMenu(false); else el.classList.remove('open'); };
    const tutte = [...document.querySelectorAll('.modal-overlay, #contacts-menu, #notifications-menu, #image-lightbox, #panel')];
    let pila = [], uscita = 0, attesa = null; // pila: finestre aperte, in ordine
    const livello = () => history.state?.strato || 0;
    const conta = () => { pila = pila.filter(aperta); tutte.forEach((el) => { if (aperta(el) && !pila.includes(el)) pila.push(el); }); return pila.length; };
    if (livello()) history.replaceState({ ...history.state, strato: 0 }, ''); // pagina ricaricata: le finestre non ci sono più
    const oss = new MutationObserver(() => {
      if (conta() > livello()) { const passo = (history.state?.passo ?? ricorda()) + 1; history.pushState({ passo, strato: pila.length }, ''); ricorda(passo); }
      clearTimeout(attesa); // chiusa dalla pagina: si toglie la sua voce, a meno che lo stesso tocco non porti altrove
      attesa = setTimeout(() => { if (conta() < livello() && Date.now() - uscita > 5000) history.back(); }, 60);
    });
    tutte.forEach((el) => oss.observe(el, { attributes: true, attributeFilter: ['class'] }));
    document.addEventListener('click', (e) => { const a = e.target.closest?.('a[href]'); if (a && /^http/.test(a.href) && a.target !== '_blank' && a.href.split('#')[0] !== location.href.split('#')[0]) uscita = Date.now(); }, true);
    addEventListener('pageshow', () => { uscita = 0; });
    addEventListener('popstate', () => {
      while (conta() > livello()) { const el = pila[pila.length - 1]; chiudi(el); if (aperta(el)) break; }
      if (conta() < livello()) history.back(); // voce di una finestra già chiusa
    });
  });
})();
