export const REGRA_DEUSES_LIVRES = 'deuses_sem_restricao_raca';
export const FONTE_DEUSES_MENORES = 'Guia de Deuses Menores';

interface Props {
    ativo: boolean;
    onChange: (ativo: boolean) => void;
    incluirMenores?: boolean;
    onToggleMenores?: (ativo: boolean) => void;
}

const norm = (s: string) =>
    (s || '')
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase()
        .replace(/\s+/g, '');

const PLURAIS_CONHECIDOS: Record<string, string[]> = {
    anao: ['anoes'],
    cacador: ['cacadores'],
    lutador: ['lutadores'],
    treinador: ['treinadores'],
    inventor: ['inventores'],
    meioelfo: ['meioselfos'],
    meioorc: ['meiosorcs'],
    golem: ['golens'],
    golemdesperto: ['golens', 'golem'],
    mashin: ['golens', 'golem'],
    sereia: ['sereias', 'sereiastritoes'],
    tritao: ['tritoes', 'sereiastritoes'],
    moreau: ['moreaus'],
};

function casaDevoto(permitidoRaw: string, alvo: string): boolean {
    if (!alvo) return false;
    const p = norm(permitidoRaw);
    const a = norm(alvo);
    if (!p || !a) return false;
    if (p === a || p === `${a}s` || p === `${a}es` || `${p}s` === a) return true;
    const extras = PLURAIS_CONHECIDOS[a] || [];
    if (extras.some(e => p === e || p.includes(e))) return true;
    // Raças compostas como "Moreau (Lobo)" casam com "Moreau"
    if (a.startsWith('moreau') && p.startsWith('moreau')) return true;
    if (a.startsWith('nagah') && p.startsWith('nagah')) return true;
    return false;
}

/** Mapa rápido: id da Herança Planar de Suraggel → nome oficial da divindade no Panteão (Deuses de Arton, p. 32). */
export const DEUS_POR_HERANCA_SURAGGEL: Record<string, string> = {
    al_gazara: 'Nimb',
    arboria: 'Allihanna',
    chacina: 'Megalokk',
    deathok: 'Thwor',
    drashantyr: 'Kallyadranoch',
    magika: 'Wynna',
    odisseia: 'Valkaria',
    ordine: 'Khalmyr',
    pelagia: 'Oceano',
    pyra: 'Thyatis',
    ramknal: 'Hyninn',
    serena: 'Marah',
    solaris: 'Azgher',
    sombria: 'Tenebra',
    sora: 'Lin-Wu',
    terapolis: 'Tanna-Toh',
    venomia: 'Sszzaas',
    vitalia: 'Lena',
    werra: 'Arsenal',
};

/** Retorna o nome do deus desbloqueado pela Herança Planar de Suraggel ativa na ficha (ou null). */
export function obterDeusHerancaSuraggel(ficha?: {
    cabecalho?: { raca?: string };
    suplementos_ativos?: string[];
    suraggel_config?: { heranca?: string } | null;
} | null): string | null {
    if (!ficha) return null;
    const raca = (ficha.cabecalho?.raca || '').trim();
    if (raca !== 'Suraggel (Aggelus)' && raca !== 'Suraggel (Sulfure)') return null;
    const sups = ficha.suplementos_ativos || [];
    if (sups.length > 0 && !sups.includes('Deuses de Arton')) return null;
    const hid = (ficha.suraggel_config?.heranca || '').trim().toLowerCase();
    if (!hid || hid === 'classica') return null;
    return DEUS_POR_HERANCA_SURAGGEL[hid] || null;
}

/** Raças livres para escolher qualquer divindade (Deuses de Arton 1.1, p. 32). */
const RACAS_DEVOCAO_LIVRE = new Set(['humano', 'meioelfo', 'meioorc', 'minauro', 'finntroll']);

export function racaTemDevocaoLivre(raca: string): boolean {
    const r = norm(raca);
    if (!r) return false;
    return RACAS_DEVOCAO_LIVRE.has(r) || r.startsWith('moreau');
}

