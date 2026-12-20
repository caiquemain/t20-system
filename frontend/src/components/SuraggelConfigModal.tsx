import React, { useEffect, useMemo, useRef, useState } from 'react';
import { T20Icon } from './T20Icon';
import { fetchDadosSuraggelVariantes } from '../services/api';
import type { SuraggelConfig } from '../types';

interface HerancaPlanarInfo {
    id: string;
    chave_hab: string;
    nome: string;
    plano: string;
    deus: string | null;
    deus_lore: string;
    fonte: string;
    resumo: string;
    descricao: string;
    escolhas_def: {
        tipo: string;
        opcoes?: string[];
        quantidade?: number;
        trocavel?: boolean;
    } | null;
}

interface CatalogoSuraggel {
    fonte: string;
    herancas: HerancaPlanarInfo[];
    magias_arcanas_1: string[];
    armas_exoticas: string[];
    pericias: string[];
    atributos: { chave: string; nome: string; sigla: string }[];
}

interface SuraggelConfigModalProps {
    aberto: boolean;
    raca: string; // "Suraggel (Aggelus)" | "Suraggel (Sulfure)"
    configInicial?: SuraggelConfig | null;
    onFechar: () => void;
    onConfirmar: (config: SuraggelConfig) => void;
}

const DEFAULT_CFG: SuraggelConfig = { heranca: 'classica', escolhas: {} };

