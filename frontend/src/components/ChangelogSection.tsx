import { useState } from 'react';
import { CHANGELOG, type TipoMudanca } from '../data/changelog';
import { T20Icon } from './T20Icon';

const BADGE_STYLE: Record<TipoMudanca, { label: string; bg: string; border: string; color: string }> = {
    novidade: { label: 'NOVIDADE', bg: 'rgba(255, 215, 0, 0.14)', border: '#ffd700', color: '#ffd700' },
    correcao: { label: 'CORREÇÃO', bg: 'rgba(129, 199, 132, 0.14)', border: '#66bb6a', color: '#81c784' },
    melhoria: { label: 'MELHORIA', bg: 'rgba(100, 181, 246, 0.14)', border: '#42a5f5', color: '#90caf9' },
};

export function ChangelogSection() {
    const [abertas, setAbertas] = useState<Record<string, boolean>>({
        [CHANGELOG[0].versao]: true,
    });

    const alternar = (versao: string) =>
        setAbertas(prev => ({ ...prev, [versao]: !prev[versao] }));

    return (
        <section id="changelog-section" style={{ marginTop: 40, marginBottom: 40 }}>
            <h2
                style={{
                    color: '#ccc',
                    marginBottom: '15px',
                    fontSize: '1.1rem',
                    borderBottom: '1px solid #333',
                    paddingBottom: '10px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                }}
            >
                <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                    <T20Icon name="pergaminho" size={18} color="#ffd700" />
                    Novidades &amp; Changelog
                </span>
                <span
                    style={{
                        fontFamily: 'var(--font-leitura)',
                        fontSize: '0.75rem',
                        color: '#ffd700',
                        background: 'rgba(255, 215, 0, 0.12)',
                        border: '1px solid rgba(255, 215, 0, 0.45)',
                        borderRadius: 999,
                        padding: '2px 10px',
                        fontWeight: 600,
                    }}
                >
                    Atual: {CHANGELOG[0].versao}
                </span>
            </h2>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {CHANGELOG.map((rel, idx) => {
                    const aberta = Boolean(abertas[rel.versao]);
                    return (
                        <div
                            key={rel.versao}
                            style={{
                                background: '#1e1e24',
                                border: idx === 0 ? '1px solid rgba(255, 215, 0, 0.4)' : '1px solid #30303a',
                                borderRadius: 10,
                                overflow: 'hidden',
                            }}
                        >
                            <button
                                type="button"
                                onClick={() => alternar(rel.versao)}
                                style={{
                                    width: '100%',
                                    background: 'transparent',
                                    border: 'none',
                                    padding: '14px 18px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'space-between',
                                    gap: 12,
                                    cursor: 'pointer',
                                    textAlign: 'left',
                                    color: '#f1f5f9',
                                }}
                            >
                                <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 10 }}>
                                    <span
                                        style={{
                                            fontFamily: 'var(--font-leitura)',
                                            fontWeight: 700,
                                            fontSize: '0.82rem',
                                            color: idx === 0 ? '#14110f' : '#ffd700',
                                            background: idx === 0 ? '#ffd700' : 'rgba(255,215,0,0.12)',
                                            padding: '2px 8px',
                                            borderRadius: 6,
                                        }}
                                    >
                                        {rel.versao}
                                    </span>
                                    <span style={{ fontFamily: 'var(--font-leitura)', fontSize: '0.8rem', color: '#94a3b8' }}>
                                        {rel.data}
                                    </span>
                                    <span style={{ fontFamily: 'var(--font-leitura)', fontSize: '0.92rem', fontWeight: 600, color: '#e2e8f0' }}>
                                        {rel.destaque}
                                    </span>
                                </div>
                                <span style={{ fontFamily: 'var(--font-leitura)', color: '#94a3b8', fontSize: '0.85rem', flexShrink: 0 }}>
                                    {aberta ? '▾' : '▸'}
                                </span>
                            </button>

                            {aberta && (
                                <ul
                                    style={{
                                        listStyle: 'none',
                                        margin: 0,
                                        padding: '4px 18px 16px 18px',
                                        borderTop: '1px solid #2b2b36',
                                        display: 'flex',
                                        flexDirection: 'column',
                                        gap: 10,
                                    }}
                                >
                                    {rel.itens.map((item, i) => {
                                        const st = BADGE_STYLE[item.tipo];
                                        return (
                                            <li
                                                key={i}
                                                style={{
                                                    display: 'flex',
                                                    alignItems: 'flex-start',
                                                    gap: 10,
                                                    fontSize: '0.86rem',
                                                    lineHeight: 1.45,
                                                    color: '#cbd5e1',
                                                }}
                                            >
                                                <span
                                                    style={{
                                                        fontFamily: 'var(--font-leitura)',
                                                        fontSize: '0.66rem',
                                                        fontWeight: 700,
                                                        letterSpacing: '0.04em',
                                                        color: st.color,
                                                        background: st.bg,
                                                        border: `1px solid ${st.border}`,
                                                        borderRadius: 4,
                                                        padding: '2px 6px',
                                                        marginTop: 2,
                                                        flexShrink: 0,
                                                        minWidth: 72,
                                                        textAlign: 'center',
                                                    }}
                                                >
                                                    {st.label}
                                                </span>
                                                <div>
                                                    <strong style={{ color: '#f8fafc' }}>{item.titulo}:</strong>{' '}
                                                    <span>{item.detalhe}</span>
                                                </div>
                                            </li>
                                        );
                                    })}
                                </ul>
                            )}
                        </div>
                    );
                })}
            </div>
        </section>
    );
}