/** Retorna o nome do deus maior escolhido na Linhagem Abençoada do Feiticeiro (ou null). */
export function obterDeusLinhagemAbencoada(ficha?: {
    habilidades?: Array<{ nome?: string; escolhas_aplicadas?: Record<string, any> }>;
} | null): string | null {
    if (!ficha?.habilidades) return null;
    const hab = ficha.habilidades.find(h => norm(h?.nome || '') === 'linhagemabencoada');
    const deus = (hab?.escolhas_aplicadas?.deus_linhagem || '').toString().trim();
    return deus || null;
}

/** Verifica se a divindade (Maior ou Menor) aceita a raça/classe conforme T20 + Guia de Deuses Menores + Deuses de Arton. */
export function deusPermitidoParaPersonagem(
    nomeDeus: string,
    dados: any,
    raca: string,
    classe: string,
    deusesLivres: boolean,
    deusHerancaPlanar?: string | null,
    deusLinhagemAbencoada?: string | null,
): boolean {
    if (!dados) return false;
    if (deusHerancaPlanar && norm(nomeDeus) === norm(deusHerancaPlanar)) return true;
    if (deusLinhagemAbencoada && norm(nomeDeus) === norm(deusLinhagemAbencoada)) return true;
    if (deusesLivres || racaTemDevocaoLivre(raca) || classe === 'Clérigo' || classe === 'Frade') return true;
    const permitidos: string[] = dados.devotos || [];
    for (const p of permitidos) {
        const pl = (p || '').trim().toLowerCase();
        if (pl === 'todos' || pl.startsWith('quaisquer')) return true;
        if (casaDevoto(p, raca) || casaDevoto(p, classe)) return true;
    }
    if (nomeDeus === 'Thwor' && ['Goblin', 'Hobgoblin', 'Bugbear', 'Orc', 'Ogro'].includes(raca)) return true;
    return false;
}

/** Controles do modal de Devoção: regra de mesa (sem restrição) + ativação de Deuses Menores. */
export function ToggleRestricaoDeuses({ ativo, onChange, incluirMenores, onToggleMenores }: Props) {
    const itemStyle = (marcado: boolean): React.CSSProperties => ({
        display: 'flex', alignItems: 'center', justifyContent: 'flex-start', gap: 10,
        padding: '8px 12px', borderRadius: 8, cursor: 'pointer',
        flex: '1 1 260px', boxSizing: 'border-box',
        background: marcado ? 'rgba(255,215,0,0.12)' : 'rgba(255,255,255,0.04)',
        border: marcado ? '1px solid #ffd700' : '1px solid #32385a',
        color: marcado ? '#ffd700' : '#cbd5e1',
        fontFamily: "'Inter Variable', system-ui, sans-serif",
        fontSize: '0.84rem', textTransform: 'none',
    });
    const cbStyle: React.CSSProperties = {
        width: 16, height: 16, minWidth: 16, margin: 0,
        flex: '0 0 auto', accentColor: '#ffd700', cursor: 'pointer',
    };
    return (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, margin: '8px 0', width: '100%' }}>
            <label
                title="No livro, cada divindade só aceita certas raças/classes. Marque para liberar todas (regra de mesa)."
                style={itemStyle(ativo)}
            >
                <input type="checkbox" checked={ativo} onChange={e => onChange(e.target.checked)} style={cbStyle} />
                <span style={{ flex: 1, textAlign: 'left' }}>Remover restrição por raça/classe</span>
            </label>
            {onToggleMenores && (
                <label
                    title="Ativa o suplemento Guia de Deuses Menores (60 divindades). Conjuradores divinos ficam limitados ao círculo = Status Divino (1–5) e classes divinas ganham +(1+Status) PM no lugar do 2º poder."
                    style={itemStyle(Boolean(incluirMenores))}
                >
                    <input
                        type="checkbox"
                        checked={Boolean(incluirMenores)}
                        onChange={e => onToggleMenores(e.target.checked)}
                        style={cbStyle}
                    />
                    <span style={{ flex: 1, textAlign: 'left' }}>Incluir Deuses Menores (Guia de Deuses Menores)</span>
                </label>
            )}
        </div>
    );
}
