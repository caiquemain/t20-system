import { useState } from 'react';
import { SelectionModal } from '../SelectionModal';
import { T20Icon } from '../../T20Icon';
import { entidadePermitidaPorSuplementos } from '../../../utils/suplementos';
import type { WizardStepProps } from '../../../types/wizard';

export function StepClasse({ ficha, updateFicha, listaClasses, dadosClasses, dadosHabilidadesClasse }: WizardStepProps) {
    const [modalAberto, setModalAberto] = useState(false);
    const classeNome = ficha.classes[0]?.nome || '';
    const nivel = Math.max(1, Number(ficha.classes[0]?.nivel || 1), Number(ficha.cabecalho?.nivel_total || 1));
    const dados = dadosClasses[classeNome];
    const classeBase = dados?.variante_de || '';

    const habilidadesAutomaticas = Object.values(dadosHabilidadesClasse || {})
        .filter((h: any) => {
            const mesmaClasse = h.classe === classeNome || (classeBase && h.classe === classeBase);
            if (!mesmaClasse) return false;
            const tipo = (h.tipo || '').toString();
            if (tipo.includes('Poder de')) return false;
            const nvHab = Number(h.nivel || 1);
            return nvHab <= nivel;
        })
        .sort((a: any, b: any) => Number(a.nivel || 1) - Number(b.nivel || 1));

    return (
        <div>
            <h2 style={{ color: '#ffd700', marginBottom: '20px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="classe" size={22} /> Passo 3: Classe
            </h2>
            <p style={{ color: '#aaa', marginBottom: '30px' }}>
                Escolha sua classe e o nível inicial do personagem.
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 16, maxWidth: 700 }}>
                <div
                    onClick={() => setModalAberto(true)}
                    style={{ background: '#1a1a1a', border: '1px solid #444', borderRadius: 10, padding: '16px 20px', cursor: 'pointer', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
                >
                    <div>
                        <div style={{ fontSize: '0.8rem', color: '#888', marginBottom: 4 }}>CLASSE</div>
                        <div style={{ fontSize: '1.1rem', color: '#fff' }}>{classeNome || 'Escolher classe...'}</div>
                    </div>
                    <span style={{ color: '#ffd700', fontSize: '1.2rem' }}>▸</span>
                </div>

                <div style={{ display: 'flex', gap: 16, flexWrap: 'wrap', alignItems: 'flex-end' }}>
                    <div style={{ width: 180 }}>
                        <label style={{ display: 'block', marginBottom: 8, color: '#ccc' }}>Nível Inicial</label>
                        <input
                            type="number" min={1} max={20} value={nivel}
                            onChange={e => {
                                const novoNivel = Math.min(20, Math.max(1, parseInt(e.target.value) || 1));
                                const nc = [...ficha.classes];
                                nc[0] = { ...nc[0], nivel: novoNivel };
                                updateFicha(
                                    {
                                        classes: nc,
                                        cabecalho: { ...ficha.cabecalho, nivel_total: novoNivel },
                                    },
                                    true,
                                );
                            }}
                            style={{ width: '100%', padding: 12, background: '#1a1a1a', border: '1px solid #555', borderRadius: 8, color: '#fff', fontSize: '1rem' }}
                        />
                    </div>

                    {classeNome === 'Arcanista' && (
                        <div style={{ flex: 1, minWidth: 240 }}>
                            <label style={{ display: 'block', marginBottom: 8, color: '#ce93d8', fontWeight: 'bold' }}>
                                Caminho do Arcanista
                            </label>
                            <div style={{ display: 'flex', gap: 8 }}>
                                {(['Bruxo', 'Feiticeiro', 'Mago'] as const).map(cam => {
                                    const ativo = (ficha.classes[0]?.subclasse || '') === cam;
                                    return (
                                        <button
                                            key={cam}
                                            type="button"
                                            onClick={() => {
                                                const nc = [...ficha.classes];
                                                nc[0] = { ...nc[0], subclasse: cam };
                                                updateFicha({ classes: nc }, true);
                                            }}
                                            style={{
                                                flex: 1,
                                                padding: '10px 12px',
                                                borderRadius: 8,
                                                border: ativo ? '2px solid #ce93d8' : '1px solid #444',
                                                background: ativo ? 'rgba(156, 39, 176, 0.22)' : '#1a1a1a',
                                                color: ativo ? '#fff' : '#bbb',
                                                fontWeight: ativo ? 'bold' : 'normal',
                                                cursor: 'pointer',
                                            }}
                                        >
                                            {cam}
                                        </button>
                                    );
                                })}
                            </div>
                        </div>
                    )}
                </div>
            </div>

            {dados && (
                <div style={{ marginTop: 26, background: '#1a1a1a', border: '1px solid #333', borderRadius: 10, padding: 20, maxWidth: 700 }}>
                    <h3 style={{ color: '#ffd700', marginTop: 0 }}>
                        {classeNome}{ficha.classes[0]?.subclasse ? ` (${ficha.classes[0].subclasse})` : ''}
                    </h3>
                    {dados.descricao && <p style={{ color: '#bbb', fontSize: '0.9rem', lineHeight: 1.5, fontFamily: "system-ui, sans-serif", textTransform: 'none' }}>{dados.descricao}</p>}
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(125px, 1fr))', gap: 10, marginTop: 16 }}>
                        <div style={{ background: '#252525', borderRadius: 8, padding: 12, textAlign: 'center' }}>
                            <div style={{ color: '#888', fontSize: '0.75rem' }}>PV INICIAL</div>
                            <div style={{ color: '#4caf50', fontSize: '1.3rem', fontWeight: 'bold' }}>{dados.pv_inicial}</div>
                        </div>
                        <div style={{ background: '#252525', borderRadius: 8, padding: 12, textAlign: 'center' }}>
                            <div style={{ color: '#888', fontSize: '0.75rem' }}>PV / NÍVEL</div>
                            <div style={{ color: '#4caf50', fontSize: '1.3rem', fontWeight: 'bold' }}>+{dados.pv_nivel}</div>
                        </div>
                        <div style={{ background: '#252525', borderRadius: 8, padding: 12, textAlign: 'center' }}>
                            <div style={{ color: '#888', fontSize: '0.75rem' }}>PM INICIAL</div>
                            <div style={{ color: '#2196f3', fontSize: '1.3rem', fontWeight: 'bold' }}>{dados.pm_inicial}</div>
                        </div>
                        <div style={{ background: '#252525', borderRadius: 8, padding: 12, textAlign: 'center' }}>
                            <div style={{ color: '#888', fontSize: '0.75rem' }}>PM / NÍVEL</div>
                            <div style={{ color: '#2196f3', fontSize: '1.3rem', fontWeight: 'bold' }}>+{dados.pm_nivel}</div>
                        </div>
                        <div style={{ background: '#252525', borderRadius: 8, padding: 12, textAlign: 'center' }}>
                            <div style={{ color: '#888', fontSize: '0.75rem' }}>ATRIBUTO PM</div>
                            <div style={{ color: '#ffd700', fontSize: '1.3rem', fontWeight: 'bold', textTransform: 'uppercase' }}>{dados.pm_atributo || '—'}</div>
                        </div>
                    </div>
                    {ficha.status?.proficiencias && (
                        <div style={{ marginTop: 14, fontSize: '0.82rem', color: '#94a3b8', fontFamily: "system-ui, sans-serif", textTransform: 'none' }}>
                            <strong style={{ color: '#cbd5e1' }}>Proficiências:</strong> {Array.isArray(ficha.status.proficiencias) ? ficha.status.proficiencias.join(', ') : ficha.status.proficiencias}
                        </div>
                    )}
                    {habilidadesAutomaticas.length > 0 && (
                        <div style={{ marginTop: 16, paddingTop: 14, borderTop: '1px solid #2c2c2c', fontFamily: "system-ui, sans-serif", textTransform: 'none' }}>
                            <div style={{ fontSize: '0.8rem', color: '#ffd700', fontWeight: 700, marginBottom: 8 }}>
                                Habilidades de Classe desbloqueadas até o Nível {nivel}
                            </div>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                                {habilidadesAutomaticas.map((h: any, idx: number) => (
                                    <span
                                        key={`${h.nome}-${idx}`}
                                        title={h.descricao || ''}
                                        style={{ fontSize: '0.78rem', padding: '4px 9px', borderRadius: 6, background: '#252525', border: '1px solid #3a3a3a', color: '#e2e8f0' }}
                                    >
                                        <strong style={{ color: '#ffd700' }}>Nv {h.nivel || 1}</strong> · {h.nome}
                                    </span>
                                ))}
                            </div>
                            {nivel >= 2 && (
                                <p style={{ margin: '10px 0 0 0', fontSize: '0.8rem', color: '#80deea' }}>
                                    ✓ No nível {nivel} você libera <strong>{nivel - 1} slot(s) de Poder de Classe ou Geral</strong> no Passo 5 (Poderes).
                                </p>
                            )}
                        </div>
                    )}
                </div>
            )}

            <SelectionModal
                isOpen={modalAberto}
                onClose={() => setModalAberto(false)}
                title="Escolha sua Classe"
                icon="classe"
                selected={classeNome}
                items={listaClasses
                    .filter(c => entidadePermitidaPorSuplementos(dadosClasses[c]?.fonte, ficha.suplementos_ativos))
                    .map(c => ({
                        nome: c,
                        descricao: dadosClasses[c]?.descricao,
                        fonte: dadosClasses[c]?.fonte || 'T20 JdA',
                        tags: [`PV ${dadosClasses[c]?.pv_inicial}`, `PM ${dadosClasses[c]?.pm_inicial}`],
                    }))}
                onSelect={nome => {
                    const nc = [...ficha.classes];
                    nc[0] = { ...nc[0], nome: nome, subclasse: undefined };
                    updateFicha({ classes: nc, pericias: {} }, true);
                }}
            />
        </div>
    );
}