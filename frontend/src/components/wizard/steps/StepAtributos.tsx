import { useState } from 'react';
import { MIN_ATTR, MAX_ATTR, TABELA_CUSTO, MAPA_ATTR_KEY } from '../../../utils/atributosRules';
import { T20Icon } from '../../T20Icon';
import { RacasAbertasConfig } from '../../RacasAbertasConfig';
import { REGRA_RACAS_ABERTAS, calcularSlotsRaca } from '../../../utils/racasAbertas';
import {
    METODOS_ATRIBUTOS,
    ehMetodoCompra,
    obterPontosMetodo,
    gerarValoresMetodo,
    type MetodoAtributosId,
} from '../../../utils/geracaoAtributos';
import type { WizardStepProps } from '../../../types/wizard';

const MAPA_ATTR: Record<string, string> = {
    forca: 'Força', destreza: 'Destreza', constituicao: 'Constituição',
    inteligencia: 'Inteligência', sabedoria: 'Sabedoria', carisma: 'Carisma'
};
const CHAVES_ATTR = Object.keys(MAPA_ATTR);

export function StepAtributos({ ficha, updateFicha, dadosRacas }: WizardStepProps) {
    const racaNome = ficha.cabecalho.raca;
    const infoRaca = dadosRacas?.[racaNome] || { attrs: {}, escolhas: 0 };
    const qtdEscolhas = infoRaca.escolhas || 0;
    const escolhasAtuais: string[] = ficha.escolhas_atributos_raciais || [];
    const usaRacasAbertas = (ficha.regras_opcionais_ativas || []).includes(REGRA_RACAS_ABERTAS);
    const { slots: slotsRacaAberta } = calcularSlotsRaca(racaNome, dadosRacas, ficha.golem_config);
    const modoRacaAberta = usaRacasAbertas && slotsRacaAberta.length > 0;

    const metodoAtual = (ficha.metodo_atributos || 'compra_10') as MetodoAtributosId;
    const modoCompra = ehMetodoCompra(metodoAtual);
    const pontosIniciais = obterPontosMetodo(metodoAtual);
    const metaMetodo = METODOS_ATRIBUTOS.find(m => m.id === metodoAtual) || METODOS_ATRIBUTOS[0];

    const [valoresRolados, setValoresRolados] = useState<number[]>(() => {
        if (modoCompra) return [];
        return CHAVES_ATTR.map(k => ficha.atributos_base[k] ?? 0);
    });
    const [atribuicoesRoladas, setAtribuicoesRoladas] = useState<string[]>(() => [...CHAVES_ATTR]);
    const [detalheRolagem, setDetalheRolagem] = useState<string>('');

    const pontosGastos = Object.values(ficha.atributos_base as Record<string, number>)
        .reduce((acc, v) => acc + (TABELA_CUSTO[String(v)] ?? 0), 0);
    const pontosRestantes = pontosIniciais - pontosGastos;

    const aplicarDistribuicaoRolada = (vals: number[], attrs: string[], metodoId: MetodoAtributosId) => {
        const novoBase: Record<string, number> = { ...ficha.atributos_base };
        const novoTotal: Record<string, number> = { ...ficha.atributos };
        for (const k of CHAVES_ATTR) {
            const deltaAnt = -(novoBase[k] ?? 0);
            novoBase[k] = 0;
            novoTotal[k] = (novoTotal[k] ?? 0) + deltaAnt;
        }
        for (let i = 0; i < vals.length; i++) {
            const k = attrs[i];
            if (k && k in novoBase) {
                novoBase[k] = vals[i];
                novoTotal[k] = (novoTotal[k] ?? 0) + vals[i];
            }
        }
        updateFicha({
            metodo_atributos: metodoId,
            atributos_base: novoBase as any,
            atributos: novoTotal as any,
        }, true);
    };

    const handleTrocarMetodo = (novoId: MetodoAtributosId) => {
        if (ehMetodoCompra(novoId)) {
            setValoresRolados([]);
            setDetalheRolagem('');
            updateFicha({ metodo_atributos: novoId }, true);
        } else {
            const { valores, detalhe } = gerarValoresMetodo(novoId);
            const attrs = [...CHAVES_ATTR];
            setValoresRolados(valores);
            setAtribuicoesRoladas(attrs);
            setDetalheRolagem(detalhe);
            aplicarDistribuicaoRolada(valores, attrs, novoId);
        }
    };

    const handleRolarNovamente = () => {
        const { valores, detalhe } = gerarValoresMetodo(metodoAtual);
        const attrs = [...CHAVES_ATTR];
        setValoresRolados(valores);
        setAtribuicoesRoladas(attrs);
        setDetalheRolagem(detalhe);
        aplicarDistribuicaoRolada(valores, attrs, metodoAtual);
    };

    const handleSwapSlotRolado = (idx: number, novoAttr: string) => {
        if (!novoAttr) return;
        const proximas = [...atribuicoesRoladas];
        const outroIdx = proximas.findIndex((a, i) => i !== idx && a === novoAttr);
        if (outroIdx !== -1) {
            proximas[outroIdx] = proximas[idx];
        }
        proximas[idx] = novoAttr;
        setAtribuicoesRoladas(proximas);
        aplicarDistribuicaoRolada(valoresRolados, proximas, metodoAtual);
    };

    const changeBase = (key: string, delta: number) => {
        const atual = ficha.atributos_base[key] ?? 0;
        const novo = atual + delta;
        const minLim = modoCompra ? MIN_ATTR : -3;
        const maxLim = modoCompra ? MAX_ATTR : 5;

        if (delta > 0) {
            if (atual >= maxLim) return;
            if (modoCompra) {
                const custoDelta = (TABELA_CUSTO[String(novo)] ?? 0) - (TABELA_CUSTO[String(atual)] ?? 0);
                if (custoDelta > pontosRestantes) return;
            }
        } else {
            if (atual <= minLim) return;
        }

        updateFicha({
            atributos_base: { ...ficha.atributos_base, [key]: novo },
            atributos: { ...ficha.atributos, [key]: (ficha.atributos[key] ?? 0) + delta }
        });
    };

    const excetoSet = new Set<string>((infoRaca.escolhas_exceto || []).map((x: string) => x.toLowerCase()));
    const excetoLabels = (infoRaca.escolhas_exceto || []).map((x: string) => x.toUpperCase()).join(', ');

    const toggleEscolhaRacial = (key: string) => {
        const shortKey = MAPA_ATTR_KEY[key];
        if (excetoSet.has(shortKey)) return;

        let novasEscolhas: string[];
        let delta: number;
        if (escolhasAtuais.includes(key)) {
            novasEscolhas = escolhasAtuais.filter(k => k !== key);
            delta = -1;
        } else {
            if (escolhasAtuais.length >= qtdEscolhas) return;
            novasEscolhas = [...escolhasAtuais, key];
            delta = +1;
        }
        updateFicha({
            escolhas_atributos_raciais: novasEscolhas,
            atributos: { ...ficha.atributos, [key]: (ficha.atributos[key] ?? 0) + delta }
        }, true);
    };

    const fmtMod = (v: number) => (v > 0 ? `+${v}` : v < 0 ? `–${Math.abs(v)}` : '0');

    return (
        <div>
            <h2 style={{ color: '#ffd700', marginBottom: '20px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="xp" size={22} /> Passo 2: Atributos
            </h2>
            <p style={{ color: '#aaa', marginBottom: '16px' }}>
                Escolha o método de geração de atributos. Bônus raciais são somados gratuitamente ao final.
            </p>

            {/* Seletor de Método de Geração */}
            <div style={{
                background: '#16161c', border: '1px solid #333', borderRadius: 8,
                padding: '12px 16px', marginBottom: 18,
            }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
                    <label style={{ color: '#cbd5e1', fontSize: '0.84rem', fontWeight: 600 }}>
                        Método de Geração:
                    </label>
                    <select
                        value={metodoAtual}
                        onChange={e => handleTrocarMetodo(e.target.value as MetodoAtributosId)}
                        style={{
                            background: '#1e1e26', color: '#f1f5f9', border: '1px solid #444',
                            borderRadius: 6, padding: '6px 10px', fontSize: '0.84rem', cursor: 'pointer',
                        }}
                    >
                        {METODOS_ATRIBUTOS.map(m => (
                            <option key={m.id} value={m.id}>{m.nome} ({m.fonte})</option>
                        ))}
                    </select>
                    {!modoCompra && metaMetodo.tipo === 'rolagem' && (
                        <button
                            type="button"
                            onClick={handleRolarNovamente}
                            style={{
                                background: 'rgba(255,215,0,0.14)', border: '1px solid rgba(255,215,0,0.5)',
                                color: '#ffd700', borderRadius: 6, padding: '6px 12px', fontSize: '0.8rem',
                                fontWeight: 600, cursor: 'pointer', display: 'inline-flex', alignItems: 'center', gap: 6,
                            }}
                        >
                            <T20Icon name="dado" size={14} color="#ffd700" />
                            Rolar novamente
                        </button>
                    )}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: 6 }}>
                    {metaMetodo.descricao}
                    {detalheRolagem && <span style={{ color: '#90caf9', marginLeft: 8 }}>• {detalheRolagem}</span>}
                </div>

                {!modoCompra && valoresRolados.length === 6 && (
                    <div style={{
                        display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))',
                        gap: 8, marginTop: 12,
                    }}>
                        {valoresRolados.map((val, idx) => (
                            <div key={idx} style={{
                                display: 'flex', alignItems: 'center', gap: 6,
                                background: '#111118', border: '1px solid #333', borderRadius: 6, padding: '5px 8px',
                            }}>
                                <span style={{
                                    minWidth: 32, textAlign: 'center', fontWeight: 700, fontSize: '0.84rem',
                                    color: val > 0 ? '#81c784' : val < 0 ? '#ef5350' : '#cbd5e1',
                                    background: val > 0 ? 'rgba(129,199,132,0.12)' : val < 0 ? 'rgba(239,83,80,0.12)' : 'rgba(255,255,255,0.05)',
                                    borderRadius: 4, padding: '2px 4px',
                                }}>
                                    {fmtMod(val)}
                                </span>
                                <select
                                    value={atribuicoesRoladas[idx] || ''}
                                    onChange={e => handleSwapSlotRolado(idx, e.target.value)}
                                    style={{
                                        flex: 1, minWidth: 0, background: '#1b1b24', color: '#f1f5f9',
                                        border: '1px solid #333', borderRadius: 4, padding: '4px 6px', fontSize: '0.78rem',
                                    }}
                                >
                                    {CHAVES_ATTR.map(k => {
                                        const usadoEm = atribuicoesRoladas.findIndex((a, i) => i !== idx && a === k);
                                        const suf = usadoEm !== -1 ? ` (trocar ${fmtMod(valoresRolados[usadoEm])})` : '';
                                        return <option key={k} value={k}>{MAPA_ATTR[k]}{suf}</option>;
                                    })}
                                </select>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {modoCompra && (
                <div style={{
                    display: 'inline-flex', alignItems: 'center', gap: 12,
                    background: pontosRestantes < 0 ? 'rgba(211,47,47,0.15)' : '#1a1a1a',
                    border: `1px solid ${pontosRestantes < 0 ? '#d32f2f' : '#444'}`,
                    borderRadius: 8, padding: '10px 20px', marginBottom: 20
                }}>
                    <span style={{ color: '#888' }}>Pontos de Atributo:</span>
                    <span style={{ color: pontosRestantes < 0 ? '#ff5252' : '#4caf50', fontSize: '1.3rem', fontWeight: 'bold' }}>
                        {pontosRestantes} / {pontosIniciais}
                    </span>
                </div>
            )}

            <RacasAbertasConfig ficha={ficha} dadosRacas={dadosRacas} onUpdate={updateFicha} />

            {!modoRacaAberta && qtdEscolhas > 0 && racaNome && (
                <div style={{
                    background: 'rgba(255,215,0,0.08)', border: '1px solid #5a4a1a',
                    borderRadius: 8, padding: '10px 16px', marginBottom: 24, color: '#ffd700', fontSize: '0.9rem',
                    display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap'
                }}>
                    <T20Icon name="raca" size={16} />
                    <span>
                        {racaNome} permite <strong>{qtdEscolhas} escolha(s) de +1</strong> em atributos diferentes
                        {excetoLabels ? ` (exceto ${excetoLabels})` : ''}.
                        Clique no botão de bônus racial nos cards abaixo. ({escolhasAtuais.length}/{qtdEscolhas} usadas)
                    </span>
                </div>
            )}

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 16 }}>
                {Object.entries(MAPA_ATTR).map(([key, label]) => {
                    const base = ficha.atributos_base[key] ?? 0;
                    const total = ficha.atributos[key] ?? 0;
                    const shortKey = MAPA_ATTR_KEY[key];
                    const racialFixo = modoRacaAberta
                        ? (ficha.atributos_raciais_abertos?.[key] ?? ficha.modificadores_raciais?.[key] ?? 0)
                        : (infoRaca.attrs?.[shortKey] || 0);
                    const isEscolhido = !modoRacaAberta && escolhasAtuais.includes(key);
                    const racialTotal = racialFixo + (isEscolhido ? 1 : 0);
                    const outros = total - base - racialTotal;
                    const podeEscolher = !modoRacaAberta && qtdEscolhas > 0 && !excetoSet.has(shortKey);
                    const escolhasCheias = escolhasAtuais.length >= qtdEscolhas;

                    const custoProx = (TABELA_CUSTO[String(base + 1)] ?? 0) - (TABELA_CUSTO[String(base)] ?? 0);
                    const podeAumentar = modoCompra ? (base < MAX_ATTR && custoProx <= pontosRestantes) : base < 5;
                    const podeDiminuir = modoCompra ? base > MIN_ATTR : base > -3;

                    return (
                        <div key={key} style={{ background: '#1a1a1a', border: '1px solid #444', borderRadius: 10, padding: 18 }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                                <strong style={{ color: '#fff' }}>{label}</strong>
                                <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: total > 0 ? '#ffd700' : total < 0 ? '#ff5252' : '#ccc' }}>
                                    {total > 0 ? `+${total}` : total}
                                </span>
                            </div>

                            <div style={{ fontSize: '0.75rem', color: '#888', marginBottom: 12, minHeight: 16 }}>
                                Base {base}
                                {racialFixo !== 0 && (
                                    <span style={{ color: racialFixo > 0 ? '#4caf50' : '#ef5350' }}>
                                        {' '}• {modoRacaAberta ? 'Raça Aberta' : 'Raça'} {racialFixo > 0 ? `+${racialFixo}` : racialFixo}
                                    </span>
                                )}
                                {isEscolhido && <span style={{ color: '#4caf50' }}> • Escolha +1</span>}
                                {outros !== 0 && <span style={{ color: '#2196f3' }}> • Outros {outros > 0 ? `+${outros}` : outros}</span>}
                            </div>

                            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                                <button
                                    onClick={() => changeBase(key, -1)}
                                    disabled={!podeDiminuir}
                                    style={{ width: 38, height: 38, background: podeDiminuir ? '#444' : '#2a2a2a', color: podeDiminuir ? '#fff' : '#555', border: 'none', borderRadius: 6, fontSize: '1.1rem', cursor: podeDiminuir ? 'pointer' : 'not-allowed' }}
                                >−</button>
                                <span style={{ flex: 1, textAlign: 'center', color: '#ccc' }}>Base: {base}</span>
                                <button
                                    onClick={() => changeBase(key, +1)}
                                    disabled={!podeAumentar}
                                    style={{ width: 38, height: 38, background: podeAumentar ? '#444' : '#2a2a2a', color: podeAumentar ? '#fff' : '#555', border: 'none', borderRadius: 6, fontSize: '1.1rem', cursor: podeAumentar ? 'pointer' : 'not-allowed' }}
                                >+</button>
                            </div>

                            {podeEscolher && (
                                <button
                                    onClick={() => toggleEscolhaRacial(key)}
                                    disabled={!isEscolhido && escolhasCheias}
                                    style={{
                                        marginTop: 10, width: '100%', padding: '6px 0',
                                        background: isEscolhido ? 'rgba(76,175,80,0.2)' : 'transparent',
                                        border: `1px solid ${isEscolhido ? '#4caf50' : '#555'}`,
                                        color: isEscolhido ? '#4caf50' : '#888',
                                        borderRadius: 6, cursor: (!isEscolhido && escolhasCheias) ? 'not-allowed' : 'pointer',
                                        fontSize: '0.8rem',
                                        display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '5px'
                                    }}
                                >
                                    <T20Icon name={isEscolhido ? 'check' : 'raca'} size={14} />
                                    {isEscolhido ? '+1 racial escolhido' : 'Escolher +1 racial'}
                                </button>
                            )}
                        </div>
                    );
                })}
            </div>
        </div>
    );
}