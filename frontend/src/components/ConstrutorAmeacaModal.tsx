import React, { useEffect, useMemo, useState } from 'react';
import {
    criarAmeaca,
    fetchTabelasConstrutorAmeacas,
    gerarAmeacaManual,
} from '../services/api';
import type { Ameaca } from '../types';
import { T20Icon } from './T20Icon';

interface Props {
    onClose: () => void;
    onCreated: (ameaca: Ameaca) => void;
}

interface LinhaTabela {
    patamar: string;
    ataque: number;
    dano_medio: number;
    defesa: number;
    res_forte: number;
    res_media: number;
    res_fraca: number;
    pv: number;
    cd: number;
}

interface ModeloChefeInfo {
    id: string;
    nome: string;
    fonte?: string;
    resumo: string;
    descricao: string;
    dobra_pv?: boolean;
}

interface FontePoderInfo {
    id: string;
    nome: string;
    pericias?: string[];
    resumo: string;
    descricao: string;
}

interface EmanacaoInfo {
    id: string;
    nome: string;
    resumo: string;
    beneficios?: string;
    estagios?: string[];
    descricao: string;
}

interface ParteModularInfo {
    id: string;
    nome: string;
    tipo_acao?: string;
    dobro_pv_parte?: boolean;
    nao_fornece_turno_extra?: boolean;
    max_escolhas?: number;
    resumo: string;
    descricao: string;
}

interface TabelasData {
    nds: string[];
    tipos: string[];
    tamanhos: string[];
    tesouros: string[];
    deslocamento_por_tamanho: Record<string, string>;
    tabelas: Record<string, Record<string, LinhaTabela>>;
    modelos_chefe?: Record<string, ModeloChefeInfo>;
    fontes_poder?: Record<string, FontePoderInfo>;
    emanacoes?: Record<string, EmanacaoInfo>;
    partes_modulares?: Record<string, ParteModularInfo>;
}

interface AtaqueForm {
    nome: string;
    tipo: 'corpo_a_corpo' | 'distancia';
    bonus: number;
    dano: string;
}

interface HabForm {
    nome: string;
    descricao: string;
    custo_pm: string;
    magica: boolean;
}

const RESISTENCIAS = [
    { id: 'fortitude', label: 'Fortitude' },
    { id: 'reflexos', label: 'Reflexos' },
    { id: 'vontade', label: 'Vontade' },
] as const;

function ndParaNumeroLocal(nd: string): number {
    if (nd === '1/4' || nd === '1/2') return 0;
    if (nd === 'S') return 22;
    if (nd === 'S+') return 25;
    const n = parseInt(nd, 10);
    return Number.isFinite(n) ? n : 1;
}

function cdChefePorPatamar(patamar?: string): number {
    if (patamar === 'Veterano') return 25;
    if (patamar === 'Campeão') return 30;
    if (patamar === 'Lenda' || patamar === 'L+') return 35;
    return 15;
}

function rdChefePorPatamar(patamar?: string): number {
    if (patamar === 'Veterano') return 5;
    if (patamar === 'Campeão') return 10;
    if (patamar === 'Lenda' || patamar === 'L+') return 20;
    return 0;
}

