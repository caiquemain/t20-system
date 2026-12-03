(function () {
  const VERSION = (chrome?.runtime?.getManifest && chrome.runtime.getManifest().version) || '1.0.0';
  console.log('[bridge:t20] content script v' + VERSION + ' carregado em', location.href);

  // Anuncia presença e versão da extensão para o app React (sem injetar botão flutuante)
  document.documentElement.dataset.t20BridgeVersion = VERSION;
  const anunciarPronto = () => {
    window.postMessage({ type: 'T20_BRIDGE_READY', version: VERSION }, '*');
  };
  anunciarPronto();

  // --- PONTE REACT <-> EXTENSÃO ---
  window.addEventListener('message', (event) => {
    if (event.source !== window || !event.data) return;

    if (event.data.type === 'T20_BRIDGE_PING') {
      anunciarPronto();
      return;
    }

    if (event.data.type === 'T20_ENVIAR_FICHA_ROLL20') {
      const ficha = event.data.ficha;
      chrome.runtime.sendMessage({ type: 'FICHA_PARA_ROLL20', ficha }, (r) => {
        if (chrome.runtime.lastError) {
          window.postMessage({
            type: 'T20_RESPOSTA_FICHA_ROLL20',
            ok: false,
            err: chrome.runtime.lastError.message || 'Extensão sem conexão. Recarregue a página.',
          }, '*');
          return;
        }
        if (r && r.ok === false) {
          window.postMessage({
            type: 'T20_RESPOSTA_FICHA_ROLL20',
            ok: false,
            err: r.err || r.erro || 'Abra uma ficha de personagem no Roll20 primeiro.',
          }, '*');
          return;
        }
        const okRes = r?.results?.find(x => x.r?.ok)?.r;
        window.postMessage({
          type: 'T20_RESPOSTA_FICHA_ROLL20',
          ok: true,
          macros: okRes?.macros || 0,
        }, '*');
      });
      return;
    }

    if (event.data.type === 'T20_ENVIAR_AMEACA_ROLL20') {
      const ameaca = event.data.ameaca;
      chrome.runtime.sendMessage({ type: 'AMEACA_PARA_ROLL20', ameaca }, (resp) => {
        if (chrome.runtime.lastError) {
          window.postMessage({
            type: 'T20_RESPOSTA_ROLL20',
            ok: false,
            err: chrome.runtime.lastError.message || 'Extensão sem conexão. Recarregue a página.',
          }, '*');
          return;
        }
        window.postMessage({
          type: 'T20_RESPOSTA_ROLL20',
          ok: resp?.ok,
          err: resp?.err,
        }, '*');
      });
    }
  });
})();
