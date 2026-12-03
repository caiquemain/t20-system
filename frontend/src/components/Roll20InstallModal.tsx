import React, { useState } from 'react';
import { T20Icon } from './T20Icon';
import { useEscapeKey } from '../hooks/useEscapeKey';
import { ROLL20_BRIDGE_VERSION, ROLL20_BRIDGE_ZIP_URL } from '../utils/roll20Bridge';

interface Roll20InstallModalProps {
    aberto: boolean;
    onFechar: () => void;
    instalada: boolean;
    versaoInstalada: string | null;
    desatualizada: boolean;
}

export const Roll20InstallModal: React.FC<Roll20InstallModalProps> = ({
    aberto,
    onFechar,
    instalada,
    versaoInstalada,
    desatualizada,
}) => {
    const [copiadoUrl, setCopiadoUrl] = useState<string | null>(null);
    useEscapeKey(aberto, onFechar);

    if (!aberto) return null;

    const copiarTexto = (url: string) => {
        navigator.clipboard?.writeText(url).catch(() => {});
        setCopiadoUrl(url);
        window.setTimeout(() => setCopiadoUrl(null), 2000);
    };

    const statusBanner = !instalada
        ? {
              bg: 'rgba(156, 39, 176, 0.14)',
              border: 'rgba(206, 147, 216, 0.5)',
              cor: '#e1bee7',
              texto: 'Extensão não detectada neste navegador. Instale em menos de 1 minuto para enviar fichas, macros e ameaças direto ao Roll20.',
          }
        : desatualizada
            ? {
                  bg: 'rgba(255, 152, 0, 0.14)',
                  border: 'rgba(255, 183, 77, 0.5)',
                  cor: '#ffb74d',
                  texto: `Você está usando a versão v${versaoInstalada}. Baixe a v${ROLL20_BRIDGE_VERSION} para ter suporte à produção, Encantos Mágicos e macros interativas.`,
              }
            : {
                  bg: 'rgba(76, 175, 80, 0.14)',
                  border: 'rgba(129, 199, 132, 0.5)',
                  cor: '#81c784',
                  texto: `Extensão T20 Roll20 Bridge v${versaoInstalada} detectada e pronta para uso!`,
              };

    const passos = [
        {
            num: '1',
            titulo: 'Baixe e extraia o pacote ZIP',
            detalhe: 'Clique no botão roxo abaixo para baixar t20-roll20-bridge.zip e extraia a pasta no seu computador.',
        },
        {
            num: '2',
            titulo: 'Abra a página de extensões do navegador',
            detalhe: 'Cole o endereço chrome://extensions (Chrome / Brave / Opera) ou edge://extensions (Edge) na barra de endereços.',
        },
        {
            num: '3',
            titulo: 'Ative o "Modo do desenvolvedor"',
            detalhe: 'No canto superior direito da página de extensões, ative a chave Modo do desenvolvedor.',
        },
        {
            num: '4',
            titulo: 'Carregue a pasta e recarregue esta aba',
            detalhe: 'Clique em "Carregar sem compactação", selecione a pasta t20-roll20-bridge extraída e aperte F5 aqui no T20 System.',
        },
    ];

    return (
        <div
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0,0,0,0.82)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 10020,
                padding: 16,
            }}
            onClick={onFechar}
        >
            <div
                style={{
                    background: '#1c1c1e',
                    border: '1px solid #ce93d8',
                    borderRadius: 10,
                    padding: 22,
                    width: '100%',
                    maxWidth: 600,
                    maxHeight: '90vh',
                    overflowY: 'auto',
                    color: '#eee',
                    boxShadow: '0 14px 40px rgba(0,0,0,0.75)',
                }}
                onClick={(e) => e.stopPropagation()}
            >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                    <h3 style={{ margin: 0, color: '#e1bee7', fontSize: '1.1rem', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                        <T20Icon name="roll20" size={18} color="#ce93d8" />
                        Extensão T20 → Roll20 Bridge (v{ROLL20_BRIDGE_VERSION})
                    </h3>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{ background: 'transparent', border: 'none', color: '#aaa', fontSize: '1.3rem', cursor: 'pointer', lineHeight: 1 }}
                    >
                        &times;
                    </button>
                </div>

                {/* Banner de status */}
                <div
                    style={{
                        background: statusBanner.bg,
                        border: `1px solid ${statusBanner.border}`,
                        color: statusBanner.cor,
                        borderRadius: 6,
                        padding: '10px 12px',
                        fontSize: '0.84rem',
                        lineHeight: 1.45,
                        marginBottom: 14,
                    }}
                >
                    {statusBanner.texto}
                </div>

                {/* Botão principal de download */}
                <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center', marginBottom: 16 }}>
                    <a
                        href={ROLL20_BRIDGE_ZIP_URL}
                        download="t20-roll20-bridge.zip"
                        style={{
                            flex: 1,
                            minWidth: 240,
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            gap: 8,
                            padding: '11px 16px',
                            borderRadius: 6,
                            background: 'linear-gradient(135deg, #7b1fa2, #9c27b0)',
                            border: '1px solid #ce93d8',
                            color: '#fff',
                            fontWeight: 700,
                            fontSize: '0.9rem',
                            textDecoration: 'none',
                            cursor: 'pointer',
                        }}
                    >
                        <T20Icon name="roll20" size={16} color="#fff" />
                        Baixar Extensão (t20-roll20-bridge.zip — v{ROLL20_BRIDGE_VERSION})
                    </a>
                </div>

                {/* Atalhos para copiar URL de extensões */}
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 14 }}>
                    {['chrome://extensions', 'edge://extensions'].map((url) => (
                        <button
                            key={url}
                            type="button"
                            onClick={() => copiarTexto(url)}
                            style={{
                                padding: '5px 10px',
                                borderRadius: 5,
                                background: '#26262a',
                                border: '1px solid #444',
                                color: copiadoUrl === url ? '#81c784' : '#ccc',
                                fontSize: '0.76rem',
                                cursor: 'pointer',
                                fontFamily: 'monospace',
                            }}
                        >
                            {copiadoUrl === url ? `Copiado: ${url}` : `Copiar ${url}`}
                        </button>
                    ))}
                </div>

                {/* Passo a passo */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 14 }}>
                    {passos.map((p) => (
                        <div
                            key={p.num}
                            style={{
                                display: 'flex',
                                gap: 10,
                                alignItems: 'flex-start',
                                background: '#242428',
                                border: '1px solid #333',
                                borderRadius: 6,
                                padding: '9px 11px',
                            }}
                        >
                            <span
                                style={{
                                    width: 22,
                                    height: 22,
                                    borderRadius: '50%',
                                    background: 'rgba(156, 39, 176, 0.28)',
                                    border: '1px solid #ce93d8',
                                    color: '#e1bee7',
                                    fontSize: '0.76rem',
                                    fontWeight: 700,
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    flexShrink: 0,
                                    marginTop: 1,
                                }}
                            >
                                {p.num}
                            </span>
                            <div>
                                <div style={{ fontSize: '0.84rem', fontWeight: 700, color: '#eee' }}>{p.titulo}</div>
                                <div style={{ fontSize: '0.77rem', color: '#aaa', lineHeight: 1.4, marginTop: 2 }}>{p.detalhe}</div>
                            </div>
                        </div>
                    ))}
                </div>

                <div style={{ fontSize: '0.76rem', color: '#999', background: 'rgba(255,255,255,0.03)', border: '1px solid #2f2f35', borderRadius: 6, padding: '8px 10px', marginBottom: 14 }}>
                    <strong style={{ color: '#ffd700' }}>Como enviar:</strong> abra sua mesa no Roll20, abra a ficha de personagem (sheet oficial <em>Tormenta20 JdA</em>) e clique no botão <strong>Roll20</strong> aqui na ficha do T20 System.
                </div>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 8 }}>
                    <button
                        type="button"
                        onClick={() => window.location.reload()}
                        style={{ padding: '7px 14px', borderRadius: 5, background: '#26262a', border: '1px solid #555', color: '#ddd', cursor: 'pointer', fontSize: '0.82rem' }}
                    >
                        Já instalei — Recarregar
                    </button>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{ padding: '7px 16px', borderRadius: 5, background: '#7b1fa2', border: 'none', color: '#fff', cursor: 'pointer', fontWeight: 700, fontSize: '0.82rem' }}
                    >
                        Fechar
                    </button>
                </div>
            </div>
        </div>
    );
};
