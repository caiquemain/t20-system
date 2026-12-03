import type { Item } from '../types';

export interface EncantoInfo {
    nome: string;
    categoria: string;
    conta_como: number;
    prerequisito?: string | null;
    incompativel?: string | null;
    apenas_escudo?: boolean;
    efeito: string;
    descricao: string;
    fonte: string;
}

export type CategoriaEncanto = 'armas' | 'armaduras_escudos' | 'esotericos' | 'acessorios';

export const PRECO_ENCANTOS_FALLBACK: Record<number, number> = {
    0: 0,
    1: 18000,
    2: 36000,
    3: 72000,
    4: 144000,
};

/** Identifica qual catálogo de encantos se aplica ao item. */
export function detectarCategoriaEncanto(
    nomeItem: string,
    dadosEquipamentos: any,
): { categoria: CategoriaEncanto; ehEscudo: boolean } {
    const armas = dadosEquipamentos?.armas || {};
    const armaduras = dadosEquipamentos?.armaduras || {};
    const gerais = dadosEquipamentos?.gerais || {};
    if (armas[nomeItem]) return { categoria: 'armas', ehEscudo: false };
    if (armaduras[nomeItem]) {
        return {
            categoria: 'armaduras_escudos',
            ehEscudo: armaduras[nomeItem]?.tipo_armadura === 'Escudo',
        };
    }
    if (gerais[nomeItem]?.subcategoria === 'Esotérico') {
        return { categoria: 'esotericos', ehEscudo: false };
    }
    return { categoria: 'acessorios', ehEscudo: false };
}

/**
 * Conta pontos de encanto respeitando a regra oficial T20 JdA (p. 334–336):
 * encantos duplos (conta_como === 2, ex.: Magnífica, Energética, Lancinante, Guardião)
 * substituem o custo do pré-requisito (Formidável + Magnífica = 2 pontos no total).
 */
export function contarPontosEncantos(
    encantos: string[],
    catalogoCat: Record<string, EncantoInfo>,
): number {
    const set = new Set(encantos);
    // Pré-requisitos que foram promovidos por um encanto de 2 pontos presente na lista
    const prereqsAbsorvidos = new Set<string>();
    for (const nome of encantos) {
        const info = catalogoCat[nome];
        if (info && info.conta_como >= 2 && info.prerequisito && set.has(info.prerequisito)) {
            prereqsAbsorvidos.add(info.prerequisito);
        }
    }
    let total = 0;
    for (const nome of encantos) {
        if (prereqsAbsorvidos.has(nome)) continue;
        const info = catalogoCat[nome];
        total += info ? Math.max(1, Number(info.conta_como || 1)) : 1;
    }
    return total;
}

export function limiteEncantosDaFicha(habilidades: any[] | undefined): number {
    const temObraPrima = (habilidades || []).some(
        (h: any) => (h?.nome || '') === 'Obra-Prima' || Boolean((h?.efeitos || {}).obra_prima),
    );
    return temObraPrima ? 4 : 3;
}

export function motivoBloqueioEncanto(
    nome: string,
    encantosAtuais: string[],
    catalogoCat: Record<string, EncantoInfo>,
    limitePontos: number,
): string | null {
    if (encantosAtuais.includes(nome)) return null;
    const info = catalogoCat[nome];
    if (!info) return null;

    if (info.incompativel && encantosAtuais.includes(info.incompativel)) {
        return `Incompatível com ${info.incompativel}`;
    }
    if (info.prerequisito) {
        if (info.prerequisito === 'Outro encanto') {
            if (encantosAtuais.length === 0) return 'Requer outro encanto';
        } else if (!encantosAtuais.includes(info.prerequisito)) {
            return `Requer ${info.prerequisito}`;
        }
    }
    const pontosDepois = contarPontosEncantos([...encantosAtuais, nome], catalogoCat);
    if (pontosDepois > limitePontos) {
        return `Excede o limite de ${limitePontos} encantos`;
    }
    return null;
}

export function alternarEncanto(
    nome: string,
    encantosAtuais: string[],
    catalogoCat: Record<string, EncantoInfo>,
    limitePontos: number,
): string[] {
    if (encantosAtuais.includes(nome)) {
        // Remove o encanto e quaisquer dependentes cujo pré-requisito seja ele
        let next = encantosAtuais.filter((e) => {
            if (e === nome) return false;
            const info = catalogoCat[e];
            return info?.prerequisito !== nome;
        });
        // Se restou apenas 1 encanto que exige "Outro encanto", remove-o também
        if (next.length === 1 && catalogoCat[next[0]]?.prerequisito === 'Outro encanto') {
            next = [];
        }
        return next;
    }
    if (motivoBloqueioEncanto(nome, encantosAtuais, catalogoCat, limitePontos)) {
        return encantosAtuais;
    }
    return [...encantosAtuais, nome];
}

export function calcularPrecoEncantos(
    encantos: string[],
    catalogoCat: Record<string, EncantoInfo>,
    precoEncantosTab?: Record<string, any>,
): number {
    const pts = contarPontosEncantos(encantos, catalogoCat);
    if (pts <= 0) return 0;
    const entry = precoEncantosTab?.[pts] || precoEncantosTab?.[String(pts)];
    if (entry && typeof entry.aumento_preco === 'number') return entry.aumento_preco;
    return PRECO_ENCANTOS_FALLBACK[pts] ?? pts * 18000;
}

export function listarEncantosCompativeis(
    item: Item | undefined | null,
    dadosEquipamentos: any,
): { categoria: CategoriaEncanto; catalogoCat: Record<string, EncantoInfo>; lista: EncantoInfo[] } {
    if (!item) return { categoria: 'armas', catalogoCat: {}, lista: [] };
    const { categoria, ehEscudo } = detectarCategoriaEncanto(item.nome, dadosEquipamentos);
    const catalogoCat: Record<string, EncantoInfo> = dadosEquipamentos?.encantos?.[categoria] || {};
    const lista = Object.values(catalogoCat)
        .filter((info) => !(info.apenas_escudo && !ehEscudo))
        .sort((a, b) => a.nome.localeCompare(b.nome));
    return { categoria, catalogoCat, lista };
}
