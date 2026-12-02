(function () {
  console.log('[bridge:t20] content script v5 carregado em', location.href);
  if (document.getElementById('t20-bridge-btn')) return;

  const btn = document.createElement('button');
  btn.id = 't20-bridge-btn';
  btn.textContent = 'Enviar pro Roll20';
  btn.style.cssText = 'position:fixed;bottom:20px;right:20px;z-index:99999;padding:11px 16px;' +
    'background:#7b1fa2;color:#fff;border:1px solid #ce93d8;border-radius:8px;font-weight:bold;cursor:pointer;' +
    'box-shadow:0 4px 12px rgba(0,0,0,.45);font-size:13px;letter-spacing:0.3px;';
  document.body.appendChild(btn);

  const reset = (txt, ms) => {
    btn.textContent = txt;
    setTimeout(() => (btn.textContent = 'Enviar pro Roll20'), ms);
  };

  btn.onclick = async () => {
    const id = location.pathname.split('/').filter(Boolean).pop();
    if (!id || !location.pathname.includes('/ficha/')) {
      return alert('Abra uma ficha de personagem (/ficha/<id>) para enviar ao Roll20.');
    }
    btn.textContent = 'Buscando ficha...';
    try {
      const resp = await fetch(`http://localhost:8000/personagens/${id}`);
      if (!resp.ok) throw new Error('API respondeu ' + resp.status);
      const ficha = await resp.json();
      chrome.runtime.sendMessage({ type: 'FICHA_PARA_ROLL20', ficha }, (r) => {
        if (chrome.runtime.lastError) {
          console.error('[bridge:t20] erro sendMessage:', chrome.runtime.lastError.message);
          return reset('Extensão sem conexão', 4000);
        }
        if (r && r.ok === false) {
          const msgErro = r.err || r.erro || 'Abra uma ficha no Roll20 primeiro';
          alert('Roll20 Bridge: ' + msgErro);
          return reset('Erro: ' + msgErro, 5000);
        }
        const okRes = r?.results?.find(x => x.r?.ok)?.r;
        const infoMacros = okRes?.macros ? ` (${okRes.macros} macros)` : '';
        reset(`Enviada ao Roll20${infoMacros}`, 4000);
      });
    } catch (e) {
      console.error('[bridge:t20] erro fetch:', e);
      reset('Erro ao buscar ficha', 3500);
    }
  };
})();

// --- PONTE REACT <-> EXTENSÃO ---
window.addEventListener('message', (event) => {
  if (event.source !== window) return;

  if (event.data && event.data.type === 'T20_ENVIAR_AMEACA_ROLL20') {
    const ameaca = event.data.ameaca;
    chrome.runtime.sendMessage({ type: 'AMEACA_PARA_ROLL20', ameaca }, (resp) => {
      window.postMessage({ type: 'T20_RESPOSTA_ROLL20', ok: resp?.ok, err: resp?.err }, '*');
    });
  }
});
