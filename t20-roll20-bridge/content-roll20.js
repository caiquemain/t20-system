(function () {
  console.log('[bridge:roll20] content script (isolated) v5 em', location.href);

  const charIdVisivel = (() => {
    const m = location.pathname.match(/\/editor\/character\/[^/]+\/([^/]+)/);
    if (m) return m[1];
    const iframe = document.querySelector('iframe[name^="iframe_"]');
    if (iframe) return iframe.name.replace('iframe_', '');
    return null;
  })();

  const pedirExec = (payload, tipo) => {
    const msg = tipo === 'ameaca'
      ? { type: 'EXEC_MAIN_AMEACA', ameaca: payload }
      : { type: 'EXEC_MAIN', ficha: payload };
    chrome.runtime.sendMessage(msg, r => console.log('[bridge:roll20] resultado MAIN world:', r));
  };

  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg.type === 'PREENCHER') {
      pedirExec(msg.ficha, 'pj');
      sendResponse({ ok: true, delegated: 'MAIN world' });
    }
    if (msg.type === 'PREENCHER_AMEACA') {
      pedirExec(msg.ameaca, 'ameaca');
      sendResponse({ ok: true, delegated: 'MAIN world' });
    }
  });

  // Aba aberta depois do envio: respeita ponteTipo ('pj' ou 'ameaca')
  chrome.storage.local.get(['pontePendente', 'ponteTipo'], r => {
    if (r.pontePendente && charIdVisivel) {
      const tipo = r.ponteTipo || 'pj';
      console.log('[bridge:roll20] payload pendente (' + tipo + ') + ficha detectada -> executando');
      pedirExec(r.pontePendente, tipo);
    }
  });
})();
