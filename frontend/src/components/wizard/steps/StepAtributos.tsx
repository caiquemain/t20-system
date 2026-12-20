import { PONTOS_INICIAIS, MIN_ATTR, MAX_ATTR, TABELA_CUSTO, MAPA_ATTR_KEY } from '../../../utils/atributosRules';
import { T20Icon } from '../../T20Icon';
import { RacasAbertasConfig } from '../../RacasAbertasConfig';
import { REGRA_RACAS_ABERTAS, calcularSlotsRaca } from '../../../utils/racasAbertas';
import type { WizardStepProps } from '../../../types/wizard';

const MAPA_ATTR: Record<string, string> = {
    forca: 'Força', destreza: 'Destreza', constituicao: 'Constituição',
    inteligencia: 'Inteligência', sabedoria: 'Sabedoria', carisma: 'Carisma'
};

export function StepAtributos({ ficha, updateFicha, dadosRacas }: WizardStepProps) {
    const racaNome = ficha.cabecalho.raca;
    const infoRaca = dadosRacas?.[racaNome] || { attrs: {}, escolhas: 0 };
    const qtdEscolhas = infoRaca.escolhas || 0;
    const escolhasAtuais: string[] = ficha.escolhas_atributos_raciais || [];
    const usaRacasAbertas = (ficha.regras_opcionais_ativas || []).includes(REGRA_RACAS_ABERTAS);
    const { slots: slotsRacaAberta } = calcularSlotsRaca(racaNome, dadosRacas, ficha.golem_config);
    const modoRacaAberta = usaRacasAbertas && slotsRacaAberta.length > 0;

    const pontosGastos = Object.values(ficha.atributos_base as Record<string, number>)
        .reduce((acc, v) => acc + (TABELA_CUSTO[String(v)] ?? 0), 0);
    const pontosRestantes = PONTOS_INICIAIS - pontosGastos;

    const changeBase = (key: string, delta: number) => {
        const atual = ficha.atributos_base[key] ?? 0;
        const novo = atual + delta;

        if (delta > 0) {
            if (atual >= MAX_ATTR) return;
            const custoDelta = (TABELA_CUSTO[String(novo)] ?? 0) - (TABELA_CUSTO[String(atual)] ?? 0);
            if (custoDelta > pontosRestantes) return;
        } else {
            if (atual <= MIN_ATTR) return;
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

    return (
        <div>
            <h2 style={{ color: '#ffd700', marginBottom: '20px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="xp" size={22} /> Passo 2: Atributos
            </h2>
            <p style={{ color: '#aaa', marginBottom: '20px' }}>
                Compre seus atributos com pontos (mín. {MIN_ATTR}, máx. +{MAX_ATTR}). Bônus raciais são gratuitos.
            </p>

            <div style={{
                display: 'inline-flex', alignItems: 'center', gap: 12,
                background: pontosRestantes < 0 ? 'rgba(211,47,47,0.15)' : '#1a1a1a',
                border: `1px solid ${pontosRestantes < 0 ? '#d32f2f' : '#444'}`,
                borderRadius: 8, padding: '10px 20px', marginBottom: 20
            }}>
                <span style={{ color: '#888' }}>Pontos de Atributo:</span>
                <span style={{ color: pontosRestantes < 0 ? '#ff5252' : '#4caf50', fontSize: '1.3rem', fontWeight: 'bold' }}>
                    {pontosRestantes} / {PONTOS_INICIAIS}
                </span>
            </div>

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
                    const podeAumentar = base < MAX_ATTR && custoProx <= pontosRestantes;
                    const podeDiminuir = base > MIN_ATTR;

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