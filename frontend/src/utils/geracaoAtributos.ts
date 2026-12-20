export type MetodoAtributosId =
    | 'compra_10'
    | 'compra_5'
    | 'compra_15'
    | 'khalmyr'
    | 'heroica'
    | 'classica'
    | 'epica'
    | 'valkaria'
    | 'nimb';

export interface MetodoAtributosMeta {
    id: MetodoAtributosId;
    nome: string;
    tipo: 'compra' | 'fixo' | 'rolagem';
    pontos?: number;
    fonte: string;
    descricao: string;
}

export const METODOS_ATRIBUTOS: MetodoAtributosMeta[] = [
    {
        id: 'compra_10',
        nome: 'Compra de 10 Pontos (Padrão)',
        tipo: 'compra',
        pontos: 10,
        fonte: 'T20 JdA, p. 17',
        descricao: 'Distribua 10 pontos entre os atributos (mín. –1, máx. +4).',
    },
    {
        id: 'compra_5',
        nome: 'Compra de 5 Pontos (Duro)',
        tipo: 'compra',
        pontos: 5,
        fonte: 'Heróis de Arton, p. 281',
        descricao: 'Pontos variados para campanhas mais desafiadoras (5 pts).',
    },
    {
        id: 'compra_15',
        nome: 'Compra de 15 Pontos (Épico)',
        tipo: 'compra',
        pontos: 15,
        fonte: 'Heróis de Arton, p. 281',
        descricao: 'Pontos variados para campanhas heroicas e épicas (15 pts).',
    },
    {
        id: 'khalmyr',
        nome: 'Khalmyr (Valores Fixos)',
        tipo: 'fixo',
        fonte: 'Heróis de Arton, p. 281',
        descricao: 'Distribua os valores fixos [+3, +3, +2, +1, 0, –1] livremente.',
    },
    {
        id: 'heroica',
        nome: 'Rolagem Heroica (4d6 menor fora)',
        tipo: 'rolagem',
        fonte: 'T20 JdA, p. 17',
        descricao: 'Role 4d6 seis vezes descartando o menor dado de cada rolagem.',
    },
    {
        id: 'classica',
        nome: 'Rolagem Clássica (3d6)',
        tipo: 'rolagem',
        fonte: 'Heróis de Arton, p. 280',
        descricao: 'Role 3d6 seis vezes e converta cada total para modificador.',
    },
    {
        id: 'epica',
        nome: 'Rolagem Épica (2d6+6)',
        tipo: 'rolagem',
        fonte: 'Heróis de Arton, p. 280',
        descricao: 'Role 3d6, mantenha os 2 maiores e some +6 seis vezes.',
    },
    {
        id: 'valkaria',
        nome: 'Valkaria (8 + 7d6)',
        tipo: 'rolagem',
        fonte: 'Heróis de Arton, p. 280',
        descricao: 'Gera 7 valores (base 8 + 1d6, máx. +4); descarta-se o menor.',
    },
    {
        id: 'nimb',
        nome: 'Nimb (7d20, descarta o menor)',
        tipo: 'rolagem',
        fonte: 'Heróis de Arton, p. 281',
        descricao: 'Role 7d20, descarte o menor e converta pela tabela de Nimb (–3 a +5).',
    },
];

export function ehMetodoCompra(metodo?: string | null): boolean {
    return !metodo || metodo.startsWith('compra_');
}

export function obterPontosMetodo(metodo?: string | null): number {
    if (metodo === 'compra_5') return 5;
    if (metodo === 'compra_15') return 15;
    return 10;
}

function d(lados: number): number {
    return Math.floor(Math.random() * lados) + 1;
}

function totalParaMod(total: number): number {
    if (total <= 7) return -2;
    if (total <= 9) return -1;
    if (total <= 11) return 0;
    if (total <= 13) return 1;
    if (total <= 15) return 2;
    if (total <= 17) return 3;
    return 4;
}

function d20NimbParaMod(valor: number): number {
    if (valor <= 3) return -3;
    if (valor <= 5) return -2;
    if (valor <= 8) return -1;
    if (valor <= 11) return 0;
    if (valor <= 14) return 1;
    if (valor <= 16) return 2;
    if (valor === 17) return 3;
    if (valor <= 19) return 4;
    return 5;
}

export function gerarValoresMetodo(metodo: MetodoAtributosId): { valores: number[]; detalhe: string } {
    if (metodo === 'khalmyr') {
        return { valores: [3, 3, 2, 1, 0, -1], detalhe: 'Conjunto fixo de Khalmyr' };
    }
    if (metodo === 'heroica') {
        const rolagens: number[] = [];
        for (let i = 0; i < 6; i++) {
            const ds = [d(6), d(6), d(6), d(6)].sort((a, b) => a - b);
            rolagens.push(ds[1] + ds[2] + ds[3]);
        }
        const valores = rolagens.map(totalParaMod).sort((a, b) => b - a);
        return { valores, detalhe: `4d6 (menor fora): [${rolagens.join(', ')}]` };
    }
    if (metodo === 'classica') {
        const rolagens = Array.from({ length: 6 }, () => d(6) + d(6) + d(6));
        const valores = rolagens.map(totalParaMod).sort((a, b) => b - a);
        return { valores, detalhe: `3d6: [${rolagens.join(', ')}]` };
    }
    if (metodo === 'epica') {
        const rolagens: number[] = [];
        for (let i = 0; i < 6; i++) {
            const ds = [d(6), d(6), d(6)].sort((a, b) => a - b);
            rolagens.push(ds[1] + ds[2] + 6);
        }
        const valores = rolagens.map(totalParaMod).sort((a, b) => b - a);
        return { valores, detalhe: `2d6+6: [${rolagens.join(', ')}]` };
    }
    if (metodo === 'valkaria') {
        const ds = Array.from({ length: 7 }, () => d(6));
        const mantidos = [...ds].sort((a, b) => b - a).slice(0, 6);
        const valores = mantidos.map(v => Math.min(4, totalParaMod(8 + v)));
        return { valores, detalhe: `8 + 7d6 [${ds.join(', ')}] (menor fora)` };
    }
    if (metodo === 'nimb') {
        const ds = Array.from({ length: 7 }, () => d(20));
        const mantidos = [...ds].sort((a, b) => b - a).slice(0, 6);
        const valores = mantidos.map(d20NimbParaMod);
        return { valores, detalhe: `7d20 [${ds.join(', ')}] (menor fora)` };
    }
    return { valores: [0, 0, 0, 0, 0, 0], detalhe: '' };
}
