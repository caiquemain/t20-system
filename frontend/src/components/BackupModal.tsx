import React, { useEffect, useRef, useState } from 'react';
import { T20Icon } from './T20Icon';
import { IS_LOCAL_STORAGE } from '../services/api';
import {
    type BackupValidacaoResultado,
    type EstrategiaRestauracao,
    type ResumoLocalBackup,
    type SnapshotUndo,
    aplicarRestauracaoBackup,
    coletarBackupCompleto,
    desfazerUltimaRestauracao,
    exportarBackupLocal,
    obterResumoLocalBackup,
    obterSnapshotDesfazer,
    validarPacoteBackup,
} from '../utils/backupService';
import {
    type DriveBackupFile,
    autenticarGoogleDrive,
    baixarBackupDoDrive,
    desconectarGoogleDrive,
    isGoogleDriveConfigurado,
    listarBackupsNoDrive,
    salvarBackupNoDrive,
    temSessaoDriveAtiva,
} from '../utils/googleDriveBackup';

interface BackupModalProps {
    aberto: boolean;
    abaInicial?: 'local' | 'drive';
    qtdPersonagensAtual: number;
    onFechar: () => void;
    onRestaurado: () => void;
}

function formatarDataHora(iso?: string | null): string {
    if (!iso) return 'Nunca';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return 'Desconhecida';
    return d.toLocaleString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    });
}

function formatarTamanho(bytes?: string): string {
    const n = Number(bytes || 0);
    if (!n) return '';
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
    return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}