export const SuraggelConfigModal: React.FC<SuraggelConfigModalProps> = ({
    aberto,
    raca,
    configInicial,
    onFechar,
    onConfirmar,
}) => {
    const [catalogo, setCatalogo] = useState<CatalogoSuraggel | null>(null);
    const [carregando, setCarregando] = useState(false);
    const [erro, setErro] = useState<string | null>(null);
    const [busca, setBusca] = useState('');

    const [heranca, setHeranca] = useState<string>(configInicial?.heranca || 'classica');
    const [escolhas, setEscolhas] = useState<SuraggelConfig['escolhas']>(configInicial?.escolhas || {});
    const [ultimoDado, setUltimoDado] = useState<number | null>(null);
    const prevAbertoRef = useRef(false);

    const ehAggelus = raca === 'Suraggel (Aggelus)';
    const habClassicaNome = ehAggelus ? 'Luz Sagrada' : 'Sombras Profanas';
    const habClassicaResumo = ehAggelus
        ? '+2 em Diplomacia e Intuição; lança Luz (Carisma; –1 PM se repetir).'
        : '+2 em Enganação e Furtividade; lança Escuridão (Inteligência; –1 PM se repetir).';

    useEffect(() => {
        const abriuAgora = aberto && !prevAbertoRef.current;
        prevAbertoRef.current = aberto;
        if (!abriuAgora) return;
        const base = configInicial || DEFAULT_CFG;
        setHeranca(base.heranca || 'classica');
        setEscolhas({ ...(base.escolhas || {}) });
        setBusca('');
        setUltimoDado(null);
        setErro(null);
    }, [aberto, configInicial]);

    useEffect(() => {
        if (!aberto || catalogo) return;
        setCarregando(true);
        fetchDadosSuraggelVariantes()
            .then(res => setCatalogo(res.data))
            .catch(() => setErro('Não foi possível carregar as Heranças Planares de Suraggel.'))
            .finally(() => setCarregando(false));
    }, [aberto, catalogo]);

    const herancaInfo = useMemo(() => {
        if (!catalogo || heranca === 'classica') return null;
        return catalogo.herancas.find(h => h.id === heranca) || null;
    }, [catalogo, heranca]);

    const herancasFiltradas = useMemo(() => {
        if (!catalogo) return [];
        const q = busca.trim().toLowerCase();
        if (!q) return catalogo.herancas;
        return catalogo.herancas.filter(h =>
            h.nome.toLowerCase().includes(q)
            || h.plano.toLowerCase().includes(q)
            || (h.deus_lore || '').toLowerCase().includes(q)
            || h.resumo.toLowerCase().includes(q)
        );
    }, [catalogo, busca]);

    const selecionarHeranca = (id: string) => {
        setHeranca(id);
        setUltimoDado(null);
        if (id === 'classica') {
            setEscolhas({});
            return;
        }
        const info = catalogo?.herancas.find(h => h.id === id);
        if (!info?.escolhas_def) {
            setEscolhas({});
            return;
        }
        const tipo = info.escolhas_def.tipo;
        if (tipo === 'atributo_aleatorio') {
            setEscolhas({ atributo: configInicial?.heranca === id ? configInicial.escolhas?.atributo : undefined });
        } else if (tipo === 'forma_selvagem') {
            setEscolhas({ forma_selvagem: info.escolhas_def.opcoes?.[0] || '' });
        } else if (tipo === 'pericias') {
            setEscolhas({ pericias: configInicial?.heranca === id ? [...(configInicial.escolhas?.pericias || [])] : [] });
        } else if (tipo === 'magia_arcana_1') {
            setEscolhas({
                magia: configInicial?.heranca === id ? configInicial.escolhas?.magia : (catalogo?.magias_arcanas_1?.[0] || ''),
                atributo_chave: (configInicial?.heranca === id ? configInicial.escolhas?.atributo_chave : 'Car') || 'Car',
            });
        } else if (tipo === 'habilidade_elfica') {
            setEscolhas({ habilidade_elfica: info.escolhas_def.opcoes?.[0] || 'Graça de Glórienn' });
        } else if (tipo === 'proficiencia_werra') {
            setEscolhas({ proficiencia_tipo: 'marciais', armas_exoticas: [] });
        } else {
            setEscolhas({});
        }
    };

    const rolarAlGazara = () => {
        const attrs = catalogo?.atributos || [];
        if (attrs.length === 0) return;
        const dado = Math.floor(Math.random() * 6) + 1;
        setUltimoDado(dado);
        setEscolhas(prev => ({ ...prev, atributo: attrs[dado - 1].chave }));
    };

    const alternarPericia = (pericia: string, limite: number) => {
        setEscolhas(prev => {
            const atuais = prev.pericias || [];
            if (atuais.includes(pericia)) {
                return { ...prev, pericias: atuais.filter(p => p !== pericia) };
            }
            if (atuais.length >= limite) return prev;
            return { ...prev, pericias: [...atuais, pericia] };
        });
    };

    const validar = (): string | null => {
        if (!herancaInfo?.escolhas_def) return null;
        const t = herancaInfo.escolhas_def.tipo;
        if (t === 'atributo_aleatorio' && !escolhas.atributo) {
            return 'Role 1d6 ou selecione manualmente o atributo de Al-Gazara.';
        }
        if (t === 'pericias') {
            const qtd = herancaInfo.escolhas_def.quantidade || 2;
            if ((escolhas.pericias || []).length !== qtd) {
                return `Selecione exatamente ${qtd} perícia(s) para ${herancaInfo.nome}.`;
            }
        }
        if (t === 'magia_arcana_1' && !escolhas.magia) {
            return 'Escolha a magia arcana de 1º círculo.';
        }
        if (t === 'proficiencia_werra' && escolhas.proficiencia_tipo === 'exoticas') {
            const armas = (escolhas.armas_exoticas || []).filter(Boolean);
            if (new Set(armas).size !== 2) {
                return 'Escolha exatamente 2 armas exóticas diferentes.';
            }
        }
        return null;
    };

    const handleConfirmar = () => {
        const msgErro = validar();
        if (msgErro) {
            setErro(msgErro);
            return;
        }
        setErro(null);
        onConfirmar({ heranca, escolhas });
    };

    if (!aberto) return null;

    return (
        <div
            onClick={onFechar}
            style={{
                position: 'fixed', inset: 0, zIndex: 1300,
                background: 'rgba(6, 8, 16, 0.82)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                padding: 16, backdropFilter: 'blur(4px)',
            }}
        >
            <div
                onClick={e => e.stopPropagation()}
                style={{
                    width: 'min(980px, 100%)', maxHeight: '90vh',
                    background: '#141724', border: '1px solid #394066',
                    borderRadius: 14, overflow: 'hidden',
                    display: 'flex', flexDirection: 'column',
                    boxShadow: '0 24px 60px rgba(0,0,0,0.65)',
                }}
            >
                {/* Cabeçalho */}
                <div style={{
                    padding: '16px 20px',
                    borderBottom: '1px solid #2b3150',
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    background: 'linear-gradient(90deg, rgba(123,31,162,0.18), rgba(255,215,0,0.08))',
                }}>
                    <div>
                        <h3 style={{ margin: 0, color: '#ffd700', display: 'flex', alignItems: 'center', gap: 8, fontSize: '1.15rem' }}>
                            <T20Icon name="raca" size={20} color="#ffd700" />
                            Herança Planar — {raca}
                        </h3>
                        <p style={{ margin: '4px 0 0', color: '#aab2d5', fontSize: '0.82rem' }}>
                            Deuses de Arton (pp. 32, 36–37): mantenha {habClassicaNome} ou substitua por uma das 22 Heranças Planares.
                        </p>
                    </div>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{
                            background: 'transparent', border: '1px solid #3e4568',
                            color: '#cbd5e1', borderRadius: 8, padding: '6px 12px', cursor: 'pointer',
                        }}
                    >
                        Fechar
                    </button>
                </div>

                {/* Conteúdo */}
                <div style={{ padding: 18, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 14 }}>
                    {carregando && <div style={{ color: '#cbd5e1', textAlign: 'center', padding: 24 }}>Carregando Heranças Planares...</div>}
                    {erro && (
                        <div style={{
                            padding: '10px 14px', borderRadius: 8,
                            background: 'rgba(239,68,68,0.14)', border: '1px solid rgba(239,68,68,0.45)',
                            color: '#fca5a5', fontSize: '0.86rem',
                        }}>
                            {erro}
                        </div>
                    )}

                    {/* Opção Clássica */}
                    <button
                        type="button"
                        onClick={() => selecionarHeranca('classica')}
                        style={{
                            textAlign: 'left', padding: '12px 16px', borderRadius: 10, cursor: 'pointer',
                            background: heranca === 'classica' ? 'rgba(255,215,0,0.13)' : '#1b1f31',
                            border: heranca === 'classica' ? '1.5px solid #ffd700' : '1px solid #2f3656',
                            color: '#f1f5f9',
                        }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                            <strong style={{ color: heranca === 'classica' ? '#ffd700' : '#fff' }}>
                                Clássica — {habClassicaNome}
                            </strong>
                            <span style={{ fontSize: '0.72rem', padding: '2px 8px', borderRadius: 99, background: '#262d49', color: '#cbd5e1' }}>
                                T20 JdA
                            </span>
                        </div>
                        <div style={{ fontSize: '0.82rem', color: '#b8c0dc', marginTop: 4 }}>{habClassicaResumo}</div>
                    </button>

                    {/* Busca */}
                    <input
                        type="text"
                        value={busca}
                        onChange={e => setBusca(e.target.value)}
                        placeholder="Filtrar por nome, plano, divindade ou efeito (ex.: Valkaria, RD, voo, +2 Defesa)..."
                        style={{
                            width: '100%', padding: '10px 12px', borderRadius: 8,
                            background: '#0f121d', border: '1px solid #353d60',
                            color: '#fff', fontSize: '0.88rem', boxSizing: 'border-box',
                        }}
                    />

                    {/* Grid das 22 Heranças Planares */}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(265px, 1fr))', gap: 10 }}>
                        {herancasFiltradas.map(h => {
                            const sel = heranca === h.id;
                            return (
                                <button
                                    key={h.id}
                                    type="button"
                                    onClick={() => selecionarHeranca(h.id)}
                                    style={{
                                        textAlign: 'left', padding: '11px 13px', borderRadius: 10, cursor: 'pointer',
                                        background: sel ? 'rgba(156,39,176,0.22)' : '#1a1e30',
                                        border: sel ? '1.5px solid #ce93d8' : '1px solid #2d3452',
                                        color: '#f1f5f9', display: 'flex', flexDirection: 'column', gap: 5,
                                    }}
                                >
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6 }}>
                                        <span style={{ fontWeight: 700, fontSize: '0.88rem', color: sel ? '#ffd700' : '#fff' }}>
                                            {h.nome.replace('Herança de ', '')}
                                        </span>
                                        <span style={{
                                            fontSize: '0.7rem', padding: '2px 7px', borderRadius: 99,
                                            background: h.deus ? 'rgba(255,215,0,0.12)' : 'rgba(148,163,184,0.14)',
                                            color: h.deus ? '#ffd700' : '#94a3b8',
                                            whiteSpace: 'nowrap',
                                        }}>
                                            {h.deus_lore}
                                        </span>
                                    </div>
                                    <div style={{ fontSize: '0.77rem', color: '#c4cbe3', lineHeight: 1.35 }}>
                                        {h.resumo}
                                    </div>
                                </button>
                            );
                        })}
                    </div>

                    {/* Painel de detalhe e sub-escolhas */}
                    {herancaInfo && (
                        <div style={{
                            padding: 16, borderRadius: 10,
                            background: '#101320', border: '1px solid #4d3b75',
                            display: 'flex', flexDirection: 'column', gap: 12,
                        }}>
                            <div>
                                <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                                    <strong style={{ color: '#ffd700', fontSize: '1rem' }}>{herancaInfo.nome}</strong>
                                    <span style={{ fontSize: '0.75rem', color: '#d8b4fe' }}>
                                        Plano: {herancaInfo.plano} • Divindade: {herancaInfo.deus_lore}
                                    </span>
                                </div>
                                <p style={{ margin: '6px 0 0', fontSize: '0.84rem', color: '#cbd5e1', lineHeight: 1.45 }}>
                                    {herancaInfo.descricao}
                                </p>
                                {herancaInfo.deus && (
                                    <div style={{
                                        marginTop: 8, fontSize: '0.78rem', color: '#86efac',
                                        display: 'inline-flex', alignItems: 'center', gap: 6,
                                    }}>
                                        <T20Icon name="deus" size={13} color="#86efac" />
                                        Exceção de Deuses de Arton (p. 32): libera devoção a {herancaInfo.deus}.
                                    </div>
                                )}
                            </div>

                            {/* Al-Gazara: Rolar 1d6 + manual */}
                            {herancaInfo.escolhas_def?.tipo === 'atributo_aleatorio' && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                                        <button
                                            type="button"
                                            onClick={rolarAlGazara}
                                            style={{
                                                padding: '8px 14px', borderRadius: 8, cursor: 'pointer',
                                                background: '#7c3aed', border: 'none', color: '#fff',
                                                fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: 6,
                                            }}
                                        >
                                            <T20Icon name="dado" size={15} color="#fff" />
                                            Rolar 1d6 (Atributo Aleatório)
                                        </button>
                                        {ultimoDado !== null && (
                                            <span style={{ color: '#ffd700', fontSize: '0.86rem', fontWeight: 600 }}>
                                                Resultado: {ultimoDado} → {(catalogo?.atributos?.[ultimoDado - 1]?.nome) || ''} (+1)
                                            </span>
                                        )}
                                    </div>
                                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                                        {(catalogo?.atributos || []).map(a => {
                                            const ativo = escolhas.atributo === a.chave;
                                            return (
                                                <button
                                                    key={a.chave}
                                                    type="button"
                                                    onClick={() => setEscolhas(prev => ({ ...prev, atributo: a.chave }))}
                                                    style={{
                                                        padding: '6px 12px', borderRadius: 7, cursor: 'pointer',
                                                        background: ativo ? 'rgba(255,215,0,0.2)' : '#1a1e30',
                                                        border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                        color: ativo ? '#ffd700' : '#cbd5e1', fontSize: '0.82rem',
                                                    }}
                                                >
                                                    {a.sigla} ({a.nome})
                                                </button>
                                            );
                                        })}
                                    </div>
                                </div>
                            )}

                            {/* Arbória / Chacina: Forma Selvagem */}
                            {herancaInfo.escolhas_def?.tipo === 'forma_selvagem' && (
                                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                                    {(herancaInfo.escolhas_def.opcoes || []).map(op => {
                                        const ativo = escolhas.forma_selvagem === op;
                                        return (
                                            <button
                                                key={op}
                                                type="button"
                                                onClick={() => setEscolhas(prev => ({ ...prev, forma_selvagem: op }))}
                                                style={{
                                                    padding: '7px 14px', borderRadius: 8, cursor: 'pointer',
                                                    background: ativo ? 'rgba(255,215,0,0.18)' : '#1a1e30',
                                                    border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                    color: ativo ? '#ffd700' : '#cbd5e1', fontSize: '0.84rem',
                                                }}
                                            >
                                                Forma {op}
                                            </button>
                                        );
                                    })}
                                </div>
                            )}

                            {/* Nivenciuén: Habilidade Élfica */}
                            {herancaInfo.escolhas_def?.tipo === 'habilidade_elfica' && (
                                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                                    {(herancaInfo.escolhas_def.opcoes || []).map(op => {
                                        const ativo = escolhas.habilidade_elfica === op;
                                        const desc = op === 'Sangue Mágico' ? '+1 PM por nível' : 'Deslocamento base 12m';
                                        return (
                                            <button
                                                key={op}
                                                type="button"
                                                onClick={() => setEscolhas(prev => ({ ...prev, habilidade_elfica: op }))}
                                                style={{
                                                    padding: '8px 14px', borderRadius: 8, cursor: 'pointer',
                                                    background: ativo ? 'rgba(255,215,0,0.18)' : '#1a1e30',
                                                    border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                    color: ativo ? '#ffd700' : '#cbd5e1', fontSize: '0.84rem',
                                                }}
                                            >
                                                {op} ({desc})
                                            </button>
                                        );
                                    })}
                                </div>
                            )}

                            {/* Deathok / Pelágia / Ramknal: seleção de perícias */}
                            {herancaInfo.escolhas_def?.tipo === 'pericias' && (() => {
                                const limite = herancaInfo.escolhas_def.quantidade || 2;
                                const opcoes = herancaInfo.escolhas_def.opcoes || catalogo?.pericias || [];
                                const selecionadas = escolhas.pericias || [];
                                return (
                                    <div>
                                        <div style={{ fontSize: '0.82rem', color: '#ffd700', marginBottom: 8 }}>
                                            Escolha {limite} perícias ({selecionadas.length}/{limite})
                                            {herancaInfo.escolhas_def.trocavel ? ' — pode trocar toda manhã na Ficha' : ''}
                                        </div>
                                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                                            {opcoes.map(p => {
                                                const ativo = selecionadas.includes(p);
                                                return (
                                                    <button
                                                        key={p}
                                                        type="button"
                                                        onClick={() => alternarPericia(p, limite)}
                                                        style={{
                                                            padding: '5px 10px', borderRadius: 7, cursor: 'pointer',
                                                            background: ativo ? 'rgba(255,215,0,0.2)' : '#1a1e30',
                                                            border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                            color: ativo ? '#ffd700' : '#cbd5e1', fontSize: '0.8rem',
                                                        }}
                                                    >
                                                        {p}
                                                    </button>
                                                );
                                            })}
                                        </div>
                                    </div>
                                );
                            })()}

                            {/* Magika: magia arcana de 1º círculo + atributo-chave */}
                            {herancaInfo.escolhas_def?.tipo === 'magia_arcana_1' && (
                                <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'flex-end' }}>
                                    <label style={{ flex: '1 1 260px', display: 'flex', flexDirection: 'column', gap: 4, fontSize: '0.8rem', color: '#cbd5e1' }}>
                                        Magia Arcana de 1º Círculo
                                        <select
                                            value={escolhas.magia || ''}
                                            onChange={e => setEscolhas(prev => ({ ...prev, magia: e.target.value }))}
                                            style={{
                                                padding: '8px 10px', borderRadius: 7,
                                                background: '#1a1e30', border: '1px solid #3e466e', color: '#fff',
                                            }}
                                        >
                                            {(catalogo?.magias_arcanas_1 || []).map(m => (
                                                <option key={m} value={m}>{m}</option>
                                            ))}
                                        </select>
                                    </label>
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: '0.8rem', color: '#cbd5e1' }}>
                                        <span>Atributo-Chave</span>
                                        <div style={{ display: 'flex', gap: 6 }}>
                                            {(['Int', 'Car'] as const).map(at => {
                                                const ativo = (escolhas.atributo_chave || 'Car') === at;
                                                return (
                                                    <button
                                                        key={at}
                                                        type="button"
                                                        onClick={() => setEscolhas(prev => ({ ...prev, atributo_chave: at }))}
                                                        style={{
                                                            padding: '8px 14px', borderRadius: 7, cursor: 'pointer',
                                                            background: ativo ? 'rgba(255,215,0,0.2)' : '#1a1e30',
                                                            border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                            color: ativo ? '#ffd700' : '#cbd5e1',
                                                        }}
                                                    >
                                                        {at === 'Int' ? 'Inteligência' : 'Carisma'}
                                                    </button>
                                                );
                                            })}
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* Werra: Armas Marciais ou 2 Exóticas */}
                            {herancaInfo.escolhas_def?.tipo === 'proficiencia_werra' && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                                    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                                        {(['marciais', 'exoticas'] as const).map(tipo => {
                                            const ativo = (escolhas.proficiencia_tipo || 'marciais') === tipo;
                                            return (
                                                <button
                                                    key={tipo}
                                                    type="button"
                                                    onClick={() => setEscolhas(prev => ({
                                                        ...prev,
                                                        proficiencia_tipo: tipo,
                                                        armas_exoticas: tipo === 'exoticas' ? (prev.armas_exoticas || []) : [],
                                                    }))}
                                                    style={{
                                                        padding: '7px 14px', borderRadius: 8, cursor: 'pointer',
                                                        background: ativo ? 'rgba(255,215,0,0.2)' : '#1a1e30',
                                                        border: ativo ? '1px solid #ffd700' : '1px solid #353c5e',
                                                        color: ativo ? '#ffd700' : '#cbd5e1', fontSize: '0.84rem',
                                                    }}
                                                >
                                                    {tipo === 'marciais' ? 'Armas Marciais' : '2 Armas Exóticas'}
                                                </button>
                                            );
                                        })}
                                    </div>
                                    {escolhas.proficiencia_tipo === 'exoticas' && (
                                        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                                            {[0, 1].map(idx => (
                                                <label key={idx} style={{ flex: '1 1 200px', display: 'flex', flexDirection: 'column', gap: 4, fontSize: '0.8rem', color: '#cbd5e1' }}>
                                                    Arma Exótica {idx + 1}
                                                    <select
                                                        value={escolhas.armas_exoticas?.[idx] || ''}
                                                        onChange={e => {
                                                            const next = [...(escolhas.armas_exoticas || ['', ''])];
                                                            next[idx] = e.target.value;
                                                            setEscolhas(prev => ({ ...prev, armas_exoticas: next.filter(Boolean) }));
                                                        }}
                                                        style={{
                                                            padding: '8px 10px', borderRadius: 7,
                                                            background: '#1a1e30', border: '1px solid #3e466e', color: '#fff',
                                                        }}
                                                    >
                                                        <option value="">Selecione...</option>
                                                        {(catalogo?.armas_exoticas || []).map(a => (
                                                            <option key={a} value={a}>{a}</option>
                                                        ))}
                                                    </select>
                                                </label>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    )}
                </div>

                {/* Rodapé */}
                <div style={{
                    padding: '14px 20px', borderTop: '1px solid #2b3150',
                    display: 'flex', justifyContent: 'flex-end', gap: 10,
                    background: '#111420',
                }}>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{
                            padding: '9px 16px', borderRadius: 8, cursor: 'pointer',
                            background: 'transparent', border: '1px solid #3e4568', color: '#cbd5e1',
                        }}
                    >
                        Cancelar
                    </button>
                    <button
                        type="button"
                        onClick={handleConfirmar}
                        style={{
                            padding: '9px 20px', borderRadius: 8, cursor: 'pointer',
                            background: 'linear-gradient(135deg, #ffd700, #f59e0b)',
                            border: 'none', color: '#111', fontWeight: 700,
                        }}
                    >
                        Confirmar Escolha
                    </button>
                </div>
            </div>
        </div>
    );
};
