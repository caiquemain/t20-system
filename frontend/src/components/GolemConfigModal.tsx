import React, { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { T20Icon } from './T20Icon';
import { fetchDadosGolemDesperto } from '../services/api';
import type { GolemConfig } from '../types';

interface ChassiInfo {
    nome: string;
    attrs: Record<string, number>;
    escolhas_attrs?: number;
    deslocamento: number;
    defesa_bonus?: number;
    penalidade_armadura?: number;
    imunidade_penalidade_mov?: string[];
    imunidades?: string[];
    rd?: string[];
    fontes_bloqueadas?: string[];
    tamanho_fixo?: string | null;
    armadura_acoplada?: boolean;
    pericias_escolha?: number;
    descricao: string;
}

interface FonteEnergiaInfo {
    nome: string;
    requer_elemento?: boolean;
    elementos?: Record<string, { nome: string; dano: string }>;
    imunidades?: string[];
    descricao: string;
}

interface TamanhoInfo {
    nome: string;
    tamanho_enum: string;
    attrs: Record<string, number>;
    descricao: string;
}

interface CatalogoGolemDesperto {
    base_attrs: Record<string, number>;
    chassis: Record<string, ChassiInfo>;
    fontes_energia: Record<string, FonteEnergiaInfo>;
    tamanhos: Record<string, TamanhoInfo>;
}

interface GolemConfigModalProps {
    aberto: boolean;
    passoInicial?: 'versao' | 'configurar';
    configInicial?: GolemConfig | null;
    onFechar: () => void;
    onEscolherClassico: () => void;
    onConfirmarDesperto: (config: GolemConfig) => void;
}

const LABELS_ATTR: Record<string, string> = {
    for: 'FOR',
    des: 'DES',
    con: 'CON',
    int: 'INT',
    sab: 'SAB',
    car: 'CAR',
};

const DEFAULT_CONFIG: GolemConfig = {
    chassi: 'ferro',
    fonte_energia: 'elemental',
    elemento: 'fogo',
    tamanho: 'medio',
};

function formatarAttrs(attrs: Record<string, number>, escolhas = 0): string {
    const partes = Object.entries(attrs || {})
        .filter(([, v]) => v !== 0)
        .map(([k, v]) => `${LABELS_ATTR[k] || k.toUpperCase()} ${v > 0 ? `+${v}` : v}`);
    if (escolhas > 0) partes.push(`+${escolhas === 2 ? '1 em 2 atributos' : `1 em ${escolhas} atributo(s)`}`);
    return partes.join(', ') || 'Sem ajustes';
}

export const GolemConfigModal: React.FC<GolemConfigModalProps> = ({
    aberto,
    passoInicial = 'versao',
    configInicial,
    onFechar,
    onEscolherClassico,
    onConfirmarDesperto,
}) => {
    const [passo, setPasso] = useState<'versao' | 'configurar'>(passoInicial);
    const [catalogo, setCatalogo] = useState<CatalogoGolemDesperto | null>(null);
    const [carregando, setCarregando] = useState(false);
    const [erro, setErro] = useState<string | null>(null);

    const [chassi, setChassi] = useState<string>(configInicial?.chassi || DEFAULT_CONFIG.chassi);
    const [fonte, setFonte] = useState<string>(configInicial?.fonte_energia || DEFAULT_CONFIG.fonte_energia);
    const [elemento, setElemento] = useState<string>(configInicial?.elemento || DEFAULT_CONFIG.elemento || 'fogo');
    const [tamanho, setTamanho] = useState<string>(configInicial?.tamanho || DEFAULT_CONFIG.tamanho);
    const prevAbertoRef = useRef(false);

    useEffect(() => {
        const abriuAgora = aberto && !prevAbertoRef.current;
        prevAbertoRef.current = aberto;
        if (!abriuAgora) return;
        setPasso(passoInicial);
        setChassi(configInicial?.chassi || DEFAULT_CONFIG.chassi);
        setFonte(configInicial?.fonte_energia || DEFAULT_CONFIG.fonte_energia);
        setElemento(configInicial?.elemento || DEFAULT_CONFIG.elemento || 'fogo');
        setTamanho(configInicial?.tamanho || DEFAULT_CONFIG.tamanho);
        setErro(null);
    }, [aberto, passoInicial, configInicial]);

    useEffect(() => {
        if (!aberto || catalogo) return;
        setCarregando(true);
        fetchDadosGolemDesperto()
            .then(res => setCatalogo(res.data))
            .catch(() => setErro('Não foi possível carregar as opções do Golem Desperto.'))
            .finally(() => setCarregando(false));
    }, [aberto, catalogo]);

    useEffect(() => {
        if (!aberto) return;
        const onKey = (e: KeyboardEvent) => {
            if (e.key === 'Escape') onFechar();
        };
        window.addEventListener('keydown', onKey);
        return () => window.removeEventListener('keydown', onKey);
    }, [aberto, onFechar]);

    const chassiInfo = catalogo?.chassis[chassi];
    const fonteInfo = catalogo?.fontes_energia[fonte];
    const tamInfo = catalogo?.tamanhos[tamanho];
    const fontesBloqueadas = useMemo(() => chassiInfo?.fontes_bloqueadas || [], [chassiInfo]);

    // Ajusta automaticamente combinações bloqueadas ao trocar de chassi
    useEffect(() => {
        if (!chassiInfo) return;
        if (chassiInfo.tamanho_fixo && tamanho !== chassiInfo.tamanho_fixo) {
            setTamanho(chassiInfo.tamanho_fixo);
        }
        const blq = chassiInfo.fontes_bloqueadas || [];
        if (blq.includes(fonte)) {
            setFonte('alquimica');
        } else if (fonte === 'elemental' && blq.includes(`elemental:${elemento}`)) {
            const elemOpts = Object.keys(catalogo?.fontes_energia.elemental?.elementos || {});
            const permitido = elemOpts.find(e => !blq.includes(`elemental:${e}`));
            if (permitido) setElemento(permitido);
        }
    }, [chassi, chassiInfo, fonte, elemento, tamanho, catalogo]);

    const previewAttrs = useMemo(() => {
        const total: Record<string, number> = { ...(catalogo?.base_attrs || { for: 1, car: -1 }) };
        for (const [k, v] of Object.entries(chassiInfo?.attrs || {})) {
            total[k] = (total[k] || 0) + v;
        }
        for (const [k, v] of Object.entries(tamInfo?.attrs || {})) {
            total[k] = (total[k] || 0) + v;
        }
        return total;
    }, [catalogo, chassiInfo, tamInfo]);

    if (!aberto) return null;

    const handleConfirmar = () => {
        const cfg: GolemConfig = {
            chassi,
            fonte_energia: fonte,
            elemento: fonte === 'elemental' ? elemento : null,
            tamanho: chassiInfo?.tamanho_fixo || tamanho,
        };
        onConfirmarDesperto(cfg);
    };

    return createPortal(
        <div
            role="dialog"
            aria-modal="true"
            aria-label="Escolher versão e configuração do Golem"
            onClick={onFechar}
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0, 0, 0, 0.8)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 2100,
                padding: 16,
            }}
        >
            <div
                onClick={e => e.stopPropagation()}
                style={{
                    width: '100%',
                    maxWidth: passo === 'versao' ? 760 : 880,
                    maxHeight: '92vh',
                    overflowY: 'auto',
                    background: '#161626',
                    border: '1px solid rgba(255, 215, 0, 0.5)',
                    borderRadius: 12,
                    padding: 22,
                    color: '#f1f5f9',
                    boxShadow: '0 24px 60px rgba(0,0,0,0.65)',
                }}
            >
                {/* Cabeçalho */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <T20Icon name="raca" size={22} color="#ffd700" />
                        <div>
                            <h2 style={{ margin: 0, fontSize: '1.2rem', color: '#ffd700' }}>
                                {passo === 'versao'
                                    ? 'Qual Golem você deseja usar?'
                                    : 'Configurar Golem Desperto (Ameaças de Arton)'}
                            </h2>
                            <div style={{ fontSize: '0.8rem', color: '#94a3b8' }}>
                                {passo === 'versao'
                                    ? 'Você está com T20 JdA e Ameaças de Arton ativos — escolha a versão para montar sua ficha.'
                                    : 'Escolha Chassi, Fonte de Energia e Tamanho. Você pode alterar depois na Ficha.'}
                            </div>
                        </div>
                    </div>
                    <button
                        type="button"
                        onClick={onFechar}
                        aria-label="Fechar"
                        style={{
                            background: 'transparent',
                            border: '1px solid rgba(148,163,184,0.35)',
                            color: '#cbd5e1',
                            borderRadius: 6,
                            padding: 6,
                            cursor: 'pointer',
                            display: 'inline-flex',
                        }}
                    >
                        <T20Icon name="fechar" size={16} />
                    </button>
                </div>

                {/* PASSO 1: ESCOLHA ENTRE OS 2 GOLENS */}
                {passo === 'versao' && (
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: 16 }}>
                        <div
                            onClick={onEscolherClassico}
                            style={{
                                background: 'rgba(183, 28, 28, 0.1)',
                                border: '1px solid rgba(239, 83, 80, 0.45)',
                                borderRadius: 10,
                                padding: 18,
                                cursor: 'pointer',
                                display: 'flex',
                                flexDirection: 'column',
                                gap: 10,
                                transition: 'transform 0.15s',
                            }}
                        >
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <strong style={{ fontSize: '1.08rem', color: '#ffcdd2' }}>Golem Clássico</strong>
                                <span style={{ fontSize: '0.7rem', fontWeight: 700, padding: '2px 8px', borderRadius: 999, background: '#b71c1c', color: '#fff' }}>
                                    T20 JdA
                                </span>
                            </div>
                            <div style={{ fontSize: '0.84rem', color: '#ffd700', fontWeight: 700 }}>
                                FOR +2, CON +1, CAR –1
                            </div>
                            <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.82rem', color: '#cbd5e1', lineHeight: 1.55 }}>
                                <li><strong>Chassi de Ferro fixo:</strong> deslocamento 6m, +2 Defesa, penalidade –2.</li>
                                <li><strong>Fonte Elemental:</strong> imune a 1 elemento (cura metade do dano mágico).</li>
                                <li><strong>Propósito de Criação:</strong> sem Origem, +1 Poder Geral.</li>
                                <li>Tamanho Médio.</li>
                            </ul>
                            <button
                                type="button"
                                style={{
                                    marginTop: 'auto',
                                    padding: '9px 14px',
                                    background: '#b71c1c',
                                    color: '#fff',
                                    border: 'none',
                                    borderRadius: 7,
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                }}
                            >
                                Usar Golem Clássico (JdA)
                            </button>
                        </div>

                        <div
                            onClick={() => setPasso('configurar')}
                            style={{
                                background: 'rgba(106, 27, 154, 0.14)',
                                border: '1px solid rgba(206, 147, 216, 0.55)',
                                borderRadius: 10,
                                padding: 18,
                                cursor: 'pointer',
                                display: 'flex',
                                flexDirection: 'column',
                                gap: 10,
                            }}
                        >
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <strong style={{ fontSize: '1.08rem', color: '#f3e5f5' }}>Golem Desperto</strong>
                                <span style={{ fontSize: '0.7rem', fontWeight: 700, padding: '2px 8px', borderRadius: 999, background: '#7b1fa2', color: '#fff' }}>
                                    Ameaças de Arton
                                </span>
                            </div>
                            <div style={{ fontSize: '0.84rem', color: '#ffd700', fontWeight: 700 }}>
                                FOR +1, CAR –1 (cumulativo com Chassi &amp; Tamanho)
                            </div>
                            <ul style={{ margin: 0, paddingLeft: 18, fontSize: '0.82rem', color: '#cbd5e1', lineHeight: 1.55 }}>
                                <li><strong>9 Chassis:</strong> Barro, Bronze, Carne, Espelhos, Ferro, Gelo Eterno, Pedra, Sucata e <strong>Mashin</strong>.</li>
                                <li><strong>4 Fontes de Energia:</strong> Alquímica, Elemental, Sagrada e Vapor.</li>
                                <li><strong>3 Tamanhos:</strong> Pequeno (DES +1), Médio ou Grande (DES –1).</li>
                                <li><strong>Propósito de Criação:</strong> sem Origem, +1 Poder Geral.</li>
                            </ul>
                            <button
                                type="button"
                                style={{
                                    marginTop: 'auto',
                                    padding: '9px 14px',
                                    background: '#7b1fa2',
                                    color: '#fff',
                                    border: 'none',
                                    borderRadius: 7,
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                }}
                            >
                                Montar Golem Desperto
                            </button>
                        </div>
                    </div>
                )}

                {/* PASSO 2: CONFIGURADOR MODULAR DO GOLEM DESPERTO */}
                {passo === 'configurar' && (
                    <div style={{ display: 'grid', gap: 18 }}>
                        {carregando && (
                            <div style={{ textAlign: 'center', padding: 24, color: '#94a3b8' }}>
                                Carregando opções do Golem Desperto...
                            </div>
                        )}
                        {erro && (
                            <div style={{ padding: 12, borderRadius: 8, background: 'rgba(239,68,68,0.15)', color: '#fca5a5', fontSize: '0.86rem' }}>
                                {erro}
                            </div>
                        )}

                        {catalogo && (
                            <>
                                {/* Preview ao vivo */}
                                <div
                                    style={{
                                        background: 'rgba(255, 215, 0, 0.08)',
                                        border: '1px solid rgba(255, 215, 0, 0.4)',
                                        borderRadius: 10,
                                        padding: '12px 14px',
                                        display: 'flex',
                                        flexWrap: 'wrap',
                                        justifyContent: 'space-between',
                                        alignItems: 'center',
                                        gap: 10,
                                        fontSize: '0.83rem',
                                    }}
                                >
                                    <div>
                                        <span style={{ color: '#ffd700', fontWeight: 700 }}>Resumo Racial: </span>
                                        <strong>{chassiInfo?.nome}</strong> • <strong>{fonteInfo?.nome}{fonte === 'elemental' ? ` (${catalogo.fontes_energia.elemental?.elementos?.[elemento]?.nome || elemento})` : ''}</strong> • <strong>{tamInfo?.nome}</strong>
                                    </div>
                                    <div style={{ color: '#e2e8f0', fontWeight: 700 }}>
                                        {formatarAttrs(previewAttrs, chassiInfo?.escolhas_attrs || 0)} • {chassiInfo?.deslocamento || 9}m
                                        {chassiInfo?.defesa_bonus ? ` • +${chassiInfo.defesa_bonus} Def` : ''}
                                        {chassiInfo?.rd?.length ? ` • RD ${chassiInfo.rd.join(', ')}` : ''}
                                    </div>
                                </div>

                                {/* 1. CHASSI */}
                                <div>
                                    <div style={{ fontWeight: 700, color: '#ffd700', marginBottom: 8, fontSize: '0.92rem' }}>
                                        1. Chassi (9 opções)
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(230px, 1fr))', gap: 8 }}>
                                        {Object.entries(catalogo.chassis).map(([key, info]) => {
                                            const ativo = chassi === key;
                                            return (
                                                <button
                                                    key={key}
                                                    type="button"
                                                    onClick={() => setChassi(key)}
                                                    style={{
                                                        textAlign: 'left',
                                                        padding: 10,
                                                        borderRadius: 8,
                                                        border: ativo ? '2px solid #ffd700' : '1px solid rgba(148,163,184,0.28)',
                                                        background: ativo ? 'rgba(255,215,0,0.12)' : 'rgba(255,255,255,0.03)',
                                                        color: '#e2e8f0',
                                                        cursor: 'pointer',
                                                        display: 'grid',
                                                        gap: 4,
                                                    }}
                                                >
                                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                                        <strong style={{ color: ativo ? '#ffd700' : '#f8fafc', fontSize: '0.88rem' }}>
                                                            {info.nome}
                                                        </strong>
                                                        <span style={{ fontSize: '0.7rem', color: '#94a3b8' }}>
                                                            {info.deslocamento}m
                                                        </span>
                                                    </div>
                                                    <div style={{ fontSize: '0.74rem', color: '#ce93d8', fontWeight: 700 }}>
                                                        {formatarAttrs(info.attrs, info.escolhas_attrs || 0)}
                                                    </div>
                                                    <div style={{ fontSize: '0.72rem', color: '#94a3b8', lineHeight: 1.35 }}>
                                                        {info.descricao}
                                                    </div>
                                                </button>
                                            );
                                        })}
                                    </div>
                                </div>

                                {/* 2. FONTE DE ENERGIA */}
                                <div>
                                    <div style={{ fontWeight: 700, color: '#ffd700', marginBottom: 8, fontSize: '0.92rem' }}>
                                        2. Fonte de Energia
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 8 }}>
                                        {Object.entries(catalogo.fontes_energia).map(([key, info]) => {
                                            const bloqueada = fontesBloqueadas.includes(key);
                                            const ativo = fonte === key;
                                            return (
                                                <button
                                                    key={key}
                                                    type="button"
                                                    disabled={bloqueada}
                                                    onClick={() => setFonte(key)}
                                                    style={{
                                                        textAlign: 'left',
                                                        padding: 10,
                                                        borderRadius: 8,
                                                        border: ativo ? '2px solid #64b5f6' : '1px solid rgba(148,163,184,0.28)',
                                                        background: bloqueada
                                                            ? 'rgba(239,68,68,0.06)'
                                                            : ativo
                                                                ? 'rgba(66,165,245,0.14)'
                                                                : 'rgba(255,255,255,0.03)',
                                                        color: bloqueada ? '#64748b' : '#e2e8f0',
                                                        cursor: bloqueada ? 'not-allowed' : 'pointer',
                                                        opacity: bloqueada ? 0.6 : 1,
                                                        display: 'grid',
                                                        gap: 4,
                                                    }}
                                                >
                                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                                        <strong style={{ color: ativo ? '#90caf9' : '#f8fafc', fontSize: '0.88rem' }}>
                                                            {info.nome}
                                                        </strong>
                                                        {bloqueada && (
                                                            <span style={{ fontSize: '0.65rem', color: '#f87171', fontWeight: 700 }}>
                                                                Bloqueada
                                                            </span>
                                                        )}
                                                    </div>
                                                    <div style={{ fontSize: '0.72rem', color: '#94a3b8', lineHeight: 1.35 }}>
                                                        {info.descricao}
                                                    </div>
                                                </button>
                                            );
                                        })}
                                    </div>

                                    {fonte === 'elemental' && catalogo.fontes_energia.elemental?.elementos && (
                                        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, marginTop: 10 }}>
                                            {Object.entries(catalogo.fontes_energia.elemental.elementos).map(([eKey, eInfo]) => {
                                                const blqElem = fontesBloqueadas.includes(`elemental:${eKey}`);
                                                const ativoElem = elemento === eKey;
                                                return (
                                                    <button
                                                        key={eKey}
                                                        type="button"
                                                        disabled={blqElem}
                                                        onClick={() => setElemento(eKey)}
                                                        style={{
                                                            padding: '6px 12px',
                                                            borderRadius: 999,
                                                            border: ativoElem ? '1px solid #ffd700' : '1px solid rgba(148,163,184,0.35)',
                                                            background: ativoElem ? 'rgba(255,215,0,0.18)' : 'rgba(255,255,255,0.04)',
                                                            color: blqElem ? '#64748b' : ativoElem ? '#ffd700' : '#cbd5e1',
                                                            fontSize: '0.8rem',
                                                            fontWeight: 700,
                                                            cursor: blqElem ? 'not-allowed' : 'pointer',
                                                            opacity: blqElem ? 0.5 : 1,
                                                        }}
                                                    >
                                                        {eInfo.nome} ({eInfo.dano}){blqElem ? ' — Bloq.' : ''}
                                                    </button>
                                                );
                                            })}
                                        </div>
                                    )}
                                </div>

                                {/* 3. TAMANHO */}
                                <div>
                                    <div style={{ fontWeight: 700, color: '#ffd700', marginBottom: 8, fontSize: '0.92rem' }}>
                                        3. Tamanho
                                        {chassiInfo?.tamanho_fixo && (
                                            <span style={{ marginLeft: 8, fontSize: '0.76rem', color: '#94a3b8', fontWeight: 400 }}>
                                                (Travado em {catalogo.tamanhos[chassiInfo.tamanho_fixo]?.nome} pelo chassi {chassiInfo.nome})
                                            </span>
                                        )}
                                    </div>
                                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
                                        {Object.entries(catalogo.tamanhos).map(([tKey, tInfo]) => {
                                            const travado = Boolean(chassiInfo?.tamanho_fixo && chassiInfo.tamanho_fixo !== tKey);
                                            const ativo = (chassiInfo?.tamanho_fixo || tamanho) === tKey;
                                            return (
                                                <button
                                                    key={tKey}
                                                    type="button"
                                                    disabled={travado}
                                                    onClick={() => setTamanho(tKey)}
                                                    style={{
                                                        flex: 1,
                                                        minWidth: 160,
                                                        padding: 10,
                                                        borderRadius: 8,
                                                        border: ativo ? '2px solid #81c784' : '1px solid rgba(148,163,184,0.28)',
                                                        background: ativo ? 'rgba(76,175,80,0.14)' : 'rgba(255,255,255,0.03)',
                                                        color: travado ? '#64748b' : '#e2e8f0',
                                                        cursor: travado ? 'not-allowed' : 'pointer',
                                                        opacity: travado ? 0.5 : 1,
                                                        textAlign: 'left',
                                                    }}
                                                >
                                                    <div style={{ fontWeight: 700, color: ativo ? '#a5d6a7' : '#f8fafc', fontSize: '0.88rem' }}>
                                                        {tInfo.nome}
                                                    </div>
                                                    <div style={{ fontSize: '0.74rem', color: '#94a3b8' }}>
                                                        {tInfo.descricao}
                                                    </div>
                                                </button>
                                            );
                                        })}
                                    </div>
                                </div>

                                {/* Rodapé */}
                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, paddingTop: 6 }}>
                                    <button
                                        type="button"
                                        onClick={() => setPasso('versao')}
                                        style={{
                                            padding: '9px 14px',
                                            background: 'transparent',
                                            border: '1px solid rgba(148,163,184,0.35)',
                                            color: '#cbd5e1',
                                            borderRadius: 8,
                                            cursor: 'pointer',
                                            display: 'inline-flex',
                                            alignItems: 'center',
                                            gap: 6,
                                            fontSize: '0.84rem',
                                        }}
                                    >
                                        <T20Icon name="voltar" size={14} />
                                        Comparar versões
                                    </button>
                                    <button
                                        type="button"
                                        onClick={handleConfirmar}
                                        style={{
                                            padding: '10px 20px',
                                            background: '#ffd700',
                                            color: '#111827',
                                            border: 'none',
                                            borderRadius: 8,
                                            fontWeight: 800,
                                            cursor: 'pointer',
                                            display: 'inline-flex',
                                            alignItems: 'center',
                                            gap: 6,
                                            fontSize: '0.9rem',
                                        }}
                                    >
                                        <T20Icon name="check" size={16} color="#111827" />
                                        Confirmar Golem Desperto
                                    </button>
                                </div>
                            </>
                        )}
                    </div>
                )}
            </div>
        </div>,
        document.body
    );
};
