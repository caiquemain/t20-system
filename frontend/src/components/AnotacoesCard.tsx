import React, { useEffect, useState } from 'react';
import { T20Icon } from './T20Icon';

interface AnotacoesCardProps {
    anotacoes: string;
    onSalvar: (novoTexto: string) => void;
}

export const AnotacoesCard: React.FC<AnotacoesCardProps> = ({ anotacoes, onSalvar }) => {
    const [expandido, setExpandido] = useState<boolean>(() => Boolean(anotacoes && anotacoes.trim().length > 0));
    const [rascunho, setRascunho] = useState(anotacoes || '');
    const [statusSalvo, setStatusSalvo] = useState<'idle' | 'editando' | 'salvo'>('idle');

    useEffect(() => {
        setRascunho(anotacoes || '');
    }, [anotacoes]);

    const persistir = (texto: string) => {
        if (texto === (anotacoes || '')) {
            setStatusSalvo('idle');
            return;
        }
        onSalvar(texto);
        setStatusSalvo('salvo');
        window.setTimeout(() => setStatusSalvo('idle'), 2000);
    };

    const linhasResumo = (rascunho || '').trim().split('\n').filter(Boolean).length;

    return (
        <div className="card-dark" style={{ marginTop: 15 }}>
            <div
                onClick={() => setExpandido((v) => !v)}
                style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    cursor: 'pointer',
                    userSelect: 'none',
                    marginBottom: expandido ? 10 : 0,
                }}
            >
                <h3
                    className="section-title"
                    style={{
                        margin: 0,
                        borderBottom: 'none',
                        paddingBottom: 0,
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: 8,
                    }}
                >
                    <T20Icon name="nota" size={16} color="#ffd700" />
                    ANOTAÇÕES DE SESSÃO
                    {!expandido && linhasResumo > 0 && (
                        <span
                            style={{
                                fontSize: '0.72rem',
                                fontWeight: 500,
                                color: '#94a3b8',
                                textTransform: 'none',
                                marginLeft: 4,
                            }}
                        >
                            ({linhasResumo} {linhasResumo === 1 ? 'linha' : 'linhas'})
                        </span>
                    )}
                </h3>
                <div style={{ display: 'inline-flex', alignItems: 'center', gap: 10 }}>
                    {statusSalvo === 'salvo' && (
                        <span style={{ fontSize: '0.74rem', color: '#81c784', fontWeight: 600 }}>
                            Salvo
                        </span>
                    )}
                    {statusSalvo === 'editando' && (
                        <span style={{ fontSize: '0.74rem', color: '#ffd700' }}>
                            Editando…
                        </span>
                    )}
                    <span style={{ fontSize: '0.78rem', color: '#94a3b8' }}>
                        {expandido ? 'Recolher ▲' : 'Abrir ▼'}
                    </span>
                </div>
            </div>

            {expandido && (
                <div>
                    <textarea
                        value={rascunho}
                        onChange={(e) => {
                            setRascunho(e.target.value);
                            setStatusSalvo('editando');
                        }}
                        onBlur={() => persistir(rascunho)}
                        placeholder="Anote pistas da campanha, NPCs, objetivos, itens emprestados ou lembretes de combate… (salvo automaticamente e incluído na ficha .odt)"
                        rows={5}
                        style={{
                            width: '100%',
                            boxSizing: 'border-box',
                            background: '#12131a',
                            color: '#e2e8f0',
                            border: '1px solid #334155',
                            borderRadius: 6,
                            padding: '10px 12px',
                            fontSize: '0.86rem',
                            lineHeight: 1.5,
                            resize: 'vertical',
                            fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
                        }}
                    />
                    <div
                        style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            marginTop: 6,
                            fontSize: '0.73rem',
                            color: '#64748b',
                        }}
                    >
                        <span>Sincronizado com a aba Descrição e exportado no ODT/PDF.</span>
                        <span>{rascunho.length} caracteres</span>
                    </div>
                </div>
            )}
        </div>
    );
};
