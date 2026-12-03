console.log('[bridge:bg] service worker v5 (PJ + Ameaças + Macros/Token Actions)');

// =====================================================================
// FUNÇÃO DE PREENCHIMENTO (PJ e AMEAÇA) + MACROS / TOKEN ACTIONS
// Executada no MAIN world do Roll20 via chrome.scripting.executeScript
// =====================================================================
async function fillRoll20(ficha, isMenace = false) {
  try {
  const findCharId = () => {
    const m = location.pathname.match(/\/editor\/character\/[^/]+\/([^/]+)/);
    if (m) return decodeURIComponent(m[1]);
    const iframe = document.querySelector('iframe[name^="iframe_"]');
    if (iframe) return iframe.name.replace('iframe_', '');
    const el = document.querySelector('[data-characterid]');
    if (el) return el.getAttribute('data-characterid');
    return null;
  };
  const charId = findCharId();
  if (!charId) return { ok: false, err: 'characterId não encontrado nesta janela' };

  for (let i = 0; i < 100 && !window.Campaign; i++) await new Promise(r => setTimeout(r, 100));
  if (!window.Campaign) return { ok: false, err: 'window.Campaign indisponível' };
  const character = window.Campaign.characters.get(charId);
  if (!character) return { ok: false, err: 'personagem não está no Campaign desta janela' };

  await new Promise(res => character.attribs.fetch({ success: res, error: res }));
  const byName = {};
  character.attribs.models.forEach(a => { byName[a.get('name')] = a; });

  let n = 0;
  const setAttr = (name, current) => {
    const v = String(current ?? '');
    if (byName[name]) byName[name].save({ current: v });
    else byName[name] = character.attribs.create({ name, current: v });
    n++;
  };

  const generateUUID = () => {
    const source = '-0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz';
    const getFirstPart = (part, seed) => seed === 0 ? `-${part}` : getFirstPart(`${source.charAt(seed % 64)}${part}`, Math.floor(seed / 64));
    const getSecondPart = (part, size) => part.length === size ? part : getSecondPart(`${part}${source.charAt(Math.floor(64 * Math.random()))}`, size);
    return `${getFirstPart('', new Date().getTime())}${getSecondPart('', 12)}`;
  };
  const rowIdsOf = group => {
    const ids = new Set();
    const re = new RegExp('^' + group + '_([^_]+)_');
    Object.keys(byName).forEach(name => { const m = name.match(re); if (m) ids.add(m[1]); });
    return [...ids];
  };
  const clearGroup = group => {
    rowIdsOf(group).forEach(id => {
      Object.keys(byName).filter(name => name.startsWith(group + '_' + id + '_')).forEach(name => {
        try { byName[name].destroy(); } catch (e) {}
        delete byName[name];
      });
    });
  };
  const addRow = (group, fields) => {
    const id = generateUUID().replace(/_/g, 'Z');
    Object.entries(fields).forEach(([k, v]) => setAttr(`${group}_${id}_${k}`, v));
  };

  // Helper: inline rolls em descrições
  const inlineRolls = txt => String(txt || '').replace(/(\d+d\d+(?:\s*[+-]\s*\d+)?)/gi, '[[$1]]');

  // Helper: garante que a URL de GIF renderize como imagem animada no chat do Roll20
  const formatarGifRoll20 = rawUrl => {
    const u = String(rawUrl || '').trim();
    if (!u || !/^https?:\/\//i.test(u)) return '';
    const semQuery = u.split(/[?#]/)[0].toLowerCase();
    const temExt = /\.(gif|png|jpg|jpeg|webp)$/i.test(semQuery);
    const urlFinal = temExt ? u : `${u}#.gif`;
    return `[gif](${urlFinal})`;
  };

  // Helper: sanitiza rótulos [Tag] usados dentro de inline rolls [[...]]
  const sanitizarTag = txt => String(txt || '').replace(/[\[\]{}|]/g, '').trim().slice(0, 28);

  // Helper: destaca valores numéricos de bônus/penalidades (+2, -1) em [[+2]] na linha Fontes
  const destacarBonusInline = txt =>
    String(txt || '').replace(/([+-]\d+)(?=\s*(?:\/dado|PM|\)|$|\s|·))/gi, '[[$1]]');

  // Helper: separa dano como "1d8+1d6+3" em { dadoBase, dadoExtra, bonusFixo }
  const parseDano = raw => {
    const limpo = String(raw || '').replace(/\s+/g, '');
    if (!limpo || limpo === '-') return { dadoBase: '', dadoExtra: '', bonusFixo: 0 };
    const tokens = limpo.match(/[+-]?[^+-]+/g) || [];
    let dadoBase = '';
    const extras = [];
    let bonusFixo = 0;
    tokens.forEach(tok => {
      if (/d/i.test(tok)) {
        const semSinal = tok.replace(/^\+/, '');
        if (!dadoBase) dadoBase = semSinal;
        else extras.push(semSinal);
      } else {
        const num = parseInt(tok, 10);
        if (!Number.isNaN(num)) bonusFixo += num;
      }
    });
    return { dadoBase, dadoExtra: extras.join('+'), bonusFixo };
  };

  // Helper: parseia "19/x3", "18", "x3" -> { margem, mult }
  const parseCritico = raw => {
    const crit = String(raw || '');
    let margem = 20, mult = 2;
    if (crit.includes('/')) {
      const [m, x] = crit.split('/');
      if (m && !Number.isNaN(parseInt(m, 10))) margem = parseInt(m, 10);
      if (x) mult = parseInt(x.replace(/[^0-9]/g, ''), 10) || 2;
    } else if (crit.toLowerCase().startsWith('x')) {
      mult = parseInt(crit.replace(/[^0-9]/g, ''), 10) || 2;
    } else if (crit && !Number.isNaN(parseInt(crit, 10))) {
      margem = parseInt(crit, 10);
    }
    return { margem, mult };
  };

  // Helper: multiplica dado base no crítico ("1d8" * 3 -> "3d8")
  const multiplicarDado = (dado, mult) => {
    const m = String(dado || '').match(/^(\d+)d(\d+)$/i);
    if (!m) return dado;
    return `${parseInt(m[1], 10) * Math.max(2, mult)}d${m[2]}`;
  };

  // Helper: gerencia Chat Menu único (T20-Menu) + submenu T20-Pericias em character.abilities
  // e mantém apenas 1 macro global (T20-Menu -> %{selected|T20-Menu}) na aba Coleção > Macros
  const BRIDGE_TAG = '[T20-BRIDGE]';
  let macrosCriadas = 0;
  const slugifyMacro = str =>
    String(str || '')
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-zA-Z0-9]+/g, '')
      .slice(0, 28) || 'Macro';

  const escapeBtnLabel = str =>
    String(str || '')
      .replace(/[\[\]|]/g, '')
      .trim() || 'Ação';

  const syncAbilities = async (macros, nomePersonagem, opts = {}) => {
    const periciasTreinadas = opts.periciasTreinadas || [];
    const whisperPrefix = isMenace ? '/w gm' : '/w "@{character_name}"';

    // 1. Character Abilities (somente T20-Menu fica como Token Action; demais ficam ocultas na ficha)
    if (character.abilities) {
      await new Promise(res => character.abilities.fetch({ success: res, error: res }));
      const antigas = character.abilities.models.filter(ab =>
        String(ab.get('description') || '').includes(BRIDGE_TAG)
      );
      antigas.forEach(ab => { try { ab.destroy(); } catch (e) {} });

      const usedNames = new Set(['T20-Menu', 'T20-Pericias']);
      const makeUniqueName = (prefix, rawLabel) => {
        const base = `${prefix}-${slugifyMacro(rawLabel)}`;
        let candidate = base;
        let idx = 2;
        while (usedNames.has(candidate)) {
          candidate = `${base}_${idx++}`;
        }
        usedNames.add(candidate);
        return candidate;
      };

      const secoes = {
        teste: [],
        ataque: [],
        magia: [],
        especial: [],
      };

      const criarAbility = (name, action, istokenaction = false) => {
        try {
          character.abilities.create({
            name,
            action,
            istokenaction,
            description: BRIDGE_TAG,
          });
          macrosCriadas++;
        } catch (e) {}
      };

      macros.forEach(m => {
        let cat = m.category;
        let label = m.label || m.name || 'Ação';
        if (!cat) {
          if (/^Atq:\s*/i.test(m.name)) {
            cat = 'ataque';
            label = m.name.replace(/^Atq:\s*/i, '');
          } else if (/^Magia:\s*/i.test(m.name)) {
            cat = 'magia';
            label = m.name.replace(/^Magia:\s*/i, '');
          } else if (['Iniciativa', 'Fortitude', 'Reflexos', 'Vontade', 'Percepção'].includes(m.name)) {
            cat = 'teste';
          } else {
            cat = 'especial';
          }
        }
        const prefixMap = {
          teste: 'T20-Teste',
          ataque: 'T20-Atq',
          magia: 'T20-Magia',
          especial: 'T20-Esp',
        };
        const abName = makeUniqueName(prefixMap[cat] || 'T20-Acao', label);
        criarAbility(abName, m.action, false);
        const btn = `[${escapeBtnLabel(label)}](~${charId}|${abName})`;
        (secoes[cat] || secoes.especial).push(btn);
      });

      // Submenu de Perícias Treinadas (T20-Pericias)
      const botoesPericias = [];
      periciasTreinadas.forEach(per => {
        const abName = makeUniqueName('T20-Per', per.nome);
        criarAbility(abName, per.action, false);
        const sinal = per.total >= 0 ? `+${per.total}` : `${per.total}`;
        const labelBtn = `${per.nome} (${sinal})`;
        botoesPericias.push(`[${escapeBtnLabel(labelBtn)}](~${charId}|${abName})`);
      });

      if (botoesPericias.length) {
        const periciasAction =
          `${whisperPrefix} &{template:default} {{name=@{character_name} — Perícias Treinadas}}` +
          ` {{Perícias=${botoesPericias.join(' ')}}}` +
          ` {{Voltar=[← Menu Principal](~${charId}|T20-Menu)}}`;
        criarAbility('T20-Pericias', periciasAction, false);
      }

      // Menu Principal (T20-Menu) — única Token Action no topo do token
      const menuPartes = [
        `${whisperPrefix} &{template:default} {{name=@{character_name} — Menu T20}}`,
      ];
      if (secoes.teste.length) menuPartes.push(`{{Testes=${secoes.teste.join(' ')}}}`);
      if (secoes.ataque.length) menuPartes.push(`{{Ataques=${secoes.ataque.join(' ')}}}`);
      if (secoes.magia.length) menuPartes.push(`{{Magias=${secoes.magia.join(' ')}}}`);
      if (secoes.especial.length) menuPartes.push(`{{Especiais=${secoes.especial.join(' ')}}}`);
      if (botoesPericias.length) {
        menuPartes.push(`{{Perícias=[Abrir Perícias Treinadas (${botoesPericias.length})](~${charId}|T20-Pericias)}}`);
      }

      criarAbility('T20-Menu', menuPartes.join(' '), true);
    }

    // 2. Aba Macros global (Coleção > Macros): mantém APENAS 1 macro universal (T20-Menu)
    //    e limpa automaticamente macros antigos gerados por versões anteriores do bridge
    try {
      const players = window.Campaign?.players;
      const myPlayer =
        (window.d20_player_id && players?.get(window.d20_player_id)) ||
        players?.models?.find(p => p.macros) ||
        null;
      if (myPlayer && myPlayer.macros) {
        const LEGACY_ACTION_RE = /^&\{template:default\}\s*\{\{name=@\{[^|}]+\|character_name\}\s*—\s/;
        const antigasBridge = myPlayer.macros.models.filter(mc => {
          const action = String(mc.get('action') || '');
          const name = String(mc.get('name') || '');
          return LEGACY_ACTION_RE.test(action) || name === 'T20-Menu';
        });
        const idsRemovidos = new Set(antigasBridge.map(mc => mc.id).filter(Boolean));
        antigasBridge.forEach(mc => { try { mc.destroy(); } catch (e) {} });

        const menuGlobal = myPlayer.macros.create({
          name: 'T20-Menu',
          action: '%{selected|T20-Menu}',
          visibleto: 'all',
          istokenaction: false,
        });

        if (menuGlobal && menuGlobal.id && typeof myPlayer.get === 'function') {
          const antigaBar = String(myPlayer.get('macrobar') || '')
            .split(',')
            .filter(Boolean)
            .filter(entry => !idsRemovidos.has(entry.split('|')[1]));
          const entryMenu = `${myPlayer.id}|${menuGlobal.id}`;
          if (!antigaBar.includes(entryMenu)) antigaBar.push(entryMenu);
          myPlayer.save({ macrobar: antigaBar.join(',') });
        }
      }
    } catch (e) {
      console.warn('[bridge:bg] aviso ao sincronizar player.macros:', e);
    }
  };

  const TAM = { 'Minúsculo': '5', 'Pequeno': '2', 'Médio': '0', 'Grande': '-2', 'Enorme': '-5', 'Colossal': '-10' };
  const PERICIA_ATQ = {
    'Luta': '@{lutatotal}+@{condicaomodataquecc}+@{condicaomodataque}',
    'Pontaria': '@{pontariatotal}+@{condicaomodataquedis}+@{condicaomodataque}',
    'Atuação': '@{atuacaototal}+@{condicaomodataquecc}+@{condicaomodataque}',
  };

  const macrosParaCriar = [];

  if (isMenace) {
    // ── Lógica para AMEAÇA (Mapeada para Ficha de Jogador) ──
    setAttr('cstype', 0);
    setAttr('character_name', ficha.nome || '');
    setAttr('trace', `${ficha.tipo || ''}${ficha.subtipo ? ' (' + ficha.subtipo + ')' : ''}`);
    setAttr('tlevel', `ND ${ficha.nd ?? ''}`);
    const nivelNd = parseInt(ficha.nd, 10) || 1;
    setAttr('charnivel', nivelNd);
    setAttr('xp', 0);

    const at = ficha.atributos || {};
    const aFor = at.forca ?? 0, aDes = at.destreza ?? 0, aCon = at.constituicao ?? 0;
    const aInt = at.inteligencia ?? 0, aSab = at.sabedoria ?? 0, aCar = at.carisma ?? 0;
    setAttr('for', aFor); setAttr('des', aDes); setAttr('con', aCon);
    setAttr('int', aInt); setAttr('sab', aSab); setAttr('car', aCar);

    setAttr('vidatotal', ficha.pontos_de_vida ?? 0);
    setAttr('vida', ficha.pontos_de_vida ?? 0);
    setAttr('vidatemp', 0);
    setAttr('manatotal', ficha.pontos_de_mana ?? 0);
    setAttr('mana', ficha.pontos_de_mana ?? 0);
    setAttr('manatemp', 0);

    const defesaOutros = (ficha.defesa ?? 10) - 10 - aDes;
    setAttr('defesaoutros', defesaOutros);
    setAttr('modatributodefesa', 'des_mod');
    setAttr('defesaatributo', 1);

    setAttr('deslocamento', ficha.deslocamento || '9m');
    setAttr('tamanho', TAM[ficha.tamanho] ?? '0');

    const SKILL_SLUG = {
      'Acrobacia': 'acrobacia', 'Adestramento': 'adestramento', 'Atletismo': 'atletismo',
      'Atuação': 'atuacao', 'Cavalgar': 'cavalgar', 'Conhecimento': 'conhecimento',
      'Cura': 'cura', 'Diplomacia': 'diplomacia', 'Enganação': 'enganacao',
      'Fortitude': 'fortitude', 'Furtividade': 'furtividade', 'Guerra': 'guerra',
      'Iniciativa': 'iniciativa', 'Intimidação': 'intimidacao', 'Intuição': 'intuicao',
      'Investigação': 'investigacao', 'Jogatina': 'jogatina', 'Ladinagem': 'ladinagem',
      'Luta': 'luta', 'Misticismo': 'misticismo', 'Nobreza': 'nobreza',
      'Percepção': 'percepcao', 'Pilotagem': 'pilotagem', 'Pontaria': 'pontaria',
      'Reflexos': 'reflexos', 'Religião': 'religiao', 'Sobrevivência': 'sobrevivencia',
      'Vontade': 'vontade',
    };
    const DEFAULT_ATTR = {
      acrobacia: 'destreza', adestramento: 'carisma', atletismo: 'forca', atuacao: 'carisma', cavalgar: 'destreza',
      conhecimento: 'inteligencia', cura: 'sabedoria', diplomacia: 'carisma', enganacao: 'carisma', fortitude: 'constituicao',
      furtividade: 'destreza', guerra: 'inteligencia', iniciativa: 'destreza', intimidacao: 'carisma', intuicao: 'sabedoria',
      investigacao: 'inteligencia', jogatina: 'carisma', ladinagem: 'destreza', luta: 'forca', misticismo: 'inteligencia',
      nobreza: 'inteligencia', percepcao: 'sabedoria', pilotagem: 'destreza', pontaria: 'destreza', reflexos: 'destreza',
      religiao: 'sabedoria', sobrevivencia: 'sabedoria', vontade: 'sabedoria',
    };
    const modsAttr = { forca: aFor, destreza: aDes, constituicao: aCon, inteligencia: aInt, sabedoria: aSab, carisma: aCar };
    const metadeNivel = Math.floor(nivelNd / 2);
    const bonusTreino = nivelNd >= 15 ? 6 : nivelNd >= 7 ? 4 : 2;
    const periciasAmeacaMap = {};
    const periciasTreinadasAmeaca = [];

    // Zera perícias anteriores para evitar sobra de ficha antiga reutilizada
    Object.values(SKILL_SLUG).forEach(slug => {
      setAttr(`${slug}_treinada`, 0);
      setAttr(`${slug}outros`, 0);
    });

    const aplicarPericiaAmeaca = (slug, valorAlvo, treinada = 1) => {
      const attrKey = DEFAULT_ATTR[slug] || 'destreza';
      setAttr(`${slug}_treinada`, treinada ? 1 : 0);
      const esperado = metadeNivel + (modsAttr[attrKey] ?? 0) + (treinada ? bonusTreino : 0);
      setAttr(`${slug}outros`, Number(valorAlvo) - esperado);
    };

    // Campos de topo da Ameaça (Iniciativa, Fortitude, Reflexos, Vontade, Percepção)
    const TOPO_PERICIAS = [
      ['iniciativa', 'Iniciativa'],
      ['fortitude', 'Fortitude'],
      ['reflexos', 'Reflexos'],
      ['vontade', 'Vontade'],
      ['percepcao', 'Percepção'],
    ];
    TOPO_PERICIAS.forEach(([slug, nome]) => {
      if (ficha[slug] !== undefined && ficha[slug] !== null && ficha[slug] !== '') {
        const val = Number(ficha[slug]);
        if (!Number.isNaN(val)) {
          periciasAmeacaMap[nome] = val;
          aplicarPericiaAmeaca(slug, val, 1);
        }
      }
    });

    (ficha.pericias || []).forEach(p => {
      const bonusNum = Number(p.bonus ?? 0);
      periciasAmeacaMap[p.nome] = bonusNum;
      const slug = SKILL_SLUG[p.nome];
      const exprRoll = slug ? `@{${slug}total}` : `${bonusNum}`;
      periciasTreinadasAmeaca.push({
        nome: p.nome,
        total: bonusNum,
        action: `&{template:default} {{name=@{character_name} — ${p.nome}}} {{Teste=[[1d20 + ${exprRoll} + ?{Bônus|0}]]}}`,
      });
      if (!slug) return;
      aplicarPericiaAmeaca(slug, bonusNum, 1);
    });

    clearGroup('repeating_attacks');
    (ficha.ataques || []).forEach(a => {
      const margem = a.margem_critico ?? 20;
      const mult = a.multiplicador_critico ?? 2;
      const { dadoBase, dadoExtra, bonusFixo } = parseDano(a.dano);
      const periciaAtqNome = a.pericia || (a.modalidade === 'à distância' ? 'Pontaria' : 'Luta');
      const periciaAtqSlug = SKILL_SLUG[periciaAtqNome] || 'luta';
      const bonusPericia = periciasAmeacaMap[periciaAtqNome] !== undefined
        ? periciasAmeacaMap[periciaAtqNome]
        : (metadeNivel + (modsAttr[DEFAULT_ATTR[periciaAtqSlug] || 'forca'] ?? 0));
      const bonusTotal = parseInt(a.bonus_ataque, 10) || 0;
      addRow('repeating_attacks', {
        nomeataque: a.nome || '',
        bonusataque: bonusTotal - bonusPericia,
        danoataque: dadoBase || (a.dano || ''),
        dadoextraataque: dadoExtra,
        danoextraataque: bonusFixo,
        margemcriticoataque: margem,
        multiplicadorcriticoataque: mult,
        ataquetipodedano: a.tipo_dano || '',
        ataquealcance: a.alcance || '',
        ataquepericia: PERICIA_ATQ[periciaAtqNome] || PERICIA_ATQ['Luta'],
        ataquedescricao: inlineRolls(a.descricao),
      });

      // Macro de ataque da ameaça (no Roll20, cs>N significa >= N)
      const critExpr = dadoBase ? multiplicarDado(dadoBase, mult) + (dadoExtra ? `+${dadoExtra}` : '') + (bonusFixo ? (bonusFixo > 0 ? `+${bonusFixo}` : `${bonusFixo}`) : '') : '';
      const danoExpr = a.dano ? `[[${a.dano}]]` : '—';
      macrosParaCriar.push({
        name: `Atq: ${a.nome || 'Ataque'}`,
        action:
          `&{template:default} {{name=@{character_name} — ${a.nome || 'Ataque'}}}` +
          ` {{Acerto=[[1d20cs>${margem} + ${bonusTotal} + ?{Bônus|0}]]}}` +
          ` {{Dano=${danoExpr} ${a.tipo_dano || ''}}}` +
          (critExpr ? ` {{Crítico (${margem}/x${mult})=[[${critExpr}]]}}` : '') +
          (a.descricao ? ` {{Efeito=${inlineRolls(a.descricao)}}}` : ''),
      });
    });

    clearGroup('repeating_abilities');
    clearGroup('repeating_powers');
    (ficha.habilidades || []).forEach(h => {
      const rollsTxt = (h.rolls && h.rolls.length) ? '\n\n' + h.rolls.map(r => `[[${r}]]`).join(' ') : '';
      addRow('repeating_abilities', {
        nameability: h.nome || '',
        abilitydescription: inlineRolls(h.descricao || '') + rollsTxt,
        skillexecucao: h.tipo_acao || '',
        skillpm: h.custo_pm ?? '',
        skillfonte: 'Ameaça',
      });
      const custoPmHab = parseInt(h.custo_pm, 10) || 0;
      if (h.nome && custoPmHab > 0) {
        macrosParaCriar.push({
          category: 'especial',
          label: h.nome,
          name: h.nome,
          action:
            `&{template:default} {{name=@{character_name} — ${h.nome}}}` +
            (h.tipo_acao ? ` {{Ação=${h.tipo_acao}}}` : '') +
            ` {{Custo=${custoPmHab} PM}}` +
            (h.descricao ? ` {{Efeito=${inlineRolls(h.descricao)}}}` : ''),
        });
      }
    });

    for (let c = 1; c <= 5; c++) clearGroup('repeating_spells' + c);
    (ficha.magias || []).forEach(mg => {
      const circ = Math.min(Math.max(parseInt(mg.circulo, 10) || 1, 1), 5);
      addRow('repeating_spells' + circ, {
        namespell: mg.nome || '',
        spelltipo: mg.escola || mg.tipo || '',
        spellexecucao: mg.execucao || '',
        spellalcance: mg.alcance || '',
        spellduracao: mg.duracao || '',
        spellalvoarea: mg.alvo || '',
        spellresistencia: mg.resistencia || '',
        spelldescription: inlineRolls(mg.descricao || ''),
      });
      if (mg.nome) {
        const custoPadrao = [0, 1, 3, 6, 10, 15][circ] || 1;
        const custoPm = parseInt(mg.custo_pm, 10) || custoPadrao;
        macrosParaCriar.push({
          category: 'magia',
          label: mg.nome,
          name: `Magia: ${mg.nome}`,
          action:
            `&{template:default} {{name=@{character_name} — Magia: ${mg.nome} (${circ}º Círculo)}}` +
            ` {{Escola=${mg.escola || mg.tipo || '—'}}} {{Execução=${mg.execucao || 'Padrão'}}}` +
            ` {{Alcance=${mg.alcance || '—'}}} {{Alvo/Área=${mg.alvo || '—'}}}` +
            ` {{Custo=${custoPm} PM}}` +
            (mg.resistencia ? ` {{Resistência=${mg.resistencia}}}` : '') +
            (mg.descricao ? ` {{Efeito=${inlineRolls(mg.descricao)}}}` : ''),
        });
      }
    });

    // Macros padrão da ameaça (resistências separadas para rolar individualmente)
    macrosParaCriar.unshift(
      {
        name: 'Iniciativa',
        action: '&{template:default} {{name=@{character_name} — Iniciativa}} {{Resultado=[[1d20 + @{iniciativatotal} + ?{Bônus|0} &{tracker}]]}}',
      },
      {
        name: 'Fortitude',
        action: '&{template:default} {{name=@{character_name} — Fortitude}} {{Teste=[[1d20 + @{fortitudetotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Reflexos',
        action: '&{template:default} {{name=@{character_name} — Reflexos}} {{Teste=[[1d20 + @{reflexostotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Vontade',
        action: '&{template:default} {{name=@{character_name} — Vontade}} {{Teste=[[1d20 + @{vontadetotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Percepção',
        action: '&{template:default} {{name=@{character_name} — Percepção}} {{Teste=[[1d20 + @{percepcaototal} + ?{Bônus|0}]]}}',
      },
    );

    try { if (ficha.nome) character.save({ name: ficha.nome }); } catch (e) {}
    await syncAbilities(macrosParaCriar, ficha.nome || 'Ameaca', { periciasTreinadas: periciasTreinadasAmeaca });
  } else {
    // ── Lógica Completa para PERSONAGEM (PJ) ──
    const c = ficha.cabecalho || {}, a = ficha.atributos || {}, s = ficha.status || {};
    const classes = ficha.classes || [];
    const nivelTotal = Math.max(
      Number(c.nivel_total || 1),
      classes.reduce((acc, cl) => acc + Number(cl?.nivel || 0), 0) || 1,
    );
    const tlevelStr = classes
      .map(cl => `${cl.nome || ''}${cl.subclasse ? ` (${cl.subclasse})` : ''} ${cl.nivel || 1}`)
      .filter(Boolean)
      .join(' / ') || '1';

    setAttr('cstype', 0);
    setAttr('character_name', c.nome || '');
    setAttr('playername', c.jogador || '');
    setAttr('trace', c.raca || '');
    setAttr('torigin', c.origem || '');
    setAttr('tlevel', tlevelStr);
    setAttr('charnivel', nivelTotal);
    setAttr('xp', c.xp?.atual ?? 0);
    setAttr('divindade', c.deus || '');

    const aFor = a.forca ?? 0, aDes = a.destreza ?? 0, aCon = a.constituicao ?? 0;
    const aInt = a.inteligencia ?? 0, aSab = a.sabedoria ?? 0, aCar = a.carisma ?? 0;
    setAttr('for', aFor); setAttr('des', aDes); setAttr('con', aCon);
    setAttr('int', aInt); setAttr('sab', aSab); setAttr('car', aCar);

    setAttr('vidatotal', s.pv?.maximo ?? 0);
    setAttr('vida', s.pv?.atual ?? s.pv?.maximo ?? 0);
    setAttr('vidatemp', s.pv?.temporario ?? 0);
    setAttr('manatotal', s.pm?.maximo ?? 0);
    setAttr('mana', s.pm?.atual ?? s.pm?.maximo ?? 0);
    setAttr('manatemp', s.pm?.temporario ?? 0);
    setAttr('deslocamento', `${s.deslocamento ?? 9}m`);
    setAttr('tamanho', TAM[ficha.descricao?.tamanho] ?? '0');

    // Defesa, Armadura e Escudo
    const equips = ficha.inventario?.equipamentos || [];
    const armaduraEq = equips.find(eq => eq.equipado && (eq.tipo === 'Armadura') && !String(eq.nome || '').toLowerCase().includes('escudo'));
    const escudoEq = equips.find(eq => eq.equipado && String(eq.nome || '').toLowerCase().includes('escudo'));
    const detDef = s.defesa?.detalhes || {};
    const armDef = Number(detDef.armadura ?? 0);
    const escDef = Number(detDef.escudo ?? 0);
    const usaDes = Number(detDef.des_mod ?? 0) !== 0 || (!armaduraEq && aDes === 0);
    const defOutros = Number(s.defesa?.total ?? 10) - 10 - (usaDes ? aDes : 0) - armDef - escDef;

    setAttr('modatributodefesa', 'des_mod');
    setAttr('defesaatributo', usaDes ? 1 : 0);
    setAttr('defesaoutros', defOutros);
    setAttr('armadura1', armaduraEq ? armaduraEq.nome : '');
    setAttr('armaduradefesa1', armDef);
    setAttr('armadurapenalidade1', 0);
    setAttr('armadura2', escudoEq ? escudoEq.nome : '');
    setAttr('armaduradefesa2', escDef);
    setAttr('armadurapenalidade2', 0);

    // Proficiências e Anotações completas (RD, Imunidades, Sentidos, TC)
    const profsTxt = Array.isArray(s.proficiencias) ? s.proficiencias.join(', ') : (s.proficiencias || '');
    setAttr('proficiencias', profsTxt);

    const notasPartes = [];
    if (s.rd && s.rd.length) notasPartes.push(`Redução de Dano: ${s.rd.join(', ')}`);
    if (s.imunidades && s.imunidades.length) notasPartes.push(`Imunidades: ${s.imunidades.join(', ')}`);
    if (s.sentidos && s.sentidos.length) notasPartes.push(`Sentidos: ${s.sentidos.join(', ')}`);
    if (s.vulnerabilidades && s.vulnerabilidades.length) notasPartes.push(`Vulnerabilidades: ${s.vulnerabilidades.join(', ')}`);
    if (s.resistencia_magia) notasPartes.push(`Resistência a Magia: +${s.resistencia_magia}`);
    const din = ficha.inventario?.dinheiro || {};
    if ((din.tl ?? 0) > 0) notasPartes.push(`Tibares de Cobre (TC): ${din.tl}`);
    if (ficha.descricao?.anotacoes) notasPartes.push(ficha.descricao.anotacoes);
    if (ficha.descricao?.historia) notasPartes.push(ficha.descricao.historia);
    setAttr('charnotes', notasPartes.join('\n\n'));

    // Perícias (com bônus de treino por patamar: +2 / +4 / +6)
    const SKILL_MAP = {
      acrobacia: 'Acrobacia', adestramento: 'Adestramento', atletismo: 'Atletismo',
      atuacao: 'Atuação', cavalgar: 'Cavalgar', conhecimento: 'Conhecimento',
      cura: 'Cura', diplomacia: 'Diplomacia', enganacao: 'Enganação',
      fortitude: 'Fortitude', furtividade: 'Furtividade', guerra: 'Guerra',
      iniciativa: 'Iniciativa', intimidacao: 'Intimidação', intuicao: 'Intuição',
      investigacao: 'Investigação', jogatina: 'Jogatina', ladinagem: 'Ladinagem',
      luta: 'Luta', misticismo: 'Misticismo', nobreza: 'Nobreza',
      percepcao: 'Percepção', pilotagem: 'Pilotagem', pontaria: 'Pontaria',
      reflexos: 'Reflexos', religiao: 'Religião', sobrevivencia: 'Sobrevivência',
      vontade: 'Vontade',
    };
    const DEFAULT_ATTR = {
      acrobacia: 'destreza', adestramento: 'carisma', atletismo: 'forca',
      atuacao: 'carisma', cavalgar: 'destreza', conhecimento: 'inteligencia',
      cura: 'sabedoria', diplomacia: 'carisma', enganacao: 'carisma',
      fortitude: 'constituicao', furtividade: 'destreza', guerra: 'inteligencia',
      iniciativa: 'destreza', intimidacao: 'carisma', intuicao: 'sabedoria',
      investigacao: 'inteligencia', jogatina: 'carisma', ladinagem: 'destreza',
      luta: 'forca', misticismo: 'inteligencia', nobreza: 'inteligencia',
      percepcao: 'sabedoria', pilotagem: 'destreza', pontaria: 'destreza',
      reflexos: 'destreza', religiao: 'sabedoria', sobrevivencia: 'sabedoria',
      vontade: 'sabedoria',
    };
    const ATTR_OPT = {
      forca: '@{for_mod} + @{condicaoperfisico} + @{condicaocego}',
      destreza: '@{des_mod} + @{condicaoperfisico} + @{condicaocego}',
      constituicao: '@{con_mod} + @{condicaoperfisico}',
      inteligencia: '@{int_mod} + @{condicaopermental}',
      sabedoria: '@{sab_mod} + @{condicaopermental}',
      carisma: '@{car_mod} + @{condicaopermental}',
    };
    const modsAttr = { forca: aFor, destreza: aDes, constituicao: aCon, inteligencia: aInt, sabedoria: aSab, carisma: aCar };
    const metadeNivel = Math.floor(nivelTotal / 2);
    const bonusTreino = nivelTotal >= 15 ? 6 : nivelTotal >= 7 ? 4 : 2;
    const periciasNosso = ficha.pericias || {};
    const periciasTreinadasPJ = [];

    Object.entries(SKILL_MAP).forEach(([slug, nomeNosso]) => {
      const p = periciasNosso[nomeNosso];
      if (!p) return;
      const treino = (p.treino ?? 0) > 0 || p.treinado === true ? 1 : 0;
      const attrKey = p.atributo || DEFAULT_ATTR[slug];
      setAttr(slug + '_treinada', treino ? '1' : '0');
      setAttr(slug + 'atributo2', ATTR_OPT[attrKey] || ATTR_OPT[DEFAULT_ATTR[slug]]);
      const esperadoSheet = metadeNivel + (modsAttr[attrKey] ?? 0) + (treino ? bonusTreino : 0);
      setAttr(slug + 'outros', (p.total ?? 0) - esperadoSheet);
      if (treino) {
        periciasTreinadasPJ.push({
          nome: nomeNosso,
          total: Number(p.total ?? 0),
          action: `&{template:default} {{name=@{character_name} — ${nomeNosso}}} {{Teste=[[1d20 + @{${slug}total} + ?{Bônus|0}]]}}`,
        });
      }
    });

    // Ofícios (oficio / oficio2) e perícias extras (repeating_skills)
    const nomesPadrao = new Set(Object.values(SKILL_MAP));
    const extrasPericias = Object.entries(periciasNosso).filter(([nome]) => !nomesPadrao.has(nome));
    const oficios = extrasPericias.filter(([nome]) => nome.toLowerCase().startsWith('ofício') || nome.toLowerCase().startsWith('oficio'));
    const outrasExtras = extrasPericias.filter(([nome]) => !nome.toLowerCase().startsWith('ofício') && !nome.toLowerCase().startsWith('oficio'));

    oficios.slice(0, 2).forEach(([nomeOf, p], idx) => {
      const slug = idx === 0 ? 'oficio' : 'oficio2';
      const treino = (p.treino ?? 0) > 0 || p.treinado === true ? 1 : 0;
      const attrKey = p.atributo || 'inteligencia';
      const label = nomeOf.replace(/^Of[ií]cio\s*/i, '').replace(/^\((.*)\)$/, '$1').trim() || nomeOf;
      setAttr(slug + 'nome', label);
      setAttr(slug + '_treinada', treino ? '1' : '0');
      setAttr(slug + 'atributo2', ATTR_OPT[attrKey] || ATTR_OPT.inteligencia);
      const esperado = metadeNivel + (modsAttr[attrKey] ?? 0) + (treino ? bonusTreino : 0);
      setAttr(slug + 'outros', (p.total ?? 0) - esperado);
      if (treino) {
        periciasTreinadasPJ.push({
          nome: nomeOf,
          total: Number(p.total ?? 0),
          action: `&{template:default} {{name=@{character_name} — ${nomeOf}}} {{Teste=[[1d20 + @{${slug}total} + ?{Bônus|0}]]}}`,
        });
      }
    });

    clearGroup('repeating_skills');
    [...oficios.slice(2), ...outrasExtras].forEach(([nomeEx, p]) => {
      const treino = (p.treino ?? 0) > 0 || p.treinado === true ? 1 : 0;
      const attrKey = p.atributo || 'inteligencia';
      const esperado = metadeNivel + (modsAttr[attrKey] ?? 0) + (treino ? bonusTreino : 0);
      addRow('repeating_skills', {
        periciaextra: nomeEx,
        periciaextratreinada: treino ? '1' : '0',
        periciaextraatributo2: ATTR_OPT[attrKey] || ATTR_OPT.inteligencia,
        periciaextraoutros: (p.total ?? 0) - esperado,
      });
      if (treino) {
        const totalEx = Number(p.total ?? 0);
        periciasTreinadasPJ.push({
          nome: nomeEx,
          total: totalEx,
          action: `&{template:default} {{name=@{character_name} — ${nomeEx}}} {{Teste=[[1d20 + ${totalEx} + ?{Bônus|0}]]}}`,
        });
      }
    });

    // Ataques (repeating_attacks) — corrige delta de bônus (sem dobrar perícia!) e cria Token Actions
    const combate = ficha.combate || {};
    const queriesAtq = [];
    const queriesDano = [];
    if (combate.furia_calc?.bonus) {
      const b = combate.furia_calc.bonus;
      queriesAtq.push(`?{Fúria (Ataque)|Não,0|Sim (+${b}),${b}}`);
      queriesDano.push(`?{Fúria (Dano)|Não,0|Sim (+${b}),${b}}`);
    }
    if (combate.ataque_especial_calc?.max_bonus) {
      const opts = ['Não,0'];
      for (let b = 4; b <= combate.ataque_especial_calc.max_bonus; b += 4) {
        opts.push(`+${b} (${b / 4} PM),${b}`);
      }
      queriesAtq.push(`?{Ataque Especial (Atq)|${opts.join('|')}}`);
      queriesDano.push(`?{Ataque Especial (Dano)|${opts.join('|')}}`);
    }
    if (combate.paladino_calc?.golpe_divino_ataque) {
      const gdAtq = combate.paladino_calc.golpe_divino_ataque;
      const gdDano = combate.paladino_calc.golpe_divino_dano || '1d8';
      queriesAtq.push(`?{Golpe Divino (Atq)|Não,0|Sim (+${gdAtq}),${gdAtq}}`);
      queriesDano.push(`?{Golpe Divino (Dano)|Não,0|Sim (+${gdDano}),${gdDano}}`);
    }
    if (combate.marca_presa_calc?.dado) {
      const mp = combate.marca_presa_calc.dado;
      queriesDano.push(`?{Marca da Presa|Não,0|Sim (+${mp}),${mp}}`);
    }
    if (combate.ataque_furtivo_calc?.dados) {
      const af = combate.ataque_furtivo_calc.dados;
      queriesDano.push(`?{Ataque Furtivo|Não,0|Sim (+${af}),${af}}`);
    }

    const attackGifs = combate.attack_gifs || {};
    clearGroup('repeating_attacks');
    (combate.ataques || []).forEach(at => {
      // Magias (ex.: Curar Ferimentos, Bola de Fogo) não vão para a lista de ataques físicos,
      // a menos que peçam explicitamente rolagem de Luta ou Pontaria
      const ehMagia = at.fonte === 'Magia';
      const pedeAtaqueFisico = at.teste === 'Luta' || at.teste === 'Pontaria';
      if (ehMagia && !pedeAtaqueFisico) return;

      const { margem, mult } = parseCritico(at.critico);
      const { dadoBase, dadoExtra, bonusFixo } = parseDano(at.dano);
      const periciaNome = at.teste || 'Luta';
      const totalPericia = Number(periciasNosso[periciaNome]?.total ?? 0);
      const bonusTotal = parseInt(String(at.bonus_ataque || '0').replace('+', ''), 10) || 0;
      const deltaAtaque = bonusTotal - totalPericia;
      const gifAtqMd = formatarGifRoll20(attackGifs[at.nome]);

      addRow('repeating_attacks', {
        nomeataque: at.nome || '',
        bonusataque: deltaAtaque,
        danoataque: dadoBase || (at.dano || ''),
        dadoextraataque: dadoExtra,
        danoextraataque: bonusFixo,
        margemcriticoataque: margem,
        multiplicadorcriticoataque: mult,
        ataquetipodedano: at.tipo || '',
        ataquealcance: at.alcance || '',
        ataquepericia: PERICIA_ATQ[periciaNome] || PERICIA_ATQ['Luta'],
        ataquedescricao: (gifAtqMd ? `${gifAtqMd}\n` : '') + inlineRolls(at.especial || ''),
      });

      if (at.nome) {
        const periciaRef = periciaNome === 'Pontaria' ? '@{pontariatotal}' : periciaNome === 'Atuação' ? '@{atuacaototal}' : '@{lutatotal}';
        const tagPericia = sanitizarTag(periciaNome);
        const fontesAtq = (at.cd_fontes || []).filter(f => !String(f).startsWith('Total:'));
        const fontesDano = (at.dano_fontes || []).filter(f => !String(f).startsWith('Total:'));
        const fontesCrit = (at.critico_fontes || []).length > 2
          ? (at.critico_fontes || []).filter(f => !String(f).startsWith('Total:'))
          : [];

        const tagDeltaAtq = sanitizarTag(
          fontesAtq.filter(f => !f.startsWith(`${periciaNome}:`)).map(f => f.split(':')[0]).join('/') || 'Bônus'
        );
        const tagBonusDano = sanitizarTag(
          fontesDano.filter(f => !f.startsWith('Dado base') && !f.startsWith('Base')).map(f => f.split(':')[0]).join('/') || 'Bônus'
        );

        const extraAtqParts = [
          deltaAtaque ? (deltaAtaque > 0 ? `+ ${deltaAtaque}[${tagDeltaAtq}]` : `- ${Math.abs(deltaAtaque)}[${tagDeltaAtq}]`) : '',
          ...queriesAtq.map(q => `+ ${q}`),
          '+ ?{Bônus extra|0}[Extra]',
        ].filter(Boolean).join(' ');

        const eqArma = equips.find(e => e.equipado && e.nome === at.nome) || equips.find(e => e.nome === at.nome);
        const encsArma = new Set((eqArma && eqArma.encantos) || []);
        const ehLancinante = encsArma.has('Lancinante') || String(at.especial || '').includes('Lancinante');
        const ehDilacerante = !ehLancinante && (encsArma.has('Dilacerante') || String(at.especial || '').includes('Dilacerante'));

        // Constrói partes de dados extras com tags individuais de encantos (ex.: + 1d6[Flamejante]) — nunca multiplicados no crítico
        const extraDadosTagged = [];
        if (dadoExtra) {
          const encsDadoMap = [
            ['Flamejante', '1d6'],
            ['Congelante', '1d6'],
            ['Elétrica', '1d6'],
            ['Corrosiva', '1d6'],
            ['Cristalina', '1d6'],
            ['Tumular', '1d8'],
            ['Piedosa', '1d8'],
          ];
          const dadosTokens = dadoExtra.split('+').map(s => s.trim()).filter(Boolean);
          const usadosEnc = new Set();
          dadosTokens.forEach(tok => {
            const matchEnc = encsDadoMap.find(([n, d]) => encsArma.has(n) && d === tok && !usadosEnc.has(n));
            if (matchEnc) {
              usadosEnc.add(matchEnc[0]);
              extraDadosTagged.push(`+ ${tok}[${sanitizarTag(matchEnc[0])}]`);
            } else {
              extraDadosTagged.push(`+ ${tok}[Extra]`);
            }
          });
        }

        const danoFullParts = [
          dadoBase ? `${dadoBase}[Base]` : (at.dano !== '-' ? at.dano : ''),
          ...extraDadosTagged,
          bonusFixo ? (bonusFixo > 0 ? `+ ${bonusFixo}[${tagBonusDano}]` : `- ${Math.abs(bonusFixo)}[${tagBonusDano}]`) : '',
          ...queriesDano.map(q => `+ ${q}`),
        ].filter(Boolean).join(' ');

        const bonusCritParte = bonusFixo
          ? (ehLancinante
              ? (bonusFixo > 0 ? `+ (${bonusFixo}*${mult})[Lancinante x${mult}]` : `- (${Math.abs(bonusFixo)}*${mult})[Lancinante x${mult}]`)
              : (bonusFixo > 0 ? `+ ${bonusFixo}[${tagBonusDano}]` : `- ${Math.abs(bonusFixo)}[${tagBonusDano}]`))
          : '';

        const critFullParts = dadoBase
          ? [
              `${multiplicarDado(dadoBase, mult)}[Crítico x${mult}]`,
              ...extraDadosTagged,
              bonusCritParte,
              ehDilacerante ? '+ 10[Dilacerante]' : '',
              ...queriesDano.map(q => `+ ${q}`),
            ].filter(Boolean).join(' ')
          : '';

        const resumoFontes = [
          fontesAtq.length ? `Acerto: ${fontesAtq.map(destacarBonusInline).join(' · ')}` : '',
          fontesDano.length ? `Dano: ${fontesDano.map(destacarBonusInline).join(' · ')}` : '',
          fontesCrit.length ? `Crítico: ${fontesCrit.join(' · ')}` : '',
        ].filter(Boolean).join(' | ');

        macrosParaCriar.push({
          name: `Atq: ${at.nome}`,
          action:
            `&{template:default} {{name=@{character_name} — ${at.nome}}}` +
            (gifAtqMd ? ` {{=${gifAtqMd}}}` : '') +
            ` {{Acerto=[[1d20cs>${margem} + ${periciaRef}[${tagPericia}] ${extraAtqParts}]]}}` +
            (danoFullParts ? ` {{Dano=[[${danoFullParts}]] ${at.tipo || ''}}}` : '') +
            (critFullParts ? ` {{Crítico (${margem}/x${mult})=[[${critFullParts}]]}}` : '') +
            (at.alcance && at.alcance !== '-' ? ` {{Alcance=${at.alcance}}}` : '') +
            (resumoFontes ? ` {{Fontes=${resumoFontes}}}` : '') +
            (at.especial ? ` {{Especial=${inlineRolls(at.especial)}}}` : ''),
        });
      }
    });

    // Habilidades e Poderes (inclui o nível em que foi obtido)
    clearGroup('repeating_abilities');
    clearGroup('repeating_powers');
    (ficha.habilidades || []).forEach(h => {
      const nvTag = h.nivel_obtido != null ? `Nv ${h.nivel_obtido}` : '';
      const fonteFmt = [h.tipo || '', nvTag].filter(Boolean).join(' · ');
      const campos = {
        skillexecucao: h.execucao || '',
        skillpm: h.custo_pm ?? h.pm ?? '',
        skillfonte: fonteFmt,
      };
      const desc = inlineRolls(h.descricao || '');
      const nomeComNivel = nvTag ? `${h.nome || ''} (${nvTag})` : (h.nome || '');
      if ((h.tipo || '').includes('Poder')) {
        addRow('repeating_powers', { namepower: nomeComNivel, powerdescription: desc, ...campos });
      } else {
        addRow('repeating_abilities', { nameability: nomeComNivel, abilitydescription: desc, ...campos });
      }
    });

    // CD de Magias (attr_cdatributo + attr_cdoutros) — detecta se select usa '@{sab_mod}' ou 'sab_mod'
    if (Number(combate.circulo_maximo || 0) > 0 || (combate.magias || []).length > 0) {
      const classe0 = classes[0]?.nome || '';
      const sub0 = classes[0]?.subclasse || '';
      let cdAttrKey = 'int_mod';
      let cdAttrVal = aInt;
      if (['Clérigo', 'Druida', 'Frade', 'Caçador'].includes(classe0)) {
        cdAttrKey = 'sab_mod'; cdAttrVal = aSab;
      } else if (['Bardo', 'Paladino', 'Nobre', 'Bucaneiro'].includes(classe0) || (classe0 === 'Arcanista' && sub0 === 'Feiticeiro')) {
        cdAttrKey = 'car_mod'; cdAttrVal = aCar;
      }
      let cdAttrValue = `@{${cdAttrKey}}`;
      try {
        const selCd = document.querySelector('select[name="attr_cdatributo"]');
        if (selCd && selCd.options) {
          const optMatch = [...selCd.options].find(o => String(o.value || '').includes(cdAttrKey));
          if (optMatch) cdAttrValue = optMatch.value;
        }
      } catch (e) {}
      setAttr('cdatributo', cdAttrValue);
      const cdBaseSheet = 10 + metadeNivel + cdAttrVal;
      setAttr('cdoutros', Number(combate.cd_magias ?? cdBaseSheet) - cdBaseSheet);
    }

    // Magias (repeating_spells1..5) + Macros dedicadas de Magia (com fontes de bônus/reduções e sem rolagem de ataque desnecessária)
    const spellConfigs = combate.spell_configs || {};
    const ataquesMagiaPorNome = {};
    (combate.ataques || []).forEach(at => {
      if (at.fonte === 'Magia' || at.cura_bonus_fixo || at.cura_bonus_por_dado) {
        ataquesMagiaPorNome[at.nome] = at;
      }
    });

    const cdFontesLista = (combate.cd_magias_calc?.fontes || []).map(f => `${f.fonte} (${f.valor >= 0 ? '+' : ''}${f.valor})`);
    const reducoesPmTipo = combate.reducao_pm_tipo || {};

    for (let circ = 1; circ <= 5; circ++) clearGroup('repeating_spells' + circ);
    (combate.magias || []).forEach(mg => {
      const circ = Math.min(Math.max(parseInt(mg.circulo, 10) || 1, 1), 5);
      const cfg = spellConfigs[mg.nome];
      const atqMg = ataquesMagiaPorNome[mg.nome];

      const formulaEfetiva =
        (cfg && cfg.formulaEfetiva) ||
        (atqMg && atqMg.dano && atqMg.dano !== '-' ? atqMg.dano : null) ||
        (mg.rolagem && mg.rolagem.formula) ||
        null;
      const custoBase = Number(mg.custo_pm ?? circ);
      const custoEfetivo =
        cfg && cfg.custoTotalPm != null ? cfg.custoTotalPm : custoBase;

      const tipoRol = mg.rolagem?.tipo || (atqMg && String(atqMg.tipo || '').toLowerCase().includes('cura') ? 'cura' : 'dano');
      const tipoRotulo =
        tipoRol === 'cura'
          ? 'Cura'
          : tipoRol === 'pv_temp'
            ? 'PV Temporários'
            : `Efeito (${mg.rolagem?.tipo_dano || atqMg?.tipo || 'Mágico'})`;

      // Resumo dos aprimoramentos ativos
      const aprimsAtivos = [];
      if (cfg && cfg.aprimoramentosQtd && Array.isArray(mg.aprimoramentos)) {
        Object.entries(cfg.aprimoramentosQtd).forEach(([idxStr, qtd]) => {
          const nQtd = Number(qtd || 0);
          const ap = mg.aprimoramentos[Number(idxStr)];
          if (nQtd > 0 && ap) {
            aprimsAtivos.push(`[x${nQtd}] ${ap.custo}: ${ap.descricao}`);
          }
        });
      }
      if (cfg && cfg.truqueAtivo) aprimsAtivos.unshift('[Truque]');
      if (cfg && cfg.comoRitual) aprimsAtivos.push('[Ritual]');

      // Fontes de bônus e reduções aplicadas a esta magia
      const fontesMagia = [];
      if (atqMg && Array.isArray(atqMg.dano_fontes)) {
        atqMg.dano_fontes.forEach(f => {
          if (!String(f).startsWith('Total:')) fontesMagia.push(f);
        });
      }
      if (atqMg && atqMg.cura_bonus_por_dado) {
        if (!fontesMagia.some(f => f.toLowerCase().includes('dado'))) {
          fontesMagia.push(`Bônus por dado de cura: +${atqMg.cura_bonus_por_dado}/dado`);
        }
      }
      if (atqMg && atqMg.cura_bonus_fixo) {
        if (!fontesMagia.some(f => f.toLowerCase().includes('fixo') || f.toLowerCase().includes('cura gentil'))) {
          fontesMagia.push(`Bônus fixo de cura: +${atqMg.cura_bonus_fixo}`);
        }
      }
      const redCura = tipoRol === 'cura' ? (reducoesPmTipo.cura || reducoesPmTipo.Cura || 0) : 0;
      const redEscola = mg.escola ? (reducoesPmTipo[mg.escola] || 0) : 0;
      let redTotal = Number(redCura || 0) + Number(redEscola || 0);

      // Versiculário (Frade): −1 PM em aprimoramentos para magias preparadas
      const mgLow = String(mg.nome || '').trim().toLowerCase();
      const habVers = (ficha.habilidades || []).find(h => (h.efeitos || {}).versiculario_pm_aprimoramento || h.nome === 'Versiculário');
      const listaVers = (habVers?.escolhas_aplicadas || {}).magias_versiculario || [];
      const noVersiculario = listaVers.some(m => String(m).trim().toLowerCase() === mgLow);
      const redVersValor = noVersiculario ? Number((habVers?.efeitos || {}).versiculario_pm_aprimoramento || 1) : 0;
      if (noVersiculario && aprimsAtivos.length > 0) {
        redTotal += redVersValor;
        fontesMagia.push(`Versiculário (-${redVersValor} PM aprim.)`);
      }
      // Aspecto da Primavera (Druida): −1 PM nas magias escolhidas
      const habPrim = (ficha.habilidades || []).find(h => (h.efeitos || {}).reducao_pm_magias_escolhidas || h.nome === 'Aspecto da Primavera');
      const listaPrim = (habPrim?.escolhas_aplicadas || {}).magias_aspecto_primavera || [];
      let redPrimValor = 0;
      if (listaPrim.some(m => String(m).trim().toLowerCase() === mgLow)) {
        redPrimValor = Number((habPrim?.efeitos?.reducao_pm_magias_escolhidas || {}).valor || 1);
        redTotal += redPrimValor;
        fontesMagia.push(`Aspecto da Primavera (-${redPrimValor} PM)`);
      }

      // Foco em Magia (T20 JdA): −1 PM cumulativo na magia escolhida
      const redFocoValor = (ficha.habilidades || []).reduce((acc, h) => {
        const efH = h.efeitos || {};
        if (!(efH.foco_magia_reducao_pm || efH.foco_em_magia || h.nome === 'Foco em Magia')) return acc;
        const escH = h.escolhas_aplicadas || {};
        const alvoF = String(escH.magia || escH.magia_escolhida || escH.foco_magia || '').trim().toLowerCase();
        return alvoF && alvoF === mgLow ? acc + Number(efH.foco_magia_reducao_pm || 1) : acc;
      }, 0);
      if (redFocoValor > 0) {
        redTotal += redFocoValor;
        fontesMagia.push(`Foco em Magia (-${redFocoValor} PM)`);
      }

      // Força da Natureza (Druida Nv 20): −2 PM em todas as magias
      const habForcaNat = (ficha.habilidades || []).find(h => (h.efeitos || {}).forca_da_natureza || h.nome === 'Força da Natureza');
      const redForcaNat = habForcaNat ? Number((habForcaNat.efeitos || {}).reducao_pm_magias || 2) : 0;
      if (redForcaNat > 0) {
        redTotal += redForcaNat;
        fontesMagia.push(`Força da Natureza (-${redForcaNat} PM)`);
      }

      // Melhoria Harmonizado em Esotérico equipado: −1 PM na magia escolhida
      const redHarmonizado = equips.reduce((acc, eq) => {
        if (!eq.equipado || String(eq.condicao || '').trim() === 'Destruído') return acc;
        if (!(eq.melhorias || []).includes('Harmonizado')) return acc;
        const alvoH = String((eq.opcoes_melhorias || {}).Harmonizado || '').trim().toLowerCase();
        return alvoH && alvoH === mgLow ? acc + 1 : acc;
      }, 0);
      if (redHarmonizado > 0) {
        redTotal += redHarmonizado;
        fontesMagia.push(`Harmonizado (-${redHarmonizado} PM)`);
      }

      // Especialização em Magia (Heróis de Arton): +2 CD na magia escolhida
      const temEspecMagia = (ficha.habilidades || []).some(h =>
        h.nome === 'Especialização em Magia' &&
        String((h.escolhas_aplicadas || {}).magia || (h.escolhas_aplicadas || {}).magia_escolhida || '').trim().toLowerCase() === mgLow
      );
      const cdEspecBonus = temEspecMagia ? 2 : 0;

      if (Number(redCura || 0) + Number(redEscola || 0) > 0) {
        fontesMagia.push(`Redução de custo: -${Number(redCura || 0) + Number(redEscola || 0)} PM`);
      }

      const fontesTexto = fontesMagia.map(destacarBonusInline).join(' · ');
      const gifMgMd = formatarGifRoll20(cfg && cfg.gifUrl);
      const gifAbaixo = (cfg && cfg.gifPosicao) === 'abaixo';

      // Constrói fórmula de rolagem com [Tags] nomeadas dentro do [[...]] para destacar cada bônus
      let formulaComTags = formulaEfetiva;
      if (formulaEfetiva) {
        const parsedMg = parseDano(formulaEfetiva);
        if (parsedMg.dadoBase) {
          const mDados = parsedMg.dadoBase.match(/^(\d+)d\d+$/i);
          const qtdDados = mDados ? parseInt(mDados[1], 10) : 0;
          const bPorDadoTotal = (atqMg && atqMg.cura_bonus_por_dado && qtdDados)
            ? Number(atqMg.cura_bonus_por_dado) * qtdDados
            : 0;
          const bFixoHab = (atqMg && atqMg.cura_bonus_fixo) ? Number(atqMg.cura_bonus_fixo) : 0;
          const bDanoMagia = (tipoRol === 'dano' && combate.bonus_dano_magias) ? Number(combate.bonus_dano_magias) : 0;
          const somaHabs = bPorDadoTotal + bFixoHab + bDanoMagia;
          const partes = [`${parsedMg.dadoBase}[Dados]`];
          if (parsedMg.dadoExtra) partes.push(`+ ${parsedMg.dadoExtra}[Extra]`);
          if (somaHabs > 0 && parsedMg.bonusFixo >= somaHabs) {
            const restoBase = parsedMg.bonusFixo - somaHabs;
            if (restoBase > 0) partes.push(`+ ${restoBase}[Base/Aprim]`);
            if (bPorDadoTotal > 0) partes.push(`+ ${bPorDadoTotal}[Bônus/Dado]`);
            if (bFixoHab > 0) partes.push(`+ ${bFixoHab}[Bônus Fixo]`);
            if (bDanoMagia > 0) partes.push(`+ ${bDanoMagia}[Bônus Magia]`);
          } else if (parsedMg.bonusFixo !== 0) {
            partes.push(parsedMg.bonusFixo > 0 ? `+ ${parsedMg.bonusFixo}[Bônus]` : `- ${Math.abs(parsedMg.bonusFixo)}[Penalidade]`);
          }
          formulaComTags = partes.join(' ');
        }
      }

      const fontesListaDesc = fontesMagia.length
        ? `\nFontes:\n${fontesMagia.map(f => `• ${destacarBonusInline(f)}`).join('\n')}\n`
        : '';
      const aprimAtivosListaDesc = aprimsAtivos.length
        ? `\nAprimoramentos ativos:\n${aprimsAtivos.map(a => `• ${a}`).join('\n')}\n`
        : '';

      const topoRolagem =
        (gifMgMd && !gifAbaixo ? `${gifMgMd}\n\n` : '') +
        (formulaEfetiva
          ? `${tipoRotulo} (${custoEfetivo} PM): [[${formulaComTags}]]\n` +
            fontesListaDesc +
            aprimAtivosListaDesc +
            '\n'
          : (aprimAtivosListaDesc
              ? `Custo: ${custoEfetivo} PM\n${fontesListaDesc}${aprimAtivosListaDesc}\n`
              : ''));
      const rodapeGif = gifMgMd && gifAbaixo ? `\n\n${gifMgMd}` : '';

      const aprimTxt = (mg.aprimoramentos || []).length
        ? '\n\nAprimoramentos:\n' + mg.aprimoramentos.map(ap => `• ${ap.custo}: ${ap.descricao}`).join('\n')
        : '';

      addRow('repeating_spells' + circ, {
        namespell: aprimsAtivos.length ? `${mg.nome} (${custoEfetivo} PM)` : (mg.nome || ''),
        spelltipo: mg.escola || mg.tipo || '',
        spellexecucao: mg.execucao || '',
        spellalcance: mg.alcance || '',
        spellduracao: mg.duracao || '',
        spellalvoarea: mg.alvo_area || mg.alvo || '',
        spellresistencia: mg.resistencia || '',
        spelldescription: topoRolagem + inlineRolls((mg.descricao || '') + aprimTxt) + rodapeGif,
      });

      const listaAprims = Array.isArray(mg.aprimoramentos) ? mg.aprimoramentos : [];
      if (formulaEfetiva || gifMgMd || listaAprims.length > 0) {
        const temResistencia = mg.resistencia && mg.resistencia !== 'Nenhuma' && mg.resistencia !== '-';

        // --- Macro interativa (Modo 2: Completo / Combinável — 1 pop-up por aprimoramento) ---
        const limparLabelQuery = (txt, maxLen = 54) => {
          const limpo = String(txt || '')
            .replace(/[|{}?,[\]]/g, ' ')
            .replace(/\s+/g, ' ')
            .trim()
            .replace(/\.$/, '');
          return limpo.length > maxLen ? limpo.slice(0, maxLen - 1).trim() + '…' : limpo;
        };

        const labelsUsados = new Set();
        const labelUnico = base => {
          let l = base;
          let n = 2;
          while (labelsUsados.has(l)) {
            l = `${base} (${n++})`;
          }
          labelsUsados.add(l);
          return l;
        };

        const queriesDefinidas = new Set();
        const usarQuery = (label, opcoesStr) => {
          if (!queriesDefinidas.has(label)) {
            queriesDefinidas.add(label);
            return `?{${label}|${opcoesStr}}`;
          }
          return `?{${label}}`;
        };

        // Fórmula base (sem aprimoramentos pré-somados) para escalar dados/bônus dinamicamente
        const mFormulaDesc = String(mg.descricao || '').match(/(\d+d\d+(?:\s*[+-]\s*\d+)?)/i);
        const formulaBaseRaw =
          (mg.rolagem && mg.rolagem.formula) ||
          (mFormulaDesc ? mFormulaDesc[1] : null) ||
          formulaEfetiva;
        const parsedBase = formulaBaseRaw ? parseDano(formulaBaseRaw) : null;
        const mBaseDados = parsedBase && parsedBase.dadoBase ? parsedBase.dadoBase.match(/^(\d+)d(\d+)$/i) : null;
        const baseQtd = mBaseDados ? parseInt(mBaseDados[1], 10) : 0;
        const baseFaces = mBaseDados ? parseInt(mBaseDados[2], 10) : 0;
        const baseFixo = parsedBase ? Number(parsedBase.bonusFixo || 0) : 0;

        const limitePmChar = Math.max(1, Number(c.nivel_total || c.nivel || 1));
        const aprimSpecs = [];
        let truqueSpec = null;

        listaAprims.forEach((ap, idx) => {
          const custoStr = String(ap.custo || '').trim();
          const descStr = String(ap.descricao || '').trim();
          const qtdSalva = Number((cfg && cfg.aprimoramentosQtd && cfg.aprimoramentosQtd[idx]) || 0);

          if (/truque/i.test(custoStr)) {
            const label = labelUnico(limparLabelQuery(`Truque: ${descStr}`));
            const opcoes = cfg && cfg.truqueAtivo ? 'Sim,1|Não,0' : 'Não,0|Sim,1';
            truqueSpec = { label, opcoes };
            return;
          }

          const mPm = custoStr.match(/\+?\s*(\d+)\s*PM/i);
          const custoPm = mPm ? parseInt(mPm[1], 10) : 0;
          if (!custoPm) return;

          const ehEscalavel = /aumenta|adiciona|\+\s*\d+d\d+/i.test(descStr) && !/^muda\b/i.test(descStr);
          let deltaDados = 0;
          let deltaFaces = 0;
          let deltaFixo = 0;

          if (ehEscalavel) {
            const mDice = descStr.match(/\+\s*(\d+)d(\d+)(?:\s*\+\s*(\d+))?/i);
            if (mDice) {
              deltaDados = parseInt(mDice[1], 10);
              deltaFaces = parseInt(mDice[2], 10);
              deltaFixo = mDice[3] ? parseInt(mDice[3], 10) : 0;
            } else {
              const mFlat = descStr.match(/(?:dano|cura|pv)[^+\d]*\+\s*(\d+)/i);
              if (mFlat) deltaFixo = parseInt(mFlat[1], 10);
            }
            const maxVezes = Math.max(4, Math.min(10, Math.ceil(limitePmChar / custoPm) + 1));
            const vals = [];
            if (qtdSalva > 0 && qtdSalva <= maxVezes) vals.push(qtdSalva);
            for (let v = 0; v <= maxVezes; v++) {
              if (!vals.includes(v)) vals.push(v);
            }
            const label = labelUnico(limparLabelQuery(`${custoStr}: ${descStr} (vezes)`));
            aprimSpecs.push({
              escalavel: true,
              custoPm,
              label,
              opcoes: vals.join('|'),
              deltaDados,
              deltaFaces,
              deltaFixo,
            });
          } else {
            const label = labelUnico(limparLabelQuery(`${custoStr}: ${descStr}`));
            const opcoes = qtdSalva > 0 ? `Sim,${custoPm}|Não,0` : `Não,0|Sim,${custoPm}`;
            aprimSpecs.push({
              escalavel: false,
              custoPm,
              label,
              opcoes,
              deltaDados: 0,
              deltaFaces: 0,
              deltaFixo: 0,
            });
          }
        });

        // Monta expressão de custo em PM dinâmico
        const redFixaMacro = Number(redCura || 0) + Number(redEscola || 0) + Number(redPrimValor || 0) + Number(redFocoValor || 0) + Number(redForcaNat || 0) + Number(redHarmonizado || 0);
        const aprimPmTermos = aprimSpecs.map(s => {
          const q = usarQuery(s.label, s.opcoes);
          if (!s.escalavel) return q;
          return s.custoPm === 1 ? q : `(${q}*${s.custoPm})`;
        });
        const aprimPmSoma = aprimPmTermos.length ? aprimPmTermos.join(' + ') : '0';

        let custoMacroExpr;
        if (!aprimSpecs.length && !truqueSpec) {
          custoMacroExpr = `[[${custoEfetivo}]]`;
        } else {
          const aprimPmRefTermos = aprimSpecs.map(s => {
            const q = `?{${s.label}}`;
            if (!s.escalavel) return q;
            return s.custoPm === 1 ? q : `(${q}*${s.custoPm})`;
          });
          const aprimPmRefSoma = aprimPmRefTermos.length ? aprimPmRefTermos.join(' + ') : '0';
          const redVersInline = redVersValor > 0 && aprimSpecs.length > 0
            ? ` - [[{[[${aprimPmRefSoma}]], 1}kl1 * ${redVersValor}]]`
            : '';
          const redFixaInline = redFixaMacro > 0 ? ` - ${redFixaMacro}` : '';
          const baseComAprim = `${custoBase} + ${aprimPmSoma}${redFixaInline}${redVersInline}`;
          const custoMin1 = (redFixaMacro > 0 || redVersValor > 0)
            ? `[[{1, (${baseComAprim})}kh1]]`
            : `(${baseComAprim})`;

          if (truqueSpec) {
            const qTr = usarQuery(truqueSpec.label, truqueSpec.opcoes);
            custoMacroExpr = `[[ (1 - ${qTr}) * ${custoMin1} ]]`;
          } else {
            custoMacroExpr = (redFixaMacro > 0 || redVersValor > 0)
              ? custoMin1
              : `[[ ${baseComAprim} ]]`;
          }
        }

        // Monta rolagem dinâmica (escala dados + bônus por dado automaticamente com os aprimoramentos escolhidos)
        let formulaMacroExpr = formulaComTags ? `${formulaComTags} + ?{Bônus extra|0}[Extra]` : null;
        const temAprimEscalandoDados = aprimSpecs.some(s => s.escalavel && (s.deltaDados > 0 || s.deltaFixo > 0));
        if (mBaseDados && temAprimEscalandoDados) {
          const dadosTermos = [String(baseQtd)];
          const extraDadosPartes = [];
          const fixoTermos = baseFixo ? [String(baseFixo)] : [];

          aprimSpecs.forEach(s => {
            if (!s.escalavel) return;
            const q = usarQuery(s.label, s.opcoes);
            if (s.deltaDados > 0) {
              if (s.deltaFaces === baseFaces) {
                dadosTermos.push(s.deltaDados === 1 ? q : `(${q}*${s.deltaDados})`);
              } else {
                const qtdExtra = s.deltaDados === 1 ? q : `(${q}*${s.deltaDados})`;
                extraDadosPartes.push(`+ (${qtdExtra})d${s.deltaFaces}[Aprim]`);
              }
            }
            if (s.deltaFixo > 0) {
              fixoTermos.push(s.deltaFixo === 1 ? q : `(${q}*${s.deltaFixo})`);
            }
          });

          const dadosSoma = dadosTermos.join(' + ');
          const bPorDado = (atqMg && atqMg.cura_bonus_por_dado) ? Number(atqMg.cura_bonus_por_dado) : 0;
          const bFixoHab = (atqMg && atqMg.cura_bonus_fixo) ? Number(atqMg.cura_bonus_fixo) : 0;
          const bDanoMagia = (tipoRol === 'dano' && combate.bonus_dano_magias) ? Number(combate.bonus_dano_magias) : 0;

          const partesDyn = [`(${dadosSoma})d${baseFaces}[Dados]`];
          extraDadosPartes.forEach(p => partesDyn.push(p));
          if (fixoTermos.length) partesDyn.push(`+ (${fixoTermos.join(' + ')})[Base/Aprim]`);
          if (bPorDado > 0) partesDyn.push(`+ ((${dadosSoma})*${bPorDado})[Bônus/Dado]`);
          if (bFixoHab > 0) partesDyn.push(`+ ${bFixoHab}[Bônus Fixo]`);
          if (bDanoMagia > 0) partesDyn.push(`+ ${bDanoMagia}[Bônus Magia]`);
          partesDyn.push('+ ?{Bônus extra|0}[Extra]');
          formulaMacroExpr = partesDyn.join(' ');
        }

        const fontesMacroLista = [...fontesMagia];
        if (noVersiculario && !fontesMacroLista.some(f => f.includes('Versiculário'))) {
          fontesMacroLista.push(`Versiculário (-${redVersValor} PM aprim.)`);
        }
        const fontesMacroTexto = fontesMacroLista.map(destacarBonusInline).join(' · ');
        const cdMacroExpr = combate.cd_magias != null
          ? Number(combate.cd_magias) + cdEspecBonus
          : (cdEspecBonus ? `@{cdtotal} + ${cdEspecBonus}` : '@{cdtotal}');
        const cdFontesMacro = cdEspecBonus
          ? [...cdFontesLista, `Especialização em Magia (+${cdEspecBonus})`]
          : cdFontesLista;

        macrosParaCriar.push({
          name: `Magia: ${mg.nome}`,
          action:
            `&{template:default} {{name=@{character_name} — Magia: ${mg.nome} (${circ}º Círculo)}}` +
            (gifMgMd && !gifAbaixo ? ` {{=${gifMgMd}}}` : '') +
            ` {{Escola=${mg.escola || mg.tipo || '—'}}} {{Execução=${mg.execucao || 'Padrão'}}}` +
            ` {{Alcance=${mg.alcance || '—'}}} {{Alvo/Área=${mg.alvo_area || mg.alvo || '—'}}}` +
            ` {{Custo=${custoMacroExpr} PM}}` +
            (formulaMacroExpr ? ` {{${tipoRotulo}=[[${formulaMacroExpr}]]}}` : '') +
            (fontesMacroTexto ? ` {{Fontes=${fontesMacroTexto}}}` : '') +
            (temResistencia ? ` {{Resistência=${mg.resistencia} — CD [[${cdMacroExpr}]]${cdFontesMacro.length ? ` (${cdFontesMacro.map(destacarBonusInline).join(', ')})` : ''}}}` : '') +
            (gifMgMd && gifAbaixo ? ` {{=${gifMgMd}}}` : ''),
        });
      }
    });

    // Equipamentos (repeating_equipment) com melhorias, material especial, encantos e sub-escolhas
    clearGroup('repeating_equipment');
    equips.forEach(eq => {
      const opcs = eq.opcoes_melhorias || {};
      const fmtItem = nome => (opcs[nome] ? `${nome}: ${opcs[nome]}` : nome);
      const mels = (eq.melhorias || []).filter(m => m !== 'Material especial').map(fmtItem);
      const encsRaw = eq.encantos || [];
      const encs = encsRaw.map(fmtItem);
      const mat = eq.material_especial || '';
      const sufixoParts = [];
      if (mat) sufixoParts.push(mat);
      if (mels.length) sufixoParts.push(mels.join(', '));
      if (encs.length) sufixoParts.push(encs.join(', '));
      const nomeExib = sufixoParts.length ? `${eq.nome} [${sufixoParts.join(' · ')}]` : (eq.nome || '');
      const low = String(eq.nome || '').toLowerCase();
      const esp = (low === 'mochila' || low === 'traje de viajante' || encsRaw.includes('Compacto')) ? 0 : (eq.espaco ?? 1);
      const descParts = [];
      if (eq.equipado) descParts.push('Equipado');
      if (mat) descParts.push(`Material: ${mat}`);
      if (mels.length) descParts.push(`Melhorias: ${mels.join(', ')}`);
      if (encs.length) descParts.push(`Encantos: ${encs.join(', ')}`);
      if (eq.descricao) descParts.push(eq.descricao);

      addRow('repeating_equipment', {
        equipname: nomeExib,
        equipquantity: eq.qtd ?? 1,
        equipslot: esp,
        eqpdescription: descParts.join(' | '),
      });
    });

    // Nome e Dinheiro (CORRIGIDO: tp = T$, to = TO)
    try {
      const nomeNosso = c.nome || '';
      if (nomeNosso) character.save({ name: nomeNosso });
      setAttr('charname', nomeNosso);
    } catch (e) {}

    setAttr('ts', din.tp ?? 0);
    setAttr('to', din.to ?? 0);

    // Macros padrão do PJ (Fortitude, Reflexos e Vontade separados)
    macrosParaCriar.unshift(
      {
        name: 'Iniciativa',
        action: '&{template:default} {{name=@{character_name} — Iniciativa}} {{Resultado=[[1d20 + @{iniciativatotal} + ?{Bônus|0} &{tracker}]]}}',
      },
      {
        name: 'Fortitude',
        action: '&{template:default} {{name=@{character_name} — Fortitude}} {{Teste=[[1d20 + @{fortitudetotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Reflexos',
        action: '&{template:default} {{name=@{character_name} — Reflexos}} {{Teste=[[1d20 + @{reflexostotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Vontade',
        action: '&{template:default} {{name=@{character_name} — Vontade}} {{Teste=[[1d20 + @{vontadetotal} + ?{Bônus|0}]]}}',
      },
      {
        name: 'Percepção',
        action: '&{template:default} {{name=@{character_name} — Percepção}} {{Teste=[[1d20 + @{percepcaototal} + ?{Bônus|0}]]}}',
      },
    );

    if (combate.paladino_calc?.cura_maos_dados) {
      macrosParaCriar.push({
        name: 'Cura pelas Mãos',
        action: `&{template:default} {{name=@{character_name} — Cura pelas Mãos}} {{Cura=[[${combate.paladino_calc.cura_maos_dados}]] PV}} {{Custo=1 PM}}`,
      });
    }
    if (combate.inspiracao_calc?.bonus) {
      macrosParaCriar.push({
        name: 'Inspiração',
        action: `&{template:default} {{name=@{character_name} — Inspiração}} {{Bônus=+${combate.inspiracao_calc.bonus} em perícias}} {{Custo=${combate.inspiracao_calc.custo ?? 2} PM}} {{Ação=${combate.inspiracao_calc.acao || 'Padrão'}}}`,
      });
    }

    await syncAbilities(macrosParaCriar, c.nome || 'PJ', { periciasTreinadas: periciasTreinadasPJ });
  }

  return { ok: true, charId, attrs: n, macros: macrosCriadas };
  } catch (err) {
    console.error('[bridge:roll20] erro em fillRoll20:', err);
    return { ok: false, err: String(err && err.message ? err.message : err) };
  }
}

// =====================================================================
// INJEÇÃO E MENSAGERIA
// =====================================================================
const extApi = typeof browser !== 'undefined' ? browser : chrome;

async function runFillInTab(tabId, payload, isMenace = false) {
  try {
    const res = await extApi.scripting.executeScript({
      target: { tabId }, world: 'MAIN', func: fillRoll20, args: [payload, isMenace]
    });
    return (res && res[0] && res[0].result) || { ok: false, err: 'sem resultado' };
  } catch (e) {
    return { ok: false, err: String(e) };
  }
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'FICHA_PARA_ROLL20') {
    chrome.storage.local.set({ pontePendente: msg.ficha, ponteTs: Date.now(), ponteTipo: 'pj' }, async () => {
      const tabs = await extApi.tabs.query({ url: 'https://app.roll20.net/*' });
      const results = [];
      for (const t of tabs) results.push({ tab: t.id, r: await runFillInTab(t.id, msg.ficha, false) });
      const ok = results.find(x => x.r && x.r.ok);
      if (ok) chrome.storage.local.remove(['pontePendente', 'ponteTipo']);
      sendResponse({ ok: !!ok, results, err: ok ? undefined : (results[0]?.r?.err || 'Nenhuma aba do Roll20 com ficha aberta') });
    });
    return true;
  }

  if (msg.type === 'AMEACA_PARA_ROLL20') {
    chrome.storage.local.set({ pontePendente: msg.ameaca, ponteTs: Date.now(), ponteTipo: 'ameaca' }, async () => {
      const tabs = await extApi.tabs.query({ url: 'https://app.roll20.net/*' });
      const results = [];
      for (const t of tabs) results.push({ tab: t.id, r: await runFillInTab(t.id, msg.ameaca, true) });
      const ok = results.find(x => x.r && x.r.ok);
      if (ok) chrome.storage.local.remove(['pontePendente', 'ponteTipo']);
      sendResponse({ ok: !!ok, results, err: ok ? undefined : (results[0]?.r?.err || 'Nenhuma aba do Roll20 com ficha aberta') });
    });
    return true;
  }

  if (msg.type === 'EXEC_MAIN' && sender.tab && sender.tab.id != null) {
    runFillInTab(sender.tab.id, msg.ficha, false).then(r => {
      if (r && r.ok) chrome.storage.local.remove(['pontePendente', 'ponteTipo']);
      sendResponse(r);
    });
    return true;
  }

  if (msg.type === 'EXEC_MAIN_AMEACA' && sender.tab && sender.tab.id != null) {
    runFillInTab(sender.tab.id, msg.ameaca, true).then(r => {
      if (r && r.ok) chrome.storage.local.remove(['pontePendente', 'ponteTipo']);
      sendResponse(r);
    });
    return true;
  }
});
