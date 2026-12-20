import type { GolemConfig } from '../types';

export const REGRA_RACAS_ABERTAS = 'racas_abertas';

export const ORDEM_ATRIBUTOS = [
    'forca',
    'destreza',
    'constituicao',
    'inteligencia',
    'sabedoria',
    'carisma',
] as const;

export type AtributoKey = (typeof ORDEM_ATRIBUTOS)[number];

export const LABELS_ATRIBUTOS: Record<string, string> = {
    forca: 'Força',
    destreza: 'Destreza',
    constituicao: 'Constituição',
    inteligencia: 'Inteligência',
    sabedoria: 'Sabedoria',
    carisma: 'Carisma',
};

const MAPA_CHAVE_ATTR: Record<string, AtributoKey> = {
    for: 'forca',
    des: 'destreza',
    con: 'constituicao',
    int: 'inteligencia',
    sab: 'sabedoria',
    car: 'carisma',
};

const GOLEM_BASE_ATTRS: Record<string, number> = { for: 1, car: -1 };

const GOLEM_CHASSIS_ATTRS: Record<string, Record<string, number>> = {
    barro: { con: 2 },
    bronze: {},
    carne: { con: 2, for: 1, car: -1 },
    espelhos: { car: 2, sab: 1, con: -1 },
    ferro: { for: 1, con: 1 },
    gelo_eterno: { con: 2 },
    pedra: { con: 2 },
    sucata: { for: 1, con: 1 },
    mashin: {},
};

const GOLEM_CHASSIS_ESCOLHAS: Record<string, number> = {
    bronze: 2,
    mashin: 2,
};

const GOLEM_TAMANHOS_ATTRS: Record<string, Record<string, number>> = {
    pequeno: { des: 1 },
    medio: {},
    grande: { des: -1 },
};

export function normalizarChaveAttr(raw?: string | null): AtributoKey | null {
    if (!raw) return null;
    const limpo = String(raw).toLowerCase();
    const curto = limpo.slice(0, 3);
    if (curto in MAPA_CHAVE_ATTR) return MAPA_CHAVE_ATTR[curto];
    if ((ORDEM_ATRIBUTOS as readonly string[]).includes(limpo)) return limpo as AtributoKey;
    return null;
}

export function formatarModificador(val: number): string {
    return val > 0 ? `+${val}` : val < 0 ? `–${Math.abs(val)}` : '0';
}

export function calcularSlotsRaca(
    racaNome: string | undefined,
    dadosRacas: Record<string, any> | undefined,
    golemConfig?: GolemConfig | null,
): { slots: number[]; padraoFixo: Record<string, number> } {
    if (!racaNome) return { slots: [], padraoFixo: {} };
    const infoRaca = dadosRacas?.[racaNome];
    if (!infoRaca && racaNome !== 'Golem Desperto') return { slots: [], padraoFixo: {} };

    const liquido: Record<string, number> = {};
    const somar = (mapa?: Record<string, number>) => {
        if (!mapa) return;
        for (const [k, v] of Object.entries(mapa)) {
            const full = normalizarChaveAttr(k);
            const num = Number(v || 0);
            if (full && num !== 0) {
                liquido[full] = (liquido[full] || 0) + num;
            }
        }
    };

    let qtdEscolhas = 0;
    if (racaNome === 'Golem Desperto') {
        const chassi = golemConfig?.chassi && golemConfig.chassi in GOLEM_CHASSIS_ATTRS
            ? golemConfig.chassi
            : 'ferro';
        const tamanhoRaw = chassi === 'mashin' ? 'medio' : (golemConfig?.tamanho || 'medio');
        const tamanho = tamanhoRaw in GOLEM_TAMANHOS_ATTRS ? tamanhoRaw : 'medio';
        somar(GOLEM_BASE_ATTRS);
        somar(GOLEM_CHASSIS_ATTRS[chassi]);
        somar(GOLEM_TAMANHOS_ATTRS[tamanho]);
        qtdEscolhas = GOLEM_CHASSIS_ESCOLHAS[chassi] || 0;
    } else {
        somar(infoRaca?.attrs);
        qtdEscolhas = Number(infoRaca?.escolhas || 0);
    }

    const padraoFixo: Record<string, number> = {};
    for (const [k, v] of Object.entries(liquido)) {
        if (v !== 0) padraoFixo[k] = v;
    }

    const bonusEscolha = Number(infoRaca?.bonus_por_escolha ?? 1);
    const extras = qtdEscolhas > 0 ? Array(qtdEscolhas).fill(bonusEscolha) : [];
    const slots = [...Object.values(padraoFixo), ...extras].sort((a, b) => b - a);
    return { slots, padraoFixo };
}

export function gerarPadraoRacaAberta(
    racaNome: string | undefined,
    dadosRacas: Record<string, any> | undefined,
    golemConfig?: GolemConfig | null,
    escolhasExistentes: string[] = [],
): Record<string, number> {
    const { slots, padraoFixo } = calcularSlotsRaca(racaNome, dadosRacas, golemConfig);
    if (slots.length === 0) return {};

    const resultado: Record<string, number> = { ...padraoFixo };
    const restantes = new Map<number, number>();
    for (const s of slots) {
        restantes.set(s, (restantes.get(s) || 0) + 1);
    }
    for (const v of Object.values(resultado)) {
        restantes.set(v, Math.max(0, (restantes.get(v) || 0) - 1));
    }

    const infoRaca = racaNome ? dadosRacas?.[racaNome] : undefined;
    const bonusEscolha = Number(infoRaca?.bonus_por_escolha ?? 1);
    for (const raw of escolhasExistentes) {
        if ((restantes.get(bonusEscolha) || 0) <= 0) break;
        const full = normalizarChaveAttr(raw);
        if (!full || full in resultado) continue;
        resultado[full] = bonusEscolha;
        restantes.set(bonusEscolha, (restantes.get(bonusEscolha) || 0) - 1);
    }

    return resultado;
}

export function mapaParaAtribuicoes(
    slots: number[],
    mapa?: Record<string, number>,
): string[] {
    const atribuicoes = slots.map(() => '');
    if (!mapa) return atribuicoes;

    const usados = new Set<string>();
    const entradasOrdenadas = Object.entries(mapa)
        .map(([k, v]) => [normalizarChaveAttr(k), Number(v)] as const)
        .filter((e): e is readonly [AtributoKey, number] => Boolean(e[0]) && e[1] !== 0);

    for (const [attr, val] of entradasOrdenadas) {
        if (usados.has(attr)) continue;
        const idx = slots.findIndex((s, i) => s === val && atribuicoes[i] === '');
        if (idx !== -1) {
            atribuicoes[idx] = attr;
            usados.add(attr);
        }
    }

    return atribuicoes;
}

export function atribuicoesParaMapa(
    slots: number[],
    atribuicoes: string[],
): Record<string, number> {
    const mapa: Record<string, number> = {};
    for (let i = 0; i < slots.length; i++) {
        const attr = atribuicoes[i];
        if (attr && !(attr in mapa)) {
            mapa[attr] = slots[i];
        }
    }
    return mapa;
}
