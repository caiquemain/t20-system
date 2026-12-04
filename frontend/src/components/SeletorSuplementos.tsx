import React from 'react';
import {
    FONTE_LIVRO_BASICO,
    SUPLEMENTOS_OFICIAIS,
    TODOS_SUPLEMENTOS_IDS,
} from '../utils/suplementos';

interface SeletorSuplementosProps {
    suplementosAtivos?: string[] | null;
    onChange: (novos: string[]) => void;
    titulo?: string;
    compacto?: boolean;
}

export const SeletorSuplementos: React.FC<SeletorSuplementosProps> = ({
    suplementosAtivos,
    onChange,
    titulo = 'LIVROS PERMITIDOS NA FICHA',
    compacto = false,
}) => {
    const ativos =
        suplementosAtivos && suplementosAtivos.length > 0
            ? suplementosAtivos
            : TODOS_SUPLEMENTOS_IDS;

    const extras = ativos.filter((id) => !TODOS_SUPLEMENTOS_IDS.includes(id));

    const toggleSuplemento = (id: string) => {
        if (id === FONTE_LIVRO_BASICO) return;
        const existe = ativos.includes(id);
        const oficiaisAtuais = ativos.filter((s) => TODOS_SUPLEMENTOS_IDS.includes(s));
        const novosOficiais = existe
            ? oficiaisAtuais.filter((s) => s !== id)
            : [...oficiaisAtuais, id];
        if (!novosOficiais.includes(FONTE_LIVRO_BASICO)) {
            novosOficiais.unshift(FONTE_LIVRO_BASICO);
        }
        onChange([...novosOficiais, ...extras]);
    };

    const selecionarSoBasico = () => {
        onChange([FONTE_LIVRO_BASICO, ...extras]);
    };

    const selecionarTodos = () => {
        onChange([...TODOS_SUPLEMENTOS_IDS, ...extras]);
    };

    const qtdOficiaisAtivos = SUPLEMENTOS_OFICIAIS.filter((s) => ativos.includes(s.id)).length;

    return (
        <div
            style={{
                padding: compacto ? '10px 12px' : '12px 14px',
                background: 'rgba(22, 24, 41, 0.7)',
                border: '1px solid #32385a',
                borderRadius: 10,
                fontFamily: "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
                textTransform: 'none',
            }}
        >
            <div
                style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: 8,
                    marginBottom: 8,
                }}
            >
                <div
                    style={{
                        fontSize: '0.75rem',
                        color: '#94a3b8',
                        fontWeight: 600,
                        letterSpacing: '0.03em',
                    }}
                >
                    {titulo} ({qtdOficiaisAtivos}/{SUPLEMENTOS_OFICIAIS.length})
                </div>
                <div style={{ display: 'flex', gap: 6 }}>
                    <button
                        type="button"
                        onClick={selecionarSoBasico}
                        style={{
                            fontSize: '0.7rem',
                            padding: '2px 8px',
                            borderRadius: 4,
                            cursor: 'pointer',
                            border: `1px solid ${qtdOficiaisAtivos === 1 ? '#b71c1c' : '#334155'}`,
                            background: qtdOficiaisAtivos === 1 ? 'rgba(183, 28, 28, 0.28)' : 'transparent',
                            color: qtdOficiaisAtivos === 1 ? '#fecaca' : '#94a3b8',
                            fontWeight: 600,
                        }}
                    >
                        Só JdA
                    </button>
                    <button
                        type="button"
                        onClick={selecionarTodos}
                        style={{
                            fontSize: '0.7rem',
                            padding: '2px 8px',
                            borderRadius: 4,
                            cursor: 'pointer',
                            border: `1px solid ${qtdOficiaisAtivos === SUPLEMENTOS_OFICIAIS.length ? '#3b82f6' : '#334155'}`,
                            background:
                                qtdOficiaisAtivos === SUPLEMENTOS_OFICIAIS.length
                                    ? 'rgba(59, 130, 246, 0.22)'
                                    : 'transparent',
                            color:
                                qtdOficiaisAtivos === SUPLEMENTOS_OFICIAIS.length
                                    ? '#bfdbfe'
                                    : '#94a3b8',
                            fontWeight: 600,
                        }}
                    >
                        Todos
                    </button>
                </div>
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {SUPLEMENTOS_OFICIAIS.map((sup) => {
                    const ativo = ativos.includes(sup.id);
                    return (
                        <button
                            key={sup.id}
                            type="button"
                            disabled={sup.basico}
                            onClick={() => toggleSuplemento(sup.id)}
                            style={{
                                fontSize: '0.76rem',
                                padding: '4px 10px',
                                borderRadius: 999,
                                cursor: sup.basico ? 'default' : 'pointer',
                                border: `1px solid ${ativo ? sup.cor : '#334155'}`,
                                background: ativo ? `${sup.cor}38` : 'transparent',
                                color: ativo ? '#f8fafc' : '#64748b',
                                fontWeight: ativo ? 700 : 500,
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 5,
                                opacity: sup.basico ? 0.9 : 1,
                            }}
                            title={
                                sup.basico
                                    ? 'Livro básico sempre ativo'
                                    : ativo
                                      ? `Clique para ocultar conteúdo de ${sup.nome}`
                                      : `Clique para liberar conteúdo de ${sup.nome}`
                            }
                        >
                            <span>{ativo ? '✓' : '+'}</span>
                            <span>{sup.nome}</span>
                        </button>
                    );
                })}
            </div>
        </div>
    );
};
