import React, { useMemo } from 'react';
import type { Personagem } from '../types';
import { T20Icon } from './T20Icon';
import {
    REGRA_RACAS_ABERTAS,
    ORDEM_ATRIBUTOS,
    LABELS_ATRIBUTOS,
    calcularSlotsRaca,
    formatarModificador,
    gerarPadraoRacaAberta,
    mapaParaAtribuicoes,
    atribuicoesParaMapa,
} from '../utils/racasAbertas';

interface RacasAbertasConfigProps {
    ficha: Personagem;
    dadosRacas: Record<string, any>;
    onUpdate: (dados: Partial<Personagem>, recalc?: boolean) => void;
    compacto?: boolean;
}

export const RacasAbertasConfig: React.FC<RacasAbertasConfigProps> = ({
    ficha,
    dadosRacas,
    onUpdate,
    compacto = false,
}) => {
    const racaNome = ficha.cabecalho?.raca || '';
    const regrasAtivas = ficha.regras_opcionais_ativas || [];
    const ativo = regrasAtivas.includes(REGRA_RACAS_ABERTAS);

    const { slots, padraoFixo } = useMemo(
        () => calcularSlotsRaca(racaNome, dadosRacas, ficha.golem_config),
        [racaNome, dadosRacas, ficha.golem_config],
    );

    const mapaEfetivo = useMemo(() => {
        if (ficha.atributos_raciais_abertos && Object.keys(ficha.atributos_raciais_abertos).length > 0) {
            return ficha.atributos_raciais_abertos;
        }
        return ativo
            ? gerarPadraoRacaAberta(racaNome, dadosRacas, ficha.golem_config, ficha.escolhas_atributos_raciais || [])
            : padraoFixo;
    }, [ativo, ficha.atributos_raciais_abertos, ficha.escolhas_atributos_raciais, ficha.golem_config, padraoFixo, racaNome, dadosRacas]);

    const atribuicoes = useMemo(
        () => mapaParaAtribuicoes(slots, mapaEfetivo),
        [slots, mapaEfetivo],
    );

    const qtdDistribuidos = atribuicoes.filter(Boolean).length;
    const negativosFaltando = slots.some((v, i) => v < 0 && !atribuicoes[i]);

    const handleToggle = (ligar: boolean) => {
        const semFlag = regrasAtivas.filter(r => r !== REGRA_RACAS_ABERTAS);
        if (ligar) {
            const padraoInicial = gerarPadraoRacaAberta(
                racaNome,
                dadosRacas,
                ficha.golem_config,
                ficha.escolhas_atributos_raciais || [],
            );
            onUpdate({
                regras_opcionais_ativas: [...semFlag, REGRA_RACAS_ABERTAS],
                atributos_raciais_abertos: padraoInicial,
            }, true);
        } else {
            onUpdate({
                regras_opcionais_ativas: semFlag,
                atributos_raciais_abertos: {},
            }, true);
        }
    };

    const handleSlotChange = (idx: number, novoAttr: string) => {
        const proximas = [...atribuicoes];
        if (!novoAttr) {
            proximas[idx] = '';
        } else {
            const outroIdx = proximas.findIndex((a, i) => i !== idx && a === novoAttr);
            if (outroIdx !== -1) {
                proximas[outroIdx] = proximas[idx];
            }
            proximas[idx] = novoAttr;
        }
        const novoMapa = atribuicoesParaMapa(slots, proximas);
        onUpdate({ atributos_raciais_abertos: novoMapa }, true);
    };

    const handleRestaurarPadrao = () => {
        const padrao = gerarPadraoRacaAberta(racaNome, dadosRacas, ficha.golem_config, []);
        onUpdate({ atributos_raciais_abertos: padrao }, true);
    };

    return (
        <div
            style={{
                background: ativo ? 'rgba(100, 181, 246, 0.08)' : '#16161c',
                border: `1px solid ${ativo ? 'rgba(100, 181, 246, 0.45)' : '#333'}`,
                borderRadius: 8,
                padding: compacto ? '10px 12px' : '12px 16px',
                marginBottom: compacto ? 12 : 20,
            }}
        >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, flexWrap: 'wrap' }}>
                <label
                    style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: 8,
                        cursor: 'pointer',
                        color: ativo ? '#90caf9' : '#e2e8f0',
                        fontSize: compacto ? '0.82rem' : '0.88rem',
                        fontWeight: 600,
                    }}
                >
                    <input
                        type="checkbox"
                        checked={ativo}
                        onChange={e => handleToggle(e.target.checked)}
                        style={{ accentColor: '#64b5f6', cursor: 'pointer' }}
                    />
                    <T20Icon name="raca" size={14} color={ativo ? '#90caf9' : '#94a3b8'} />
                    <span>Raças Abertas</span>
                    <span
                        style={{
                            fontSize: '0.68rem',
                            fontWeight: 500,
                            padding: '1px 6px',
                            borderRadius: 4,
                            background: 'rgba(255, 215, 0, 0.12)',
                            border: '1px solid rgba(255, 215, 0, 0.35)',
                            color: '#ffd700',
                        }}
                    >
                        Heróis de Arton, p. 281
                    </span>
                </label>

                {ativo && slots.length > 0 && (
                    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, fontSize: '0.75rem' }}>
                        <span style={{ color: qtdDistribuidos === slots.length ? '#81c784' : '#ffd700', fontWeight: 600 }}>
                            {qtdDistribuidos}/{slots.length} distribuídos
                        </span>
                        <button
                            type="button"
                            onClick={handleRestaurarPadrao}
                            style={{
                                background: '#23232f',
                                border: '1px solid #444',
                                color: '#cbd5e1',
                                borderRadius: 5,
                                padding: '3px 8px',
                                fontSize: '0.72rem',
                                cursor: 'pointer',
                            }}
                        >
                            Restaurar padrão
                        </button>
                    </div>
                )}
            </div>

            {!ativo && (
                <div style={{ fontSize: '0.74rem', color: '#94a3b8', marginTop: 4 }}>
                    Distribua os modificadores da sua raça em quaisquer atributos, sem repetir.
                </div>
            )}

            {ativo && !racaNome && (
                <div style={{ fontSize: '0.78rem', color: '#94a3b8', marginTop: 8 }}>
                    Escolha uma raça para distribuir os modificadores livremente.
                </div>
            )}

            {ativo && racaNome && slots.length === 0 && (
                <div style={{ fontSize: '0.76rem', color: '#cbd5e1', marginTop: 8 }}>
                    {racaNome} não possui modificadores fixos ou escolhas raciais padrão (seus atributos vêm das habilidades da raça).
                </div>
            )}

            {ativo && racaNome && slots.length > 0 && (
                <div style={{ marginTop: 10 }}>
                    <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginBottom: 8 }}>
                        Aplique cada modificador de {racaNome} em um atributo diferente. Selecionar um atributo já usado troca os dois automaticamente.
                    </div>

                    <div
                        style={{
                            display: 'grid',
                            gridTemplateColumns: compacto
                                ? 'repeat(auto-fit, minmax(150px, 1fr))'
                                : 'repeat(auto-fit, minmax(185px, 1fr))',
                            gap: 8,
                        }}
                    >
                        {slots.map((valor, idx) => {
                            const attrAtual = atribuicoes[idx] || '';
                            const positivo = valor > 0;
                            return (
                                <div
                                    key={`${idx}-${valor}`}
                                    style={{
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: 6,
                                        background: '#111118',
                                        border: `1px solid ${attrAtual ? (positivo ? 'rgba(129, 199, 132, 0.35)' : 'rgba(239, 83, 80, 0.4)') : '#3b3b47'}`,
                                        borderRadius: 6,
                                        padding: '5px 8px',
                                    }}
                                >
                                    <span
                                        style={{
                                            minWidth: 32,
                                            textAlign: 'center',
                                            fontWeight: 700,
                                            fontSize: '0.82rem',
                                            color: positivo ? '#81c784' : '#ef5350',
                                            background: positivo ? 'rgba(129, 199, 132, 0.12)' : 'rgba(239, 83, 80, 0.12)',
                                            borderRadius: 4,
                                            padding: '2px 4px',
                                        }}
                                    >
                                        {formatarModificador(valor)}
                                    </span>
                                    <select
                                        value={attrAtual}
                                        onChange={e => handleSlotChange(idx, e.target.value)}
                                        aria-label={`Atributo para modificador ${formatarModificador(valor)}`}
                                        style={{
                                            flex: 1,
                                            minWidth: 0,
                                            background: '#1b1b24',
                                            color: attrAtual ? '#f1f5f9' : '#94a3b8',
                                            border: '1px solid #333',
                                            borderRadius: 4,
                                            padding: '4px 6px',
                                            fontSize: '0.78rem',
                                            cursor: 'pointer',
                                        }}
                                    >
                                        <option value="">— Escolher —</option>
                                        {ORDEM_ATRIBUTOS.map(key => {
                                            const usadoEm = atribuicoes.findIndex((a, i) => i !== idx && a === key);
                                            const sufixo = usadoEm !== -1
                                                ? ` (trocar ${formatarModificador(slots[usadoEm])})`
                                                : '';
                                            return (
                                                <option key={key} value={key}>
                                                    {LABELS_ATRIBUTOS[key]}{sufixo}
                                                </option>
                                            );
                                        })}
                                    </select>
                                </div>
                            );
                        })}
                    </div>

                    {negativosFaltando && (
                        <div
                            style={{
                                marginTop: 8,
                                fontSize: '0.74rem',
                                color: '#ffab91',
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 5,
                            }}
                        >
                            <T20Icon name="alerta" size={13} color="#ffab91" />
                            Falta atribuir pelo menos um modificador negativo da raça.
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};
