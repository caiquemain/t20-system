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

const PREVIEW_SIZE = 200;
const EXPORT_SIZE = 420;

function lerArquivoComoDataUrl(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onerror = () => reject(new Error('Falha ao ler arquivo de imagem.'));
        reader.onload = () => resolve(String(reader.result || ''));
        reader.readAsDataURL(file);
    });
}

/**
 * Renderiza o recorte quadrado (EXPORT_SIZE x EXPORT_SIZE) exatamente como está
 * na prévia (PREVIEW_SIZE x PREVIEW_SIZE) considerando zoom e deslocamento (offsetX, offsetY).
 */
function gerarRecorteCanvas(
    img: HTMLImageElement,
    zoom: number,
    offsetX: number,
    offsetY: number,
): string {
    const canvas = document.createElement('canvas');
    canvas.width = EXPORT_SIZE;
    canvas.height = EXPORT_SIZE;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Canvas indisponível.');

    ctx.fillStyle = '#11131b';
    ctx.fillRect(0, 0, EXPORT_SIZE, EXPORT_SIZE);

    const iw = img.naturalWidth || img.width || 1;
    const ih = img.naturalHeight || img.height || 1;
    // Escala base "cover" dentro do quadrado de prévia
    const baseScale = Math.max(PREVIEW_SIZE / iw, PREVIEW_SIZE / ih);
    const drawWPreview = iw * baseScale * zoom;
    const drawHPreview = ih * baseScale * zoom;

    const ratio = EXPORT_SIZE / PREVIEW_SIZE;
    const drawW = drawWPreview * ratio;
    const drawH = drawHPreview * ratio;
    const cx = EXPORT_SIZE / 2 + offsetX * ratio;
    const cy = EXPORT_SIZE / 2 + offsetY * ratio;

    ctx.drawImage(img, cx - drawW / 2, cy - drawH / 2, drawW, drawH);
    return canvas.toDataURL('image/jpeg', 0.86);
}

