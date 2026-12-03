(function () {
  if (window.__t20ManaWatcherInstalled) return;
  window.__t20ManaWatcherInstalled = true;

  console.log('[bridge:pm] auto-desconto de PM ativo no Roll20');

  const TOAST_CONTAINER_ID = 't20-pm-toast-container';

  function getToastContainer() {
    let el = document.getElementById(TOAST_CONTAINER_ID);
    if (!el) {
      el = document.createElement('div');
      el.id = TOAST_CONTAINER_ID;
      Object.assign(el.style, {
        position: 'fixed',
        right: '16px',
        bottom: '16px',
        zIndex: '999999',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
        pointerEvents: 'none',
        fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif',
      });
      document.body.appendChild(el);
    }
    return el;
  }

  function showToast({ text, variant = 'ok', onUndo = null, durationMs = 8000 }) {
    const container = getToastContainer();
    const toast = document.createElement('div');
    const isWarn = variant === 'warn';
    Object.assign(toast.style, {
      pointerEvents: 'auto',
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      padding: '10px 14px',
      borderRadius: '8px',
      background: isWarn ? 'rgba(120, 53, 15, 0.95)' : 'rgba(24, 24, 32, 0.95)',
      color: '#f8fafc',
      border: isWarn ? '1px solid #f59e0b' : '1px solid #7c3aed',
      boxShadow: '0 8px 24px rgba(0, 0, 0, 0.45)',
      fontSize: '13px',
      lineHeight: '1.35',
      maxWidth: '340px',
      transition: 'opacity 0.2s ease',
    });

    const msgSpan = document.createElement('span');
    msgSpan.textContent = text;
    msgSpan.style.flex = '1';
    toast.appendChild(msgSpan);

    let timer = null;
    const dismiss = () => {
      if (timer) clearTimeout(timer);
      toast.style.opacity = '0';
      setTimeout(() => { try { toast.remove(); } catch (e) {} }, 220);
    };

    if (typeof onUndo === 'function') {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = 'Desfazer';
      Object.assign(btn.style, {
        background: '#7c3aed',
        color: '#ffffff',
        border: 'none',
        borderRadius: '5px',
        padding: '4px 9px',
        fontSize: '12px',
        fontWeight: '600',
        cursor: 'pointer',
        whiteSpace: 'nowrap',
      });
      btn.addEventListener('click', () => {
        btn.disabled = true;
        try {
          const undoMsg = onUndo();
          msgSpan.textContent = undoMsg || 'Desconto de PM desfeito.';
          btn.remove();
          if (timer) clearTimeout(timer);
          timer = setTimeout(dismiss, 2500);
        } catch (e) {
          console.warn('[bridge:pm] erro ao desfazer:', e);
        }
      });
      toast.appendChild(btn);
    }

    container.appendChild(toast);
    timer = setTimeout(dismiss, durationMs);
  }

  function findCharacterByName(charName) {
    const chars = window.Campaign?.characters?.models;
    if (!chars || !chars.length) return null;
    const target = String(charName || '').trim();
    if (!target) return null;
    const exact = chars.find(ch => String(ch.get('name') || '').trim() === target);
    if (exact) return exact;
    const low = target.toLowerCase();
    return chars.find(ch => String(ch.get('name') || '').trim().toLowerCase() === low) || null;
  }

  async function ensureAttribsLoaded(character) {
    if (!character.attribs) return;
    if (!character.attribs.models || character.attribs.models.length === 0) {
      await new Promise(res => {
        try {
          character.attribs.fetch({ success: res, error: res });
        } catch (e) {
          res();
        }
      });
    }
  }

  function getAttrModel(character, attrName) {
    return character.attribs.models.find(a => a.get('name') === attrName) || null;
  }

  function saveAttrValue(character, attrName, value) {
    const strVal = String(value);
    const existing = getAttrModel(character, attrName);
    if (existing) {
      existing.save({ current: strVal });
    } else {
      character.attribs.create({ name: attrName, current: strVal });
    }
  }

  function extrairCustoCard(msgNode) {
    // Apenas rolagens feitas pelo próprio usuário (evita desconto duplicado na mesa)
    if (!msgNode || !msgNode.classList) return null;
    if (!msgNode.classList.contains('you')) return null;
    if (msgNode.classList.contains('whisper')) return null;

    const tpl = msgNode.querySelector('.sheet-rolltemplate-default');
    if (!tpl) return null;

    const caption = tpl.querySelector('caption');
    if (!caption) return null;
    const headerText = String(caption.textContent || '').trim();
    const mHeader = headerText.match(/^(.+?)\s+—\s+(.+)$/);
    if (!mHeader) return null;

    const charName = mHeader[1].trim();
    const actionLabel = mHeader[2].trim();

    let custo = 0;
    const rows = tpl.querySelectorAll('tr');
    for (const tr of rows) {
      const tds = tr.querySelectorAll('td');
      if (tds.length < 2) continue;
      const key = String(tds[0].textContent || '').trim().toLowerCase();
      if (key === 'custo' || key === 'custo:' || key === 'custo pm') {
        const valText = String(tds[1].textContent || '').trim();
        const mPm = valText.match(/(-?\d+)\s*PM\b/i);
        if (mPm) {
          custo = parseInt(mPm[1], 10);
          break;
        }
      }
    }

    if (!Number.isFinite(custo) || custo <= 0) return null;
    return { charName, actionLabel, custo };
  }

  async function processarMensagemChat(msgNode) {
    if (!msgNode || msgNode.nodeType !== 1) return;
    if (msgNode.dataset && msgNode.dataset.t20PmChecked === '1') return;
    if (msgNode.dataset) msgNode.dataset.t20PmChecked = '1';

    const info = extrairCustoCard(msgNode);
    if (!info) return;

    const character = findCharacterByName(info.charName);
    if (!character || !character.attribs) return;

    await ensureAttribsLoaded(character);

    const manaModel = getAttrModel(character, 'mana');
    const tempModel = getAttrModel(character, 'manatemp');
    const manaAtual = parseInt(manaModel?.get('current'), 10) || 0;
    const tempAtual = parseInt(tempModel?.get('current'), 10) || 0;
    const totalDisp = manaAtual + tempAtual;

    if (totalDisp < info.custo) {
      showToast({
        variant: 'warn',
        text: `${info.charName}: PM insuficiente (precisa ${info.custo} PM, tem ${totalDisp} PM)`,
        durationMs: 6000,
      });
      return;
    }

    // Regra de T20: PM temporários (manatemp) são gastos antes dos PM normais (mana)
    const gastoTemp = Math.min(tempAtual, info.custo);
    const gastoMana = info.custo - gastoTemp;
    const novoTemp = tempAtual - gastoTemp;
    const novoMana = manaAtual - gastoMana;

    if (gastoTemp > 0) saveAttrValue(character, 'manatemp', novoTemp);
    if (gastoMana > 0) saveAttrValue(character, 'mana', novoMana);

    const detalhe = gastoTemp > 0
      ? (gastoMana > 0
        ? `temp -${gastoTemp}, PM ${manaAtual} → ${novoMana}`
        : `temp ${tempAtual} → ${novoTemp}`)
      : `${manaAtual} → ${novoMana}`;

    showToast({
      variant: 'ok',
      text: `${info.charName}: -${info.custo} PM (${detalhe})`,
      durationMs: 8000,
      onUndo: () => {
        if (gastoTemp > 0) saveAttrValue(character, 'manatemp', tempAtual);
        if (gastoMana > 0) saveAttrValue(character, 'mana', manaAtual);
        return `${info.charName}: +${info.custo} PM restaurados (${manaAtual} PM)`;
      },
    });
  }

  function iniciarObserver() {
    const chatContent = document.querySelector('#textchat .content');
    if (!chatContent) return false;

    // Marca mensagens históricas já presentes no chat para não descontar ao recarregar a aba
    chatContent.querySelectorAll('.message').forEach(el => {
      if (el.dataset) el.dataset.t20PmChecked = '1';
    });

    const observer = new MutationObserver((mutations) => {
      for (const mut of mutations) {
        mut.addedNodes.forEach(node => {
          if (node.nodeType !== 1) return;
          if (node.classList && node.classList.contains('message')) {
            processarMensagemChat(node);
          } else if (node.querySelectorAll) {
            node.querySelectorAll('.message').forEach(m => processarMensagemChat(m));
          }
        });
      }
    });

    observer.observe(chatContent, { childList: true });
    console.log('[bridge:pm] observador de chat conectado');
    return true;
  }

  // Exposto para testes unitários/smoke tests
  window.__t20ProcessarMensagemChat = processarMensagemChat;

  if (!iniciarObserver()) {
    let tentativas = 0;
    const interval = setInterval(() => {
      tentativas++;
      if (iniciarObserver() || tentativas >= 60) {
        clearInterval(interval);
      }
    }, 500);
  }
})();
