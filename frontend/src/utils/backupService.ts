import type { Personagem } from '../types';
import {
    IS_LOCAL_STORAGE,
    exportarBackupMongoApi,
    fetchHistoricoPersonagem,
    restaurarBackupMongoApi,
    validarBackupApi,
} from '../services/api';

export const BACKUP_FORMAT = 't20-system-backup';
export const BACKUP_SCHEMA_VERSION = 1;
export const BACKUP_APP_VERSION = 'v2.11.0';

const LS_PERSONAGENS_KEY = 't20_personagens_v1';
const LS_AMEACAS_KEY = 't20_ameacas_custom_v1';
const LS_HIST_PREFIX = 't20_historico_v1_';

export const LS_ULTIMO_BACKUP_KEY = 't20_ultimo_backup_em';
export const LS_ULTIMA_ALTERACAO_KEY = 't20_ultima_alteracao_em';
export const LS_LEMBRETE_ADIADO_KEY = 't20_lembrete_adiado_ate';
export const LS_BACKUP_UNDO_KEY = 't20_backup_undo_v1';

const DIAS_LEMBRETE = 7;
const MS_POR_DIA = 24 * 60 * 60 * 1000;

export type EstrategiaRestauracao = 'mesclar_copia' | 'atualizar' | 'substituir';

export interface T20BackupDados {
    personagens: Personagem[];
    historicos: Record<string, any[]>;
    ameacas_custom: any[];
}

export interface T20BackupV1 {
    formato: typeof BACKUP_FORMAT;
    schema_version: number;
    tipo: 'completo' | 'ficha_individual';
    app_version: string;
    exportado_em: string;
    dados: T20BackupDados;
}

export interface BackupValidacaoResultado {
    valido: boolean;
    formato: string;
    schema_version: number;
    tipo: string;
    exportado_em: string | null;
    resumo: {
        personagens: number;
        historicos: number;
        ameacas_custom: number;
    };
    avisos: string[];
    erros: string[];
    dados: T20BackupDados;
}

export interface OpcoesRestauracao {
    estrategia: EstrategiaRestauracao;
    incluir_personagens: boolean;
    incluir_historicos: boolean;
    incluir_ameacas: boolean;
}

export interface SnapshotUndo {
    salvo_em: string;
    dados: T20BackupDados;
    resumo: {
        personagens: number;
        historicos: number;
        ameacas_custom: number;
    };
}

export interface LembreteBackupInfo {
    precisaBackup: boolean;
    diasSemBackup: number | null;
    ultimoBackupEm: string | null;
}

export interface ResumoLocalBackup {
    personagens: number;
    historicos: number;
    ameacas_custom: number;
    ultimoBackupEm: string | null;
}

