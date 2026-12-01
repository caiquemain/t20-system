import React from 'react';
import { T20Icon, type IconName } from './T20Icon';
import type { SituacionalItem } from '../types';

// Espelha o registro legado do backend (pericias.py / custo_magia.py)
const CONDICAO_POR_HABILIDADE: Record<string, string> = {
    'Conhecimento das Rochas': 'subterraneo',
    'Reptiliano': 'sem_armadura',
    'Magia Instintiva': 'magia_instintiva_sab',
};
const CONDICOES: Record<string, { label: string; icone: IconName; desc: string }> = {
    subterraneo: { label: 'No subterrâneo', icone: 'escalada', desc: '+2 Percepção/Sobrevivência (Conhecimento das Rochas)' },
    sem_armadura: { label: 'Sem armadura ou roupas pesadas', icone: 'voo', desc: '+5 Furtividade (Reptiliano)' },
    magia_instintiva_sab: { label: 'Usar Sabedoria (Magias Arcanas e Misticismo)', icone: 'magia', desc: 'Troca o atributo-chave de magias arcanas (CD e PM) e Misticismo para SAB' },
};

interface Props { ficha: any; updateFicha: (d: any) => void; }

function resumirMods(mods: Record<string, any>, rolagem?: string | null): string {
    const partes: string[] = [];
    const sinal = (n: number) => (n >= 0 ? `+${n}` : `${n}`);
    if (mods.defesa) partes.push(`${sinal(mods.defesa)} Defesa`);
    if (mods.deslocamento) partes.push(`${sinal(mods.deslocamento)}m Desl.`);
    if (mods.ataque) partes.push(`${sinal(mods.ataque)} Ataque`);
    if (mods.ataque_cac) partes.push(`${sinal(mods.ataque_cac)} Ataque CaC`);
    if (mods.ataque_dist) partes.push(`${sinal(mods.ataque_dist)} Ataque Dist.`);
    if (mods.dano) partes.push(`${sinal(mods.dano)} Dano`);
    if (mods.dano_dados) partes.push(`+${mods.dano_dados} Dano`);
    if (mods.margem_ameaca) partes.push(`+${mods.margem_ameaca} Margem`);
    if (mods.multiplicador_critico) partes.push(`+${mods.multiplicador_critico} Crit.`);
    if (mods.rd) partes.push(`RD ${mods.rd}`);
    if (mods.cd_magias) partes.push(`${sinal(mods.cd_magias)} CD Magias`);
    if (mods.cd) partes.push(`${sinal(mods.cd)} CD`);
    if (mods.resistencias) partes.push(`${sinal(mods.resistencias)} Resistências`);
    if (mods.pericias_todas) partes.push(`${sinal(mods.pericias_todas)} Perícias`);
    if (mods.pericias && typeof mods.pericias === 'object') {
        Object.entries(mods.pericias).forEach(([p, v]) => partes.push(`${sinal(Number(v))} ${p}`));
    }
    if (mods.pm_temp) partes.push(`+${mods.pm_temp} PM temp`);
    if (mods.custo_pm_magias) partes.push(`${sinal(mods.custo_pm_magias)} PM`);
    if (rolagem && !mods.dano_dados) partes.push(`🎲 ${rolagem}`);
    if (partes.length === 0 && mods.texto) partes.push(String(mods.texto));
    return partes.join(' · ');
}

