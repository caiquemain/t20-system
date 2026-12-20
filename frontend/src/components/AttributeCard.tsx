import React from 'react';
import '../Ficha.css';
import { PortalTooltip, type TooltipLinha } from './PortalTooltip';

// Tabela de Custo para tooltip/dicas (Regra JdA)
const TABELA_CUSTO: Record<string, number> = {
    "-1": -1, "0": 0, "1": 1, "2": 2, "3": 4, "4": 7
};

const NOMES_ATRIBUTOS: Record<string, string> = {
    forca: 'Força',
    destreza: 'Destreza',
    constituicao: 'Constituição',
    inteligencia: 'Inteligência',
    sabedoria: 'Sabedoria',
    carisma: 'Carisma',
};

interface FonteAttrCalc {
    fonte: string;
    categoria?: string;
    valor: number;
    descricao?: string;
}

interface AttrCalcData {
    base: number;
    total: number;
    fontes?: FonteAttrCalc[];
}

interface AttributeCardProps {
    attrKey: string;      // ex: 'forca'
    valBase: number;      // Valor comprado
    valTotal: number;     // Valor final (Base + Racial + Outros)
    attrCalc?: AttrCalcData;

    // Dados Raciais
    racialFixo: number;        // ex: +2 (Anão/Con) ou 0
    isRacialChosen: boolean;   // Se o checkbox está marcado (Humano)
    canChooseRacial: boolean;  // Se deve exibir o checkbox
    isRacialDisabled: boolean; // Se o checkbox deve estar travado (limite atingido)
    bonusEscolha?: number; // Bônus por escolha da raça (Humano +2, demais +1)

    // Limites opcionais (para métodos rolados como Nimb: -3..+5)
    minBase?: number;
    maxBase?: number;

    // Ações
    onBaseChange: (key: string, delta: number) => void;
    onToggleRacial: (key: string) => void;
}

export const AttributeCard: React.FC<AttributeCardProps> = ({
    attrKey, valBase, valTotal, attrCalc,
    racialFixo, isRacialChosen, canChooseRacial, isRacialDisabled,
    bonusEscolha = 1, minBase = -1, maxBase = 4, onBaseChange, onToggleRacial
}) => {

    // Labels
    const label = attrKey.substring(0, 3).toUpperCase();
    const nomeCompleto = NOMES_ATRIBUTOS[attrKey] || label;

    // Cálculos
    const racialTotal = racialFixo + (isRacialChosen ? bonusEscolha : 0);
    const outrosMods = valTotal - valBase - racialTotal;
    const custoProximo = TABELA_CUSTO[String(valBase + 1)];

    const formatarSinal = (n: number) => (n >= 0 ? `+${n}` : `${n}`);

    const linhasTooltip: TooltipLinha[] = (() => {
        const linhas: TooltipLinha[] = [
            { texto: `Base (Compra): ${formatarSinal(valBase)}`, cor: '#ccc' },
        ];
        const fontes = attrCalc?.fontes || [];
        if (fontes.length > 0) {
            for (const f of fontes) {
                const desc = f.descricao ? ` — ${f.descricao}` : '';
                linhas.push({
                    texto: `${f.fonte}${desc}: ${formatarSinal(f.valor)}`,
                    cor: f.valor < 0 ? '#ff8a80' : '#81c784',
                });
            }
        } else {
            if (racialTotal !== 0) {
                linhas.push({
                    texto: `Racial: ${formatarSinal(racialTotal)}`,
                    cor: racialTotal < 0 ? '#ff8a80' : '#64b5f6',
                });
            }
            if (outrosMods !== 0) {
                linhas.push({
                    texto: `Outros (Poder/Item/Nível): ${formatarSinal(outrosMods)}`,
                    cor: outrosMods < 0 ? '#ff8a80' : '#81c784',
                });
            }
        }
        linhas.push({
            texto: `Total: ${formatarSinal(valTotal)}`,
            cor: '#ffd700',
            negrito: true,
            separador: true,
        });
        return linhas;
    })();

    return (
        <div className="attr-box">
            {/* CABEÇALHO + VALOR TOTAL COM TOOLTIP DETALHADO */}
            <PortalTooltip titulo={`Auditoria — ${nomeCompleto}`} linhas={linhasTooltip}>
                <div style={{ cursor: 'help', width: '100%' }}>
                    <div className="attr-header-row">
                        <span className="attr-label">{label}</span>
                    </div>

                    <div className="attr-total-container">
                        <span className="attr-main-value">
                            {valTotal >= 0 ? `+${valTotal}` : valTotal}
                        </span>
                    </div>
                </div>
            </PortalTooltip>

            {/* CONTROLES DE BASE */}
            <div className="attr-controls-wrapper">
                <button
                    className="btn-attr"
                    onClick={() => onBaseChange(attrKey, -1)}
                    disabled={valBase <= minBase}
                    title="Reduzir Base"
                >
                    -
                </button>

                <div className="attr-base-display">
                    <span className="attr-base-label">BASE</span>
                    <span className="attr-base-val">{valBase}</span>
                </div>

                <button
                    className="btn-attr"
                    onClick={() => onBaseChange(attrKey, 1)}
                    disabled={valBase >= maxBase}
                    title={valBase < maxBase ? (custoProximo !== undefined ? `Custo para +${valBase + 1}: ${custoProximo} pts` : `Aumentar para +${valBase + 1}`) : "Máximo atingido"}
                >
                    +
                </button>
            </div>

            {/* ÁREA RACIAL (Checkbox ou Badge) */}
            <div style={{ minHeight: '24px', marginTop: '6px', display: 'flex', justifyContent: 'center', alignItems: 'center' }}>

                {/* CASO 1: Checkbox de Escolha (Humano, Lefou, etc) */}
                {canChooseRacial && (
                    <label style={{
                        fontSize: '0.7rem',
                        display: 'flex',
                        alignItems: 'center',
                        gap: 4,
                        cursor: (!isRacialDisabled || isRacialChosen) ? 'pointer' : 'not-allowed',
                        color: isRacialChosen ? '#64b5f6' : '#666',
                        fontWeight: isRacialChosen ? 'bold' : 'normal'
                    }}>
                        <input
                            type="checkbox"
                            checked={isRacialChosen}
                            onChange={() => onToggleRacial(attrKey)}
                            disabled={isRacialDisabled && !isRacialChosen}
                            style={{ width: 12, height: 12, accentColor: '#2196f3', cursor: 'inherit' }}
                        />
                        +{bonusEscolha} Racial
                    </label>
                )}

                {/* CASO 2: Badge Fixo (Anão, Elfo, etc) */}
                {!canChooseRacial && racialFixo !== 0 && (
                    <span className={`mod-badge ${racialFixo < 0 ? 'negativo' : ''}`} style={{
                        color: racialFixo < 0 ? '#ef5350' : '#61dafb',
                        borderColor: racialFixo < 0 ? '#ef5350' : '#3b5f70'
                    }}>
                        {racialFixo > 0 ? `+${racialFixo}` : racialFixo} Raça
                    </span>
                )}

            </div>
        </div>
    );
};