export const ConstrutorAmeacaModal: React.FC<Props> = ({ onClose, onCreated }) => {
    const [tabelas, setTabelas] = useState<TabelasData | null>(null);
    const [salvando, setSalvando] = useState(false);
    const [erro, setErro] = useState('');

    // Passo 0-2: Conceito, Tipo, Tamanho, Papel e ND
    const [nome, setNome] = useState('');
    const [tipo, setTipo] = useState('Monstro');
    const [tamanho, setTamanho] = useState('Médio');
    const [papel, setPapel] = useState<'solo' | 'lacaio' | 'especial'>('solo');
    const [nd, setNd] = useState('1');
    const [deslocamento, setDeslocamento] = useState('9m (6q)');

    // Passo 3: Distribuição de resistências e ajustes finos
    const [resForte, setResForte] = useState('fortitude');
    const [resMedia, setResMedia] = useState('reflexos');
    const [resFraca, setResFraca] = useState('vontade');
    const [ajusteDefesa, setAjusteDefesa] = useState(0);
    const [ajustePv, setAjustePv] = useState(0);
    const [ajusteAtaque, setAjusteAtaque] = useState(0);
    const [ajusteCd, setAjusteCd] = useState(0);
    const [pmManual, setPmManual] = useState('');

    // Chefe Final (Bestiário de Arton)
    const [modeloChefe, setModeloChefe] = useState<'nenhum' | 'mestre_da_fonte' | 'vilao_modular'>('nenhum');
    const [fontePoder, setFontePoder] = useState<string>('');
    const [emanacoesSelecionadas, setEmanacoesSelecionadas] = useState<string[]>([]);
    const [partesSelecionadas, setPartesSelecionadas] = useState<string[]>([]);
    const [expandidoChefe, setExpandidoChefe] = useState<string | null>(null);

    // Passo 4-5: Ataques e Habilidades
    const [ataques, setAtaques] = useState<AtaqueForm[]>([
        { nome: 'Garra / Espada', tipo: 'corpo_a_corpo', bonus: 9, dano: '2d8+6' },
    ]);
    const [habilidades, setHabilidades] = useState<HabForm[]>([]);

    // Passo 6-7: Atributos, Sentidos, Equipamento e Tesouro
    const [atributos, setAtributos] = useState({
        forca: 2,
        destreza: 1,
        constituicao: 2,
        inteligencia: 0,
        sabedoria: 1,
        carisma: 0,
    });
    const [sentidosStr, setSentidosStr] = useState('Visão no escuro');
    const [equipamento, setEquipamento] = useState('');
    const [tesouro, setTesouro] = useState('Padrão');

    useEffect(() => {
        fetchTabelasConstrutorAmeacas()
            .then(res => setTabelas(res.data))
            .catch(() => setErro('Não foi possível carregar as tabelas do Manual de Criação de Ameaças.'));
    }, []);

    const listaFontesPoder = useMemo(
        () => (tabelas?.fontes_poder ? Object.values(tabelas.fontes_poder) : []),
        [tabelas]
    );
    const listaEmanacoes = useMemo(
        () => (tabelas?.emanacoes ? Object.values(tabelas.emanacoes) : []),
        [tabelas]
    );
    const listaPartes = useMemo(
        () => (tabelas?.partes_modulares ? Object.values(tabelas.partes_modulares) : []),
        [tabelas]
    );

    const linhaAtual: LinhaTabela | null = tabelas?.tabelas?.[papel]?.[nd] || null;

    // Atualiza bônus do 1º ataque quando muda Papel/ND/ajusteAtaque
    useEffect(() => {
        if (!linhaAtual) return;
        setAtaques(prev => {
            if (prev.length === 0) return prev;
            const first = { ...prev[0], bonus: linhaAtual.ataque + ajusteAtaque };
            return [first, ...prev.slice(1)];
        });
    }, [linhaAtual?.ataque, ajusteAtaque]);

    useEffect(() => {
        if (tabelas?.deslocamento_por_tamanho?.[tamanho]) {
            setDeslocamento(tabelas.deslocamento_por_tamanho[tamanho]);
        }
    }, [tamanho, tabelas]);

    const patamarIndice = (p?: string) => {
        if (p === 'Veterano') return 2;
        if (p === 'Campeão') return 3;
        if (p === 'Lenda' || p === 'L+') return 4;
        return 1;
    };

    const habsSugeridas = () => {
        const idx = patamarIndice(linhaAtual?.patamar);
        return papel === 'especial' ? `${idx * 2} a ${idx * 3}` : `${idx} a ${idx * 2}`;
    };

    const pvBasePreview = Math.max(1, (linhaAtual?.pv || 1) + ajustePv);
    const pvFinalPreview = modeloChefe === 'mestre_da_fonte' ? pvBasePreview * 2 : pvBasePreview;
    const pvParteNormal = Math.max(1, Math.round(pvFinalPreview * 0.4));
    const cdChefe = cdChefePorPatamar(linhaAtual?.patamar);
    const rdChefe = rdChefePorPatamar(linhaAtual?.patamar);
    const ndNum = ndParaNumeroLocal(nd);

    const selecionarModeloChefe = (novo: 'nenhum' | 'mestre_da_fonte' | 'vilao_modular') => {
        setModeloChefe(novo);
        setErro('');
        if (novo === 'mestre_da_fonte') {
            if (!fontePoder && listaFontesPoder.length > 0) {
                setFontePoder(listaFontesPoder[0].id);
            }
            if (emanacoesSelecionadas.length === 0 && listaEmanacoes.length > 0) {
                setEmanacoesSelecionadas([listaEmanacoes[0].id]);
            }
        }
    };

    const toggleEmanacao = (id: string) => {
        setEmanacoesSelecionadas(prev =>
            prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
        );
    };

    const contarParte = (id: string) => partesSelecionadas.filter(x => x === id).length;

    const toggleParteModular = (parte: ParteModularInfo) => {
        const maxEsc = parte.max_escolhas || 1;
        setPartesSelecionadas(prev => {
            const count = prev.filter(x => x === parte.id).length;
            if (maxEsc === 1) {
                return count > 0 ? prev.filter(x => x !== parte.id) : [...prev, parte.id];
            }
            if (count === 0) return [...prev, parte.id];
            if (count < maxEsc) return [...prev, parte.id];
            return prev.filter(x => x !== parte.id);
        });
    };

    const handleSalvar = async () => {
        if (!nome.trim()) {
            setErro('Informe o nome da ameaça.');
            return;
        }
        if (modeloChefe === 'mestre_da_fonte') {
            if (!fontePoder) {
                setErro('Escolha uma Fonte de Poder para o Mestre da Fonte.');
                return;
            }
            if (emanacoesSelecionadas.length === 0) {
                setErro('Marque pelo menos uma Emanação para o Mestre da Fonte.');
                return;
            }
        }
        if (modeloChefe === 'vilao_modular' && partesSelecionadas.length === 0) {
            setErro('Selecione pelo menos uma Parte Modular para o Vilão Modular.');
            return;
        }

        setErro('');
        setSalvando(true);
        try {
            const payload = {
                nome: nome.trim(),
                nd,
                papel,
                tipo,
                tamanho,
                res_forte: resForte,
                res_media: resMedia,
                res_fraca: resFraca,
                deslocamento: deslocamento.trim() || '9m (6q)',
                pontos_de_mana: pmManual.trim() ? Number(pmManual) : null,
                sentidos: sentidosStr.split(',').map(s => s.trim()).filter(Boolean),
                ataques: ataques
                    .filter(a => a.nome.trim())
                    .map(a => ({
                        nome: a.nome.trim(),
                        modalidade: a.tipo === 'distancia' ? 'à distância' : 'corpo a corpo',
                        bonus_ataque: Number(a.bonus) || 0,
                        dano: a.dano.trim() || '1d8+2',
                    })),
                habilidades: habilidades
                    .filter(h => h.nome.trim())
                    .map(h => ({
                        nome: h.nome.trim(),
                        descricao: h.descricao.trim() || 'Habilidade especial.',
                        custo_pm: h.custo_pm.trim() ? Number(h.custo_pm) : null,
                        magica: h.magica,
                    })),
                atributos,
                equipamento: equipamento.trim() || null,
                tesouro,
                ajustes: {
                    defesa: ajusteDefesa,
                    pv: ajustePv,
                    ataque: ajusteAtaque,
                    cd: ajusteCd,
                },
                modelo_chefe: modeloChefe === 'nenhum' ? null : modeloChefe,
                fonte_poder: modeloChefe === 'mestre_da_fonte' ? (fontePoder || null) : null,
                emanacoes: modeloChefe === 'mestre_da_fonte' ? emanacoesSelecionadas : null,
                partes_modulares: modeloChefe === 'vilao_modular' ? partesSelecionadas : null,
            };

            const geradaRes = await gerarAmeacaManual(payload);
            let gerada = geradaRes.data;

            // Fallback caso o roteador ainda não encaminhe os parâmetros de Chefe Final
            if (modeloChefe !== 'nenhum' && !(gerada?.tags || []).includes('Chefe Final')) {
                const habsExtra: any[] = [
                    ...(gerada.habilidades || []),
                    {
                        nome: 'Maior que a Morte',
                        tipo_acao: 'passiva',
                        descricao:
                            'Enquanto tiver pelo menos metade de seus PV, é imune a habilidades de "morte instantânea".',
                    },
                ];
                const tagsExtra: string[] = [
                    ...(gerada.tags || ['Custom']),
                    'Chefe Final',
                    'Bestiário de Arton',
                ];
                let pvFinal = Number(gerada.pontos_de_vida || pvBasePreview);
                let pmFinal = gerada.pontos_de_mana;
                if (typeof pmFinal === 'number' && pmFinal > 0) {
                    pmFinal += 2 * Math.max(1, ndNum);
                }
                const defEsp = {
                    ...(gerada.defesas_especiais || {}),
                    reducao_dano: [
                        ...((gerada.defesas_especiais?.reducao_dano as string[]) || []),
                        ...(rdChefe > 0 ? [String(rdChefe)] : []),
                    ],
                };
                if (modeloChefe === 'mestre_da_fonte') {
                    pvFinal *= 2;
                    tagsExtra.push('Mestre da Fonte');
                    const fp = tabelas?.fontes_poder?.[fontePoder];
                    if (fp) {
                        habsExtra.push({
                            nome: `Fonte de Poder: ${fp.nome}`,
                            tipo_acao: 'passiva',
                            descricao: `[Chefe Final • CD ${cdChefe}] ${fp.descricao}`,
                        });
                    }
                    for (const emId of emanacoesSelecionadas) {
                        const em = tabelas?.emanacoes?.[emId];
                        if (em) {
                            habsExtra.push({
                                nome: `Emanação: ${em.nome}`,
                                tipo_acao: 'passiva',
                                descricao: `[Chefe Final • CD ${cdChefe}] ${em.descricao}`,
                            });
                        }
                    }
                } else if (modeloChefe === 'vilao_modular') {
                    tagsExtra.push('Vilão Modular');
                    const pvParteBase = Math.max(1, Math.round(pvFinal * 0.4));
                    habsExtra.push({
                        nome: 'Arquétipo: Vilão Modular',
                        tipo_acao: 'passiva',
                        descricao: `[Chefe Final • CD ${cdChefe}] Possui ${partesSelecionadas.length} parte(s) modular(es) com ${pvParteBase} PV cada (40% do chefe). Imune até todas as partes serem desabilitadas.`,
                    });
                    const occ: Record<string, number> = {};
                    for (const pId of partesSelecionadas) {
                        const p = tabelas?.partes_modulares?.[pId];
                        if (!p) continue;
                        occ[pId] = (occ[pId] || 0) + 1;
                        const sufixo = occ[pId] > 1 ? ` #${occ[pId]}` : '';
                        const pvParteItem = p.dobro_pv_parte ? pvParteBase * 2 : pvParteBase;
                        habsExtra.push({
                            nome: `Parte Modular: ${p.nome}${sufixo}`,
                            tipo_acao: 'passiva',
                            descricao: `[${pvParteItem} PV • CD ${cdChefe}] ${p.descricao}`,
                        });
                    }
                }
                gerada = {
                    ...gerada,
                    pontos_de_vida: pvFinal,
                    pontos_de_mana: pmFinal,
                    defesas_especiais: defEsp,
                    habilidades: habsExtra,
                    tags: tagsExtra,
                    fonte: {
                        livro: 'Manual de Criação de Ameaças (Ameaças de Arton) + Chefes Finais (Bestiário de Arton)',
                        custom: true,
                    },
                };
            }

            const salvaRes = await criarAmeaca(gerada);
            onCreated(salvaRes.data);
        } catch (e: any) {
            setErro(e?.response?.data?.detail || 'Erro ao criar ameaça.');
        } finally {
            setSalvando(false);
        }
    };

    const inputStyle: React.CSSProperties = {
        width: '100%',
        padding: '8px 10px',
        background: '#222',
        border: '1px solid #444',
        borderRadius: 6,
        color: '#fff',
        boxSizing: 'border-box',
    };

    return (
        <div
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0,0,0,0.82)',
                zIndex: 1000,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                padding: 16,
            }}
        >
            <div
                style={{
                    width: '100%',
                    maxWidth: 960,
                    maxHeight: '90vh',
                    overflowY: 'auto',
                    background: '#161616',
                    border: '1px solid #d32f2f',
                    borderRadius: 10,
                    padding: 24,
                    color: '#eee',
                }}
            >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                    <div>
                        <h2 style={{ margin: 0, color: '#ef5350', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                            <T20Icon name="monstro" size={22} color="#ef5350" /> Construtor de Ameaças (Manual Oficial)
                        </h2>
                        <small style={{ display: 'block', color: '#999' }}>
                            Ameaças de Arton (Tabelas 2-3 A/B/C) & Bestiário de Arton (Chefes Finais)
                        </small>
                    </div>
                    <button
                        onClick={onClose}
                        style={{ background: '#333', color: '#fff', border: '1px solid #555', borderRadius: 6, padding: '6px 12px', cursor: 'pointer' }}
                    >
                        Fechar
                    </button>
                </div>

                {erro && (
                    <div style={{ background: 'rgba(211,47,47,0.2)', border: '1px solid #ef5350', padding: 10, borderRadius: 6, marginBottom: 14, color: '#ffcdd2' }}>
                        {erro}
                    </div>
                )}

                {/* PASSO 0-2 */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: 12, marginBottom: 16 }}>
                    <div style={{ gridColumn: 'span 2' }}>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Nome da Ameaça *</label>
                        <input style={inputStyle} value={nome} onChange={e => setNome(e.target.value)} placeholder="Ex: Golem de Obsidiana" />
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Papel (Tabela 2-3)</label>
                        <select style={inputStyle} value={papel} onChange={e => setPapel(e.target.value as any)}>
                            <option value="solo">Solo (2-3 A)</option>
                            <option value="lacaio">Lacaio (2-3 B)</option>
                            <option value="especial">Especial (2-3 C)</option>
                        </select>
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>ND</label>
                        <select style={inputStyle} value={nd} onChange={e => setNd(e.target.value)}>
                            {(tabelas?.nds || ['1/4', '1/2', '1', '2', '3', '4', '5', '10', '15', '20', 'S', 'S+']).map(n => (
                                <option key={n} value={n}>ND {n}</option>
                            ))}
                        </select>
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Tipo</label>
                        <select style={inputStyle} value={tipo} onChange={e => setTipo(e.target.value)}>
                            {(tabelas?.tipos || ['Animal', 'Construto', 'Espírito', 'Humanoide', 'Monstro', 'Morto-vivo']).map(t => (
                                <option key={t} value={t}>{t}</option>
                            ))}
                        </select>
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Tamanho</label>
                        <select style={inputStyle} value={tamanho} onChange={e => setTamanho(e.target.value)}>
                            {(tabelas?.tamanhos || ['Minúsculo', 'Pequeno', 'Médio', 'Grande', 'Enorme', 'Colossal']).map(t => (
                                <option key={t} value={t}>{t}</option>
                            ))}
                        </select>
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Deslocamento</label>
                        <input style={inputStyle} value={deslocamento} onChange={e => setDeslocamento(e.target.value)} />
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Tesouro</label>
                        <select style={inputStyle} value={tesouro} onChange={e => setTesouro(e.target.value)}>
                            {(tabelas?.tesouros || ['Nenhum', 'Metade', 'Padrão', 'Dobro']).map(t => (
                                <option key={t} value={t}>{t}</option>
                            ))}
                        </select>
                    </div>
                </div>

                {/* PREVIEW OFICIAL DA TABELA 2-3 */}
                {linhaAtual && (
                    <div style={{ background: '#211818', border: '1px solid #6d2626', borderRadius: 8, padding: 14, marginBottom: 16 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
                            <strong style={{ color: '#ffb74d' }}>
                                Parâmetros Oficiais — {papel.toUpperCase()} ND {nd} ({linhaAtual.patamar})
                                {modeloChefe !== 'nenhum' && (
                                    <span style={{ marginLeft: 8, fontSize: '0.78rem', color: '#80cbc4' }}>
                                        • Chefe Final (CD {cdChefe}{rdChefe > 0 ? `, RD ${rdChefe}` : ''}, +2 PM/ND)
                                    </span>
                                )}
                            </strong>
                            <span style={{ fontSize: '0.82rem', color: '#bbb' }}>
                                Habilidades sugeridas: <strong>{habsSugeridas()}</strong>
                            </span>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(110px, 1fr))', gap: 8, textAlign: 'center' }}>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>ATAQUE</div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#ff8a65' }}>+{linhaAtual.ataque + ajusteAtaque}</div>
                            </div>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>DANO MÉDIO</div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#ff8a65' }}>{linhaAtual.dano_medio}</div>
                            </div>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>DEFESA</div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#64b5f6' }}>{linhaAtual.defesa + ajusteDefesa}</div>
                            </div>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>
                                    PV {modeloChefe === 'mestre_da_fonte' ? '(×2)' : modeloChefe === 'vilao_modular' ? '(Chefe)' : ''}
                                </div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#81c784' }}>{pvFinalPreview}</div>
                            </div>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>CD EFEITOS</div>
                                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#ce93d8' }}>{linhaAtual.cd + ajusteCd}</div>
                            </div>
                            <div style={{ background: '#181818', padding: 8, borderRadius: 6 }}>
                                <div style={{ fontSize: '0.72rem', color: '#aaa' }}>RES (80/50/20%)</div>
                                <div style={{ fontSize: '0.95rem', fontWeight: 'bold', color: '#ffd54f' }}>
                                    +{linhaAtual.res_forte} / +{linhaAtual.res_media} / {linhaAtual.res_fraca >= 0 ? `+${linhaAtual.res_fraca}` : linhaAtual.res_fraca}
                                </div>
                            </div>
                        </div>

                        {/* Distribuição de Resistências + Ajustes Finos */}
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: 10, marginTop: 12 }}>
                            <div>
                                <label style={{ fontSize: '0.75rem', color: '#bbb' }}>Res. Forte (+{linhaAtual.res_forte})</label>
                                <select style={inputStyle} value={resForte} onChange={e => setResForte(e.target.value)}>
                                    {RESISTENCIAS.map(r => <option key={r.id} value={r.id}>{r.label}</option>)}
                                </select>
                            </div>
                            <div>
                                <label style={{ fontSize: '0.75rem', color: '#bbb' }}>Res. Média (+{linhaAtual.res_media})</label>
                                <select style={inputStyle} value={resMedia} onChange={e => setResMedia(e.target.value)}>
                                    {RESISTENCIAS.map(r => <option key={r.id} value={r.id}>{r.label}</option>)}
                                </select>
                            </div>
                            <div>
                                <label style={{ fontSize: '0.75rem', color: '#bbb' }}>Res. Fraca ({linhaAtual.res_fraca >= 0 ? `+${linhaAtual.res_fraca}` : linhaAtual.res_fraca})</label>
                                <select style={inputStyle} value={resFraca} onChange={e => setResFraca(e.target.value)}>
                                    {RESISTENCIAS.map(r => <option key={r.id} value={r.id}>{r.label}</option>)}
                                </select>
                            </div>
                            <div>
                                <label style={{ fontSize: '0.75rem', color: '#bbb' }}>PM (opcional)</label>
                                <input style={inputStyle} type="number" value={pmManual} onChange={e => setPmManual(e.target.value)} placeholder={papel === 'especial' ? 'Auto' : '0'} />
                            </div>
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 8, marginTop: 10 }}>
                            <div>
                                <label style={{ fontSize: '0.72rem', color: '#999' }}>Ajuste Defesa</label>
                                <input style={inputStyle} type="number" value={ajusteDefesa} onChange={e => setAjusteDefesa(Number(e.target.value))} />
                            </div>
                            <div>
                                <label style={{ fontSize: '0.72rem', color: '#999' }}>Ajuste PV</label>
                                <input style={inputStyle} type="number" value={ajustePv} onChange={e => setAjustePv(Number(e.target.value))} />
                            </div>
                            <div>
                                <label style={{ fontSize: '0.72rem', color: '#999' }}>Ajuste Ataque</label>
                                <input style={inputStyle} type="number" value={ajusteAtaque} onChange={e => setAjusteAtaque(Number(e.target.value))} />
                            </div>
                            <div>
                                <label style={{ fontSize: '0.72rem', color: '#999' }}>Ajuste CD</label>
                                <input style={inputStyle} type="number" value={ajusteCd} onChange={e => setAjusteCd(Number(e.target.value))} />
                            </div>
                        </div>
                    </div>
                )}

                {/* MODELO DE CHEFE FINAL (Bestiário de Arton, p. 175–182) */}
                <div style={{ background: '#142022', border: '1px solid #00695c', borderRadius: 8, padding: 14, marginBottom: 16 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
                        <strong style={{ color: '#4db6ac', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                            <T20Icon name="deus" size={16} color="#4db6ac" /> Modelo de Chefe Final (Bestiário de Arton)
                        </strong>
                        <span style={{ fontSize: '0.75rem', color: '#80cbc4' }}>
                            Opcional • +2 ND (XP/Tesouro), Maior que a Morte, RD 5/10/20
                        </span>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 8, marginBottom: modeloChefe !== 'nenhum' ? 14 : 0 }}>
                        {[
                            {
                                id: 'nenhum' as const,
                                titulo: 'Nenhum (Ameaça Padrão)',
                                desc: 'Ficha padrão da Tabela 2-3 sem arquétipo de chefe final.',
                            },
                            {
                                id: 'mestre_da_fonte' as const,
                                titulo: 'Mestre da Fonte',
                                desc:
                                    tabelas?.modelos_chefe?.mestre_da_fonte?.resumo ||
                                    'Dobra PV, Fonte de Poder + Emanações em 3 estágios.',
                            },
                            {
                                id: 'vilao_modular' as const,
                                titulo: 'Vilão Modular',
                                desc:
                                    tabelas?.modelos_chefe?.vilao_modular?.resumo ||
                                    'NÃO dobra PV; 3 a 5 partes com 40% dos PV e turnos extras.',
                            },
                        ].map(op => {
                            const ativo = modeloChefe === op.id;
                            return (
                                <button
                                    key={op.id}
                                    type="button"
                                    onClick={() => selecionarModeloChefe(op.id)}
                                    style={{
                                        textAlign: 'left',
                                        padding: '10px 12px',
                                        borderRadius: 6,
                                        border: `1px solid ${ativo ? '#4db6ac' : '#2f4547'}`,
                                        background: ativo ? 'rgba(0, 105, 92, 0.35)' : '#181c1d',
                                        color: '#eee',
                                        cursor: 'pointer',
                                    }}
                                >
                                    <div style={{ fontWeight: 'bold', fontSize: '0.88rem', color: ativo ? '#80cbc4' : '#ddd', marginBottom: 4 }}>
                                        {op.titulo}
                                    </div>
                                    <div style={{ fontSize: '0.74rem', color: '#aaa', lineHeight: 1.35 }}>
                                        {op.desc}
                                    </div>
                                </button>
                            );
                        })}
                    </div>

                    {/* CONFIGURAÇÃO MESTRE DA FONTE */}
                    {modeloChefe === 'mestre_da_fonte' && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                            <div>
                                <div style={{ fontSize: '0.82rem', fontWeight: 'bold', color: '#80cbc4', marginBottom: 6 }}>
                                    1. Fonte de Poder (escolha 1 das 6 • CD {cdChefe})
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 8 }}>
                                    {listaFontesPoder.map(fp => {
                                        const sel = fontePoder === fp.id;
                                        return (
                                            <label
                                                key={fp.id}
                                                style={{
                                                    display: 'flex',
                                                    flexDirection: 'column',
                                                    gap: 4,
                                                    padding: 10,
                                                    borderRadius: 6,
                                                    border: `1px solid ${sel ? '#4db6ac' : '#2f4547'}`,
                                                    background: sel ? 'rgba(0, 150, 136, 0.2)' : '#1a1f20',
                                                    cursor: 'pointer',
                                                }}
                                            >
                                                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                                                    <input
                                                        type="radio"
                                                        name="fonte_poder"
                                                        checked={sel}
                                                        onChange={() => setFontePoder(fp.id)}
                                                    />
                                                    <strong style={{ fontSize: '0.85rem', color: sel ? '#b2dfdb' : '#eee' }}>{fp.nome}</strong>
                                                </div>
                                                {fp.pericias && fp.pericias.length > 0 && (
                                                    <div style={{ fontSize: '0.7rem', color: '#4db6ac' }}>
                                                        Perícias: {fp.pericias.join(' ou ')}
                                                    </div>
                                                )}
                                                <div style={{ fontSize: '0.74rem', color: '#bbb', lineHeight: 1.35 }}>
                                                    {expandidoChefe === fp.id ? fp.descricao : fp.resumo}
                                                </div>
                                                <button
                                                    type="button"
                                                    onClick={(e) => {
                                                        e.preventDefault();
                                                        setExpandidoChefe(expandidoChefe === fp.id ? null : fp.id);
                                                    }}
                                                    style={{ alignSelf: 'flex-start', background: 'transparent', border: 'none', color: '#80cbc4', fontSize: '0.7rem', cursor: 'pointer', padding: 0 }}
                                                >
                                                    {expandidoChefe === fp.id ? 'Ocultar regra completa' : 'Ver regra completa'}
                                                </button>
                                            </label>
                                        );
                                    })}
                                </div>
                            </div>

                            <div>
                                <div style={{ fontSize: '0.82rem', fontWeight: 'bold', color: '#80cbc4', marginBottom: 6 }}>
                                    2. Emanações (selecione 1 ou mais entre as 4 • CD {cdChefe})
                                </div>
                                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(270px, 1fr))', gap: 8 }}>
                                    {listaEmanacoes.map(em => {
                                        const sel = emanacoesSelecionadas.includes(em.id);
                                        return (
                                            <label
                                                key={em.id}
                                                style={{
                                                    display: 'flex',
                                                    flexDirection: 'column',
                                                    gap: 4,
                                                    padding: 10,
                                                    borderRadius: 6,
                                                    border: `1px solid ${sel ? '#4db6ac' : '#2f4547'}`,
                                                    background: sel ? 'rgba(0, 150, 136, 0.2)' : '#1a1f20',
                                                    cursor: 'pointer',
                                                }}
                                            >
                                                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                                                    <input
                                                        type="checkbox"
                                                        checked={sel}
                                                        onChange={() => toggleEmanacao(em.id)}
                                                    />
                                                    <strong style={{ fontSize: '0.85rem', color: sel ? '#b2dfdb' : '#eee' }}>{em.nome}</strong>
                                                </div>
                                                <div style={{ fontSize: '0.74rem', color: '#bbb', lineHeight: 1.35 }}>
                                                    {expandidoChefe === em.id ? em.descricao : em.resumo}
                                                </div>
                                                <button
                                                    type="button"
                                                    onClick={(e) => {
                                                        e.preventDefault();
                                                        setExpandidoChefe(expandidoChefe === em.id ? null : em.id);
                                                    }}
                                                    style={{ alignSelf: 'flex-start', background: 'transparent', border: 'none', color: '#80cbc4', fontSize: '0.7rem', cursor: 'pointer', padding: 0 }}
                                                >
                                                    {expandidoChefe === em.id ? 'Ocultar estágios' : 'Ver benefícios e 3 estágios'}
                                                </button>
                                            </label>
                                        );
                                    })}
                                </div>
                            </div>
                        </div>
                    )}

                    {/* CONFIGURAÇÃO VILÃO MODULAR */}
                    {modeloChefe === 'vilao_modular' && (
                        <div>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 8 }}>
                                <span style={{ fontSize: '0.82rem', fontWeight: 'bold', color: '#80cbc4' }}>
                                    Partes do Vilão Modular ({partesSelecionadas.length} selecionada(s) — recomendado 3 a 5)
                                </span>
                                <span style={{ fontSize: '0.74rem', color: '#bbb' }}>
                                    PV/parte normal: <strong>{pvParteNormal} PV</strong> (40%) • ND Recompensa: <strong>+{2 + Math.max(0, partesSelecionadas.length - 3)}</strong>
                                </span>
                            </div>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 8 }}>
                                {listaPartes.map(parte => {
                                    const qtd = contarParte(parte.id);
                                    const sel = qtd > 0;
                                    const pvEsta = parte.dobro_pv_parte ? pvParteNormal * 2 : pvParteNormal;
                                    return (
                                        <div
                                            key={parte.id}
                                            onClick={() => toggleParteModular(parte)}
                                            style={{
                                                display: 'flex',
                                                flexDirection: 'column',
                                                gap: 4,
                                                padding: 10,
                                                borderRadius: 6,
                                                border: `1px solid ${sel ? '#4db6ac' : '#2f4547'}`,
                                                background: sel ? 'rgba(0, 150, 136, 0.2)' : '#1a1f20',
                                                cursor: 'pointer',
                                            }}
                                        >
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6 }}>
                                                <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                                                    <input
                                                        type="checkbox"
                                                        checked={sel}
                                                        onChange={() => {}}
                                                    />
                                                    <strong style={{ fontSize: '0.84rem', color: sel ? '#b2dfdb' : '#eee' }}>
                                                        {parte.nome}
                                                        {qtd > 1 ? ` (${qtd}x)` : ''}
                                                    </strong>
                                                </div>
                                                <span style={{ fontSize: '0.68rem', color: '#80cbc4', border: '1px solid #2e6b62', borderRadius: 4, padding: '1px 5px', whiteSpace: 'nowrap' }}>
                                                    {pvEsta} PV
                                                </span>
                                            </div>
                                            {parte.tipo_acao && (
                                                <div style={{ fontSize: '0.68rem', color: '#80cbc4' }}>
                                                    Ações: {parte.tipo_acao}
                                                    {parte.max_escolhas && parte.max_escolhas > 1 ? ' • Clique novamente para 2x' : ''}
                                                </div>
                                            )}
                                            <div style={{ fontSize: '0.73rem', color: '#bbb', lineHeight: 1.35 }}>
                                                {expandidoChefe === parte.id ? parte.descricao : parte.resumo}
                                            </div>
                                            <button
                                                type="button"
                                                onClick={(e) => {
                                                    e.stopPropagation();
                                                    setExpandidoChefe(expandidoChefe === parte.id ? null : parte.id);
                                                }}
                                                style={{ alignSelf: 'flex-start', background: 'transparent', border: 'none', color: '#80cbc4', fontSize: '0.7rem', cursor: 'pointer', padding: 0 }}
                                            >
                                                {expandidoChefe === parte.id ? 'Ocultar detalhes' : 'Ver detalhes da parte'}
                                            </button>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    )}
                </div>

                {/* ATAQUES */}
                <div style={{ marginBottom: 16 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                        <strong style={{ color: '#ff8a65' }}>Ataques</strong>
                        <button
                            type="button"
                            onClick={() => setAtaques([...ataques, { nome: 'Mordida', tipo: 'corpo_a_corpo', bonus: (linhaAtual?.ataque || 6) + ajusteAtaque, dano: '1d8+4' }])}
                            style={{ background: '#333', color: '#fff', border: '1px solid #555', borderRadius: 6, padding: '4px 10px', cursor: 'pointer', fontSize: '0.8rem' }}
                        >
                            + Ataque
                        </button>
                    </div>
                    {ataques.map((a, idx) => (
                        <div key={idx} style={{ display: 'grid', gridTemplateColumns: '2fr 1.2fr 0.8fr 1.2fr auto', gap: 8, marginBottom: 6 }}>
                            <input style={inputStyle} value={a.nome} onChange={e => setAtaques(ataques.map((x, i) => i === idx ? { ...x, nome: e.target.value } : x))} placeholder="Nome do ataque" />
                            <select style={inputStyle} value={a.tipo} onChange={e => setAtaques(ataques.map((x, i) => i === idx ? { ...x, tipo: e.target.value as any } : x))}>
                                <option value="corpo_a_corpo">Corpo a Corpo</option>
                                <option value="distancia">À Distância</option>
                            </select>
                            <input style={inputStyle} type="number" value={a.bonus} onChange={e => setAtaques(ataques.map((x, i) => i === idx ? { ...x, bonus: Number(e.target.value) } : x))} placeholder="Bônus" />
                            <input style={inputStyle} value={a.dano} onChange={e => setAtaques(ataques.map((x, i) => i === idx ? { ...x, dano: e.target.value } : x))} placeholder="Ex: 2d8+8" />
                            <button type="button" onClick={() => setAtaques(ataques.filter((_, i) => i !== idx))} style={{ background: '#4a1c1c', color: '#fff', border: 'none', borderRadius: 6, padding: '0 10px', cursor: 'pointer' }}>×</button>
                        </div>
                    ))}
                </div>

                {/* HABILIDADES */}
                <div style={{ marginBottom: 16 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                        <strong style={{ color: '#ce93d8' }}>Habilidades ({habilidades.length})</strong>
                        <button
                            type="button"
                            onClick={() => setHabilidades([...habilidades, { nome: '', descricao: '', custo_pm: '', magica: false }])}
                            style={{ background: '#333', color: '#fff', border: '1px solid #555', borderRadius: 6, padding: '4px 10px', cursor: 'pointer', fontSize: '0.8rem' }}
                        >
                            + Habilidade
                        </button>
                    </div>
                    {habilidades.map((h, idx) => (
                        <div key={idx} style={{ background: '#1e1e1e', padding: 10, borderRadius: 6, marginBottom: 8, border: '1px solid #333' }}>
                            <div style={{ display: 'grid', gridTemplateColumns: '2fr 0.7fr auto auto', gap: 8, marginBottom: 6, alignItems: 'center' }}>
                                <input style={inputStyle} value={h.nome} onChange={e => setHabilidades(habilidades.map((x, i) => i === idx ? { ...x, nome: e.target.value } : x))} placeholder="Nome da habilidade" />
                                <input style={inputStyle} type="number" value={h.custo_pm} onChange={e => setHabilidades(habilidades.map((x, i) => i === idx ? { ...x, custo_pm: e.target.value } : x))} placeholder="PM" />
                                <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: 4 }}>
                                    <input type="checkbox" checked={h.magica} onChange={e => setHabilidades(habilidades.map((x, i) => i === idx ? { ...x, magica: e.target.checked } : x))} />
                                    Mágica
                                </label>
                                <button type="button" onClick={() => setHabilidades(habilidades.filter((_, i) => i !== idx))} style={{ background: '#4a1c1c', color: '#fff', border: 'none', borderRadius: 6, padding: '6px 10px', cursor: 'pointer' }}>×</button>
                            </div>
                            <textarea style={{ ...inputStyle, minHeight: 46 }} value={h.descricao} onChange={e => setHabilidades(habilidades.map((x, i) => i === idx ? { ...x, descricao: e.target.value } : x))} placeholder="Descrição mecânica da habilidade..." />
                        </div>
                    ))}
                </div>

                {/* ATRIBUTOS E EXTRAS */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: 8, marginBottom: 14 }}>
                    {(Object.keys(atributos) as Array<keyof typeof atributos>).map(k => (
                        <div key={k}>
                            <label style={{ fontSize: '0.72rem', color: '#aaa', textTransform: 'uppercase' }}>{k.slice(0, 3)}</label>
                            <input
                                style={inputStyle}
                                type="number"
                                value={atributos[k]}
                                onChange={e => setAtributos({ ...atributos, [k]: Number(e.target.value) })}
                            />
                        </div>
                    ))}
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 20 }}>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Sentidos (separados por vírgula)</label>
                        <input style={inputStyle} value={sentidosStr} onChange={e => setSentidosStr(e.target.value)} placeholder="Visão no escuro, Faro" />
                    </div>
                    <div>
                        <label style={{ fontSize: '0.8rem', color: '#bbb' }}>Equipamento</label>
                        <input style={inputStyle} value={equipamento} onChange={e => setEquipamento(e.target.value)} placeholder="Ex: Espada longa, couraça..." />
                    </div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                    <button onClick={onClose} style={{ background: '#333', color: '#fff', border: '1px solid #555', borderRadius: 6, padding: '10px 18px', cursor: 'pointer' }}>
                        Cancelar
                    </button>
                    <button
                        onClick={handleSalvar}
                        disabled={salvando}
                        style={{ background: '#d32f2f', color: '#fff', border: 'none', borderRadius: 6, padding: '10px 22px', fontWeight: 'bold', cursor: 'pointer' }}
                    >
                        {salvando ? 'Salvando...' : 'Salvar no Bestiário'}
                    </button>
                </div>
            </div>
        </div>
    );
};
