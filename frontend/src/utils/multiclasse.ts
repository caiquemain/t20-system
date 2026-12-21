import type { ClasseInfo } from '../types';
import { deusPermitidoParaPersonagem } from '../components/ToggleRestricaoDeuses';

export function formatarClasses(classes?: ClasseInfo[] | null): string {
    if (!classes || classes.length === 0) return 'Nível 1';
    return classes
        .map(c => `${c.nome || 'Classe'} ${c.nivel || 1}`)
        .join(' / ');
}

export function calcularNivelTotal(classes?: ClasseInfo[] | null): number {
    if (!classes || classes.length === 0) return 1;
    return classes.reduce((acc, c) => acc + Math.max(1, Number(c.nivel || 1)), 0);
}

/** T20 JdA p. 33: cada classe concede poderes de classe a partir do 2º nível naquela classe. */
export function calcularSlotsPoderesClasse(classes?: ClasseInfo[] | null): number {
    if (!classes || classes.length === 0) return 0;
    return classes.reduce((acc, c) => acc + Math.max(0, Number(c.nivel || 1) - 1), 0);
}

export function obterClassesElegiveisPoder(classes?: ClasseInfo[] | null): ClasseInfo[] {
    if (!classes || classes.length === 0) return [];
    return classes.filter(c => Number(c.nivel || 1) >= 2);
}

export function mapaNiveisPorClasse(classes?: ClasseInfo[] | null): Record<string, number> {
    const mapa: Record<string, number> = {};
    for (const c of classes || []) {
        if (!c?.nome) continue;
        mapa[c.nome] = (mapa[c.nome] || 0) + Math.max(1, Number(c.nivel || 1));
    }
    return mapa;
}

/** Espelha validar_multiclasse_variante (Heróis de Arton v1.1, p. 22). */
export function classeBloqueadaPorVariante(
    nomeCandidata: string,
    classesAtuais: ClasseInfo[] | undefined,
    dadosClasses: Record<string, any> | undefined,
): string | null {
    if (!nomeCandidata || !classesAtuais || classesAtuais.length === 0) return null;
    const baseDa = (nome: string): string => {
        const meta = dadosClasses?.[nome];
        return (meta?.classe_base || nome || '').trim();
    };
    const baseCand = baseDa(nomeCandidata);
    for (const c of classesAtuais) {
        if (!c?.nome) continue;
        if (c.nome === nomeCandidata) {
            return `Personagem já possui níveis em ${c.nome}.`;
        }
        if (baseDa(c.nome) === baseCand) {
            return `Não é permitido multiclasse entre ${c.nome} e ${nomeCandidata} (ambas pertencem à classe ${baseCand} — Heróis de Arton, p. 22).`;
        }
    }
    return null;
}

/** T20 JdA p. 97: entre múltiplas classes, prevalece a restrição de devoção mais severa (intersecção). */
export function calcularDeusesPermitidosMulticlasse(
    listaDeuses: string[],
    dadosDeuses: Record<string, any>,
    raca: string,
    classes: ClasseInfo[],
    deusesLivres: boolean,
    deusHerancaPlanar?: string | null,
    deusLinhagemAbencoada?: string | null,
): string[] {
    if (!classes || classes.length === 0) {
        return listaDeuses.filter(d =>
            deusPermitidoParaPersonagem(d, dadosDeuses[d], raca, '', deusesLivres, deusHerancaPlanar, deusLinhagemAbencoada),
        );
    }
    return listaDeuses.filter(d =>
        classes.every(c =>
            deusPermitidoParaPersonagem(d, dadosDeuses[d], raca, c.nome || '', deusesLivres, deusHerancaPlanar, deusLinhagemAbencoada),
        ),
    );
}
