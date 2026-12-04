import React, { useEffect, useRef, useState } from 'react';
import { T20Icon } from './T20Icon';
import { useEscapeKey } from '../hooks/useEscapeKey';

interface RetratoPersonagemModalProps {
    aberto: boolean;
    onFechar: () => void;
    imagemAtual?: string;
    nomePersonagem?: string;
    onSalvar: (novaUrl: string) => void;
}

const MAX_DIM = 420;

function redimensionarParaDataUrl(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onerror = () => reject(new Error('Falha ao ler arquivo de imagem.'));
        reader.onload = () => {
            const img = new Image();
            img.onerror = () => reject(new Error('Arquivo não é uma imagem válida.'));
            img.onload = () => {
                const escala = Math.min(1, MAX_DIM / Math.max(img.width, img.height));
                const w = Math.max(1, Math.round(img.width * escala));
                const h = Math.max(1, Math.round(img.height * escala));
                const canvas = document.createElement('canvas');
                canvas.width = w;
                canvas.height = h;
                const ctx = canvas.getContext('2d');
                if (!ctx) {
                    reject(new Error('Canvas indisponível.'));
                    return;
                }
                ctx.fillStyle = '#141418';
                ctx.fillRect(0, 0, w, h);
                ctx.drawImage(img, 0, 0, w, h);
                resolve(canvas.toDataURL('image/jpeg', 0.85));
            };
            img.src = String(reader.result || '');
        };
        reader.readAsDataURL(file);
    });
}

