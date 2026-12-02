import React, { useEffect, useMemo, useState } from 'react';
import type { Magia } from '../types';
import {
    getSchoolColor,
    getCircleColor,
    getTypeColor,
    calcularCustoMagiaView,
    calcularLimitePmMagiaView,
} from '../utils/magicUtils';
import {
    rolarExpressao,
    extrairFormulaDeTexto,
    parseCustoAprimoramento,
    aplicarAprimoramentosNaFormula,
    type ResultadoExpressao,
} from '../utils/diceRoller';
import { useEscapeKey } from '../hooks/useEscapeKey';
import { T20Icon } from './T20Icon';

export interface SpellRollConfig {
    aprimoramentosQtd: Record<number, number>;
    metamagiasAtivas: Record<string, boolean>;
    comoRitual: boolean;
    truqueAtivo: boolean;
    formulaEfetiva: string | null;
    custoTotalPm: number;
    gifUrl?: string;
    gifPosicao?: 'topo' | 'abaixo';
}

interface SpellDetailsModalProps {
    magia: Magia | null;
    onClose: () => void;
    onRemove: () => void;
    ficha?: any;
    hideRemove?: boolean;
    configInicial?: SpellRollConfig;
    onConfigChange?: (nomeMagia: string, cfg: SpellRollConfig) => void;
}

const METAMAGIAS_PODERES = [
    { nome: 'Magia Ampliada', pm: 2, resumo: 'Aumenta alcance em 1 passo ou dobra área' },
    { nome: 'Magia Discreta', pm: 2, resumo: 'Sem gestos/palavras nem teste de armadura' },
    { nome: 'Magia Acelerada', pm: 4, resumo: 'Muda execução para ação livre (1x/rodada)' },
];

/** Recalcula formulaEfetiva e custoTotalPm de uma configuração salva usando o estado atual da ficha. */
export function recalcularSpellRollConfig(magia: Magia, ficha: any, cfg: Partial<SpellRollConfig>): SpellRollConfig {
    const aprimoramentosQtd = cfg.aprimoramentosQtd || {};
    const metamagiasAtivas = cfg.metamagiasAtivas || {};
    const comoRitual = Boolean(cfg.comoRitual);
    const truqueAtivo = Boolean(cfg.truqueAtivo);
    const gifUrl = typeof cfg.gifUrl === 'string' ? cfg.gifUrl : '';
    const gifPosicao: 'topo' | 'abaixo' = cfg.gifPosicao === 'abaixo' ? 'abaixo' : 'topo';

    const nomesHabs = new Set((ficha?.habilidades || []).map((h: any) => (h?.nome || '').trim()));
    const pmAprimoramentos = truqueAtivo
        ? 0
        : (magia.aprimoramentos || []).reduce((acc, ap, idx) => {
            const qtd = Number((aprimoramentosQtd as any)[idx] || 0);
            if (!qtd) return acc;
            return acc + parseCustoAprimoramento(ap.custo).pm * qtd;
        }, 0);
    const pmMetamagias = truqueAtivo
        ? 0
        : METAMAGIAS_PODERES
            .filter(m => nomesHabs.has(m.nome))
            .reduce((acc, m) => acc + (metamagiasAtivas[m.nome] ? m.pm : 0), 0);

    const custoTotalPm = truqueAtivo
        ? 0
        : calcularCustoMagiaView(magia, ficha, pmAprimoramentos + pmMetamagias).total;

    const bonusDanoMagias = Number(ficha?.combate?.bonus_dano_magias || 0);
    const formulaBase = magia.rolagem?.formula || extrairFormulaDeTexto(magia.descricao);
    const tipoRolagem = magia.rolagem?.tipo || (/cura|recupera/i.test(magia.descricao) ? 'cura' : 'dano');
    const ataqueCura: any = tipoRolagem === 'cura'
        ? (ficha?.combate?.ataques || []).find((a: any) => a.nome === magia.nome)
        : null;
    const formulaSemBonusCura = aplicarAprimoramentosNaFormula(
        formulaBase,
        magia.aprimoramentos || [],
        aprimoramentosQtd,
        truqueAtivo,
        tipoRolagem === 'dano' ? bonusDanoMagias : 0
    );
    let bonusCuraExtra = 0;
    if (ataqueCura && !truqueAtivo && formulaSemBonusCura) {
        const dados = Array.from(formulaSemBonusCura.matchAll(/(\d+)d\d+/g))
            .reduce((acc, m) => acc + parseInt(m[1], 10), 0);
        bonusCuraExtra = Number(ataqueCura.cura_bonus_fixo || 0) + Number(ataqueCura.cura_bonus_por_dado || 0) * dados;
    }
    const formulaEfetiva = bonusCuraExtra
        ? aplicarAprimoramentosNaFormula(formulaBase, magia.aprimoramentos || [], aprimoramentosQtd, truqueAtivo, bonusCuraExtra)
        : formulaSemBonusCura;

    return { aprimoramentosQtd, metamagiasAtivas, comoRitual, truqueAtivo, formulaEfetiva, custoTotalPm, gifUrl, gifPosicao };
}

