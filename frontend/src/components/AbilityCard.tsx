import React, { useState } from 'react';
import { DesejosButton } from './DesejosButton';
import { T20Icon, type IconName } from './T20Icon';
import type { Habilidade } from '../types';

// Condições situacionais ativáveis direto no card da habilidade
const CONDICOES_TOGGLE: Record<string, { id: string; label: string; icone: IconName }> = {
    "Reptiliano": { id: "sem_armadura", label: "Sem armadura ou roupas pesadas", icone: "voo" },
    "Conhecimento das Rochas": { id: "subterraneo", label: "No subterrâneo", icone: "escalada" },
};

interface AbilityCardProps {
    habilidade: Habilidade;
    ficha?: any;
    pmAtual: number;
    onAtivar: (custo: number, nome: string) => void;
    updateFicha?: (data: any, salvarAgora?: boolean) => void;
    magiasConhecidas?: string[];
    condicoesAtivas?: string[];
    onTrocarPoder?: (poderAntigo: string) => void;
}

export const AbilityCard: React.FC<AbilityCardProps> = ({ habilidade, ficha, pmAtual, onAtivar, updateFicha, magiasConhecidas = [], condicoesAtivas = [], onTrocarPoder }) => {
    const [poderAlmaSelecionado, setPoderAlmaSelecionado] = useState<string>('');
    const ativavel = habilidade.efeitos?.habilidade_ativavel;
    const podePagar = ativavel ? pmAtual >= ativavel.custo : false;

    const getActionColor = (acao?: string) => {
        const a = acao?.toLowerCase() || '';
        if (a.includes('padrão')) return '#d32f2f';
        if (a.includes('movimento')) return '#fbc02d';
        if (a.includes('livre') || a.includes('reac')) return '#388e3c';
        if (a.includes('completa')) return '#7b1fa2';
        return '#666';
    };

    // Chips de ESCOLHAS REAIS
    const efeitos = habilidade.efeitos || {};
    const escolhas = habilidade.escolhas_aplicadas || {};
    const ROTULOS_ESCOLHA: Record<string, string> = {
        poder_escolha: 'Poder Geral',
        resistencia_rd_escolha: 'Ascendência',
    };

    // Seletor interativo de magias (Versiculário / Aspecto da Primavera / Foco em Magia / Especialização em Magia)
    const ehVersiculario = Boolean((efeitos as any).versiculario_pm_aprimoramento || habilidade.nome === 'Versiculário');
    const ehAspectoPrimavera = Boolean((efeitos as any).reducao_pm_magias_escolhidas || habilidade.nome === 'Aspecto da Primavera');
    const ehFocoEmMagia = Boolean((efeitos as any).foco_magia_reducao_pm || (efeitos as any).foco_em_magia || habilidade.nome === 'Foco em Magia');
    const ehEspecializacaoMagia = habilidade.nome === 'Especialização em Magia';
    const ehSeletorUnico = ehFocoEmMagia || ehEspecializacaoMagia;
    const chaveMagiasSel = ehVersiculario
        ? 'magias_versiculario'
        : ehAspectoPrimavera
            ? 'magias_aspecto_primavera'
            : ehSeletorUnico
                ? 'magia'
                : null;
    const limiteMagiasSel = (() => {
        if (ehVersiculario) {
            const intVal = Number(ficha?.atributos?.inteligencia ?? 1);
            const clFrade = (ficha?.classes || []).find((c: any) => c.nome === 'Frade');
            const nv = Number(clFrade?.nivel || ficha?.cabecalho?.nivel_total || 1);
            return Math.max(1, Math.min(Math.max(1, intVal), nv));
        }
        if (ehAspectoPrimavera) {
            const carVal = Number(ficha?.atributos?.carisma ?? 1);
            return Math.max(1, carVal);
        }
        if (ehSeletorUnico) return 1;
        return 0;
    })();
    const magiasSelecionadas: string[] = (() => {
        if (!chaveMagiasSel) return [];
        const raw = (escolhas as any)[chaveMagiasSel];
        if (ehSeletorUnico) {
            const s = String(raw || (escolhas as any).magia_escolhida || (escolhas as any).foco_magia || '').trim();
            return s ? [s] : [];
        }
        return Array.isArray(raw) ? raw : [];
    })();

    const magiasComFoco: string[] = (ficha?.habilidades || [])
        .filter((h: any) => (h.efeitos || {}).foco_magia_reducao_pm || (h.efeitos || {}).foco_em_magia || h.nome === 'Foco em Magia')
        .map((h: any) => String((h.escolhas_aplicadas || {}).magia || (h.escolhas_aplicadas || {}).magia_escolhida || (h.escolhas_aplicadas || {}).foco_magia || '').trim())
        .filter(Boolean);
    const magiasParaEscolher: string[] = ehEspecializacaoMagia && magiasComFoco.length > 0
        ? Array.from(new Set(magiasComFoco))
        : magiasConhecidas;

    const handleToggleMagiaPreparada = (nomeMagia: string) => {
        if (!chaveMagiasSel || !updateFicha) return;
        const todasHabs: any[] = (habilidade as any)._ficha_habilidades || ficha?.habilidades || [];
        const jaTem = magiasSelecionadas.includes(nomeMagia);
        let novoValor: any;
        if (ehSeletorUnico) {
            novoValor = jaTem ? '' : nomeMagia;
        } else {
            if (jaTem) {
                novoValor = magiasSelecionadas.filter(m => m !== nomeMagia);
            } else {
                if (magiasSelecionadas.length >= limiteMagiasSel) return;
                novoValor = [...magiasSelecionadas, nomeMagia];
            }
        }
        const temRefExata = todasHabs.some((h: any) => h === habilidade);
        let jaAtualizou = false;
        const novasHabs = todasHabs.map((h: any) => {
            const ehAlvo = temRefExata ? (h === habilidade) : (!jaAtualizou && h.nome === habilidade.nome);
            if (!ehAlvo) return h;
            jaAtualizou = true;
            const escAtual = { ...(h.escolhas_aplicadas || {}) };
            if (ehSeletorUnico && !novoValor) {
                delete escAtual[chaveMagiasSel];
            } else {
                escAtual[chaveMagiasSel] = novoValor;
            }
            return { ...h, escolhas_aplicadas: escAtual };
        });
        updateFicha({ habilidades: novasHabs }, true);
    };

    // Formata rótulo legível: magia_0 -> "Magia 1", magia_1 -> "Magia 2"
    const formatarRotuloEscolha = (chave: string): string => {
        if (ROTULOS_ESCOLHA[chave]) return ROTULOS_ESCOLHA[chave];
        const m = chave.match(/^(.+)_(\d+)$/);
        if (m) {
            const base = m[1].replace(/_/g, ' ');
            const idx = parseInt(m[2], 10) + 1;
            return base.charAt(0).toUpperCase() + base.slice(1) + ' ' + idx;
        }
        return chave.replace(/_/g, ' ');
    };
    const chavesEscolha = Object.keys(escolhas).filter(chave => {
        if (chave === 'magias_versiculario' || chave === 'magias_aspecto_primavera' || chave === 'trocas_alma_mudanca') return false;
        if (ehSeletorUnico && (chave === 'magia' || chave === 'magia_escolhida' || chave === 'foco_magia')) return false;
        // Gatilhos de escolha nunca são escolhas reais — EXCETO quando o
        // gatilho é numérico (quantidade) e o valor salvo é string
        // (escolha real), ex.: poder_escolha=1 + "Lobo Solitário"
        if (chave.endsWith('_escolha')) {
            const vEscolha = escolhas[chave];
            if (!(typeof vEscolha === 'string' && vEscolha)) return false;
        }
        const v = escolhas[chave];
        // Ignora metadados internos de `efeitos` que foram copiados com o mesmo valor
        if (chave in efeitos && JSON.stringify((efeitos as any)[chave]) === JSON.stringify(v)) {
            return false;
        }
        // Objetos não renderizam (evita [object Object])
        if (v !== null && typeof v === 'object' && !Array.isArray(v)) return false;
        if (Array.isArray(v)) {
            if (v.some(item => typeof item === 'object')) return false;
        }
        return true;
    });

    const tituloSeletorMagias = ehVersiculario
        ? 'Magias no Versiculário (−1 PM em aprimoramentos)'
        : ehAspectoPrimavera
            ? 'Magias do Aspecto (−1 PM ao lançar)'
            : ehFocoEmMagia
                ? 'Magia com Foco em Magia (−1 PM cumulativo)'
                : 'Magia com Especialização (+2 na CD)';

    return (
        <div style={{ background: '#1e1e1e', borderRadius: '8px', marginBottom: '10px', border: '1px solid #333', overflow: 'hidden' }}>
            <div style={{ padding: '10px 15px', background: '#252525', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <span style={{ fontWeight: 'bold', color: '#e0e0e0' }}>{habilidade.nome}</span>
                <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, flexShrink: 0 }}>
                    {habilidade.nivel_obtido != null && (
                        <span style={{ fontSize: '0.68rem', padding: '1px 6px', borderRadius: 4, background: 'rgba(255, 215, 0, 0.14)', border: '1px solid rgba(255, 215, 0, 0.4)', color: '#ffd700', fontWeight: 700 }}>
                            Nv {habilidade.nivel_obtido}
                        </span>
                    )}
                    <span style={{ fontSize: '0.75rem', color: '#888', textTransform: 'uppercase' }}>{habilidade.tipo}</span>
                </div>
            </div>
            <div style={{ padding: '15px', color: '#ccc', fontSize: '0.9rem', lineHeight: '1.5' }}>
                {habilidade.descricao}
                {chaveMagiasSel && updateFicha && (
                    <div style={{ marginTop: 12, padding: 10, background: 'rgba(156, 39, 176, 0.08)', border: '1px solid rgba(206, 147, 216, 0.35)', borderRadius: 6 }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8, fontSize: '0.78rem' }}>
                            <span style={{ color: '#ce93d8', fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: 5 }}>
                                <T20Icon name="grimorio" size={13} color="#ce93d8" />
                                {tituloSeletorMagias}
                            </span>
                            <span style={{ color: magiasSelecionadas.length >= limiteMagiasSel ? '#81c784' : '#ffd700', fontWeight: 700 }}>
                                {magiasSelecionadas.length} / {limiteMagiasSel}
                            </span>
                        </div>
                        {magiasParaEscolher.length === 0 ? (
                            <span style={{ fontSize: '0.78rem', color: '#888' }}>Adicione magias ao Grimório para selecioná-las aqui.</span>
                        ) : (
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                                {magiasParaEscolher.map(nomeM => {
                                    const ativa = magiasSelecionadas.includes(nomeM);
                                    const bloqueada = !ehSeletorUnico && !ativa && magiasSelecionadas.length >= limiteMagiasSel;
                                    return (
                                        <button
                                            key={nomeM}
                                            type="button"
                                            disabled={bloqueada}
                                            onClick={() => handleToggleMagiaPreparada(nomeM)}
                                            style={{
                                                padding: '4px 9px',
                                                borderRadius: 5,
                                                fontSize: '0.76rem',
                                                fontWeight: ativa ? 700 : 500,
                                                border: ativa ? '1px solid #ce93d8' : '1px solid #444',
                                                background: ativa ? 'rgba(156, 39, 176, 0.28)' : '#242428',
                                                color: ativa ? '#f3e5f5' : bloqueada ? '#666' : '#ccc',
                                                cursor: bloqueada ? 'not-allowed' : 'pointer',
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                gap: 4,
                                            }}
                                        >
                                            {ativa && <T20Icon name="check" size={11} color="#ce93d8" />}
                                            {nomeM}
                                        </button>
                                    );
                                })}
                            </div>
                        )}
                    </div>
                )}
                {(() => {
                    // Oculta metadados de UI (modo_slot_*) e chaves vazias
                    const chavesVisiveis = chavesEscolha.filter(c =>
                        !c.startsWith('modo_slot') &&
                        (Array.isArray(escolhas[c]) ? escolhas[c] : [escolhas[c]])
                            .some((v: any) => v !== '' && v !== null && v !== undefined)
                    );
                    // Rótulos legíveis por família de chave (Deformidade/Lefou)
                    const ROTULOS_FAMILIA: Record<string, string> = {
                        poder_tormenta: 'Poder da Tormenta',
                        pericia_bonus: 'Perícia +2',
                    };
                    if (chavesVisiveis.length === 0) return null;
                    return (
                        <div style={{ marginTop: '10px', display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                            {chavesVisiveis.map(chave => {
                                const valores = (Array.isArray(escolhas[chave]) ? escolhas[chave] : [escolhas[chave]])
                                    .filter((v: any) => v !== '' && v !== null && v !== undefined);
                                const mFam = chave.match(/^(.+)_(\d+)$/);
                                const familia = mFam ? mFam[1] : null;
                                // Numera só quando há 2+ escolhas da mesma família
                                const qtdFamilia = familia
                                    ? chavesVisiveis.filter(c => c.startsWith(familia + '_')).length
                                    : 0;
                                const idx = mFam ? parseInt(mFam[2], 10) + 1 : 0;
                                const rotulo = familia && ROTULOS_FAMILIA[familia]
                                    ? (qtdFamilia > 1 ? `${ROTULOS_FAMILIA[familia]} (${idx})` : ROTULOS_FAMILIA[familia])
                                    : formatarRotuloEscolha(chave);
                                return valores.map((v: any, i: number) => (
                                    <span key={`${chave}-${i}`} style={{
                                        fontSize: '0.75rem', color: '#80deea',
                                        background: 'rgba(0, 188, 212, 0.1)',
                                        padding: '2px 8px', borderRadius: '4px',
                                        border: '1px solid rgba(0, 188, 212, 0.4)',
                                        display: 'inline-flex', alignItems: 'center', gap: '4px'
                                    }}>
                                        <T20Icon name="efeito" size={12} /> {rotulo}: <strong>{String(v)}</strong>
                                    </span>
                                ));
                            })}
                        </div>
                    );
                })()}
                {ativavel && (
                    <div style={{ marginTop: '10px', display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                        {ativavel.alcance && <Badge label="Alcance" value={ativavel.alcance} />}
                        {ativavel.duracao && <Badge label="Duração" value={ativavel.duracao} />}
                        {ativavel.resistencia && <Badge label="Resistência" value={ativavel.resistencia} />}
                    </div>
                )}
                {CONDICOES_TOGGLE[habilidade.nome] && (efeitos as any).bonus_pericia_condicional && updateFicha && (() => {
                    const cfg = CONDICOES_TOGGLE[habilidade.nome];
                    const ativa = condicoesAtivas.includes(cfg.id);
                    const bonusTxt = Object.entries((efeitos as any).bonus_pericia_condicional as Record<string, number>)
                        .map(([p, v]) => `+${v} ${p}`).join(', ');
                    return (
                        <div style={{ marginTop: 10 }}>
                            <button
                                className="btn-action"
                                style={{
                                    background: ativa ? 'rgba(76, 175, 80, 0.15)' : 'transparent',
                                    border: `1px solid ${ativa ? '#4caf50' : '#555'}`,
                                    color: ativa ? '#4caf50' : '#888',
                                    fontWeight: 'bold', fontSize: '0.8rem', padding: '6px 12px',
                                    display: 'flex', alignItems: 'center', gap: '6px', width: '100%', textAlign: 'left'
                                }}
                                title={ativa ? 'Desativar condição (remove o bônus)' : 'Ativar condição (aplica o bônus)'}
                                onClick={() => {
                                    const novas = ativa
                                        ? condicoesAtivas.filter((c: string) => c !== cfg.id)
                                        : [...condicoesAtivas, cfg.id];
                                    updateFicha({ condicoes_ativas: novas } as any);
                                }}
                            >
                                <T20Icon name={cfg.icone} size={14} /> {ativa ? 'ATIVO:' : 'Ativar:'} {cfg.label} ({bonusTxt})
                            </button>
                        </div>
                    );
                })()}
                {habilidade.nome === "Desejos" && updateFicha && (
                    <DesejosButton
                        magiaAtual={escolhas.magia_desejada || ''}
                        magiasConhecidas={magiasConhecidas}
                        reducao={efeitos.reducao_pm_condicional || 1}
                        onEscolher={(nome: string) => {
                            const novasEscolhas = { ...escolhas, magia_desejada: nome || null };
                            const novasHabilidades = (habilidade as any)._ficha_habilidades || [];
                            const habIndex = novasHabilidades.findIndex((h: any) => h.nome === habilidade.nome);
                            if (habIndex >= 0) {
                                const updated = [...novasHabilidades];
                                updated[habIndex] = { ...updated[habIndex], escolhas_aplicadas: novasEscolhas };
                                updateFicha({ habilidades: updated });
                            }
                        }}
                    />
                )}
                {habilidade.nome === "Alma de Mudança" && ficha && updateFicha && (() => {
                    const limiteTrocas = Math.max(0, Number(ficha.atributos?.sabedoria ?? 0));
                    const trocas: Array<{ antigo: string; novo: string; backup?: any }> = Array.isArray((escolhas as any).trocas_alma_mudanca)
                        ? (escolhas as any).trocas_alma_mudanca
                        : [];
                    const todasHabs: any[] = (habilidade as any)._ficha_habilidades || ficha.habilidades || [];
                    const poderesTrocaveis: string[] = Array.from(new Set(
                        todasHabs
                            .filter((h: any) => {
                                if (!h?.nome || h.nome === 'Alma de Mudança') return false;
                                const t = String(h.tipo || '').toLowerCase();
                                return t.includes('poder');
                            })
                            .map((h: any) => String(h.nome))
                    ));
                    const poderAlvo = poderAlmaSelecionado && poderesTrocaveis.includes(poderAlmaSelecionado)
                        ? poderAlmaSelecionado
                        : (poderesTrocaveis[0] || '');
                    const podeTrocar = limiteTrocas > 0 && trocas.length < limiteTrocas && Boolean(poderAlvo) && Boolean(onTrocarPoder);

                    const desfazerTroca = (idxTroca: number) => {
                        const troca = trocas[idxTroca];
                        if (!troca) return;
                        const novasHabs = [...todasHabs];
                        const idxNovo = novasHabs.findIndex((h: any) => h.nome === troca.novo);
                        if (idxNovo >= 0 && troca.backup) {
                            novasHabs[idxNovo] = troca.backup;
                        }
                        const idxAlma = novasHabs.findIndex((h: any) => h.nome === 'Alma de Mudança');
                        if (idxAlma >= 0) {
                            const escAtual = { ...(novasHabs[idxAlma].escolhas_aplicadas || {}) };
                            escAtual.trocas_alma_mudanca = trocas.filter((_, i) => i !== idxTroca);
                            novasHabs[idxAlma] = { ...novasHabs[idxAlma], escolhas_aplicadas: escAtual };
                        }
                        updateFicha({ habilidades: novasHabs }, true);
                    };

                    const novaAventura = () => {
                        const novasHabs = todasHabs.map((h: any) => {
                            if (h.nome !== 'Alma de Mudança') return h;
                            const escAtual = { ...(h.escolhas_aplicadas || {}) };
                            escAtual.trocas_alma_mudanca = [];
                            return { ...h, escolhas_aplicadas: escAtual };
                        });
                        updateFicha({ habilidades: novasHabs }, true);
                    };

                    return (
                        <div style={{ marginTop: 12, padding: 10, background: 'rgba(255, 193, 7, 0.08)', border: '1px solid rgba(255, 193, 7, 0.35)', borderRadius: 6 }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8, fontSize: '0.78rem' }}>
                                <span style={{ color: '#ffd54f', fontWeight: 700, display: 'inline-flex', alignItems: 'center', gap: 5 }}>
                                    <T20Icon name="refresh" size={13} color="#ffd54f" />
                                    Trocas nesta aventura (Sabedoria)
                                </span>
                                <span style={{ color: trocas.length >= limiteTrocas ? '#81c784' : '#ffd54f', fontWeight: 700 }}>
                                    {trocas.length} / {limiteTrocas}
                                </span>
                            </div>

                            {limiteTrocas === 0 ? (
                                <span style={{ fontSize: '0.78rem', color: '#888' }}>
                                    Requer Sabedoria 1 ou maior para trocar poderes nesta aventura.
                                </span>
                            ) : poderesTrocaveis.length === 0 ? (
                                <span style={{ fontSize: '0.78rem', color: '#888' }}>
                                    Nenhum outro poder disponível na ficha para trocar.
                                </span>
                            ) : (
                                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center' }}>
                                    <select
                                        value={poderAlvo}
                                        onChange={(e) => setPoderAlmaSelecionado(e.target.value)}
                                        disabled={trocas.length >= limiteTrocas}
                                        style={{
                                            flex: '1 1 180px',
                                            background: '#242428',
                                            color: '#e0e0e0',
                                            border: '1px solid #444',
                                            borderRadius: 5,
                                            padding: '5px 8px',
                                            fontSize: '0.8rem',
                                        }}
                                    >
                                        {poderesTrocaveis.map(nomeP => (
                                            <option key={nomeP} value={nomeP}>{nomeP}</option>
                                        ))}
                                    </select>
                                    <button
                                        type="button"
                                        disabled={!podeTrocar}
                                        onClick={() => poderAlvo && onTrocarPoder && onTrocarPoder(poderAlvo)}
                                        style={{
                                            padding: '5px 10px',
                                            borderRadius: 5,
                                            fontSize: '0.78rem',
                                            fontWeight: 700,
                                            border: podeTrocar ? '1px solid #ffd54f' : '1px solid #444',
                                            background: podeTrocar ? 'rgba(255, 193, 7, 0.2)' : '#242428',
                                            color: podeTrocar ? '#ffe082' : '#666',
                                            cursor: podeTrocar ? 'pointer' : 'not-allowed',
                                            display: 'inline-flex',
                                            alignItems: 'center',
                                            gap: 5,
                                        }}
                                    >
                                        <T20Icon name="refresh" size={12} color={podeTrocar ? '#ffe082' : '#666'} />
                                        Trocar Poder
                                    </button>
                                </div>
                            )}

                            {trocas.length > 0 && (
                                <div style={{ marginTop: 10, display: 'flex', flexDirection: 'column', gap: 5 }}>
                                    {trocas.map((t, idx) => (
                                        <div
                                            key={`${t.antigo}-${t.novo}-${idx}`}
                                            style={{
                                                display: 'flex',
                                                justifyContent: 'space-between',
                                                alignItems: 'center',
                                                gap: 8,
                                                padding: '4px 8px',
                                                background: 'rgba(0, 0, 0, 0.25)',
                                                borderRadius: 4,
                                                fontSize: '0.76rem',
                                            }}
                                        >
                                            <span style={{ color: '#ddd', display: 'inline-flex', alignItems: 'center', gap: 5, flexWrap: 'wrap' }}>
                                                <span style={{ color: '#999', textDecoration: 'line-through' }}>{t.antigo}</span>
                                                <T20Icon name="avancar" size={11} color="#ffd54f" />
                                                <strong style={{ color: '#ffe082' }}>{t.novo}</strong>
                                            </span>
                                            <button
                                                type="button"
                                                onClick={() => desfazerTroca(idx)}
                                                title="Restaurar o poder original"
                                                style={{
                                                    padding: '2px 7px',
                                                    borderRadius: 4,
                                                    fontSize: '0.72rem',
                                                    border: '1px solid #555',
                                                    background: 'transparent',
                                                    color: '#ccc',
                                                    cursor: 'pointer',
                                                    display: 'inline-flex',
                                                    alignItems: 'center',
                                                    gap: 4,
                                                    flexShrink: 0,
                                                }}
                                            >
                                                <T20Icon name="voltar" size={11} /> Desfazer
                                            </button>
                                        </div>
                                    ))}
                                    <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 4 }}>
                                        <button
                                            type="button"
                                            onClick={novaAventura}
                                            title="Zera o contador de trocas para uma nova aventura (mantém os poderes atuais)"
                                            style={{
                                                padding: '3px 8px',
                                                borderRadius: 4,
                                                fontSize: '0.72rem',
                                                border: '1px solid rgba(255, 213, 79, 0.4)',
                                                background: 'transparent',
                                                color: '#ffd54f',
                                                cursor: 'pointer',
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                gap: 4,
                                            }}
                                        >
                                            <T20Icon name="efeito" size={11} color="#ffd54f" /> Nova aventura (resetar contador)
                                        </button>
                                    </div>
                                </div>
                            )}
                        </div>
                    );
                })()}
            </div>
            {ativavel && (
                <div style={{ padding: '10px 15px', background: '#1a1a1a', borderTop: '1px solid #333', display: 'flex', justifyContent: 'flex-end' }}>
                    <button
                        onClick={() => onAtivar(ativavel.custo, habilidade.nome)}
                        disabled={!podePagar}
                        style={{
                            background: podePagar ? 'transparent' : 'rgba(255,255,255,0.05)',
                            border: `1px solid ${podePagar ? getActionColor(ativavel.acao) : '#444'}`,
                            color: podePagar ? getActionColor(ativavel.acao) : '#666',
                            padding: '6px 12px', borderRadius: '4px',
                            cursor: podePagar ? 'pointer' : 'not-allowed',
                            fontWeight: 'bold', fontSize: '0.85rem',
                            display: 'flex', alignItems: 'center', gap: '8px', transition: 'all 0.2s'
                        }}
                        onMouseOver={(e) => { if (podePagar) { e.currentTarget.style.background = getActionColor(ativavel.acao); e.currentTarget.style.color = '#111'; } }}
                        onMouseOut={(e) => { if (podePagar) { e.currentTarget.style.background = 'transparent'; e.currentTarget.style.color = getActionColor(ativavel.acao); } }}
                    >
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}><T20Icon name="energia" size={14} /> {ativavel.custo} PM</span>
                        <span style={{ borderLeft: `1px solid ${podePagar ? 'currentColor' : '#444'}`, paddingLeft: '8px', opacity: 0.8 }}>
                            {ativavel.acao || 'Livre'}
                        </span>
                    </button>
                </div>
            )}
        </div>
    );
};

const Badge = ({ label, value }: { label: string, value: string }) => (
    <span style={{ fontSize: '0.75rem', color: '#888', background: '#222', padding: '2px 6px', borderRadius: '4px', border: '1px solid #333' }}>
        <strong>{label}:</strong> {value}
    </span>
);