export const RetratoPersonagemModal: React.FC<RetratoPersonagemModalProps> = ({
    aberto,
    onFechar,
    imagemAtual = '',
    nomePersonagem = 'Personagem',
    onSalvar,
}) => {
    const [valor, setValor] = useState(imagemAtual);
    const [urlInput, setUrlInput] = useState(imagemAtual.startsWith('data:') ? '' : imagemAtual);
    const [erro, setErro] = useState<string | null>(null);
    const [processando, setProcessando] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    useEscapeKey(aberto, onFechar);

    useEffect(() => {
        if (aberto) {
            setValor(imagemAtual || '');
            setUrlInput(imagemAtual && !imagemAtual.startsWith('data:') ? imagemAtual : '');
            setErro(null);
        }
    }, [aberto, imagemAtual]);

    if (!aberto) return null;

    const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;
        if (!file.type.startsWith('image/')) {
            setErro('Selecione um arquivo de imagem (PNG, JPG, WebP ou GIF).');
            return;
        }
        setErro(null);
        setProcessando(true);
        try {
            const dataUrl = await redimensionarParaDataUrl(file);
            setValor(dataUrl);
            setUrlInput('');
        } catch (err: any) {
            setErro(err?.message || 'Não foi possível processar a imagem.');
        } finally {
            setProcessando(false);
            if (fileInputRef.current) fileInputRef.current.value = '';
        }
    };

    const handleAplicarUrl = (novaUrl: string) => {
        setUrlInput(novaUrl);
        setErro(null);
        const limpa = novaUrl.trim();
        if (!limpa) {
            if (!valor.startsWith('data:')) setValor('');
            return;
        }
        if (/^https?:\/\//i.test(limpa)) {
            setValor(limpa);
        }
    };

    const handleConfirmar = () => {
        const finalUrl = valor.trim();
        if (finalUrl && !finalUrl.startsWith('data:image/') && !/^https?:\/\//i.test(finalUrl)) {
            setErro('Informe uma URL válida (http:// ou https://) ou faça upload de um arquivo.');
            return;
        }
        onSalvar(finalUrl);
        onFechar();
    };

    return (
        <div
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0,0,0,0.82)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 10025,
                padding: 16,
            }}
            onClick={onFechar}
        >
            <div
                style={{
                    background: '#181a24',
                    border: '1px solid #d4af37',
                    borderRadius: 10,
                    padding: 22,
                    width: '100%',
                    maxWidth: 480,
                    color: '#eee',
                    boxShadow: '0 14px 40px rgba(0,0,0,0.75)',
                }}
                onClick={(e) => e.stopPropagation()}
            >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                    <h3 style={{ margin: 0, color: '#ffd700', fontSize: '1.05rem', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                        <T20Icon name="usuario" size={18} color="#ffd700" />
                        Retrato de {nomePersonagem}
                    </h3>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{ background: 'transparent', border: 'none', color: '#aaa', fontSize: '1.3rem', cursor: 'pointer', lineHeight: 1 }}
                    >
                        &times;
                    </button>
                </div>

                {/* Prévia */}
                <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
                    <div
                        style={{
                            width: 150,
                            height: 150,
                            borderRadius: 12,
                            border: '2px solid #d4af37',
                            background: '#11131b',
                            overflow: 'hidden',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                        }}
                    >
                        {valor ? (
                            <img
                                src={valor}
                                alt={nomePersonagem}
                                onError={() => setErro('Não foi possível carregar a imagem desta URL.')}
                                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                            />
                        ) : (
                            <T20Icon name="usuario" size={56} color="#475569" />
                        )}
                    </div>
                </div>

                {/* Upload do computador */}
                <div style={{ marginBottom: 14 }}>
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/*"
                        onChange={handleFileChange}
                        style={{ display: 'none' }}
                    />
                    <button
                        type="button"
                        disabled={processando}
                        onClick={() => fileInputRef.current?.click()}
                        style={{
                            width: '100%',
                            padding: '10px 14px',
                            borderRadius: 6,
                            border: '1px dashed #d4af37',
                            background: 'rgba(212, 175, 55, 0.1)',
                            color: '#fde68a',
                            fontWeight: 700,
                            fontSize: '0.86rem',
                            cursor: processando ? 'wait' : 'pointer',
                        }}
                    >
                        {processando ? 'Processando imagem...' : 'Enviar imagem do computador (PNG / JPG / WebP)'}
                    </button>
                    <div style={{ fontSize: '0.73rem', color: '#94a3b8', marginTop: 4, textAlign: 'center' }}>
                        A imagem é redimensionada automaticamente (até 420×420) e embutida também na ficha .odt.
                    </div>
                </div>

                {/* Ou colar URL */}
                <div style={{ marginBottom: 14 }}>
                    <label style={{ display: 'block', fontSize: '0.76rem', color: '#94a3b8', marginBottom: 4 }}>
                        Ou cole uma URL externa de imagem (https://...)
                    </label>
                    <input
                        type="url"
                        value={urlInput}
                        onChange={(e) => handleAplicarUrl(e.target.value)}
                        placeholder="https://exemplo.com/meu-personagem.png"
                        style={{
                            width: '100%',
                            boxSizing: 'border-box',
                            padding: '8px 10px',
                            borderRadius: 6,
                            border: '1px solid #334155',
                            background: '#0f111a',
                            color: '#f8fafc',
                            fontSize: '0.84rem',
                        }}
                    />
                </div>

                {erro && (
                    <div
                        style={{
                            marginBottom: 12,
                            padding: '8px 10px',
                            borderRadius: 6,
                            background: 'rgba(183, 28, 28, 0.2)',
                            border: '1px solid #ef4444',
                            color: '#fecaca',
                            fontSize: '0.78rem',
                        }}
                    >
                        {erro}
                    </div>
                )}

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                    {valor ? (
                        <button
                            type="button"
                            onClick={() => {
                                setValor('');
                                setUrlInput('');
                                setErro(null);
                            }}
                            style={{
                                padding: '7px 12px',
                                borderRadius: 6,
                                border: '1px solid #7f1d1d',
                                background: 'rgba(127, 29, 29, 0.25)',
                                color: '#fca5a5',
                                fontSize: '0.8rem',
                                cursor: 'pointer',
                                fontWeight: 600,
                            }}
                        >
                            Remover
                        </button>
                    ) : (
                        <span />
                    )}
                    <div style={{ display: 'flex', gap: 8 }}>
                        <button
                            type="button"
                            onClick={onFechar}
                            style={{
                                padding: '7px 14px',
                                borderRadius: 6,
                                border: '1px solid #475569',
                                background: 'transparent',
                                color: '#cbd5e1',
                                fontSize: '0.82rem',
                                cursor: 'pointer',
                            }}
                        >
                            Cancelar
                        </button>
                        <button
                            type="button"
                            onClick={handleConfirmar}
                            style={{
                                padding: '7px 16px',
                                borderRadius: 6,
                                border: 'none',
                                background: '#b71c1c',
                                color: '#fff',
                                fontWeight: 700,
                                fontSize: '0.82rem',
                                cursor: 'pointer',
                            }}
                        >
                            Salvar Retrato
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};
