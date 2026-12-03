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

    const enviarParaBackground = (msg, replyType, formatOk) => {
      if (!chrome?.runtime?.id) {
        window.postMessage({
          type: replyType,
          ok: false,
          err: 'Extensão recarregada — dê F5 nesta página e tente novamente.',
        }, '*');
        return;
      }
      try {
        chrome.runtime.sendMessage(msg, (r) => {
          if (chrome.runtime.lastError) {
            window.postMessage({
              type: replyType,
              ok: false,
              err: chrome.runtime.lastError.message || 'Extensão sem conexão. Recarregue a página (F5).',
            }, '*');
            return;
          }
          if (!r || r.ok === false) {
            window.postMessage({
              type: replyType,
              ok: false,
              err: (r && (r.err || r.erro)) || 'Abra uma ficha de personagem no Roll20 primeiro.',
            }, '*');
            return;
          }
          window.postMessage({ type: replyType, ok: true, ...formatOk(r) }, '*');
        });
      } catch (e) {
        window.postMessage({
          type: replyType,
          ok: false,
          err: 'Extensão recarregada — dê F5 nesta página e tente novamente.',
        }, '*');
      }
    };

    if (event.data.type === 'T20_ENVIAR_FICHA_ROLL20') {
      enviarParaBackground(
        { type: 'FICHA_PARA_ROLL20', ficha: event.data.ficha },
        'T20_RESPOSTA_FICHA_ROLL20',
        (r) => ({ macros: r?.results?.find(x => x.r?.ok)?.r?.macros || 0 }),
      );
      return;
    }

    if (event.data.type === 'T20_ENVIAR_AMEACA_ROLL20') {
      enviarParaBackground(
        { type: 'AMEACA_PARA_ROLL20', ameaca: event.data.ameaca },
        'T20_RESPOSTA_ROLL20',
        () => ({}),
      );
    }
  });
})();