export const BackupModal: React.FC<BackupModalProps> = ({
    aberto,
    abaInicial = 'local',
    qtdPersonagensAtual,
    onFechar,
    onRestaurado,
}) => {
    const [aba, setAba] = useState<'local' | 'drive'>(abaInicial);
    const [resumo, setResumo] = useState<ResumoLocalBackup>(() => obterResumoLocalBackup());
    const [undoSnap, setUndoSnap] = useState<SnapshotUndo | null>(() => obterSnapshotDesfazer());
    const [mensagem, setMensagem] = useState<{ tipo: 'ok' | 'erro' | 'info'; texto: string } | null>(null);
    const [ocupado, setOcupado] = useState(false);

    // Prévia de importação (compartilhada entre Local e Google Drive)
    const [origemPrevia, setOrigemPrevia] = useState<string>('');
    const [validado, setValidado] = useState<BackupValidacaoResultado | null>(null);
    const [estrategia, setEstrategia] = useState<EstrategiaRestauracao>('mesclar_copia');
    const [incluirPersonagens, setIncluirPersonagens] = useState(true);
    const [incluirHistoricos, setIncluirHistoricos] = useState(true);
    const [incluirAmeacas, setIncluirAmeacas] = useState(true);
    const [confirmouSubstituir, setConfirmouSubstituir] = useState(false);
    const [arrastando, setArrastando] = useState(false);

    // Estado Google Drive
    const driveConfigurado = isGoogleDriveConfigurado();
    const [driveConectado, setDriveConectado] = useState(() => temSessaoDriveAtiva());
    const [driveArquivos, setDriveArquivos] = useState<DriveBackupFile[]>([]);
    const [driveCarregando, setDriveCarregando] = useState(false);

    const fileInputRef = useRef<HTMLInputElement>(null);

    useEffect(() => {
        if (!aberto) return;
        setAba(abaInicial);
        setResumo(obterResumoLocalBackup());
        setUndoSnap(obterSnapshotDesfazer());
        setMensagem(null);
        setDriveConectado(temSessaoDriveAtiva());
    }, [aberto, abaInicial]);

    useEffect(() => {
        if (!aberto) return;
        const onKey = (e: KeyboardEvent) => {
            if (e.key === 'Escape') onFechar();
        };
        window.addEventListener('keydown', onKey);
        return () => window.removeEventListener('keydown', onKey);
    }, [aberto, onFechar]);

    if (!aberto) return null;

    const atualizarContadores = () => {
        setResumo(obterResumoLocalBackup());
        setUndoSnap(obterSnapshotDesfazer());
    };

    const handleExportarLocal = async () => {
        setOcupado(true);
        setMensagem(null);
        try {
            const { nomeArquivo, pacote } = await exportarBackupLocal();
            atualizarContadores();
            setMensagem({
                tipo: 'ok',
                texto: `Backup salvo: ${nomeArquivo} (${pacote.dados.personagens.length} fichas, ${pacote.dados.ameacas_custom.length} ameaças customizadas).`,
            });
        } catch (err: any) {
            setMensagem({
                tipo: 'erro',
                texto: err?.response?.data?.detail || err?.message || 'Erro ao exportar backup.',
            });
        } finally {
            setOcupado(false);
        }
    };

    const carregarJsonParaPrevia = async (rawObj: unknown, origem: string) => {
        setOcupado(true);
        setMensagem(null);
        try {
            const res = await validarPacoteBackup(rawObj);
            setValidado(res);
            setOrigemPrevia(origem);
            setEstrategia('mesclar_copia');
            setIncluirPersonagens(res.resumo.personagens > 0);
            setIncluirHistoricos(res.resumo.historicos > 0);
            setIncluirAmeacas(res.resumo.ameacas_custom > 0);
            setConfirmouSubstituir(false);
            if (!res.valido) {
                setMensagem({
                    tipo: 'erro',
                    texto: res.erros[0] || 'Nenhum dado válido encontrado neste arquivo.',
                });
            }
        } catch (err: any) {
            setMensagem({ tipo: 'erro', texto: err?.message || 'Falha ao validar o arquivo.' });
        } finally {
            setOcupado(false);
        }
    };

    const processarArquivoLocal = async (file: File) => {
        try {
            const texto = await file.text();
            const parsed = JSON.parse(texto);
            await carregarJsonParaPrevia(parsed, file.name);
        } catch {
            setMensagem({ tipo: 'erro', texto: 'Arquivo JSON inválido ou corrompido.' });
        }
    };

    const handleConfirmarRestauracao = async () => {
        if (!validado) return;
        if (!incluirPersonagens && !incluirHistoricos && !incluirAmeacas) {
            setMensagem({ tipo: 'erro', texto: 'Selecione pelo menos uma categoria para restaurar.' });
            return;
        }
        if (estrategia === 'substituir' && !confirmouSubstituir) {
            setMensagem({ tipo: 'erro', texto: 'Confirme a caixa de substituição total antes de prosseguir.' });
            return;
        }

        setOcupado(true);
        setMensagem(null);
        try {
            const rest = await aplicarRestauracaoBackup(validado, {
                estrategia,
                incluir_personagens: incluirPersonagens,
                incluir_historicos: incluirHistoricos,
                incluir_ameacas: incluirAmeacas,
            });
            setValidado(null);
            setOrigemPrevia('');
            setConfirmouSubstituir(false);
            atualizarContadores();
            onRestaurado();
            setMensagem({
                tipo: 'ok',
                texto: `Restauração concluída: ${rest.personagens} ficha(s), ${rest.historicos} evento(s) de histórico e ${rest.ameacas_custom} ameaça(s) customizada(s).`,
            });
        } catch (err: any) {
            setMensagem({
                tipo: 'erro',
                texto: err?.response?.data?.detail || err?.message || 'Erro ao restaurar backup.',
            });
        } finally {
            setOcupado(false);
        }
    };

    const handleDesfazer = async () => {
        setOcupado(true);
        setMensagem(null);
        try {
            const rest = await desfazerUltimaRestauracao();
            atualizarContadores();
            onRestaurado();
            setMensagem({
                tipo: 'ok',
                texto: `Restauração desfeita! Estado anterior recuperado (${rest.personagens} fichas).`,
            });
        } catch (err: any) {
            setMensagem({ tipo: 'erro', texto: err?.message || 'Não foi possível desfazer.' });
        } finally {
            setOcupado(false);
        }
    };

    const handleDriveListar = async (forcarLogin = false) => {
        setDriveCarregando(true);
        setMensagem(null);
        try {
            const token = await autenticarGoogleDrive(forcarLogin);
            setDriveConectado(true);
            const lista = await listarBackupsNoDrive(token);
            setDriveArquivos(lista);
            setMensagem({
                tipo: 'info',
                texto: lista.length === 0
                    ? 'Conectado ao Google Drive. Nenhum backup encontrado ainda na pasta "T20 System Backups".'
                    : `${lista.length} backup(s) encontrado(s) no Google Drive.`,
            });
        } catch (err: any) {
            setMensagem({ tipo: 'erro', texto: err?.message || 'Erro ao conectar no Google Drive.' });
        } finally {
            setDriveCarregando(false);
        }
    };

    const handleDriveSalvar = async () => {
        setDriveCarregando(true);
        setMensagem(null);
        try {
            const token = await autenticarGoogleDrive(false);
            setDriveConectado(true);
            const pacote = await coletarBackupCompleto();
            const { file, listaAtualizada } = await salvarBackupNoDrive(token, pacote);
            setDriveArquivos(listaAtualizada);
            atualizarContadores();
            setMensagem({
                tipo: 'ok',
                texto: `Backup salvo no Google Drive (${file.name}). Histórico mantido com os últimos 5 arquivos.`,
            });
        } catch (err: any) {
            setMensagem({ tipo: 'erro', texto: err?.message || 'Erro ao enviar backup ao Google Drive.' });
        } finally {
            setDriveCarregando(false);
        }
    };

    const handleDriveBaixarPrevia = async (file: DriveBackupFile) => {
        setDriveCarregando(true);
        setMensagem(null);
        try {
            const token = await autenticarGoogleDrive(false);
            setDriveConectado(true);
            const parsed = await baixarBackupDoDrive(token, file.id);
            await carregarJsonParaPrevia(parsed, `Google Drive: ${file.name}`);
        } catch (err: any) {
            setMensagem({ tipo: 'erro', texto: err?.message || 'Erro ao baixar backup do Drive.' });
        } finally {
            setDriveCarregando(false);
        }
    };

    const handleDriveDesconectar = () => {
        desconectarGoogleDrive();
        setDriveConectado(false);
        setDriveArquivos([]);
        setMensagem({ tipo: 'info', texto: 'Sessão local do Google Drive encerrada.' });
    };

    const corMensagem =
        mensagem?.tipo === 'ok'
            ? { bg: 'rgba(76, 175, 80, 0.14)', border: 'rgba(129, 199, 132, 0.5)', color: '#a5d6a7' }
            : mensagem?.tipo === 'erro'
                ? { bg: 'rgba(239, 83, 80, 0.14)', border: 'rgba(239, 83, 80, 0.5)', color: '#ef9a9a' }
                : { bg: 'rgba(66, 165, 245, 0.14)', border: 'rgba(144, 202, 249, 0.45)', color: '#bbdefb' };

    return (
        <div
            role="dialog"
            aria-modal="true"
            aria-label="Backup e Restauração de Fichas"
            onClick={onFechar}
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0, 0, 0, 0.78)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 2000,
                padding: 16,
            }}
        >
            <div
                onClick={e => e.stopPropagation()}
                style={{
                    width: '100%',
                    maxWidth: 680,
                    maxHeight: '90vh',
                    overflowY: 'auto',
                    background: '#161626',
                    border: '1px solid rgba(255, 215, 0, 0.45)',
                    borderRadius: 12,
                    padding: 22,
                    color: '#f1f5f9',
                    boxShadow: '0 24px 60px rgba(0,0,0,0.6)',
                }}
            >
                {/* Cabeçalho */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <T20Icon name="harddrive" size={22} color="#ffd700" />
                        <div>
                            <h2 style={{ margin: 0, fontSize: '1.2rem', color: '#ffd700' }}>
                                Backup &amp; Restauração
                            </h2>
                            <div style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                                {IS_LOCAL_STORAGE ? 'Modo Navegador (localStorage)' : 'Modo Servidor (MongoDB)'} • Último backup: {formatarDataHora(resumo.ultimoBackupEm)}
                            </div>
                        </div>
                    </div>
                    <button
                        type="button"
                        onClick={onFechar}
                        aria-label="Fechar modal de backup"
                        style={{
                            background: 'transparent',
                            border: '1px solid rgba(148, 163, 184, 0.35)',
                            color: '#cbd5e1',
                            borderRadius: 6,
                            padding: 6,
                            cursor: 'pointer',
                            display: 'inline-flex',
                        }}
                    >
                        <T20Icon name="fechar" size={16} />
                    </button>
                </div>

                {/* Faixa Desfazer última restauração */}
                {undoSnap && (
                    <div
                        style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            gap: 10,
                            flexWrap: 'wrap',
                            padding: '10px 12px',
                            marginBottom: 14,
                            borderRadius: 8,
                            background: 'rgba(255, 193, 7, 0.12)',
                            border: '1px solid rgba(255, 193, 7, 0.45)',
                            fontSize: '0.82rem',
                        }}
                    >
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#ffe082' }}>
                            <T20Icon name="undo" size={15} color="#ffd54f" />
                            <span>
                                Snapshot de segurança salvo em {formatarDataHora(undoSnap.salvo_em)} ({undoSnap.resumo.personagens} fichas).
                            </span>
                        </div>
                        <button
                            type="button"
                            disabled={ocupado}
                            onClick={handleDesfazer}
                            style={{
                                background: '#ffb300',
                                color: '#111827',
                                border: 'none',
                                borderRadius: 6,
                                padding: '5px 10px',
                                fontWeight: 700,
                                fontSize: '0.78rem',
                                cursor: ocupado ? 'wait' : 'pointer',
                            }}
                        >
                            Desfazer restauração
                        </button>
                    </div>
                )}

                {/* Abas */}
                <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
                    <button
                        type="button"
                        onClick={() => setAba('local')}
                        style={{
                            flex: 1,
                            padding: '9px 12px',
                            borderRadius: 8,
                            border: aba === 'local' ? '1px solid #ffd700' : '1px solid rgba(148,163,184,0.28)',
                            background: aba === 'local' ? 'rgba(255, 215, 0, 0.14)' : 'rgba(255,255,255,0.03)',
                            color: aba === 'local' ? '#ffd700' : '#cbd5e1',
                            fontWeight: 700,
                            fontSize: '0.86rem',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: 7,
                        }}
                    >
                        <T20Icon name="harddrive" size={15} />
                        Arquivo Local (.json)
                    </button>
                    <button
                        type="button"
                        onClick={() => setAba('drive')}
                        style={{
                            flex: 1,
                            padding: '9px 12px',
                            borderRadius: 8,
                            border: aba === 'drive' ? '1px solid #64b5f6' : '1px solid rgba(148,163,184,0.28)',
                            background: aba === 'drive' ? 'rgba(66, 165, 245, 0.14)' : 'rgba(255,255,255,0.03)',
                            color: aba === 'drive' ? '#90caf9' : '#cbd5e1',
                            fontWeight: 700,
                            fontSize: '0.86rem',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: 7,
                        }}
                    >
                        <T20Icon name="cloud" size={15} />
                        Google Drive
                        {!driveConfigurado && (
                            <span
                                style={{
                                    fontSize: '0.66rem',
                                    fontWeight: 700,
                                    padding: '2px 6px',
                                    borderRadius: 999,
                                    background: 'rgba(148, 163, 184, 0.2)',
                                    color: '#cbd5e1',
                                    border: '1px solid rgba(148, 163, 184, 0.35)',
                                }}
                            >
                                Em breve
                            </span>
                        )}
                    </button>
                </div>

                {/* Mensagem de feedback */}
                {mensagem && (
                    <div
                        style={{
                            padding: '10px 12px',
                            borderRadius: 8,
                            marginBottom: 14,
                            background: corMensagem.bg,
                            border: `1px solid ${corMensagem.border}`,
                            color: corMensagem.color,
                            fontSize: '0.84rem',
                            display: 'flex',
                            alignItems: 'center',
                            gap: 8,
                        }}
                    >
                        <T20Icon
                            name={mensagem.tipo === 'ok' ? 'check' : mensagem.tipo === 'erro' ? 'alerta' : 'info'}
                            size={15}
                        />
                        <span>{mensagem.texto}</span>
                    </div>
                )}

                {/* Prévia Interativa (compartilhada entre Local e Drive) */}
                {validado && (
                    <div
                        style={{
                            background: 'rgba(15, 23, 42, 0.85)',
                            border: '1px solid rgba(255, 215, 0, 0.4)',
                            borderRadius: 10,
                            padding: 16,
                            marginBottom: 16,
                        }}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                            <div>
                                <div style={{ fontWeight: 700, color: '#ffd700', fontSize: '0.94rem' }}>
                                    Prévia da Restauração
                                </div>
                                <div style={{ fontSize: '0.76rem', color: '#94a3b8' }}>
                                    Origem: {origemPrevia}
                                    {validado.exportado_em ? ` • Exportado em ${formatarDataHora(validado.exportado_em)}` : ''}
                                </div>
                            </div>
                            <button
                                type="button"
                                onClick={() => setValidado(null)}
                                style={{
                                    background: 'transparent',
                                    border: 'none',
                                    color: '#94a3b8',
                                    cursor: 'pointer',
                                    fontSize: '0.78rem',
                                }}
                            >
                                Cancelar
                            </button>
                        </div>

                        {validado.avisos.length > 0 && (
                            <div style={{ fontSize: '0.78rem', color: '#ffe082', marginBottom: 8 }}>
                                {validado.avisos.map((av, i) => (
                                    <div key={i}>• {av}</div>
                                ))}
                            </div>
                        )}
                        {validado.erros.length > 0 && (
                            <div style={{ fontSize: '0.78rem', color: '#ef9a9a', marginBottom: 8 }}>
                                {validado.erros.map((er, i) => (
                                    <div key={i}>• {er}</div>
                                ))}
                            </div>
                        )}

                        {validado.valido && (
                            <>
                                {/* Lista resumida de fichas */}
                                {validado.dados.personagens.length > 0 && (
                                    <div
                                        style={{
                                            maxHeight: 110,
                                            overflowY: 'auto',
                                            background: 'rgba(255,255,255,0.03)',
                                            borderRadius: 6,
                                            padding: '6px 10px',
                                            marginBottom: 12,
                                            fontSize: '0.8rem',
                                        }}
                                    >
                                        {validado.dados.personagens.map((p, i) => (
                                            <div key={i} style={{ padding: '2px 0', color: '#e2e8f0' }}>
                                                <strong>{p.cabecalho?.nome || 'Sem nome'}</strong> — {p.cabecalho?.raca || 'Raça'} • Nv {p.cabecalho?.nivel_total || 1}
                                            </div>
                                        ))}
                                    </div>
                                )}

                                {/* Checkboxes de categorias */}
                                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, marginBottom: 12, fontSize: '0.84rem' }}>
                                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                                        <input
                                            type="checkbox"
                                            checked={incluirPersonagens}
                                            disabled={validado.resumo.personagens === 0}
                                            onChange={e => setIncluirPersonagens(e.target.checked)}
                                        />
                                        Personagens ({validado.resumo.personagens})
                                    </label>
                                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                                        <input
                                            type="checkbox"
                                            checked={incluirHistoricos}
                                            disabled={validado.resumo.historicos === 0}
                                            onChange={e => setIncluirHistoricos(e.target.checked)}
                                        />
                                        Históricos ({validado.resumo.historicos})
                                    </label>
                                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'pointer' }}>
                                        <input
                                            type="checkbox"
                                            checked={incluirAmeacas}
                                            disabled={validado.resumo.ameacas_custom === 0}
                                            onChange={e => setIncluirAmeacas(e.target.checked)}
                                        />
                                        Ameaças Customizadas ({validado.resumo.ameacas_custom})
                                    </label>
                                </div>

                                {/* Estratégia de conflito */}
                                <div style={{ display: 'grid', gap: 6, marginBottom: 12, fontSize: '0.82rem' }}>
                                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                                        <input
                                            type="radio"
                                            name="estrategia"
                                            checked={estrategia === 'mesclar_copia'}
                                            onChange={() => { setEstrategia('mesclar_copia'); setConfirmouSubstituir(false); }}
                                        />
                                        <span><strong>Mesclar criando cópia</strong> (recomendado — nunca sobrescreve fichas existentes)</span>
                                    </label>
                                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                                        <input
                                            type="radio"
                                            name="estrategia"
                                            checked={estrategia === 'atualizar'}
                                            onChange={() => { setEstrategia('atualizar'); setConfirmouSubstituir(false); }}
                                        />
                                        <span><strong>Atualizar existentes (por ID)</strong> — atualiza fichas iguais e adiciona novas</span>
                                    </label>
                                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer', color: '#fca5a5' }}>
                                        <input
                                            type="radio"
                                            name="estrategia"
                                            checked={estrategia === 'substituir'}
                                            onChange={() => setEstrategia('substituir')}
                                        />
                                        <span><strong>Substituir tudo</strong> (um snapshot de segurança será salvo para Desfazer)</span>
                                    </label>
                                </div>

                                {estrategia === 'substituir' && (
                                    <label
                                        style={{
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: 8,
                                            padding: '8px 10px',
                                            marginBottom: 12,
                                            borderRadius: 6,
                                            background: 'rgba(239, 68, 68, 0.14)',
                                            border: '1px solid rgba(239, 68, 68, 0.45)',
                                            color: '#fecaca',
                                            fontSize: '0.8rem',
                                            cursor: 'pointer',
                                        }}
                                    >
                                        <input
                                            type="checkbox"
                                            checked={confirmouSubstituir}
                                            onChange={e => setConfirmouSubstituir(e.target.checked)}
                                        />
                                        Entendo que os dados atuais nas categorias marcadas serão substituídos.
                                    </label>
                                )}

                                <button
                                    type="button"
                                    disabled={ocupado}
                                    onClick={handleConfirmarRestauracao}
                                    style={{
                                        width: '100%',
                                        padding: '10px 14px',
                                        background: estrategia === 'substituir' ? '#dc2626' : '#ffd700',
                                        color: estrategia === 'substituir' ? '#fff' : '#111827',
                                        border: 'none',
                                        borderRadius: 8,
                                        fontWeight: 800,
                                        fontSize: '0.9rem',
                                        cursor: ocupado ? 'wait' : 'pointer',
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        justifyContent: 'center',
                                        gap: 8,
                                    }}
                                >
                                    <T20Icon name="upload" size={16} />
                                    {ocupado ? 'Validando e restaurando...' : 'Confirmar Restauração'}
                                </button>
                            </>
                        )}
                    </div>
                )}

                {/* ABA LOCAL */}
                {aba === 'local' && (
                    <div style={{ display: 'grid', gap: 14 }}>
                        <div
                            style={{
                                background: 'rgba(255,255,255,0.03)',
                                border: '1px solid rgba(148,163,184,0.2)',
                                borderRadius: 10,
                                padding: 14,
                            }}
                        >
                            <div style={{ fontWeight: 700, marginBottom: 4, color: '#f8fafc' }}>
                                Exportar Backup Completo (.json)
                            </div>
                            <div style={{ fontSize: '0.82rem', color: '#94a3b8', marginBottom: 12 }}>
                                {IS_LOCAL_STORAGE
                                    ? `${resumo.personagens} personagens · ${resumo.historicos} eventos de histórico · ${resumo.ameacas_custom} ameaças customizadas`
                                    : `${qtdPersonagensAtual} personagens carregados + históricos e ameaças customizadas do banco`}
                            </div>
                            <button
                                type="button"
                                disabled={ocupado}
                                onClick={handleExportarLocal}
                                style={{
                                    width: '100%',
                                    padding: '10px 14px',
                                    background: '#ffd700',
                                    color: '#111827',
                                    border: 'none',
                                    borderRadius: 8,
                                    fontWeight: 800,
                                    cursor: ocupado ? 'wait' : 'pointer',
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    gap: 8,
                                }}
                            >
                                <T20Icon name="download" size={16} />
                                {ocupado ? 'Gerando backup...' : 'Baixar Backup Completo (.json)'}
                            </button>
                        </div>

                        <div
                            onDragOver={e => { e.preventDefault(); setArrastando(true); }}
                            onDragLeave={() => setArrastando(false)}
                            onDrop={e => {
                                e.preventDefault();
                                setArrastando(false);
                                const file = e.dataTransfer.files?.[0];
                                if (file) processarArquivoLocal(file);
                            }}
                            onClick={() => fileInputRef.current?.click()}
                            style={{
                                border: `2px dashed ${arrastando ? '#ffd700' : 'rgba(148,163,184,0.35)'}`,
                                background: arrastando ? 'rgba(255,215,0,0.08)' : 'rgba(255,255,255,0.02)',
                                borderRadius: 10,
                                padding: 22,
                                textAlign: 'center',
                                cursor: 'pointer',
                            }}
                        >
                            <input
                                ref={fileInputRef}
                                type="file"
                                accept=".json,application/json"
                                style={{ display: 'none' }}
                                onChange={e => {
                                    const file = e.target.files?.[0];
                                    if (file) processarArquivoLocal(file);
                                    e.target.value = '';
                                }}
                            />
                            <T20Icon name="upload" size={26} color="#94a3b8" style={{ marginBottom: 8 }} />
                            <div style={{ fontWeight: 700, color: '#e2e8f0', fontSize: '0.9rem' }}>
                                Importar / Arrastar arquivo .json
                            </div>
                            <div style={{ fontSize: '0.78rem', color: '#94a3b8', marginTop: 4 }}>
                                Aceita backup completo, ficha individual (.t20.json) ou JSON cru de personagem.
                            </div>
                        </div>
                    </div>
                )}

                {/* ABA GOOGLE DRIVE */}
                {aba === 'drive' && (
                    <div style={{ display: 'grid', gap: 14 }}>
                        {!driveConfigurado ? (
                            <div
                                style={{
                                    background: 'rgba(66, 165, 245, 0.08)',
                                    border: '1px solid rgba(100, 181, 246, 0.35)',
                                    borderRadius: 10,
                                    padding: 18,
                                    fontSize: '0.86rem',
                                    color: '#cbd5e1',
                                    lineHeight: 1.55,
                                    display: 'grid',
                                    gap: 10,
                                }}
                            >
                                <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#90caf9', fontWeight: 700, fontSize: '0.94rem' }}>
                                    <T20Icon name="info" size={17} />
                                    Backup no Google Drive ainda não disponível por hora
                                </div>
                                <p style={{ margin: 0 }}>
                                    A integração direta com o Google Drive ainda não está disponível por hora e será liberada em breve.
                                    Enquanto isso, utilize a aba <strong>Arquivo Local (.json)</strong> para exportar e restaurar suas fichas,
                                    históricos e ameaças customizadas com segurança.
                                </p>
                                <div>
                                    <button
                                        type="button"
                                        onClick={() => setAba('local')}
                                        style={{
                                            padding: '8px 14px',
                                            background: '#ffd700',
                                            color: '#111827',
                                            border: 'none',
                                            borderRadius: 8,
                                            fontWeight: 700,
                                            fontSize: '0.82rem',
                                            cursor: 'pointer',
                                            display: 'inline-flex',
                                            alignItems: 'center',
                                            gap: 6,
                                        }}
                                    >
                                        <T20Icon name="harddrive" size={14} color="#111827" />
                                        Usar Backup Local (.json)
                                    </button>
                                </div>
                            </div>
                        ) : (
                            <>
                                <div
                                    style={{
                                        background: 'rgba(255,255,255,0.03)',
                                        border: '1px solid rgba(100, 181, 246, 0.25)',
                                        borderRadius: 10,
                                        padding: 14,
                                        display: 'grid',
                                        gap: 10,
                                    }}
                                >
                                    <div style={{ fontSize: '0.82rem', color: '#cbd5e1', lineHeight: 1.45 }}>
                                        Salva na pasta visível <strong>T20 System Backups</strong> do seu Google Drive usando o escopo mínimo
                                        (<code>drive.file</code>) e mantém automaticamente os <strong>últimos 5 backups datados</strong>.
                                    </div>
                                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                                        <button
                                            type="button"
                                            disabled={driveCarregando}
                                            onClick={handleDriveSalvar}
                                            style={{
                                                flex: 1,
                                                minWidth: 180,
                                                padding: '10px 14px',
                                                background: '#1976d2',
                                                color: '#fff',
                                                border: 'none',
                                                borderRadius: 8,
                                                fontWeight: 700,
                                                cursor: driveCarregando ? 'wait' : 'pointer',
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                justifyContent: 'center',
                                                gap: 7,
                                            }}
                                        >
                                            <T20Icon name="cloud-upload" size={16} />
                                            {driveCarregando ? 'Processando...' : 'Salvar Backup no Drive'}
                                        </button>
                                        <button
                                            type="button"
                                            disabled={driveCarregando}
                                            onClick={() => handleDriveListar(false)}
                                            style={{
                                                padding: '10px 14px',
                                                background: 'rgba(255,255,255,0.07)',
                                                color: '#e2e8f0',
                                                border: '1px solid rgba(148,163,184,0.35)',
                                                borderRadius: 8,
                                                fontWeight: 600,
                                                cursor: driveCarregando ? 'wait' : 'pointer',
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                gap: 6,
                                            }}
                                        >
                                            <T20Icon name="refresh" size={14} />
                                            {driveConectado ? 'Atualizar Lista' : 'Conectar & Listar'}
                                        </button>
                                        {driveConectado && (
                                            <button
                                                type="button"
                                                onClick={handleDriveDesconectar}
                                                style={{
                                                    padding: '10px 12px',
                                                    background: 'transparent',
                                                    color: '#94a3b8',
                                                    border: '1px solid rgba(148,163,184,0.25)',
                                                    borderRadius: 8,
                                                    fontSize: '0.78rem',
                                                    cursor: 'pointer',
                                                }}
                                            >
                                                Desconectar
                                            </button>
                                        )}
                                    </div>
                                </div>

                                {driveArquivos.length > 0 && (
                                    <div style={{ display: 'grid', gap: 8 }}>
                                        <div style={{ fontSize: '0.8rem', color: '#94a3b8', fontWeight: 700 }}>
                                            Últimos Backups no Google Drive (máx. 5)
                                        </div>
                                        {driveArquivos.map(file => (
                                            <div
                                                key={file.id}
                                                style={{
                                                    display: 'flex',
                                                    justifyContent: 'space-between',
                                                    alignItems: 'center',
                                                    gap: 10,
                                                    padding: '10px 12px',
                                                    borderRadius: 8,
                                                    background: 'rgba(255,255,255,0.03)',
                                                    border: '1px solid rgba(148,163,184,0.2)',
                                                }}
                                            >
                                                <div style={{ minWidth: 0 }}>
                                                    <div style={{ fontSize: '0.84rem', fontWeight: 600, color: '#e2e8f0', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                                        {file.name}
                                                    </div>
                                                    <div style={{ fontSize: '0.74rem', color: '#94a3b8' }}>
                                                        {formatarDataHora(file.modifiedTime)}
                                                        {file.size ? ` • ${formatarTamanho(file.size)}` : ''}
                                                    </div>
                                                </div>
                                                <button
                                                    type="button"
                                                    disabled={driveCarregando}
                                                    onClick={() => handleDriveBaixarPrevia(file)}
                                                    style={{
                                                        padding: '6px 10px',
                                                        background: 'rgba(100, 181, 246, 0.16)',
                                                        border: '1px solid rgba(100, 181, 246, 0.45)',
                                                        color: '#90caf9',
                                                        borderRadius: 6,
                                                        fontWeight: 700,
                                                        fontSize: '0.78rem',
                                                        cursor: driveCarregando ? 'wait' : 'pointer',
                                                        display: 'inline-flex',
                                                        alignItems: 'center',
                                                        gap: 5,
                                                        flexShrink: 0,
                                                    }}
                                                >
                                                    <T20Icon name="cloud-download" size={14} />
                                                    Restaurar
                                                </button>
                                            </div>
                                        ))}
                                    </div>
                                )}
                            </>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};