export const RetratoPersonagemModal: React.FC<RetratoPersonagemModalProps> = ({
    aberto,
    onFechar,
    imagemAtual = '',
    nomePersonagem = 'Personagem',
    onSalvar,
}) => {
    const [fonteImg, setFonteImg] = useState(imagemAtual);
    const [urlInput, setUrlInput] = useState(imagemAtual.startsWith('data:') ? '' : imagemAtual);
    const [zoom, setZoom] = useState(1);
    const [offsetX, setOffsetX] = useState(0);
    const [offsetY, setOffsetY] = useState(0);
    const [natSize, setNatSize] = useState<{ w: number; h: number }>({ w: 0, h: 0 });
    const [arrastando, setArrastando] = useState(false);
    const [erro, setErro] = useState<string | null>(null);
    const [processando, setProcessando] = useState(false);

    const fileInputRef = useRef<HTMLInputElement>(null);
    const imgRef = useRef<HTMLImageElement>(null);
    const dragStartRef = useRef<{ x: number; y: number; ox: number; oy: number } | null>(null);

    useEscapeKey(aberto, onFechar);

    useEffect(() => {
        if (aberto) {
            setFonteImg(imagemAtual || '');
            setUrlInput(imagemAtual && !imagemAtual.startsWith('data:') ? imagemAtual : '');
            setZoom(1);
            setOffsetX(0);
            setOffsetY(0);
            setNatSize({ w: 0, h: 0 });
            setErro(null);
        }
    }, [aberto, imagemAtual]);

    if (!aberto) return null;

    // Limites seguros de deslocamento para nunca deixar faixa vazia além do necessário
    const baseScale = natSize.w && natSize.h
        ? Math.max(PREVIEW_SIZE / natSize.w, PREVIEW_SIZE / natSize.h)
        : 1;
    const renderW = natSize.w ? natSize.w * baseScale * zoom : PREVIEW_SIZE * zoom;
    const renderH = natSize.h ? natSize.h * baseScale * zoom : PREVIEW_SIZE * zoom;
    const maxOffsetX = Math.max(0, Math.round((renderW - PREVIEW_SIZE) / 2) + 40);
    const maxOffsetY = Math.max(0, Math.round((renderH - PREVIEW_SIZE) / 2) + 40);

    const clamp = (v: number, lim: number) => Math.max(-lim, Math.min(lim, v));

    const resetarAjuste = () => {
        setZoom(1);
        setOffsetX(0);
        setOffsetY(0);
    };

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
            const dataUrl = await lerArquivoComoDataUrl(file);
            setFonteImg(dataUrl);
            setUrlInput('');
            resetarAjuste();
        } catch (err: any) {
            setErro(err?.message || 'Não foi possível ler a imagem.');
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
            if (!fonteImg.startsWith('data:')) {
                setFonteImg('');
                resetarAjuste();
            }
            return;
        }
        if (/^https?:\/\//i.test(limpa)) {
            setFonteImg(limpa);
            resetarAjuste();
        }
    };

    const handlePointerDown = (e: React.PointerEvent<HTMLDivElement>) => {
        if (!fonteImg) return;
        e.currentTarget.setPointerCapture(e.pointerId);
        setArrastando(true);
        dragStartRef.current = { x: e.clientX, y: e.clientY, ox: offsetX, oy: offsetY };
    };

    const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
        if (!arrastando || !dragStartRef.current) return;
        const dx = e.clientX - dragStartRef.current.x;
        const dy = e.clientY - dragStartRef.current.y;
        setOffsetX(clamp(Math.round(dragStartRef.current.ox + dx), maxOffsetX));
        setOffsetY(clamp(Math.round(dragStartRef.current.oy + dy), maxOffsetY));
    };

    const handlePointerUp = (e: React.PointerEvent<HTMLDivElement>) => {
        if (arrastando) {
            try {
                e.currentTarget.releasePointerCapture(e.pointerId);
            } catch {}
            setArrastando(false);
            dragStartRef.current = null;
        }
    };

    const handleConfirmar = () => {
        const finalUrl = fonteImg.trim();
        if (!finalUrl) {
            onSalvar('');
            onFechar();
            return;
        }
        if (!finalUrl.startsWith('data:image/') && !/^https?:\/\//i.test(finalUrl)) {
            setErro('Informe uma URL válida (http:// ou https://) ou faça upload de um arquivo.');
            return;
        }

        const houveAjuste = zoom !== 1 || offsetX !== 0 || offsetY !== 0 || finalUrl.startsWith('data:image/');
        if (imgRef.current && natSize.w > 0 && houveAjuste) {
            try {
                const recortada = gerarRecorteCanvas(imgRef.current, zoom, offsetX, offsetY);
                onSalvar(recortada);
                onFechar();
                return;
            } catch {
                // URL externa sem CORS: salva a URL original sem quebrar
                if (zoom !== 1 || offsetX !== 0 || offsetY !== 0) {
                    setErro(
                        'Este site bloqueia recorte direto por CORS. Salvando a URL original — para aplicar zoom/posição nela, baixe a imagem e envie pelo botão acima.',
                    );
                }
            }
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
                    maxWidth: 500,
                    maxHeight: '92vh',
                    overflowY: 'auto',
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

                {/* Prévia interativa (arrastar para reposicionar + zoom) */}
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginBottom: 14 }}>
                    <div
                        onPointerDown={handlePointerDown}
                        onPointerMove={handlePointerMove}
                        onPointerUp={handlePointerUp}
                        onPointerCancel={handlePointerUp}
                        title={fonteImg ? 'Arraste para ajustar o enquadramento da foto' : undefined}
                        style={{
                            width: PREVIEW_SIZE,
                            height: PREVIEW_SIZE,
                            borderRadius: 12,
                            border: '2px solid #d4af37',
                            background: '#11131b',
                            overflow: 'hidden',
                            position: 'relative',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            cursor: fonteImg ? (arrastando ? 'grabbing' : 'grab') : 'default',
                            userSelect: 'none',
                            touchAction: 'none',
                        }}
                    >
                        {fonteImg ? (
                            <img
                                ref={imgRef}
                                src={fonteImg}
                                alt={nomePersonagem}
                                crossOrigin={fonteImg.startsWith('data:') ? undefined : 'anonymous'}
                                draggable={false}
                                onLoad={(e) => {
                                    const el = e.currentTarget;
                                    setNatSize({ w: el.naturalWidth, h: el.naturalHeight });
                                    setErro(null);
                                }}
                                onError={() => {
                                    // Tenta sem crossOrigin caso o servidor rejeite cabeçalho CORS
                                    if (imgRef.current && imgRef.current.crossOrigin) {
                                        imgRef.current.removeAttribute('crossorigin');
                                        imgRef.current.src = fonteImg;
                                        return;
                                    }
                                    setErro('Não foi possível carregar a imagem desta URL.');
                                }}
                                style={{
                                    position: 'absolute',
                                    left: '50%',
                                    top: '50%',
                                    width: natSize.w ? `${renderW}px` : '100%',
                                    height: natSize.h ? `${renderH}px` : '100%',
                                    objectFit: natSize.w ? undefined : 'cover',
                                    transform: `translate(calc(-50% + ${offsetX}px), calc(-50% + ${offsetY}px))`,
                                    pointerEvents: 'none',
                                }}
                            />
                        ) : (
                            <T20Icon name="usuario" size={64} color="#475569" />
                        )}
                    </div>
                    {fonteImg && (
                        <div style={{ fontSize: '0.73rem', color: '#94a3b8', marginTop: 6 }}>
                            Arraste a imagem acima ou use os controles abaixo para enquadrar
                        </div>
                    )}
                </div>

                {/* Controles de Zoom e Posição */}
                {fonteImg && (
                    <div
                        style={{
                            background: '#12141e',
                            border: '1px solid #2b3148',
                            borderRadius: 8,
                            padding: '10px 12px',
                            marginBottom: 14,
                            display: 'flex',
                            flexDirection: 'column',
                            gap: 8,
                        }}
                    >
                        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                            <span style={{ fontSize: '0.76rem', color: '#cbd5e1', width: 68 }}>Zoom ({zoom.toFixed(1)}×)</span>
                            <input
                                type="range"
                                min={1}
                                max={3}
                                step={0.05}
                                value={zoom}
                                onChange={(e) => setZoom(Number(e.target.value))}
                                style={{ flex: 1, accentColor: '#d4af37' }}
                            />
                            <button
                                type="button"
                                onClick={resetarAjuste}
                                style={{
                                    padding: '3px 8px',
                                    borderRadius: 4,
                                    border: '1px solid #475569',
                                    background: 'transparent',
                                    color: '#cbd5e1',
                                    fontSize: '0.72rem',
                                    cursor: 'pointer',
                                }}
                            >
                                Centralizar
                            </button>
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
                            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.74rem', color: '#94a3b8' }}>
                                <span>Lados</span>
                                <input
                                    type="range"
                                    min={-maxOffsetX}
                                    max={maxOffsetX}
                                    step={1}
                                    value={clamp(offsetX, maxOffsetX)}
                                    onChange={(e) => setOffsetX(Number(e.target.value))}
                                    style={{ flex: 1, accentColor: '#d4af37' }}
                                />
                            </label>
                            <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.74rem', color: '#94a3b8' }}>
                                <span>Altura</span>
                                <input
                                    type="range"
                                    min={-maxOffsetY}
                                    max={maxOffsetY}
                                    step={1}
                                    value={clamp(offsetY, maxOffsetY)}
                                    onChange={(e) => setOffsetY(Number(e.target.value))}
                                    style={{ flex: 1, accentColor: '#d4af37' }}
                                />
                            </label>
                        </div>
                    </div>
                )}

                {/* Upload do computador */}
                <div style={{ marginBottom: 12 }}>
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
                            fontSize: '0.85rem',
                            cursor: processando ? 'wait' : 'pointer',
                        }}
                    >
                        {processando ? 'Processando imagem...' : 'Enviar imagem do computador (PNG / JPG / WebP)'}
                    </button>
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
                    {fonteImg ? (
                        <button
                            type="button"
                            onClick={() => {
                                setFonteImg('');
                                setUrlInput('');
                                resetarAjuste();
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