export const CondicoesRaciais: React.FC<Props> = ({ ficha, updateFicha }) => {
    const nomesHabs = (ficha.habilidades || []).map((h: any) => h.nome);
    const relevantes = Object.entries(CONDICAO_POR_HABILIDADE).filter(([hab]) => nomesHabs.includes(hab));
    const situacionais: SituacionalItem[] = ficha.status?.situacionais || [];

    if (relevantes.length === 0 && situacionais.length === 0) return null;

    const ativas: string[] = ficha.condicoes_ativas || [];

    const toggleLegado = (id: string) => {
        const ligando = !ativas.includes(id);
        const nova = ligando ? [...ativas, id] : ativas.filter(x => x !== id);
        if (id === 'magia_instintiva_sab' && ficha.pericias?.Misticismo) {
            updateFicha({
                condicoes_ativas: nova,
                pericias: {
                    ...ficha.pericias,
                    Misticismo: {
                        ...ficha.pericias.Misticismo,
                        atributo_chave: ligando ? 'sab' : 'int',
                    },
                },
            });
            return;
        }
        updateFicha({ condicoes_ativas: nova });
    };

    const toggleSituacional = (item: SituacionalItem) => {
        if (item.automatico || !item.requisito_ok) return;
        const ligando = !ativas.includes(item.id);
        const nova = ligando ? [...ativas, item.id] : ativas.filter(x => x !== item.id);
        if (ligando && item.custo_pm > 0) {
            const pmAtual = ficha.status?.pm?.atual ?? 0;
            if (pmAtual < item.custo_pm) {
                alert(`PM insuficiente (${pmAtual}/${item.custo_pm} PM) para ativar ${item.habilidade}.`);
                return;
            }
            updateFicha({
                condicoes_ativas: nova,
                status: {
                    ...ficha.status,
                    pm: { ...ficha.status.pm, atual: pmAtual - item.custo_pm },
                },
            });
            return;
        }
        updateFicha({ condicoes_ativas: nova });
    };

    return (
        <div className="section-card" style={{ padding: 12, marginBottom: 15 }}>
            <h3 style={{ margin: '0 0 10px 0', fontSize: '1rem', color: '#fff', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="filtro" size={16} color="#2196f3" /> Condições & Modificadores Situacionais
            </h3>

            {relevantes.map(([hab, id]) => {
                const ativa = ativas.includes(id);
                const meta = CONDICOES[id] || { label: id, icone: 'info' as IconName, desc: '' };
                return (
                    <div key={id} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 0', borderTop: '1px solid #333' }}>
                        <button onClick={() => toggleLegado(id)} style={{
                            padding: '4px 12px', borderRadius: 4, border: '1px solid #444', cursor: 'pointer',
                            background: ativa ? '#4caf50' : '#333', color: ativa ? '#000' : '#888', fontWeight: 'bold', minWidth: 52
                        }}>{ativa ? 'ON' : 'OFF'}</button>
                        <div>
                            <div style={{ color: ativa ? '#a5d6a7' : '#ccc', fontSize: '0.85rem', display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                                <T20Icon name={meta.icone} size={14} /> {meta.label}
                            </div>
                            <div style={{ color: '#777', fontSize: '0.7rem' }}>{hab}: {meta.desc}</div>
                        </div>
                    </div>
                );
            })}

            {situacionais.map((item) => {
                const resumo = resumirMods(item.mods, item.rolagem);
                const desabilitado = item.automatico || !item.requisito_ok;
                const labelBtn = item.automatico
                    ? (item.ativo ? 'AUTO' : 'REQ')
                    : (!item.requisito_ok ? 'REQ' : (item.ativo ? 'ON' : 'OFF'));
                return (
                    <div key={item.id} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '8px 0', borderTop: '1px solid #333', opacity: item.requisito_ok ? 1 : 0.55 }}>
                        <button
                            onClick={() => toggleSituacional(item)}
                            disabled={desabilitado}
                            title={item.automatico ? 'Aplicado automaticamente quando o requisito está ativo' : undefined}
                            style={{
                                padding: '4px 10px', borderRadius: 4, border: '1px solid #444',
                                cursor: desabilitado ? 'default' : 'pointer', minWidth: 52, fontWeight: 'bold', fontSize: '0.75rem',
                                background: item.ativo ? (item.automatico ? '#1976d2' : '#4caf50') : '#333',
                                color: item.ativo ? '#fff' : '#888',
                            }}
                        >
                            {labelBtn}
                        </button>
                        <div style={{ flex: 1 }}>
                            <div style={{ color: item.ativo ? '#a5d6a7' : '#ddd', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                <strong>{item.habilidade}</strong>
                                {item.custo_pm > 0 && (
                                    <span style={{ fontSize: '0.7rem', padding: '1px 6px', borderRadius: 10, background: '#1e3a5f', color: '#90caf9' }}>
                                        {item.custo_pm} PM
                                    </span>
                                )}
                                {resumo && (
                                    <span style={{ fontSize: '0.72rem', color: '#ffd54f' }}>{resumo}</span>
                                )}
                            </div>
                            <div style={{ color: '#888', fontSize: '0.72rem' }}>{item.rotulo}</div>
                        </div>
                    </div>
                );
            })}
        </div>
    );
};