function gerarIdLocal(): string {
    if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
        return crypto.randomUUID();
    }
    return `local-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

function formatarDataArquivo(data = new Date()): string {
    const pad = (n: number) => String(n).padStart(2, '0');
    return `${data.getFullYear()}-${pad(data.getMonth() + 1)}-${pad(data.getDate())}_${pad(data.getHours())}-${pad(data.getMinutes())}`;
}

function slugNome(nome: string): string {
    return (
        (nome || 'personagem')
            .normalize('NFD')
            .replace(/[\u0300-\u036f]/g, '')
            .replace(/[^a-zA-Z0-9_-]+/g, '-')
            .replace(/^-+|-+$/g, '')
            .toLowerCase() || 'personagem'
    );
}

function dispararDownloadJson(nomeArquivo: string, conteudo: unknown): void {
    const blob = new Blob([JSON.stringify(conteudo, null, 2)], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = nomeArquivo;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function lerJsonLocal<T>(chave: string, fallback: T): T {
    try {
        const raw = localStorage.getItem(chave);
        return raw ? (JSON.parse(raw) as T) : fallback;
    } catch {
        return fallback;
    }
}

function coletarDadosLocalStorage(): T20BackupDados {
    const personagens = lerJsonLocal<Personagem[]>(LS_PERSONAGENS_KEY, []);
    const ameacas_custom = lerJsonLocal<any[]>(LS_AMEACAS_KEY, []);
    const historicos: Record<string, any[]> = {};

    for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        if (!k || !k.startsWith(LS_HIST_PREFIX)) continue;
        const pid = k.slice(LS_HIST_PREFIX.length);
        const lista = lerJsonLocal<any[]>(k, []);
        if (Array.isArray(lista) && lista.length > 0) {
            historicos[pid] = lista;
        }
    }

    return {
        personagens: Array.isArray(personagens) ? personagens : [],
        historicos,
        ameacas_custom: Array.isArray(ameacas_custom) ? ameacas_custom : [],
    };
}

function contarEventosHistorico(historicos: Record<string, any[]>): number {
    return Object.values(historicos || {}).reduce(
        (acc, arr) => acc + (Array.isArray(arr) ? arr.length : 0),
        0
    );
}

export function obterResumoLocalBackup(): ResumoLocalBackup {
    const dados = IS_LOCAL_STORAGE
        ? coletarDadosLocalStorage()
        : { personagens: [], historicos: {}, ameacas_custom: [] };
    return {
        personagens: dados.personagens.length,
        historicos: contarEventosHistorico(dados.historicos),
        ameacas_custom: dados.ameacas_custom.length,
        ultimoBackupEm: localStorage.getItem(LS_ULTIMO_BACKUP_KEY),
    };
}

export function marcarBackupRealizado(): void {
    localStorage.setItem(LS_ULTIMO_BACKUP_KEY, new Date().toISOString());
    localStorage.removeItem(LS_LEMBRETE_ADIADO_KEY);
}

export function adiarLembreteBackup(dias = DIAS_LEMBRETE): void {
    const ate = new Date(Date.now() + dias * MS_POR_DIA).toISOString();
    localStorage.setItem(LS_LEMBRETE_ADIADO_KEY, ate);
}

export function verificarLembreteBackup(qtdItens: number): LembreteBackupInfo {
    const ultimoBackupEm = localStorage.getItem(LS_ULTIMO_BACKUP_KEY);
    if (qtdItens <= 0) {
        return { precisaBackup: false, diasSemBackup: null, ultimoBackupEm };
    }

    const adiadoAte = localStorage.getItem(LS_LEMBRETE_ADIADO_KEY);
    if (adiadoAte) {
        const tsAdiado = Date.parse(adiadoAte);
        if (!Number.isNaN(tsAdiado) && tsAdiado > Date.now()) {
            return { precisaBackup: false, diasSemBackup: null, ultimoBackupEm };
        }
    }

    if (!ultimoBackupEm) {
        return { precisaBackup: true, diasSemBackup: null, ultimoBackupEm: null };
    }

    const tsUltimo = Date.parse(ultimoBackupEm);
    if (Number.isNaN(tsUltimo)) {
        return { precisaBackup: true, diasSemBackup: null, ultimoBackupEm: null };
    }

    const diasSemBackup = Math.floor((Date.now() - tsUltimo) / MS_POR_DIA);
    const ultimaAlteracaoRaw = localStorage.getItem(LS_ULTIMA_ALTERACAO_KEY);
    const tsAlteracao = ultimaAlteracaoRaw ? Date.parse(ultimaAlteracaoRaw) : NaN;
    const houveAlteracaoAposBackup = !Number.isNaN(tsAlteracao) && tsAlteracao > tsUltimo;

    return {
        precisaBackup: diasSemBackup >= DIAS_LEMBRETE && (houveAlteracaoAposBackup || diasSemBackup >= DIAS_LEMBRETE),
        diasSemBackup,
        ultimoBackupEm,
    };
}

export async function coletarBackupCompleto(): Promise<T20BackupV1> {
    if (!IS_LOCAL_STORAGE) {
        const res = await exportarBackupMongoApi();
        return res.data as T20BackupV1;
    }

    return {
        formato: BACKUP_FORMAT,
        schema_version: BACKUP_SCHEMA_VERSION,
        tipo: 'completo',
        app_version: BACKUP_APP_VERSION,
        exportado_em: new Date().toISOString(),
        dados: coletarDadosLocalStorage(),
    };
}

export async function exportarBackupLocal(): Promise<{ nomeArquivo: string; pacote: T20BackupV1 }> {
    const pacote = await coletarBackupCompleto();
    const nomeArquivo = `t20-backup-${formatarDataArquivo()}.json`;
    dispararDownloadJson(nomeArquivo, pacote);
    marcarBackupRealizado();
    return { nomeArquivo, pacote };
}

export async function exportarFichaIndividualJson(ficha: Personagem, id?: string): Promise<string> {
    let historico: any[] = [];
    const pid = id || ficha._id || '';
    if (pid) {
        try {
            const res = await fetchHistoricoPersonagem(pid);
            if (Array.isArray(res.data)) historico = res.data;
        } catch {
            historico = [];
        }
    }

    const pacote: T20BackupV1 = {
        formato: BACKUP_FORMAT,
        schema_version: BACKUP_SCHEMA_VERSION,
        tipo: 'ficha_individual',
        app_version: BACKUP_APP_VERSION,
        exportado_em: new Date().toISOString(),
        dados: {
            personagens: [pid ? { ...ficha, _id: pid } : ficha],
            historicos: pid && historico.length > 0 ? { [pid]: historico } : {},
            ameacas_custom: [],
        },
    };

    const nomeArquivo = `ficha-${slugNome(ficha.cabecalho?.nome || 'personagem')}.t20.json`;
    dispararDownloadJson(nomeArquivo, pacote);
    return nomeArquivo;
}

function validacaoFallbackLocal(rawJson: unknown): BackupValidacaoResultado {
    const avisos: string[] = ['Validação local (API indisponível no momento — as fichas serão recalculadas ao abrir).'];
    const erros: string[] = [];
    let personagens: Personagem[] = [];
    let historicos: Record<string, any[]> = {};
    let ameacas_custom: any[] = [];
    let tipo = 'completo';
    let exportado_em: string | null = null;

    if (Array.isArray(rawJson)) {
        personagens = rawJson.filter((x): x is Personagem => Boolean(x && typeof x === 'object'));
    } else if (rawJson && typeof rawJson === 'object') {
        const obj = rawJson as Record<string, any>;
        if (obj.dados && typeof obj.dados === 'object') {
            tipo = String(obj.tipo || 'completo');
            exportado_em = obj.exportado_em || null;
            personagens = Array.isArray(obj.dados.personagens) ? obj.dados.personagens : [];
            historicos = obj.dados.historicos && typeof obj.dados.historicos === 'object' ? obj.dados.historicos : {};
            ameacas_custom = Array.isArray(obj.dados.ameacas_custom) ? obj.dados.ameacas_custom : [];
        } else if (obj.ficha && typeof obj.ficha === 'object') {
            tipo = 'ficha_individual';
            personagens = [obj.ficha as Personagem];
            const pid = String(obj.ficha._id || 'import-0');
            if (Array.isArray(obj.historico) && obj.historico.length > 0) {
                historicos = { [pid]: obj.historico };
            }
        } else if (obj.cabecalho && typeof obj.cabecalho === 'object') {
            tipo = 'ficha_individual';
            personagens = [obj as unknown as Personagem];
        } else {
            erros.push('Estrutura JSON não reconhecida como backup do T20 System.');
        }
    } else {
        erros.push('Arquivo JSON inválido.');
    }

    const totalHist = contarEventosHistorico(historicos);
    return {
        valido: erros.length === 0 && (personagens.length > 0 || ameacas_custom.length > 0 || totalHist > 0),
        formato: BACKUP_FORMAT,
        schema_version: BACKUP_SCHEMA_VERSION,
        tipo,
        exportado_em,
        resumo: {
            personagens: personagens.length,
            historicos: totalHist,
            ameacas_custom: ameacas_custom.length,
        },
        avisos,
        erros,
        dados: { personagens, historicos, ameacas_custom },
    };
}

export async function validarPacoteBackup(rawJson: unknown): Promise<BackupValidacaoResultado> {
    try {
        const res = await validarBackupApi(rawJson);
        return res.data as BackupValidacaoResultado;
    } catch (err: any) {
        if (err?.response?.status === 400) {
            const detail = err.response?.data?.detail || 'Arquivo de backup inválido.';
            return {
                valido: false,
                formato: BACKUP_FORMAT,
                schema_version: BACKUP_SCHEMA_VERSION,
                tipo: 'completo',
                exportado_em: null,
                resumo: { personagens: 0, historicos: 0, ameacas_custom: 0 },
                avisos: [],
                erros: [String(detail)],
                dados: { personagens: [], historicos: {}, ameacas_custom: [] },
            };
        }
        return validacaoFallbackLocal(rawJson);
    }
}

export function obterSnapshotDesfazer(): SnapshotUndo | null {
    const snap = lerJsonLocal<SnapshotUndo | null>(LS_BACKUP_UNDO_KEY, null);
    if (!snap || !snap.dados || !snap.salvo_em) return null;
    return snap;
}

export function limparSnapshotDesfazer(): void {
    localStorage.removeItem(LS_BACKUP_UNDO_KEY);
}

function salvarSnapshotDesfazerLocal(dados: T20BackupDados): void {
    const snap: SnapshotUndo = {
        salvo_em: new Date().toISOString(),
        dados,
        resumo: {
            personagens: dados.personagens.length,
            historicos: contarEventosHistorico(dados.historicos),
            ameacas_custom: dados.ameacas_custom.length,
        },
    };
    try {
        localStorage.setItem(LS_BACKUP_UNDO_KEY, JSON.stringify(snap));
    } catch {
        // Caso o localStorage esteja próximo do limite, não interrompe a restauração
    }
}

function aplicarNoLocalStorage(
    dados: T20BackupDados,
    opcoes: OpcoesRestauracao,
    gravarUndo: boolean
): { personagens: number; historicos: number; ameacas_custom: number } {
    if (gravarUndo && opcoes.estrategia === 'substituir') {
        salvarSnapshotDesfazerLocal(coletarDadosLocalStorage());
    }

    let restP = 0;
    let restH = 0;
    let restA = 0;
    const mapaIds: Record<string, string> = {};

    if (opcoes.estrategia === 'substituir') {
        if (opcoes.incluir_personagens) {
            localStorage.setItem(LS_PERSONAGENS_KEY, JSON.stringify([]));
        }
        if (opcoes.incluir_historicos) {
            const chavesRemover: string[] = [];
            for (let i = 0; i < localStorage.length; i++) {
                const k = localStorage.key(i);
                if (k && k.startsWith(LS_HIST_PREFIX)) chavesRemover.push(k);
            }
            chavesRemover.forEach(k => localStorage.removeItem(k));
        }
        if (opcoes.incluir_ameacas) {
            localStorage.setItem(LS_AMEACAS_KEY, JSON.stringify([]));
        }
    }

    if (opcoes.incluir_personagens) {
        const atuais = lerJsonLocal<Personagem[]>(LS_PERSONAGENS_KEY, []);
        const proximos = [...atuais];

        for (const p of dados.personagens || []) {
            const oldId = String(p._id || '');
            if (opcoes.estrategia === 'mesclar_copia') {
                const novoId = gerarIdLocal();
                proximos.push({ ...p, _id: novoId });
                if (oldId) mapaIds[oldId] = novoId;
            } else if (opcoes.estrategia === 'atualizar') {
                const targetId = oldId || gerarIdLocal();
                const idx = proximos.findIndex(item => item._id === targetId);
                if (idx >= 0) {
                    proximos[idx] = { ...p, _id: targetId };
                } else {
                    proximos.push({ ...p, _id: targetId });
                }
                if (oldId) mapaIds[oldId] = targetId;
            } else {
                const targetId = oldId || gerarIdLocal();
                proximos.push({ ...p, _id: targetId });
                if (oldId) mapaIds[oldId] = targetId;
            }
            restP += 1;
        }
        localStorage.setItem(LS_PERSONAGENS_KEY, JSON.stringify(proximos));
    }

    if (opcoes.incluir_historicos) {
        for (const [oldPid, eventos] of Object.entries(dados.historicos || {})) {
            if (!Array.isArray(eventos) || eventos.length === 0) continue;
            const targetPid = mapaIds[oldPid] || oldPid;
            const chave = `${LS_HIST_PREFIX}${targetPid}`;
            const normalizados = eventos.map(ev => ({ ...ev, personagem_id: targetPid }));
            localStorage.setItem(chave, JSON.stringify(normalizados));
            restH += normalizados.length;
        }
    }

    if (opcoes.incluir_ameacas) {
        const atuais = lerJsonLocal<any[]>(LS_AMEACAS_KEY, []);
        const proximos = [...atuais];

        for (const am of dados.ameacas_custom || []) {
            const oldAid = String(am._id || '');
            const fonte = { ...(am.fonte || {}), custom: true };
            if (opcoes.estrategia === 'mesclar_copia') {
                const novoId = `custom-${gerarIdLocal()}`;
                proximos.unshift({ ...am, _id: novoId, fonte });
            } else if (opcoes.estrategia === 'atualizar') {
                const targetId = oldAid.startsWith('custom-') ? oldAid : `custom-${oldAid || gerarIdLocal()}`;
                const idx = proximos.findIndex(item => item._id === targetId || (oldAid && item._id === oldAid));
                if (idx >= 0) {
                    proximos[idx] = { ...am, _id: proximos[idx]._id, fonte };
                } else {
                    proximos.unshift({ ...am, _id: targetId, fonte });
                }
            } else {
                const targetId = oldAid || `custom-${gerarIdLocal()}`;
                proximos.push({ ...am, _id: targetId, fonte });
            }
            restA += 1;
        }
        localStorage.setItem(LS_AMEACAS_KEY, JSON.stringify(proximos));
    }

    return { personagens: restP, historicos: restH, ameacas_custom: restA };
}

export async function aplicarRestauracaoBackup(
    validado: BackupValidacaoResultado,
    opcoes: OpcoesRestauracao
): Promise<{ personagens: number; historicos: number; ameacas_custom: number }> {
    if (IS_LOCAL_STORAGE) {
        return aplicarNoLocalStorage(validado.dados, opcoes, true);
    }

    // Best-effort snapshot de segurança no modo MongoDB antes de substituir tudo
    if (opcoes.estrategia === 'substituir') {
        try {
            const atual = await coletarBackupCompleto();
            salvarSnapshotDesfazerLocal(atual.dados);
        } catch {
            // Se falhar ao gerar snapshot, prossegue conforme confirmação explícita do usuário
        }
    }

    const res = await restaurarBackupMongoApi({
        dados: validado.dados,
        estrategia: opcoes.estrategia,
        incluir_personagens: opcoes.incluir_personagens,
        incluir_historicos: opcoes.incluir_historicos,
        incluir_ameacas: opcoes.incluir_ameacas,
    });
    return res.data.restaurados;
}

export async function desfazerUltimaRestauracao(): Promise<{ personagens: number; historicos: number; ameacas_custom: number }> {
    const snap = obterSnapshotDesfazer();
    if (!snap) {
        throw new Error('Nenhum snapshot de segurança disponível para desfazer.');
    }

    const opcoes: OpcoesRestauracao = {
        estrategia: 'substituir',
        incluir_personagens: true,
        incluir_historicos: true,
        incluir_ameacas: true,
    };

    let resultado: { personagens: number; historicos: number; ameacas_custom: number };
    if (IS_LOCAL_STORAGE) {
        resultado = aplicarNoLocalStorage(snap.dados, opcoes, false);
    } else {
        const res = await restaurarBackupMongoApi({
            dados: snap.dados,
            ...opcoes,
        });
        resultado = res.data.restaurados;
    }

    limparSnapshotDesfazer();
    return resultado;
}