export const SpellDetailsModal: React.FC<SpellDetailsModalProps> = ({
    magia,
    onClose,
    onRemove,
    ficha,
    hideRemove,
    configInicial,
    onConfigChange,
}) => {
    const [aprimoramentosQtd, setAprimoramentosQtd] = useState<Record<number, number>>(configInicial?.aprimoramentosQtd || {});
    const [metamagiasAtivas, setMetamagiasAtivas] = useState<Record<string, boolean>>(configInicial?.metamagiasAtivas || {});
    const [comoRitual, setComoRitual] = useState<boolean>(Boolean(configInicial?.comoRitual));
    const [truqueAtivo, setTruqueAtivo] = useState<boolean>(Boolean(configInicial?.truqueAtivo));
    const [gifUrl, setGifUrl] = useState<string>(configInicial?.gifUrl || '');
    const [gifPosicao, setGifPosicao] = useState<'topo' | 'abaixo'>(configInicial?.gifPosicao === 'abaixo' ? 'abaixo' : 'topo');
    const [ultimoRoll, setUltimoRoll] = useState<{
        resultado: ResultadoExpressao;
        rotulo: string;
        custoPm: number;
    } | null>(null);

    useEscapeKey(Boolean(magia), onClose);

    // Recarrega a configuração salva ao trocar a magia aberta
    useEffect(() => {
        setAprimoramentosQtd(configInicial?.aprimoramentosQtd || {});
        setMetamagiasAtivas(configInicial?.metamagiasAtivas || {});
        setComoRitual(Boolean(configInicial?.comoRitual));
        setTruqueAtivo(Boolean(configInicial?.truqueAtivo));
        setGifUrl(configInicial?.gifUrl || '');
        setGifPosicao(configInicial?.gifPosicao === 'abaixo' ? 'abaixo' : 'topo');
        setUltimoRoll(null);
    }, [magia?.nome]);

    const limiteView = useMemo(() => calcularLimitePmMagiaView(ficha, comoRitual), [ficha, comoRitual]);

    const nomesHabs = useMemo(
        () => new Set((ficha?.habilidades || []).map((h: any) => (h?.nome || '').trim())),
        [ficha?.habilidades]
    );
    const metamagiasDisponiveis = useMemo(
        () => METAMAGIAS_PODERES.filter(m => nomesHabs.has(m.nome)),
        [nomesHabs]
    );

    const pmAprimoramentos = truqueAtivo
        ? 0
        : (magia?.aprimoramentos || []).reduce((acc, ap, idx) => {
            const qtd = aprimoramentosQtd[idx] || 0;
            if (!qtd) return acc;
            const parsed = parseCustoAprimoramento(ap.custo);
            return acc + parsed.pm * qtd;
        }, 0);

    const pmMetamagias = truqueAtivo
        ? 0
        : metamagiasDisponiveis.reduce((acc, m) => acc + (metamagiasAtivas[m.nome] ? m.pm : 0), 0);

    const custoBaseView = useMemo(
        () => (magia ? calcularCustoMagiaView(magia, ficha, pmAprimoramentos + pmMetamagias) : { total: 0, fontes: [] }),
        [magia, ficha, pmAprimoramentos, pmMetamagias]
    );

    const custoTotalPm = truqueAtivo ? 0 : custoBaseView.total;
    const acimaLimitePm = !truqueAtivo && custoTotalPm > limiteView.limite;

    const bonusDanoMagias = Number(ficha?.combate?.bonus_dano_magias || 0);
    const formulaBase = magia ? (magia.rolagem?.formula || extrairFormulaDeTexto(magia.descricao)) : null;
    const tipoRolagem = magia ? (magia.rolagem?.tipo || (/cura|recupera/i.test(magia.descricao) ? 'cura' : 'dano')) : 'dano';
    const tipoDano = magia?.rolagem?.tipo_dano || '';
    // Cura: bônus fixos (Cura Gentil) e por dado (Colégio Real, Mago Branco, Aura Restauradora) vindos do backend,
    // aplicados sobre a fórmula já com aprimoramentos (mais dados => mais bônus por dado).
    const ataqueCura: any = magia && tipoRolagem === 'cura'
        ? (ficha?.combate?.ataques || []).find((a: any) => a.nome === magia.nome)
        : null;
    const formulaSemBonusCura = magia
        ? aplicarAprimoramentosNaFormula(
            formulaBase,
            magia.aprimoramentos || [],
            aprimoramentosQtd,
            truqueAtivo,
            tipoRolagem === 'dano' ? bonusDanoMagias : 0
        )
        : null;
    const bonusCuraExtra = (() => {
        if (!ataqueCura || truqueAtivo || !formulaSemBonusCura) return 0;
        const dados = Array.from(formulaSemBonusCura.matchAll(/(\d+)d\d+/g))
            .reduce((acc, m) => acc + parseInt(m[1], 10), 0);
        return Number(ataqueCura.cura_bonus_fixo || 0) + Number(ataqueCura.cura_bonus_por_dado || 0) * dados;
    })();
    const formulaFinal = magia
        ? (bonusCuraExtra
            ? aplicarAprimoramentosNaFormula(
                formulaBase,
                magia.aprimoramentos || [],
                aprimoramentosQtd,
                truqueAtivo,
                bonusCuraExtra
            )
            : formulaSemBonusCura)
        : null;

    // Sincroniza configuração atual com a lista externa de Ataques
    useEffect(() => {
        if (!magia || !onConfigChange) return;
        onConfigChange(magia.nome, {
            aprimoramentosQtd,
            metamagiasAtivas,
            comoRitual,
            truqueAtivo,
            formulaEfetiva: formulaFinal,
            custoTotalPm,
            gifUrl: gifUrl.trim(),
            gifPosicao,
        });
    }, [magia?.nome, aprimoramentosQtd, metamagiasAtivas, comoRitual, truqueAtivo, formulaFinal, custoTotalPm, gifUrl, gifPosicao]);

    if (!magia) return null;

    const typeColor = getTypeColor(magia.tipo);
    const schoolColor = getSchoolColor(magia.escola);
    const circleColor = getCircleColor(magia.circulo);
    const cdMagia = ficha?.combate?.cd_magias ?? 10;

    const handleToggleAprimoramento = (idx: number, ehTruque: boolean, delta: number) => {
        if (ehTruque) {
            const prox = !truqueAtivo;
            setTruqueAtivo(prox);
            if (prox) setAprimoramentosQtd({});
            return;
        }
        setTruqueAtivo(false);
        setAprimoramentosQtd(prev => {
            const atual = prev[idx] || 0;
            const prox = Math.max(0, atual + delta);
            const next = { ...prev };
            if (prox === 0) delete next[idx];
            else next[idx] = prox;
            return next;
        });
    };

    const handleRolarMagia = () => {
        if (!formulaFinal) return;
        const res = rolarExpressao(formulaFinal);
        if (!res) return;
        const rotulo =
            tipoRolagem === 'cura'
                ? 'Cura (PV)'
                : tipoRolagem === 'pv_temp'
                    ? 'PV Temporários'
                    : `Dano${tipoDano ? ` (${tipoDano})` : ''}`;
        setUltimoRoll({ resultado: res, rotulo, custoPm: custoTotalPm });
    };

    return (
        <div className="modal-overlay" style={{ zIndex: 3000 }}>
            <div className="modal-content" style={{ maxWidth: '540px', borderTop: `4px solid ${typeColor}` }}>

                <div className="modal-header">
                    <h3 style={{ fontSize: '1.4rem', color: '#fff', margin: 0 }}>
                        {magia.nome}
                    </h3>
                    <button className="close-btn" onClick={onClose}>&times;</button>
                </div>

                <div className="modal-body">
                    {/* Tags Coloridas */}
                    <div style={{ display: 'flex', gap: '8px', marginBottom: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
                        <span style={{ background: `${typeColor}15`, color: typeColor, border: `1px solid ${typeColor}60`, padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 'bold', textTransform: 'uppercase' }}>
                            {magia.tipo || 'Universal'}
                        </span>

                        <span style={{
                            background: `${schoolColor}15`, color: schoolColor, border: `1px solid ${schoolColor}50`,
                            padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 'bold', textTransform: 'uppercase'
                        }}>
                            {magia.escola}
                        </span>

                        <span style={{
                            color: circleColor, border: `1px solid ${circleColor}80`,
                            padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 'bold'
                        }}>
                            {magia.circulo}º Círculo
                        </span>

                        <span className="badge-pm">{custoTotalPm} PM</span>

                        {(() => {
                            const nomeLow = magia.nome.trim().toLowerCase();
                            const temEspec = (ficha?.habilidades || []).some((h: any) =>
                                h.nome === 'Especialização em Magia' &&
                                String((h.escolhas_aplicadas || {}).magia || (h.escolhas_aplicadas || {}).magia_escolhida || '').trim().toLowerCase() === nomeLow,
                            );
                            const cdFinal = Number(cdMagia) + (temEspec ? 2 : 0);
                            return magia.resistencia ? (
                                <span style={{ background: 'rgba(255, 183, 77, 0.12)', color: '#ffb74d', border: '1px solid rgba(255, 183, 77, 0.4)', padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 'bold' }}>
                                    CD {cdFinal}
                                </span>
                            ) : null;
                        })()}

                        {(() => {
                            const nomeLow = magia.nome.trim().toLowerCase();
                            const qtdFoco = (ficha?.habilidades || []).filter((h: any) =>
                                ((h.efeitos || {}).foco_magia_reducao_pm || (h.efeitos || {}).foco_em_magia || h.nome === 'Foco em Magia') &&
                                String((h.escolhas_aplicadas || {}).magia || (h.escolhas_aplicadas || {}).magia_escolhida || (h.escolhas_aplicadas || {}).foco_magia || '').trim().toLowerCase() === nomeLow,
                            ).length;
                            if (!qtdFoco) return null;
                            return (
                                <span style={{ background: 'rgba(255, 215, 0, 0.14)', color: '#ffd700', border: '1px solid rgba(255, 215, 0, 0.45)', padding: '4px 9px', borderRadius: '4px', fontSize: '0.76rem', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                                    <T20Icon name="magia" size={12} color="#ffd700" /> Foco em Magia (−{qtdFoco} PM)
                                </span>
                            );
                        })()}

                        {(ficha?.habilidades || []).some((h: any) =>
                            h.nome === 'Especialização em Magia' &&
                            String((h.escolhas_aplicadas || {}).magia || (h.escolhas_aplicadas || {}).magia_escolhida || '').trim().toLowerCase() === magia.nome.trim().toLowerCase(),
                        ) && (
                            <span style={{ background: 'rgba(255, 152, 0, 0.16)', color: '#ffb74d', border: '1px solid rgba(255, 183, 77, 0.5)', padding: '4px 9px', borderRadius: '4px', fontSize: '0.76rem', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                                <T20Icon name="magia" size={12} color="#ffb74d" /> Especialização em Magia (+2 CD)
                            </span>
                        )}

                        {(ficha?.habilidades || []).some((h: any) =>
                            ((h.escolhas_aplicadas || {}).magias_versiculario || []).some(
                                (m: string) => String(m).trim().toLowerCase() === magia.nome.trim().toLowerCase(),
                            ),
                        ) && (
                            <span style={{ background: 'rgba(156, 39, 176, 0.18)', color: '#ce93d8', border: '1px solid rgba(206, 147, 216, 0.5)', padding: '4px 9px', borderRadius: '4px', fontSize: '0.76rem', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                                <T20Icon name="grimorio" size={12} color="#ce93d8" /> Versiculário (−1 PM aprim.)
                            </span>
                        )}

                        {(ficha?.habilidades || []).some((h: any) =>
                            ((h.escolhas_aplicadas || {}).magias_aspecto_primavera || []).some(
                                (m: string) => String(m).trim().toLowerCase() === magia.nome.trim().toLowerCase(),
                            ),
                        ) && (
                            <span style={{ background: 'rgba(76, 175, 80, 0.18)', color: '#81c784', border: '1px solid rgba(129, 199, 132, 0.5)', padding: '4px 9px', borderRadius: '4px', fontSize: '0.76rem', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                                <T20Icon name="magia" size={12} color="#81c784" /> Aspecto da Primavera (−1 PM)
                            </span>
                        )}
                    </div>

                    {/* Painel de Rolagem Rápida da Magia */}
                    {formulaFinal && (
                        <div style={{ background: '#16161e', border: `1px solid ${typeColor}55`, borderRadius: '8px', padding: '12px', marginBottom: '14px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                                <div>
                                    <div style={{ fontSize: '0.72rem', color: '#999', textTransform: 'uppercase' }}>
                                        Rolagem da Magia ({tipoRolagem === 'cura' ? 'Cura' : tipoRolagem === 'pv_temp' ? 'PV Temp.' : tipoDano || 'Dano'})
                                    </div>
                                    <div style={{ fontSize: '1rem', fontWeight: 'bold', color: '#ffcc80' }}>
                                        {formulaFinal}
                                        {magia.resistencia ? ` • ${magia.resistencia} (CD ${cdMagia})` : ''}
                                    </div>
                                </div>
                                <button
                                    onClick={handleRolarMagia}
                                    style={{
                                        background: '#7b1fa2',
                                        color: '#fff',
                                        border: 'none',
                                        borderRadius: '6px',
                                        padding: '8px 14px',
                                        cursor: 'pointer',
                                        fontWeight: 'bold',
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: '6px',
                                    }}
                                >
                                    <T20Icon name="dado" size={15} /> Rolar ({formulaFinal})
                                </button>
                            </div>

                            {ultimoRoll && (
                                <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid #2d2d3a', display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                                    <div style={{ fontSize: '0.82rem', color: '#ccc' }}>
                                        <strong>{ultimoRoll.rotulo}:</strong>{' '}
                                        {ultimoRoll.resultado.detalhes.map((d, i) => (
                                            <span key={i} style={{ marginRight: '6px', color: '#b39ddb' }}>
                                                {d.dado}[{d.rolagens.join(', ')}]
                                            </span>
                                        ))}
                                        {ultimoRoll.resultado.bonus !== 0 && (
                                            <span style={{ color: '#81c784' }}>
                                                {ultimoRoll.resultado.bonus > 0 ? `+${ultimoRoll.resultado.bonus}` : ultimoRoll.resultado.bonus}
                                            </span>
                                        )}
                                        <span style={{ marginLeft: '8px', color: '#888', fontSize: '0.75rem' }}>
                                            ({ultimoRoll.custoPm} PM)
                                        </span>
                                    </div>
                                    <div style={{ fontSize: '1.35rem', fontWeight: 'bold', color: '#ffd54f' }}>
                                        = {ultimoRoll.resultado.total}
                                    </div>
                                </div>
                            )}
                        </div>
                    )}

                    {/* Poderes de Metamagia & Celebrar Ritual do personagem */}
                    {(metamagiasDisponiveis.length > 0 || limiteView.temCelebrarRitual) && (
                        <div style={{ marginBottom: '12px', background: '#16161d', border: '1px solid #2e2e42', borderRadius: '6px', padding: '8px 10px', display: 'flex', flexWrap: 'wrap', gap: '10px', fontSize: '0.78rem' }}>
                            {metamagiasDisponiveis.map(m => (
                                <label key={m.nome} title={m.resumo} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', cursor: 'pointer', color: metamagiasAtivas[m.nome] ? '#ce93d8' : '#bbb' }}>
                                    <input
                                        type="checkbox"
                                        checked={Boolean(metamagiasAtivas[m.nome])}
                                        disabled={truqueAtivo}
                                        onChange={() => setMetamagiasAtivas(prev => ({ ...prev, [m.nome]: !prev[m.nome] }))}
                                    />
                                    <span>{m.nome} (+{m.pm} PM)</span>
                                </label>
                            ))}
                            {limiteView.temCelebrarRitual && (
                                <label title="Dobra o limite de PM (execução 1h ou dobro, T$ 10/PM)" style={{ display: 'inline-flex', alignItems: 'center', gap: '5px', cursor: 'pointer', color: comoRitual ? '#80deea' : '#bbb' }}>
                                    <input
                                        type="checkbox"
                                        checked={comoRitual}
                                        onChange={() => setComoRitual(v => !v)}
                                    />
                                    <span>Celebrar Ritual (Limite ×2 → {limiteView.limiteRitual} PM)</span>
                                </label>
                            )}
                        </div>
                    )}

                    {/* Breakdown de Custo em PM */}
                    <div style={{ marginBottom: '14px', background: '#151515', border: '1px solid #333', borderRadius: '4px', padding: '6px 10px', fontSize: '0.72rem', color: '#aaa' }}>
                        {!truqueAtivo && custoBaseView.fontes.map((f: any, i: number) => (
                            <div key={i} style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span>{f.label}</span>
                                <span style={{ color: f.valor < 0 ? '#81c784' : '#ccc' }}>{f.valor >= 0 ? `+${f.valor}` : f.valor} PM</span>
                            </div>
                        ))}
                        {!truqueAtivo && pmAprimoramentos > 0 && (
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span>Aprimoramentos selecionados</span>
                                <span style={{ color: '#ce93d8' }}>+{pmAprimoramentos} PM</span>
                            </div>
                        )}
                        {!truqueAtivo && pmMetamagias > 0 && (
                            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                                <span>Poderes de Magia ativos</span>
                                <span style={{ color: '#ce93d8' }}>+{pmMetamagias} PM</span>
                            </div>
                        )}
                        {truqueAtivo && (
                            <div style={{ display: 'flex', justifyContent: 'space-between', color: '#80deea' }}>
                                <span>Truque ativo (versão simples)</span>
                                <span>0 PM</span>
                            </div>
                        )}
                        <div style={{ display: 'flex', justifyContent: 'space-between', borderTop: '1px solid #444', marginTop: '4px', paddingTop: '4px', color: acimaLimitePm ? '#ff8a80' : '#ce93d8', fontWeight: 'bold' }}>
                            <span>Total {acimaLimitePm ? `(acima do limite de ${limiteView.limite} PM!)` : `(Limite: ${limiteView.limite} PM — ${limiteView.detalhe})`}</span>
                            <span>{custoTotalPm} PM</span>
                        </div>
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', background: '#1a1a1a', padding: '15px', borderRadius: '8px', marginBottom: '16px', border: '1px solid #333' }}>
                        <DetailInfo label="Execução" value={magia.execucao} />
                        <DetailInfo label="Alcance" value={magia.alcance} />
                        <DetailInfo label="Alvo/Área" value={magia.alvo || magia.alvo_area || '-'} />
                        <DetailInfo label="Duração" value={magia.duracao} />
                        <DetailInfo label="Resistência" value={magia.resistencia ? `${magia.resistencia} (CD ${cdMagia})` : '-'} />
                    </div>

                    <div style={{ background: '#111', padding: '15px', borderRadius: '6px', color: '#ddd', lineHeight: '1.6', fontSize: '0.95rem', whiteSpace: 'pre-wrap', borderLeft: `2px solid ${typeColor}80` }}>
                        {magia.descricao}
                    </div>

                    {magia.aprimoramentos && magia.aprimoramentos.length > 0 && (
                        <div style={{ marginTop: '20px' }}>
                            <h4 style={{ color: '#aaa', fontSize: '0.85rem', textTransform: 'uppercase', borderBottom: '1px solid #333', paddingBottom: '5px', marginBottom: '10px' }}>
                                Aprimoramentos (clique para somar PM)
                            </h4>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                {magia.aprimoramentos.map((ap, idx) => {
                                    const parsed = parseCustoAprimoramento(ap.custo);
                                    const cumulativo = /^aumenta/i.test((ap.descricao || '').trim());
                                    const qtd = parsed.ehTruque ? (truqueAtivo ? 1 : 0) : (aprimoramentosQtd[idx] || 0);
                                    const ativo = qtd > 0;
                                    return (
                                        <div
                                            key={idx}
                                            style={{
                                                display: 'flex',
                                                gap: '10px',
                                                background: ativo ? 'rgba(156, 39, 176, 0.14)' : '#1a1a1a',
                                                padding: '8px',
                                                borderRadius: '4px',
                                                border: ativo ? '1px solid rgba(206, 147, 216, 0.6)' : '1px solid #2a2a2a',
                                                flexWrap: 'wrap',
                                                alignItems: 'flex-start',
                                            }}
                                        >
                                            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', minWidth: '88px' }}>
                                                {cumulativo && !parsed.ehTruque ? (
                                                    <>
                                                        <button
                                                            type="button"
                                                            className="btn-step"
                                                            onClick={() => handleToggleAprimoramento(idx, false, -1)}
                                                            disabled={qtd === 0}
                                                            style={{ width: 22, height: 22, background: '#2a2a2a', color: '#fff', border: '1px solid #444', borderRadius: 3, cursor: qtd ? 'pointer' : 'not-allowed' }}
                                                        >-</button>
                                                        <span style={{ color: '#ce93d8', fontWeight: 'bold', fontSize: '0.8rem', minWidth: 16, textAlign: 'center' }}>{qtd}</span>
                                                        <button
                                                            type="button"
                                                            className="btn-step"
                                                            onClick={() => handleToggleAprimoramento(idx, false, 1)}
                                                            style={{ width: 22, height: 22, background: '#2a2a2a', color: '#fff', border: '1px solid #444', borderRadius: 3, cursor: 'pointer' }}
                                                        >+</button>
                                                    </>
                                                ) : (
                                                    <input
                                                        type="checkbox"
                                                        checked={ativo}
                                                        onChange={() => handleToggleAprimoramento(idx, parsed.ehTruque, ativo ? -1 : 1)}
                                                        style={{ cursor: 'pointer' }}
                                                    />
                                                )}
                                                <span style={{ color: parsed.ehTruque ? '#80deea' : '#ce93d8', fontWeight: 'bold', fontSize: '0.82rem', whiteSpace: 'nowrap' }}>
                                                    {parsed.ehTruque ? 'Truque · 0 PM' : ap.custo}
                                                </span>
                                            </div>
                                            <div style={{ color: '#ccc', fontSize: '0.88rem', lineHeight: '1.4', flex: 1 }}>{ap.descricao}</div>
                                            {parsed.ehTruque && (
                                                <div style={{ color: '#80deea', fontSize: '0.7rem', minWidth: '100%', display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                                                    <T20Icon name="info" size={12} /> Truque: custo 0 PM — não combina com outros aprimoramentos
                                                </div>
                                            )}
                                            {/Requer \dº círculo/.test(ap.descricao) && (magia.fonte_origem || '').startsWith('Racial') && (
                                                <div style={{ color: '#ff8a80', fontSize: '0.7rem', minWidth: '100%', display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                                                    <T20Icon name="cadeado" size={12} /> Pré-requisito de círculo: magias raciais não podem cumpri-lo
                                                </div>
                                            )}
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    )}

                    {/* GIF no Roll20 */}
                    {onConfigChange && (
                        <div style={{ marginTop: 18, padding: 12, background: '#17171b', border: '1px solid #333', borderRadius: 6 }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap', marginBottom: 8 }}>
                                <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.82rem', color: '#ce93d8', fontWeight: 700, margin: 0 }}>
                                    <T20Icon name="visao" size={14} color="#ce93d8" />
                                    GIF da Magia no Roll20 (URL opcional)
                                </label>
                                <div style={{ display: 'inline-flex', alignItems: 'center', gap: 4, fontSize: '0.76rem', color: '#bbb' }}>
                                    <span>Posição:</span>
                                    <button
                                        type="button"
                                        onClick={() => setGifPosicao('topo')}
                                        style={{
                                            padding: '3px 9px',
                                            borderRadius: 4,
                                            cursor: 'pointer',
                                            fontSize: '0.75rem',
                                            fontWeight: gifPosicao === 'topo' ? 700 : 500,
                                            background: gifPosicao === 'topo' ? 'rgba(156, 39, 176, 0.28)' : '#242428',
                                            color: gifPosicao === 'topo' ? '#e1bee7' : '#999',
                                            border: `1px solid ${gifPosicao === 'topo' ? 'rgba(206, 147, 216, 0.65)' : '#444'}`,
                                        }}
                                    >
                                        Acima
                                    </button>
                                    <button
                                        type="button"
                                        onClick={() => setGifPosicao('abaixo')}
                                        style={{
                                            padding: '3px 9px',
                                            borderRadius: 4,
                                            cursor: 'pointer',
                                            fontSize: '0.75rem',
                                            fontWeight: gifPosicao === 'abaixo' ? 700 : 500,
                                            background: gifPosicao === 'abaixo' ? 'rgba(156, 39, 176, 0.28)' : '#242428',
                                            color: gifPosicao === 'abaixo' ? '#e1bee7' : '#999',
                                            border: `1px solid ${gifPosicao === 'abaixo' ? 'rgba(206, 147, 216, 0.65)' : '#444'}`,
                                        }}
                                    >
                                        Abaixo
                                    </button>
                                </div>
                            </div>
                            <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                                <input
                                    type="url"
                                    value={gifUrl}
                                    onChange={(e) => setGifUrl(e.target.value)}
                                    placeholder="https://media.giphy.com/media/.../giphy.gif"
                                    style={{ flex: 1, margin: 0, padding: '7px 10px', fontSize: '0.84rem', borderRadius: 5, background: '#242428', border: '1px solid #444', color: '#eee' }}
                                />
                                {gifUrl && (
                                    <button
                                        type="button"
                                        onClick={() => setGifUrl('')}
                                        style={{ padding: '7px 10px', borderRadius: 5, background: '#333', border: '1px solid #555', color: '#ddd', cursor: 'pointer', fontSize: '0.8rem' }}
                                    >
                                        Limpar
                                    </button>
                                )}
                            </div>
                            {gifUrl.trim() && /^https?:\/\//i.test(gifUrl.trim()) && (
                                <div style={{ marginTop: 10, display: 'flex', justifyContent: 'center', background: '#111', borderRadius: 6, padding: 6, border: '1px solid #2c2c34' }}>
                                    <img
                                        src={gifUrl.trim()}
                                        alt={`Prévia GIF — ${magia.nome}`}
                                        style={{ maxWidth: '100%', maxHeight: 160, borderRadius: 4, objectFit: 'contain' }}
                                    />
                                </div>
                            )}
                        </div>
                    )}
                </div>

                <div className="modal-footer" style={{ justifyContent: 'space-between' }}>
                    {!hideRemove && (
                        <button className="btn-delete" style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }} onClick={() => { if (window.confirm(`Tem certeza que deseja esquecer a magia "${magia.nome}"?`)) { onRemove(); onClose(); } }}>
                            <T20Icon name="excluir" size={14} /> Esquecer Magia
                        </button>
                    )}
                    <button className="btn-cancel" onClick={onClose}>Fechar</button>
                </div>
            </div>
            <style>{`
                .badge-pm { background: rgba(156, 39, 176, 0.15); color: #ce93d8; padding: 4px 10px; border-radius: 4px; font-size: 0.8rem; font-weight: bold; border: 1px solid rgba(156, 39, 176, 0.4); }
                .btn-delete { background: rgba(255, 82, 82, 0.1); color: #ff5252; border: 1px solid #ff5252; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-size: 0.9rem; transition: all 0.2s; }
                .btn-delete:hover { background: #ff5252; color: white; }
            `}</style>
        </div>
    );
};

const DetailInfo = ({ label, value }: { label: string, value: string }) => (
    <div style={{ display: 'flex', flexDirection: 'column' }}>
        <span style={{ fontSize: '0.75rem', color: '#888', textTransform: 'uppercase', marginBottom: '3px', fontWeight: '600' }}>{label}</span>
        <span style={{ fontSize: '0.9rem', color: '#fff', fontWeight: '500' }}>{value}</span>
    </div>
);