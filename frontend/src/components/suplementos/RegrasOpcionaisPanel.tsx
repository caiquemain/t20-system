import React, { useEffect, useMemo, useState } from 'react';
import { createPortal } from 'react-dom';
import type { ComplicacaoPersonagem, Personagem } from '../../types';
import { fetchCapangasVeiculosBases, fetchDadosRegrasOpcionais } from '../../services/api';
import { EntitySelectorModal, type EntityItem } from '../EntitySelectorModal';
import { T20Icon } from '../T20Icon';
import { REGRA_RACAS_ABERTAS, gerarPadraoRacaAberta } from '../../utils/racasAbertas';

interface Props {
    ficha: Personagem;
    dadosRacas?: Record<string, any>;
    onUpdate: (dados: Partial<Personagem>) => void;
}

interface ComplicacaoCatalogoItem {
    nome: string;
    categoria: string;
    descricao: string;
    classe?: string;
}

export const RegrasOpcionaisPanel: React.FC<Props> = ({ ficha, dadosRacas, onUpdate }) => {
    const [catalogo, setCatalogo] = useState<any>(null);
    const [modalCompAberto, setModalCompAberto] = useState(false);

    const [modalCvbAberto, setModalCvbAberto] = useState(false);
    const [abaCvb, setAbaCvb] = useState<'capangas' | 'veiculos' | 'bases'>('capangas');
    const [dadosCvb, setDadosCvb] = useState<any>(null);
    const [carregandoCvb, setCarregandoCvb] = useState(false);
    const [buscaBase, setBuscaBase] = useState('');

    useEffect(() => {
        fetchDadosRegrasOpcionais()
            .then(res => setCatalogo(res.data))
            .catch(() => {});
    }, []);

    const abrirGuiaCvb = () => {
        setModalCvbAberto(true);
        if (!dadosCvb && !carregandoCvb) {
            setCarregandoCvb(true);
            fetchCapangasVeiculosBases()
                .then(res => setDadosCvb(res.data))
                .catch(() => {})
                .finally(() => setCarregandoCvb(false));
        }
    };

    const regrasAtivas: string[] = ficha.regras_opcionais_ativas || [];
    const complicacoes: ComplicacaoPersonagem[] = ficha.complicacoes || [];
    const papelGrupo = ficha.papel_grupo || '';
    const objetivoAtual = (ficha.objetivo_heroico as any)?.nome || '';

    const toggleRegra = (chave: string) => {
        const existe = regrasAtivas.includes(chave);
        onUpdate({
            regras_opcionais_ativas: existe
                ? regrasAtivas.filter(r => r !== chave)
                : [...regrasAtivas, chave],
        });
    };

    // Unifica as 73 complicações oficiais (32 gerais + 22 de classe + 19 de idade)
    const todasComplicacoes = useMemo<Record<string, ComplicacaoCatalogoItem>>(() => {
        const mapa: Record<string, ComplicacaoCatalogoItem> = {};
        if (!catalogo) return mapa;
        const addDict = (dict: any, categoriaPadrao: string) => {
            if (!dict || typeof dict !== 'object') return;
            Object.entries(dict).forEach(([chave, val]: [string, any]) => {
                const nome = val?.nome || chave;
                const cat = val?.classe
                    ? `Restrição de Classe (${val.classe})`
                    : categoriaPadrao;
                mapa[nome] = {
                    nome,
                    categoria: cat,
                    descricao: val?.descricao || '',
                    classe: val?.classe,
                };
            });
        };
        addDict(catalogo.complicacoes, 'Geral');
        addDict(catalogo.complicacoes_gerais, 'Complicação Geral');
        addDict(catalogo.complicacoes_classe, 'Restrição de Classe');
        addDict(catalogo.complicacoes_idade, 'Complicação de Idade');
        return mapa;
    }, [catalogo]);

    const itensModalComplicacoes = useMemo<EntityItem[]>(() => {
        const jaTem = new Set(complicacoes.map(c => c.nome));
        return Object.values(todasComplicacoes)
            .filter(c => !jaTem.has(c.nome))
            .sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'))
            .map((c): EntityItem => ({
                nome: c.nome,
                icone: 'alerta',
                bonus: c.categoria,
                descricao: c.descricao,
                tooltip: `${c.nome} — ${c.categoria}\nDescrição: ${c.descricao}\nBenefício: Concede +1 Poder Geral adicional (Heróis de Arton, Cap. 4).`,
                fonte: 'Heróis de Arton',
            }));
    }, [todasComplicacoes, complicacoes]);

    const handleAddComp = (nomeAlvo: string) => {
        const info = todasComplicacoes[nomeAlvo];
        if (!info) return;
        const nova: ComplicacaoPersonagem = {
            nome: info.nome,
            descricao: info.descricao || '',
            poder_bonus: '',
            fonte: 'Heróis de Arton',
        };
        onUpdate({ complicacoes: [...complicacoes, nova] });
        setModalCompAberto(false);
    };

    const handleRemComp = (nome: string) => {
        onUpdate({ complicacoes: complicacoes.filter(c => c.nome !== nome) });
    };

    const papeis = catalogo?.papeis_grupo ? Object.keys(catalogo.papeis_grupo) : [];
    const objetivos = catalogo?.objetivos_heroicos ? Object.keys(catalogo.objetivos_heroicos) : [];
    const totalComplicacoesCatalogo = Object.keys(todasComplicacoes).length;

    const termoBase = buscaBase.trim().toLowerCase();
    const comodosFiltrados = useMemo(() => {
        const lista: any[] = dadosCvb?.bases?.comodos || [];
        if (!termoBase) return lista;
        return lista.filter(c =>
            c.nome.toLowerCase().includes(termoBase) ||
            c.beneficio.toLowerCase().includes(termoBase) ||
            (c.prerequisito || '').toLowerCase().includes(termoBase)
        );
    }, [dadosCvb, termoBase]);

    const mobiliasFiltradas = useMemo(() => {
        const lista: any[] = dadosCvb?.bases?.mobilias || [];
        if (!termoBase) return lista;
        return lista.filter(m =>
            m.nome.toLowerCase().includes(termoBase) ||
            m.beneficio.toLowerCase().includes(termoBase)
        );
    }, [dadosCvb, termoBase]);

    const tabStyle = (ativa: boolean): React.CSSProperties => ({
        padding: '7px 14px',
        borderRadius: 6,
        border: ativa ? '1px solid #ffd700' : '1px solid #333',
        background: ativa ? 'rgba(255, 215, 0, 0.14)' : '#232329',
        color: ativa ? '#ffd700' : '#cbd5e1',
        fontWeight: 600,
        fontSize: '0.84rem',
        cursor: 'pointer',
        display: 'inline-flex',
        alignItems: 'center',
        gap: 6,
    });

    return (
        <div className="section-card" style={{ marginBottom: 16 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
                <h3 className="section-title" style={{ margin: 0 }}>
                    Regras Opcionais (Heróis de Arton &amp; T20 JdA)
                </h3>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
                    <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>
                        Estritamente opt-in — nenhuma regra altera a ficha sem ser ativada
                    </span>
                    <button
                        type="button"
                        onClick={abrirGuiaCvb}
                        style={{
                            background: '#23232f',
                            color: '#ffd700',
                            border: '1px solid rgba(255, 215, 0, 0.55)',
                            borderRadius: 6,
                            padding: '6px 12px',
                            fontWeight: 600,
                            cursor: 'pointer',
                            fontSize: '0.8rem',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: 6,
                        }}
                    >
                        <T20Icon name="grimorio" size={14} color="#ffd700" />
                        Consultar Capangas, Veículos &amp; Bases
                    </button>
                </div>
            </div>

            <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 14 }}>
                <label
                    title="Permite aplicar cada modificador de atributo da raça em qualquer atributo, sem repetir (Heróis de Arton, p. 281)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes(REGRA_RACAS_ABERTAS)}
                        onChange={e => {
                            const ligar = e.target.checked;
                            const semFlag = regrasAtivas.filter(r => r !== REGRA_RACAS_ABERTAS);
                            if (ligar) {
                                const padrao = dadosRacas
                                    ? gerarPadraoRacaAberta(ficha.cabecalho?.raca, dadosRacas, ficha.golem_config, ficha.escolhas_atributos_raciais || [])
                                    : {};
                                onUpdate({
                                    regras_opcionais_ativas: [...semFlag, REGRA_RACAS_ABERTAS],
                                    atributos_raciais_abertos: padrao,
                                });
                            } else {
                                onUpdate({
                                    regras_opcionais_ativas: semFlag,
                                    atributos_raciais_abertos: {},
                                });
                            }
                        }}
                    />
                    <span><strong>Raças Abertas</strong> (Heróis de Arton, p. 281)</span>
                </label>
                <label
                    title="Personagens recebem +1 na Defesa por nível par (Heróis de Arton, p. 297)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('defesa_epica')}
                        onChange={() => toggleRegra('defesa_epica')}
                    />
                    <span><strong>Defesa Épica</strong> (+½ nível na Defesa)</span>
                </label>
                <label
                    title="Substitui a tabela básica de envelhecimento por 7 faixas etárias (Heróis de Arton, p. 288)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('idades_variadas')}
                        onChange={() => toggleRegra('idades_variadas')}
                    />
                    <span><strong>Idades Variadas</strong></span>
                </label>
                <label
                    title="Ao cair a 0 PV ou menos, sofre –2 cumulativo em perícias; recupera 1 lesão/noite (2 com cuidados prolongados) — Heróis de Arton, p. 304."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('lesoes')}
                        onChange={() => toggleRegra('lesoes')}
                    />
                    <span><strong>Lesões</strong> (–2 em perícias ao cair a 0 PV)</span>
                </label>
                <label
                    title="Ao sofrer dano, role d4 (iniciante), d6 (veterano) ou d8 (mestre) por parceiro; em 1 fica ferido, segundo 1 morre — T20 JdA, p. 262."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('parceiros_vulneraveis')}
                        onChange={() => toggleRegra('parceiros_vulneraveis')}
                    />
                    <span><strong>Parceiros Vulneráveis</strong> (d4/d6/d8)</span>
                </label>
                <label
                    title="Custo mensal define condição de descanso: Pobre (T$ 10, ruim), Médio (T$ 50, normal), Rico (T$ 100, confortável), Luxuoso (T$ 200, luxuosa) — T20 JdA, p. 277."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('custo_de_vida')}
                        onChange={() => toggleRegra('custo_de_vida')}
                    />
                    <span><strong>Custo de Vida</strong> (T$ 10–200/mês)</span>
                </label>
                <label
                    title="Permite usar Destreza no ataque e dano com armas leves, ágeis e de arremesso sem exigir Acuidade com Arma (Heróis de Arton, p. 296)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('armas_leves_e_ageis')}
                        onChange={() => toggleRegra('armas_leves_e_ageis')}
                    />
                    <span><strong>Armas Leves e Ágeis</strong> (DES sem Acuidade)</span>
                </label>
                <label
                    title="Azagaia (corpo a corpo), bordão e lança também contam como armas ágeis (Heróis de Arton, p. 304)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('mais_armas_ageis')}
                        onChange={() => toggleRegra('mais_armas_ageis')}
                    />
                    <span><strong>Mais Armas Ágeis</strong></span>
                </label>
                <label
                    title="Redução de dano de armadura e escudo se acumulam por tipo (Heróis de Arton, p. 304)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('rd_combinada')}
                        onChange={() => toggleRegra('rd_combinada')}
                    />
                    <span><strong>RD Combinada</strong> (armadura + escudo)</span>
                </label>
                <label
                    title="No crítico com arma Lancinante, o bônus fixo +10 de Dilacerante é multiplicado pelo multiplicador de crítico (Heróis de Arton, p. 304)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('lancinante_revisado')}
                        onChange={() => toggleRegra('lancinante_revisado')}
                    />
                    <span><strong>Lancinante Revisado</strong> (Dilacerante ×crit)</span>
                </label>
                <label
                    title="Ativa Devoção Ampla com acesso expandido a poderes concedidos (Deuses de Arton)."
                    style={{ display: 'inline-flex', alignItems: 'center', gap: 6, padding: '6px 10px', background: '#16161c', border: '1px solid #333', borderRadius: 4, cursor: 'pointer', fontSize: '0.82rem' }}
                >
                    <input
                        type="checkbox"
                        checked={regrasAtivas.includes('devocao_ampla')}
                        onChange={() => toggleRegra('devocao_ampla')}
                    />
                    <span><strong>Devoção Ampla</strong> (Deuses de Arton)</span>
                </label>
            </div>

            {(regrasAtivas.includes('lesoes') || regrasAtivas.includes('custo_de_vida')) && (
                <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: 14, padding: '10px 12px', background: '#121218', border: '1px solid #2a2a36', borderRadius: 6 }}>
                    {regrasAtivas.includes('lesoes') && (
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontSize: '0.82rem' }}>
                            <T20Icon name="alerta" size={14} color="#ef9a9a" />
                            <span>Lesões atuais:</span>
                            <button
                                type="button"
                                onClick={() => onUpdate({ lesoes_atuais: Math.max(0, Number(ficha.lesoes_atuais || 0) - 1) })}
                                style={{ width: 24, height: 24, borderRadius: 4, border: '1px solid #444', background: '#1e1e26', color: '#fff', cursor: 'pointer' }}
                            >−</button>
                            <strong style={{ minWidth: 16, textAlign: 'center', color: Number(ficha.lesoes_atuais || 0) > 0 ? '#ef5350' : '#eee' }}>
                                {Number(ficha.lesoes_atuais || 0)}
                            </strong>
                            <button
                                type="button"
                                onClick={() => onUpdate({ lesoes_atuais: Number(ficha.lesoes_atuais || 0) + 1 })}
                                style={{ width: 24, height: 24, borderRadius: 4, border: '1px solid #444', background: '#1e1e26', color: '#fff', cursor: 'pointer' }}
                            >+</button>
                            {Number(ficha.lesoes_atuais || 0) > 0 && (
                                <span style={{ color: '#ef5350' }}>(–{Number(ficha.lesoes_atuais || 0) * 2} em perícias)</span>
                            )}
                        </div>
                    )}
                    {regrasAtivas.includes('custo_de_vida') && (
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontSize: '0.82rem' }}>
                            <span>Padrão de Vida:</span>
                            <select
                                value={ficha.custo_de_vida_nivel || ''}
                                onChange={e => onUpdate({ custo_de_vida_nivel: (e.target.value || null) as any })}
                                style={{ background: '#1a1a22', border: '1px solid #444', color: '#eee', borderRadius: 4, padding: '4px 8px', fontSize: '0.8rem' }}
                            >
                                <option value="">Não definido</option>
                                <option value="pobre">Pobre (T$ 10/mês — Ruim)</option>
                                <option value="medio">Médio (T$ 50/mês — Normal)</option>
                                <option value="rico">Rico (T$ 100/mês — Confortável)</option>
                                <option value="luxuoso">Luxuoso (T$ 200/mês — Luxuosa)</option>
                            </select>
                        </div>
                    )}
                </div>
            )}

            {catalogo?.estilos_de_jogo && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginBottom: 14 }}>
                    <span style={{ fontSize: '0.75rem', color: '#94a3b8' }}>Presets (Estilo de Jogo, p. 328):</span>
                    {Object.entries(catalogo.estilos_de_jogo).map(([nome, est]: [string, any]) => {
                        const sugeridas: string[] = est?.regras_sugeridas || [];
                        return (
                            <button
                                key={nome}
                                type="button"
                                title={`${est?.descricao || ''}\nRegras: ${sugeridas.join(', ')}`}
                                onClick={() => {
                                    const uniao = Array.from(new Set([...regrasAtivas, ...sugeridas]));
                                    onUpdate({ regras_opcionais_ativas: uniao });
                                }}
                                style={{
                                    background: '#1e1e28', color: '#cbd5e1', border: '1px solid #3f3f52',
                                    borderRadius: 5, padding: '4px 10px', fontSize: '0.76rem', cursor: 'pointer', fontWeight: 600,
                                }}
                            >
                                + {nome}
                            </button>
                        );
                    })}
                </div>
            )}

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 12, marginBottom: 14 }}>
                <div>
                    <label style={{ display: 'block', fontSize: '0.75rem', color: '#94a3b8', marginBottom: 4 }}>
                        Papel no Grupo
                    </label>
                    <select
                        value={papelGrupo}
                        onChange={e => onUpdate({ papel_grupo: e.target.value || null })}
                        style={{ width: '100%', background: '#141418', border: '1px solid #333', color: '#eee', borderRadius: 4, padding: '6px 10px', fontSize: '0.85rem' }}
                    >
                        <option value="">Nenhum</option>
                        {papeis.map(p => <option key={p} value={p}>{p}</option>)}
                    </select>
                </div>
                <div>
                    <label style={{ display: 'block', fontSize: '0.75rem', color: '#94a3b8', marginBottom: 4 }}>
                        Objetivo Heroico
                    </label>
                    <select
                        value={objetivoAtual}
                        onChange={e => {
                            const val = e.target.value;
                            onUpdate({
                                objetivo_heroico: val
                                    ? { nome: val, ...(catalogo?.objetivos_heroicos?.[val] || {}) }
                                    : null,
                            });
                        }}
                        style={{ width: '100%', background: '#141418', border: '1px solid #333', color: '#eee', borderRadius: 4, padding: '6px 10px', fontSize: '0.85rem' }}
                    >
                        <option value="">Nenhum</option>
                        {objetivos.map(o => <option key={o} value={o}>{o}</option>)}
                    </select>
                </div>
            </div>

            <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
                    <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase' }}>
                        Complicações ({complicacoes.length}) — cada complicação concede +1 Poder Geral
                    </div>
                    <button
                        type="button"
                        onClick={() => setModalCompAberto(true)}
                        disabled={itensModalComplicacoes.length === 0}
                        style={{
                            background: '#ffd700',
                            color: '#111',
                            border: 'none',
                            borderRadius: 6,
                            padding: '7px 14px',
                            fontWeight: 'bold',
                            cursor: 'pointer',
                            fontSize: '0.82rem',
                        }}
                    >
                        + Escolher Complicação ({totalComplicacoesCatalogo})
                    </button>
                </div>

                {complicacoes.length > 0 && (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                        {complicacoes.map(c => (
                            <div
                                key={c.nome}
                                style={{
                                    background: '#16161c',
                                    border: '1px solid rgba(255, 183, 77, 0.35)',
                                    borderRadius: 6,
                                    padding: '8px 12px',
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'flex-start',
                                    gap: 10,
                                }}
                            >
                                <div>
                                    <div style={{ fontWeight: 'bold', color: '#ffb74d', fontSize: '0.88rem' }}>
                                        {c.nome}
                                    </div>
                                    <div style={{ fontSize: '0.78rem', color: '#cbd5e1', marginTop: 3, lineHeight: 1.4 }}>
                                        {c.descricao || todasComplicacoes[c.nome]?.descricao}
                                    </div>
                                </div>
                                <button
                                    type="button"
                                    onClick={() => handleRemComp(c.nome)}
                                    style={{
                                        background: '#3a2222',
                                        color: '#ff8a80',
                                        border: '1px solid #663333',
                                        borderRadius: 4,
                                        padding: '4px 9px',
                                        cursor: 'pointer',
                                        fontSize: '0.76rem',
                                        whiteSpace: 'nowrap',
                                    }}
                                >
                                    Remover
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            <EntitySelectorModal
                aberto={modalCompAberto}
                titulo={`Escolher Complicação (${totalComplicacoesCatalogo})`}
                iconeTitulo="alerta"
                itens={itensModalComplicacoes}
                onConfirm={handleAddComp}
                onFechar={() => setModalCompAberto(false)}
            />

            {modalCvbAberto && createPortal(
                <div
                    onClick={() => setModalCvbAberto(false)}
                    style={{
                        position: 'fixed',
                        inset: 0,
                        background: 'rgba(0,0,0,0.82)',
                        zIndex: 10050,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        padding: 16,
                    }}
                >
                    <div
                        onClick={e => e.stopPropagation()}
                        style={{
                            background: '#1a1a20',
                            border: '1px solid #ffd700',
                            borderRadius: 10,
                            width: '100%',
                            maxWidth: 920,
                            maxHeight: '90vh',
                            display: 'flex',
                            flexDirection: 'column',
                            color: '#eee',
                            overflow: 'hidden',
                            padding: 20,
                        }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexShrink: 0 }}>
                            <h2 style={{ margin: 0, fontSize: '1.1rem', color: '#ffd700', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                                <T20Icon name="grimorio" size={18} color="#ffd700" />
                                Capangas, Veículos &amp; Bases (Heróis de Arton v1.1, pp. 240–244)
                            </h2>
                            <button
                                type="button"
                                onClick={() => setModalCvbAberto(false)}
                                style={{ background: 'transparent', border: '1px solid #444', borderRadius: 6, color: '#cbd5e1', padding: '4px 8px', cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: 4 }}
                            >
                                <T20Icon name="fechar" size={14} /> Fechar
                            </button>
                        </div>

                        <div style={{ display: 'flex', gap: 8, marginBottom: 14, flexWrap: 'wrap', flexShrink: 0 }}>
                            <button type="button" style={tabStyle(abaCvb === 'capangas')} onClick={() => setAbaCvb('capangas')}>
                                <T20Icon name="espada" size={14} /> Capangas (6)
                            </button>
                            <button type="button" style={tabStyle(abaCvb === 'veiculos')} onClick={() => setAbaCvb('veiculos')}>
                                <T20Icon name="deslocamento" size={14} /> Veículos (5)
                            </button>
                            <button type="button" style={tabStyle(abaCvb === 'bases')} onClick={() => setAbaCvb('bases')}>
                                <T20Icon name="escudo" size={14} /> Bases
                            </button>
                        </div>

                        <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', paddingRight: 4 }}>
                            {carregandoCvb && (
                                <p style={{ color: '#94a3b8', textAlign: 'center', padding: 24 }}>Carregando catálogo...</p>
                            )}

                            {!carregandoCvb && dadosCvb && abaCvb === 'capangas' && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                                    <div style={{ background: '#141418', border: '1px solid #333', borderRadius: 6, padding: 12, fontSize: '0.8rem', color: '#cbd5e1', lineHeight: 1.45 }}>
                                        <strong style={{ color: '#ffd700' }}>Regras Gerais:</strong>
                                        <ul style={{ margin: '6px 0 8px 18px', padding: 0 }}>
                                            {(dadosCvb.capangas?.regras?.regras || []).map((r: string, idx: number) => (
                                                <li key={idx} style={{ marginBottom: 3 }}>{r}</li>
                                            ))}
                                        </ul>
                                        <div><strong style={{ color: '#80deea' }}>Capangas Convocados:</strong> {dadosCvb.capangas?.regras?.convocados}</div>
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 10 }}>
                                        {(dadosCvb.capangas?.grupos || []).map((g: any) => (
                                            <div key={g.nome} style={{ background: '#22222a', border: '1px solid #383844', borderRadius: 6, padding: 12, fontSize: '0.8rem', lineHeight: 1.4 }}>
                                                <div style={{ fontWeight: 700, color: '#ffd700', fontSize: '0.9rem', marginBottom: 4 }}>{g.nome}</div>
                                                <div style={{ color: '#94a3b8', marginBottom: 6 }}>{g.descricao}</div>
                                                <div><strong style={{ color: '#a5d6a7' }}>Iniciante:</strong> {g.iniciante}</div>
                                                <div style={{ marginTop: 4 }}><strong style={{ color: '#80deea' }}>Veterano:</strong> {g.veterano}</div>
                                                <div style={{ marginTop: 4 }}><strong style={{ color: '#ce93d8' }}>Mestre:</strong> {g.mestre}</div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {!carregandoCvb && dadosCvb && abaCvb === 'veiculos' && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                                    <div style={{ background: '#141418', border: '1px solid #333', borderRadius: 6, padding: 12, fontSize: '0.8rem', color: '#cbd5e1', lineHeight: 1.45 }}>
                                        <strong style={{ color: '#ffd700' }}>Regras de Pilotagem &amp; Combate:</strong>
                                        <ul style={{ margin: '6px 0 0 18px', padding: 0 }}>
                                            {(dadosCvb.veiculos?.regras?.regras || []).map((r: string, idx: number) => (
                                                <li key={idx} style={{ marginBottom: 3 }}>{r}</li>
                                            ))}
                                        </ul>
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 10 }}>
                                        {(dadosCvb.veiculos?.itens || []).map((v: any) => (
                                            <div key={v.nome} style={{ background: '#22222a', border: '1px solid #383844', borderRadius: 6, padding: 12, fontSize: '0.8rem', lineHeight: 1.4 }}>
                                                <div style={{ fontWeight: 700, color: '#ffd700', fontSize: '0.9rem', marginBottom: 4 }}>{v.nome}</div>
                                                <div style={{ color: '#80deea', marginBottom: 6 }}>
                                                    {v.tamanho} · Desl. {v.deslocamento} · PV {v.pv} · RD {v.rd}
                                                </div>
                                                <div><strong>Defesa:</strong> {v.defesa}</div>
                                                <div><strong>Carga:</strong> {v.carga}</div>
                                                <div><strong>Tripulação:</strong> {v.tripulacao}</div>
                                                <div><strong>Cobertura:</strong> {v.cobertura}</div>
                                                <div style={{ color: '#cbd5e1', marginTop: 6 }}>{v.descricao}</div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {!carregandoCvb && dadosCvb && abaCvb === 'bases' && (
                                <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                                    <div>
                                        <h4 style={{ margin: '0 0 8px 0', color: '#ffd700', fontSize: '0.9rem' }}>Portes de Base (Tabela 3-6)</h4>
                                        <div style={{ overflowX: 'auto' }}>
                                            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                                                <thead>
                                                    <tr style={{ background: '#141418', color: '#ffd700', textAlign: 'left' }}>
                                                        <th style={{ padding: '6px 8px', border: '1px solid #333' }}>Porte</th>
                                                        <th style={{ padding: '6px 8px', border: '1px solid #333' }}>Custo</th>
                                                        <th style={{ padding: '6px 8px', border: '1px solid #333' }}>Manutenção</th>
                                                        <th style={{ padding: '6px 8px', border: '1px solid #333' }}>Cômodos</th>
                                                        <th style={{ padding: '6px 8px', border: '1px solid #333' }}>Exemplos</th>
                                                    </tr>
                                                </thead>
                                                <tbody>
                                                    {(dadosCvb.bases?.portes || []).map((p: any) => (
                                                        <tr key={p.nome} style={{ background: '#22222a' }}>
                                                            <td style={{ padding: '6px 8px', border: '1px solid #333', fontWeight: 600 }}>{p.nome}</td>
                                                            <td style={{ padding: '6px 8px', border: '1px solid #333' }}>T$ {p.custo.toLocaleString('pt-BR')}</td>
                                                            <td style={{ padding: '6px 8px', border: '1px solid #333' }}>T$ {p.manutencao.toLocaleString('pt-BR')}</td>
                                                            <td style={{ padding: '6px 8px', border: '1px solid #333' }}>{p.comodos}</td>
                                                            <td style={{ padding: '6px 8px', border: '1px solid #333', color: '#cbd5e1' }}>{p.exemplos}</td>
                                                        </tr>
                                                    ))}
                                                </tbody>
                                            </table>
                                        </div>
                                    </div>

                                    <div>
                                        <h4 style={{ margin: '0 0 8px 0', color: '#ffd700', fontSize: '0.9rem' }}>Tipos de Base</h4>
                                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: 8 }}>
                                            {(dadosCvb.bases?.tipos || []).map((t: any) => (
                                                <div key={t.nome} style={{ background: '#22222a', border: '1px solid #383844', borderRadius: 6, padding: 10, fontSize: '0.78rem', lineHeight: 1.38 }}>
                                                    <strong style={{ color: '#ffd700' }}>{t.nome}</strong>
                                                    <div style={{ color: '#80deea', marginTop: 3 }}>{t.beneficio}</div>
                                                    <div style={{ color: '#94a3b8', marginTop: 3 }}>{t.descricao}</div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>

                                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: '#141418', border: '1px solid #444', borderRadius: 6, padding: '6px 10px' }}>
                                        <T20Icon name="buscar" size={14} color="#94a3b8" />
                                        <input
                                            value={buscaBase}
                                            onChange={e => setBuscaBase(e.target.value)}
                                            placeholder="Buscar cômodo ou mobília..."
                                            style={{ flex: 1, background: 'transparent', border: 'none', color: '#fff', outline: 'none', fontSize: '0.84rem', margin: 0, padding: 0 }}
                                        />
                                    </div>

                                    <div>
                                        <h4 style={{ margin: '0 0 8px 0', color: '#ffd700', fontSize: '0.9rem' }}>
                                            Cômodos — Tabela 3-7 ({comodosFiltrados.length})
                                        </h4>
                                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: 8 }}>
                                            {comodosFiltrados.map((c: any) => (
                                                <div key={c.nome} style={{ background: '#22222a', border: '1px solid #383844', borderRadius: 6, padding: 9, fontSize: '0.78rem', lineHeight: 1.38 }}>
                                                    <strong style={{ color: '#f5f5f5' }}>{c.nome}</strong>
                                                    <div style={{ color: '#cbd5e1', marginTop: 3 }}>{c.beneficio}</div>
                                                    {c.prerequisito && (
                                                        <div style={{ color: '#ffb74d', fontSize: '0.72rem', marginTop: 3 }}>
                                                            Pré-req.: {c.prerequisito}
                                                        </div>
                                                    )}
                                                </div>
                                            ))}
                                        </div>
                                    </div>

                                    <div>
                                        <h4 style={{ margin: '0 0 8px 0', color: '#ffd700', fontSize: '0.9rem' }}>
                                            Mobílias — Tabela 3-8 ({mobiliasFiltradas.length})
                                        </h4>
                                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: 8 }}>
                                            {mobiliasFiltradas.map((m: any) => (
                                                <div key={m.nome} style={{ background: '#22222a', border: '1px solid #383844', borderRadius: 6, padding: 9, fontSize: '0.78rem', lineHeight: 1.38 }}>
                                                    <div style={{ display: 'flex', justifyContent: 'space-between', gap: 6 }}>
                                                        <strong style={{ color: '#f5f5f5' }}>{m.nome}</strong>
                                                        <span style={{ color: '#ffd700', fontWeight: 600, whiteSpace: 'nowrap' }}>
                                                            T$ {m.preco.toLocaleString('pt-BR')}
                                                        </span>
                                                    </div>
                                                    <div style={{ color: '#cbd5e1', marginTop: 3 }}>{m.beneficio}</div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>,
                document.body
            )}
        </div>
    );
};
