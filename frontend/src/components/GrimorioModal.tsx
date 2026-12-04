import React, { useState, useEffect } from 'react';
import type { Magia } from '../types';
import { getSchoolColor, getCircleColor, getTypeColor } from '../utils/magicUtils';
import { T20Icon } from './T20Icon';
import { entidadePermitidaPorSuplementos } from '../utils/suplementos';
import { useEscapeKey } from '../hooks/useEscapeKey';

interface GrimorioModalProps {
    ficha?: any;
    isOpen: boolean;
    onClose: () => void;
    onAddMagia: (magia: Magia) => void;
    dadosMagias: Record<string, Magia>;
    magiasConhecidas: Magia[];
    pmAtual: number;
    pmMaximo: number;
    circuloMaximo: number;      // trava de círculo (backend)
    limiteMagias: number | null; // trava de quantidade (backend)
}

export const GrimorioModal: React.FC<GrimorioModalProps> = ({
    ficha, isOpen, onClose, onAddMagia,
    dadosMagias, limiteMagias, magiasConhecidas, pmAtual, pmMaximo, circuloMaximo
}) => {
    const [busca, setBusca] = useState('');
    const [filtroCirculo, setFiltroCirculo] = useState<number | 'todos'>('todos');
    const [filtroTipo, setFiltroTipo] = useState<string>('todos');
    const [filtroAcessiveis, setFiltroAcessiveis] = useState<boolean>(false);
    const [magiaSelecionada, setMagiaSelecionada] = useState<Magia | null>(null);

    useEscapeKey(isOpen, onClose);

    useEffect(() => {
        if (!isOpen) {
            setBusca('');
            setFiltroCirculo('todos');
            setFiltroTipo('todos');
            setFiltroAcessiveis(false);
            setMagiaSelecionada(null);
        }
    }, [isOpen]);

    if (!isOpen) return null;

    const circuloAtual = typeof circuloMaximo === 'number' ? circuloMaximo : 0;

    // Magias escolhidas manualmente (as de habilidades não consomem slot)
    const magiasManuais = magiasConhecidas.filter(
        m => !String((m as any).fonte || '').startsWith('Habilidade:')
    );
    const limiteAtingido =
        limiteMagias !== null && limiteMagias !== undefined &&
        magiasManuais.length >= limiteMagias;

    // Trava T20 por círculo/nível: ex. Frade nv 6 libera 2º círculo no nv 5 → máx 2 magias de 2º círculo
    const limitesPorCirculo: Record<string, number> = ficha?.combate?.limite_magias_por_circulo || {};
    const motivoBloqueioCotaCirculo = (circulo: number): string | null => {
        if (circulo < 2) return null;
        for (let c = 2; c <= circulo; c++) {
            const maxC = limitesPorCirculo[String(c)] ?? (limitesPorCirculo as any)[c];
            if (typeof maxC === 'number') {
                const atuaisC = magiasManuais.filter(m => (m.circulo || 1) >= c).length;
                if (atuaisC >= maxC) {
                    return `Limite de magias de ${c}º círculo ou maior atingido para o seu nível (${atuaisC}/${maxC}). As demais magias aprendidas antes de liberar o ${c}º círculo precisam ser de círculo inferior.`;
                }
            }
        }
        return null;
    };

    // Regra oficial: Feiticeiro de Linhagem Abençoada (Deuses de Arton, p. 33)
    const habLinhagemAbencoada = (ficha?.habilidades || []).find(
        (h: any) => (h.nome || '').trim().toLowerCase() === 'linhagem abençoada'
    );
    const circulosDivinosAbencoado: number[] | null = habLinhagemAbencoada
        ? (
            Array.isArray(habLinhagemAbencoada.efeitos?.circulos_divinos_feiticeiro)
                ? habLinhagemAbencoada.efeitos.circulos_divinos_feiticeiro
                : (ficha?.habilidades || []).some((h: any) => h.nome === 'Herança Superior')
                    ? [1, 2, 3, 4, 5]
                    : (ficha?.habilidades || []).some((h: any) => h.nome === 'Herança Aprimorada')
                        ? [1, 2, 3]
                        : [1]
        )
        : null;
    const maxCirculoDivinoAbencoado = circulosDivinosAbencoado ? Math.max(...circulosDivinosAbencoado) : 0;

    const motivoBloqueioDivinaAbencoado = (m: Magia): string | null => {
        if (!circulosDivinosAbencoado) return null;
        const tipoM = (m.tipo || 'Universal').toLowerCase();
        if (tipoM !== 'divina') return null;
        const circ = m.circulo || 1;
        if (!circulosDivinosAbencoado.includes(circ)) {
            const req = circ <= 3 ? 'Herança Aprimorada' : 'Herança Superior';
            return `Linhagem Abençoada permite magias divinas até o ${maxCirculoDivinoAbencoado}º círculo. Para aprender ${m.nome} (${circ}º círculo divina), é necessário o poder ${req}.`;
        }
        return null;
    };

    const todasMagias = Object.values(dadosMagias);
    const magiasFiltradas = todasMagias.filter(m => {
        if (!entidadePermitidaPorSuplementos((m as any).fonte, ficha?.suplementos_ativos)) return false;
        const matchNome = m.nome.toLowerCase().includes(busca.toLowerCase());
        const matchCirculo = filtroCirculo === 'todos' || m.circulo === filtroCirculo;
        const tipoAtual = m.tipo || 'Universal';
        const matchTipo =
            filtroTipo === 'todos'
                ? true
                : filtroTipo === 'Universal'
                    ? tipoAtual === 'Universal'
                    : tipoAtual === filtroTipo || tipoAtual === 'Universal';
        const naoConhecida = !magiasConhecidas.some(k => k.nome === m.nome);
        const acessivel = !filtroAcessiveis || (
            (m.circulo || 1) <= circuloAtual
            && !motivoBloqueioCotaCirculo(m.circulo || 1)
            && !motivoBloqueioDivinaAbencoado(m)
        );
        return matchNome && matchCirculo && matchTipo && naoConhecida && acessivel;
    }).sort((a, b) => a.circulo - b.circulo || a.nome.localeCompare(b.nome));

    const handleAprender = () => {
        if (!magiaSelecionada) return;
        const circulo = magiaSelecionada.circulo || 1;
        if (circulo > circuloAtual) {
            alert(`${magiaSelecionada.nome} é uma magia de ${circulo}º círculo.\nSeu círculo máximo atual é ${circuloAtual}º (definido pela sua classe e nível).`);
            return;
        }
        const erroDivina = motivoBloqueioDivinaAbencoado(magiaSelecionada);
        if (erroDivina) {
            alert(erroDivina);
            return;
        }
        const erroCota = motivoBloqueioCotaCirculo(circulo);
        if (erroCota) {
            alert(erroCota);
            return;
        }
        if (limiteAtingido) {
            alert(`Você já conhece o máximo de magias para o seu nível (${limiteMagias}).\nNovas magias vêm com subida de nível ou poderes como Conhecimento Mágico.`);
            return;
        }
        onAddMagia(magiaSelecionada);
        setMagiaSelecionada(null);
    };

    const erroDivinaSelecionada = magiaSelecionada ? motivoBloqueioDivinaAbencoado(magiaSelecionada) : null;
    const erroCotaSelecionada = magiaSelecionada ? motivoBloqueioCotaCirculo(magiaSelecionada.circulo || 1) : null;
    const magiaEhIlegal = !!magiaSelecionada && (
        (magiaSelecionada.circulo || 1) > circuloAtual
        || Boolean(erroCotaSelecionada)
        || Boolean(erroDivinaSelecionada)
    );
    const botaoBloqueado = !magiaSelecionada || magiaEhIlegal || limiteAtingido;
    const selectedTypeColor = getTypeColor(magiaSelecionada?.tipo);
    const selectedSchoolColor = getSchoolColor(magiaSelecionada?.escola);

    return (
        <div className="modal-overlay" style={{ zIndex: 3000 }}>
            <div className="modal-content large" style={{ display: 'flex', flexDirection: 'column', height: '85vh' }}>

                <div className="modal-header">
                    <h3 style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', margin: 0 }}>
                        <T20Icon name="grimorio" size={18} /> Estudo Arcano
                    </h3>
                    <button className="close-btn" onClick={onClose}>&times;</button>
                </div>

                {/* BARRA DE FILTROS */}
                <div style={{ display: 'flex', gap: '10px', padding: '12px 20px', background: '#181818', borderBottom: '1px solid #333', flexWrap: 'wrap', alignItems: 'center' }}>
                    <input
                        className="input-dark"
                        placeholder="Buscar magia..."
                        value={busca}
                        onChange={e => setBusca(e.target.value)}
                        style={{ flex: 1.5, minWidth: 180 }}
                        autoFocus
                    />
                    <select
                        className="input-dark"
                        value={filtroTipo}
                        onChange={e => setFiltroTipo(e.target.value)}
                        style={{ width: '130px' }}
                    >
                        <option value="todos">Todos Tipos</option>
                        <option value="Arcana">Arcana</option>
                        <option value="Divina">Divina</option>
                        <option value="Universal">Universal</option>
                    </select>
                    <select
                        className="input-dark"
                        value={filtroCirculo}
                        onChange={e => setFiltroCirculo(e.target.value === 'todos' ? 'todos' : Number(e.target.value))}
                        style={{ width: '140px' }}
                    >
                        <option value="todos">Todos Círculos</option>
                        {[1, 2, 3, 4, 5].map(c => (
                            <option key={c} value={c}>
                                {c}º Círculo {c > circuloAtual ? '🔒' : ''}
                            </option>
                        ))}
                    </select>
                    <label
                        style={{
                            display: 'flex', alignItems: 'center', gap: 6,
                            color: filtroAcessiveis ? '#4caf50' : '#888',
                            fontSize: '0.85rem', cursor: 'pointer',
                            padding: '6px 12px', borderRadius: 6,
                            background: filtroAcessiveis ? 'rgba(76, 175, 80, 0.15)' : 'transparent',
                            border: `1px solid ${filtroAcessiveis ? '#4caf50' : '#333'}`,
                            userSelect: 'none'
                        }}
                    >
                        <input
                            type="checkbox"
                            checked={filtroAcessiveis}
                            onChange={e => setFiltroAcessiveis(e.target.checked)}
                            style={{ cursor: 'pointer' }}
                        />
                        Só acessíveis
                    </label>
                    {[2, 3, 4, 5].map(c => {
                        const maxC = limitesPorCirculo[String(c)] ?? (limitesPorCirculo as any)[c];
                        if (typeof maxC !== 'number' || c > circuloAtual) return null;
                        const atuaisC = magiasManuais.filter(m => (m.circulo || 1) >= c).length;
                        const cheio = atuaisC >= maxC;
                        return (
                            <span
                                key={c}
                                title={`Máximo de magias de ${c}º círculo ou superior permitidas no seu nível atual`}
                                style={{
                                    fontSize: '0.76rem',
                                    padding: '4px 9px',
                                    borderRadius: 999,
                                    background: cheio ? 'rgba(239, 68, 68, 0.16)' : 'rgba(56, 189, 248, 0.14)',
                                    border: `1px solid ${cheio ? 'rgba(239, 68, 68, 0.45)' : 'rgba(56, 189, 248, 0.35)'}`,
                                    color: cheio ? '#fca5a5' : '#bae6fd',
                                    fontWeight: 600,
                                }}
                            >
                                {c}º+ círc: {atuaisC}/{maxC} {cheio ? '🔒' : ''}
                            </span>
                        );
                    })}
                    {circulosDivinosAbencoado && (
                        <span
                            title="Linhagem Abençoada (Deuses de Arton p. 33): Básica = divinas de 1º círculo; Aprimorada = até 3º; Superior = até 5º."
                            style={{
                                fontSize: '0.76rem',
                                padding: '4px 9px',
                                borderRadius: 999,
                                background: 'rgba(255, 215, 0, 0.14)',
                                border: '1px solid rgba(255, 215, 0, 0.45)',
                                color: '#fde68a',
                                fontWeight: 600,
                            }}
                        >
                            ✨ Abençoada: Divinas até {maxCirculoDivinoAbencoado}º círc.
                        </span>
                    )}
                </div>

                <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>

                    {/* LISTA LATERAL */}
                    <div style={{ flex: 1, overflowY: 'auto', borderRight: '1px solid #333', background: '#121212' }}>
                        {magiasFiltradas.length === 0 ? (
                            <div style={{ padding: 30, textAlign: 'center', color: '#666' }}>Nenhuma magia encontrada.</div>
                        ) : (
                            magiasFiltradas.map(m => {
                                const isSelected = magiaSelecionada?.nome === m.nome;
                                const schoolColor = getSchoolColor(m.escola);
                                const circulo = m.circulo || 1;
                                const travadaCirculo = circulo > circuloAtual || Boolean(motivoBloqueioCotaCirculo(circulo)) || Boolean(motivoBloqueioDivinaAbencoado(m));

                                return (
                                    <div
                                        key={m.nome}
                                        onClick={() => setMagiaSelecionada(m)}
                                        style={{
                                            padding: '10px 15px',
                                            borderBottom: '1px solid #252525',
                                            cursor: 'pointer',
                                            background: isSelected ? '#2e2e2e' : 'transparent',
                                            opacity: travadaCirculo ? 0.5 : 1,
                                            borderLeft: isSelected ? `4px solid ${schoolColor}` : '4px solid transparent',
                                            transition: 'background 0.1s, opacity 0.1s'
                                        }}
                                    >
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                            <span style={{ fontWeight: 'bold', color: isSelected ? (travadaCirculo ? '#888' : '#fff') : (travadaCirculo ? '#777' : '#ccc'), display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                                                {travadaCirculo && <T20Icon name="cadeado" size={13} color="#ff5252" />}{m.nome}
                                            </span>
                                            <span style={{ fontSize: '0.75rem', color: getCircleColor(m.circulo), fontWeight: 'bold' }}>{m.circulo}º</span>
                                        </div>
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 2 }}>
                                            <div style={{ fontSize: '0.75rem', color: schoolColor, textTransform: 'uppercase' }}>
                                                {m.escola}
                                            </div>
                                            {travadaCirculo && (
                                                <span style={{
                                                    fontSize: '0.65rem', color: '#ff5252',
                                                    background: 'rgba(255, 82, 82, 0.1)',
                                                    padding: '1px 6px', borderRadius: 4,
                                                    border: '1px solid rgba(255, 82, 82, 0.3)'
                                                }}>
                                                    Exige {circulo}º
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                );
                            })
                        )}
                    </div>

                    {/* DETALHES (DIREITA) */}
                    <div style={{ flex: 1.6, padding: '25px', overflowY: 'auto', background: '#1a1a1a' }}>
                        {magiaSelecionada ? (
                            <div>
                                {magiaEhIlegal && (
                                    <div style={{
                                        background: 'rgba(255, 82, 82, 0.1)',
                                        border: '1px solid rgba(255, 82, 82, 0.4)',
                                        borderRadius: 8, padding: '12px 16px',
                                        marginBottom: 16, color: '#ff8a80',
                                        display: 'flex', alignItems: 'center', gap: 10
                                    }}>
                                        <T20Icon name="cadeado" size={22} color="#ff5252" />
                                        <div>
                                            <strong style={{ display: 'block', color: '#ff5252' }}>
                                                Magia de {magiaSelecionada.circulo}º círculo indisponível
                                            </strong>
                                            <span style={{ fontSize: '0.85rem', color: '#aaa' }}>
                                                Seu círculo máximo atual é <strong style={{ color: '#ffd700' }}>{circuloAtual}º</strong>.
                                            </span>
                                        </div>
                                    </div>
                                )}

                                {limiteAtingido && (
                                    <div style={{
                                        background: 'rgba(255, 152, 0, 0.1)',
                                        border: '1px solid rgba(255, 152, 0, 0.4)',
                                        borderRadius: 8, padding: '12px 16px',
                                        marginBottom: 16, color: '#ffcc80',
                                        display: 'flex', alignItems: 'center', gap: 10
                                    }}>
                                        <T20Icon name="grimorio" size={22} color="#ff9800" />
                                        <div>
                                            <strong style={{ display: 'block', color: '#ff9800' }}>
                                                Limite de magias conhecidas atingido ({limiteMagias})
                                            </strong>
                                            <span style={{ fontSize: '0.85rem', color: '#aaa' }}>
                                                Você aprende novas magias subindo de nível ou com poderes como Conhecimento Mágico.
                                            </span>
                                        </div>
                                    </div>
                                )}

                                <div style={{ marginBottom: '20px' }}>
                                    <h2 style={{ margin: '0 0 10px 0', color: magiaEhIlegal ? '#888' : '#fff', fontSize: '1.5rem', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                                        {magiaEhIlegal && <T20Icon name="cadeado" size={20} color="#ff5252" />}{magiaSelecionada.nome}
                                    </h2>
                                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                                        <span style={{ background: `${selectedTypeColor}15`, color: selectedTypeColor, border: `1px solid ${selectedTypeColor}60`, padding: '2px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold', textTransform: 'uppercase' }}>{magiaSelecionada.tipo || 'Universal'}</span>
                                        <span style={{ background: 'rgba(156, 39, 176, 0.15)', color: '#ce93d8', border: '1px solid rgba(156, 39, 176, 0.4)', padding: '2px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold' }}>{magiaSelecionada.custo_pm} PM</span>
                                        <span style={{ background: `${selectedSchoolColor}20`, color: selectedSchoolColor, border: `1px solid ${selectedSchoolColor}40`, padding: '2px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold' }}>{magiaSelecionada.escola}</span>
                                        <span style={{ color: getCircleColor(magiaSelecionada.circulo), border: `1px solid ${getCircleColor(magiaSelecionada.circulo)}`, padding: '2px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold' }}>{magiaSelecionada.circulo}º Círculo</span>
                                    </div>
                                </div>

                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px', background: '#222', padding: '15px', borderRadius: '8px', marginBottom: '20px', border: '1px solid #333' }}>
                                    <DetailRow label="Execução" value={magiaSelecionada.execucao} />
                                    <DetailRow label="Alcance" value={magiaSelecionada.alcance} />
                                    <DetailRow label="Duração" value={magiaSelecionada.duracao} />
                                    <DetailRow label="Alvo/Área" value={magiaSelecionada.alvo || magiaSelecionada.alvo_area || '-'} />
                                    <DetailRow label="Resistência" value={magiaSelecionada.resistencia || '-'} />
                                </div>
                                <div style={{ color: '#ddd', lineHeight: '1.6', whiteSpace: 'pre-wrap', fontSize: '0.95rem', borderLeft: `2px solid ${selectedTypeColor}80`, paddingLeft: '15px' }}>
                                    {magiaSelecionada.descricao}
                                </div>

                                {magiaSelecionada.aprimoramentos && magiaSelecionada.aprimoramentos.length > 0 && (
                                    <div style={{ marginTop: '25px' }}>
                                        <h4 style={{ color: '#aaa', fontSize: '0.85rem', textTransform: 'uppercase', borderBottom: '1px solid #333', paddingBottom: '5px', marginBottom: '10px' }}>Aprimoramentos</h4>
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                            {magiaSelecionada.aprimoramentos.map((ap, idx) => (
                                                <div key={idx} style={{ display: 'flex', gap: '10px', background: '#222', padding: '10px', borderRadius: '4px', border: '1px solid #333' }}>
                                                    <div style={{ color: '#ce93d8', fontWeight: 'bold', fontSize: '0.85rem', whiteSpace: 'nowrap', minWidth: '60px' }}>{ap.custo}</div>
                                                    <div style={{ color: '#ccc', fontSize: '0.9rem', lineHeight: '1.4' }}>{ap.descricao}</div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        ) : (
                            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100%', color: '#555', flexDirection: 'column', gap: '12px' }}>
                                <T20Icon name="magia" size={52} color="#666" />
                                <p style={{ fontSize: '1.1rem' }}>Selecione uma magia para ver os detalhes.</p>
                            </div>
                        )}
                    </div>
                </div>

                <div className="modal-footer" style={{ justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: '0.9rem', color: '#888', display: 'inline-flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                        <span>PM: <strong style={{ color: '#ce93d8' }}>{pmAtual}</strong> / {pmMaximo}</span>
                        <span>•</span>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}><T20Icon name="magia" size={14} color="#ffd700" /> Círculo máx: <strong style={{ color: '#ffd700' }}>{circuloAtual}º</strong></span>
                        <span>•</span>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}><T20Icon name="grimorio" size={14} /> Magias: <strong style={{ color: limiteAtingido ? '#ff5252' : '#8bc34a' }}>{magiasManuais.length}</strong> / {limiteMagias ?? '∞'}</span>
                    </span>
                    <div>
                        <button className="btn-cancel" onClick={onClose} style={{ marginRight: '10px' }}>Cancelar</button>
                        <button
                            className="btn-save"
                            disabled={!!botaoBloqueado}
                            onClick={handleAprender}
                            style={{
                                opacity: botaoBloqueado ? 0.5 : 1,
                                background: botaoBloqueado ? '#333' : '#4caf50',
                                color: botaoBloqueado ? '#888' : 'white',
                                cursor: botaoBloqueado ? 'not-allowed' : 'pointer',
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: '6px'
                            }}
                        >
                            {limiteAtingido ? (
                                <><T20Icon name="grimorio" size={14} /> Limite de magias atingido</>
                            ) : magiaEhIlegal ? (
                                <><T20Icon name="cadeado" size={14} /> Círculo Insuficiente</>
                            ) : (
                                '+ Adicionar ao Grimório'
                            )}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
};

const DetailRow = ({ label, value }: { label: string, value: string }) => (
    <div>
        <span style={{ color: '#888', fontSize: '0.75rem', textTransform: 'uppercase', display: 'block', marginBottom: '3px' }}>{label}</span>
        <div style={{ color: '#eee', fontWeight: '500', fontSize: '0.9rem' }}>{value}</div>
    </div>
);