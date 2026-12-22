import React from 'react';
import { T20Icon, type IconName } from './T20Icon';
import type { SituacionalItem } from '../types';

// Espelha o registro legado do backend (pericias.py / custo_magia.py)
const CONDICAO_POR_HABILIDADE: Record<string, string> = {
    'Conhecimento das Rochas': 'subterraneo',
    'Reptiliano': 'sem_armadura',
    'Magia Instintiva': 'magia_instintiva_sab',
    'Canção Divina': 'cancao_divina_sab',
};
const CONDICOES: Record<string, { label: string; icone: IconName; desc: string }> = {
    subterraneo: { label: 'No subterrâneo', icone: 'escalada', desc: '+2 Percepção/Sobrevivência (Conhecimento das Rochas)' },
    sem_armadura: { label: 'Sem armadura ou roupas pesadas', icone: 'voo', desc: '+5 Furtividade (Reptiliano)' },
    magia_instintiva_sab: { label: 'Usar Sabedoria (Magias Arcanas e Misticismo)', icone: 'magia', desc: 'Troca o atributo-chave de magias arcanas (CD e PM) e Misticismo para SAB' },
    cancao_divina_sab: { label: 'Usar Sabedoria (Magias de Bardo e Atuação)', icone: 'magia', desc: 'Troca o atributo-chave de magias de Bardo (CD e PM) e Atuação para SAB (Canção Divina)' },
};

const LICANTROPIA_FORMAS: Array<{
    id: string;
    label: string;
    icone: IconName;
    resumo: string;
}> = [
    {
        id: 'licantropia_humana',
        label: 'Humana',
        icone: 'usuario',
        resumo: 'Aparência normal; mantém faro, visão na penumbra, +5 Adestramento com lobos e aversão a mitral.',
    },
    {
        id: 'licantropia_hibrida',
        label: 'Híbrida',
        icone: 'ataque',
        resumo: '+2 Força, mordida (1d6) e 2 garras (1d6; 1 PM ataque extra ao agredir); equipamento vestido mantém efeitos.',
    },
    {
        id: 'licantropia_lupina',
        label: 'Lupina',
        icone: 'deslocamento',
        resumo: '+2 Força, Médio, desl. 15m, mordida (1d6; 1 PM derrubar), +10 Enganação p/ parecer animal; não fala, empunha ou lança magias.',
    },
];
const LICANTROPIA_IDS = new Set(LICANTROPIA_FORMAS.map(f => f.id));

const DIETAS_SANGUE_VAMPIRO: Array<{
    id: string;
    label: string;
    icone: IconName;
    resumo: string;
}> = [
    {
        id: 'vampiro_dieta_humanoide',
        label: 'Humanoide',
        icone: 'usuario',
        resumo: 'Alimento tradicional de vampiros. Não fornece benefícios nem penalidades adicionais.',
    },
    {
        id: 'vampiro_dieta_espirito',
        label: 'Espírito',
        icone: 'pm',
        resumo: 'Por 24h: total de PM aumenta em +2 por patamar do espírito e +2 na CD de habilidades mágicas.',
    },
    {
        id: 'vampiro_dieta_monstro',
        label: 'Monstro',
        icone: 'dano',
        resumo: 'Excitação feral por 1 dia: +1 em Força, mas sofre –2 em perícias baseadas em Carisma (exceto Intimidação).',
    },
    {
        id: 'vampiro_dieta_animal',
        label: 'Animal',
        icone: 'alerta',
        resumo: 'Sangue menos nutritivo: fica fraco e só remove a condição ingerindo sangue de outros tipos de criaturas.',
    },
];
const DIETA_SANGUE_IDS = new Set(DIETAS_SANGUE_VAMPIRO.map(d => d.id));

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
    if (rolagem && !mods.dano_dados) partes.push(`Rolagem: ${rolagem}`);
    if (partes.length === 0 && mods.texto) partes.push(String(mods.texto));
    return partes.join(' · ');
}

export const CondicoesRaciais: React.FC<Props> = ({ ficha, updateFicha }) => {
    const nomesHabs = (ficha.habilidades || []).map((h: any) => h.nome);
    const relevantes = Object.entries(CONDICAO_POR_HABILIDADE).filter(([hab]) => nomesHabs.includes(hab));
    const situacionais: SituacionalItem[] = ficha.status?.situacionais || [];
    const ehVampiro = (ficha.cabecalho?.raca || '').trim().toLowerCase() === 'vampiro';

    const ativas: string[] = ficha.condicoes_ativas || [];
    const formaLicantropiaAtiva = LICANTROPIA_FORMAS.find(f => ativas.includes(f.id)) || null;
    const dietaAtiva = DIETAS_SANGUE_VAMPIRO.find(d => ativas.includes(d.id)) || null;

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

    const toggleLicantropia = () => {
        if (formaLicantropiaAtiva) {
            updateFicha({
                condicoes_ativas: ativas.filter(x => !LICANTROPIA_IDS.has(x)),
            });
        } else {
            updateFicha({
                condicoes_ativas: [...ativas.filter(x => !LICANTROPIA_IDS.has(x)), 'licantropia_humana'],
            });
        }
    };

    const selecionarFormaLicantropia = (formaId: string) => {
        const semOutras = ativas.filter(x => !LICANTROPIA_IDS.has(x));
        updateFicha({
            condicoes_ativas: [...semOutras, formaId],
        });
    };

    const selecionarDietaSangue = (dietaId: string | null) => {
        const semOutras = ativas.filter(x => !DIETA_SANGUE_IDS.has(x));
        if (!dietaId || dietaAtiva?.id === dietaId) {
            updateFicha({ condicoes_ativas: semOutras });
            return;
        }
        updateFicha({ condicoes_ativas: [...semOutras, dietaId] });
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

            {/* BLOCO DIETA DE SANGUE (APENAS VAMPIRO — Bestiário de Arton, p. 163) */}
            {ehVampiro && (
                <div style={{ padding: '10px 0 4px', borderTop: '1px solid #333', marginTop: 4 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 8 }}>
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: '#ef9a9a', fontSize: '0.88rem', fontWeight: 700 }}>
                            <T20Icon name="hp" size={15} color="#ef5350" />
                            Dieta de Sangue (Vampiro)
                        </div>
                        {dietaAtiva && (
                            <button
                                type="button"
                                onClick={() => selecionarDietaSangue(null)}
                                style={{
                                    padding: '3px 9px',
                                    borderRadius: 4,
                                    border: '1px solid #555',
                                    background: '#2a2222',
                                    color: '#ffcdd2',
                                    fontSize: '0.72rem',
                                    cursor: 'pointer',
                                }}
                            >
                                Desativar dieta
                            </button>
                        )}
                    </div>
                    <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: dietaAtiva ? 6 : 0 }}>
                        {DIETAS_SANGUE_VAMPIRO.map(dieta => {
                            const ativo = dietaAtiva?.id === dieta.id;
                            return (
                                <button
                                    key={dieta.id}
                                    type="button"
                                    onClick={() => selecionarDietaSangue(dieta.id)}
                                    title={dieta.resumo}
                                    style={{
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 6,
                                        padding: '5px 11px',
                                        borderRadius: 6,
                                        border: `1px solid ${ativo ? '#ef5350' : '#444'}`,
                                        background: ativo ? 'rgba(211, 47, 47, 0.25)' : '#252525',
                                        color: ativo ? '#ffcdd2' : '#ccc',
                                        fontSize: '0.78rem',
                                        fontWeight: ativo ? 700 : 500,
                                        cursor: 'pointer',
                                    }}
                                >
                                    <T20Icon name={dieta.icone} size={13} color={ativo ? '#ef5350' : '#999'} />
                                    {dieta.label}
                                </button>
                            );
                        })}
                    </div>
                    <div style={{ color: '#888', fontSize: '0.72rem' }}>
                        {dietaAtiva
                            ? `${dietaAtiva.label}: ${dietaAtiva.resumo}`
                            : 'Selecione o tipo de sangue consumido recentemente (efeito mútuo exclusivo).'}
                    </div>
                </div>
            )}

            {/* BLOCO LICANTROPIA (LOBISOMEM) — Bestiário de Arton, p. 109–111 */}
            <div style={{ padding: '10px 0 4px', borderTop: '1px solid #333', marginTop: 4 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8, marginBottom: 8 }}>
                    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                        <button
                            type="button"
                            onClick={toggleLicantropia}
                            style={{
                                padding: '4px 12px',
                                borderRadius: 4,
                                border: '1px solid #444',
                                cursor: 'pointer',
                                background: formaLicantropiaAtiva ? '#f59e0b' : '#333',
                                color: formaLicantropiaAtiva ? '#111' : '#888',
                                fontWeight: 'bold',
                                minWidth: 52,
                            }}
                        >
                            {formaLicantropiaAtiva ? 'ON' : 'OFF'}
                        </button>
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: formaLicantropiaAtiva ? '#ffd54f' : '#ccc', fontSize: '0.88rem', fontWeight: 700 }}>
                            <T20Icon name="monstro" size={15} color={formaLicantropiaAtiva ? '#ffb74d' : '#888'} />
                            Licantropia (Lobisomem)
                        </span>
                    </div>
                    <span style={{ fontSize: '0.7rem', color: '#888' }}>
                        Bestiário de Arton • Qualquer raça
                    </span>
                </div>

                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 6 }}>
                    {LICANTROPIA_FORMAS.map(forma => {
                        const ativa = formaLicantropiaAtiva?.id === forma.id;
                        return (
                            <button
                                key={forma.id}
                                type="button"
                                onClick={() => selecionarFormaLicantropia(forma.id)}
                                title={forma.resumo}
                                style={{
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    gap: 6,
                                    padding: '5px 11px',
                                    borderRadius: 6,
                                    border: `1px solid ${ativa ? '#ffb74d' : '#444'}`,
                                    background: ativa ? 'rgba(245, 158, 11, 0.22)' : '#252525',
                                    color: ativa ? '#ffe082' : '#ccc',
                                    fontSize: '0.78rem',
                                    fontWeight: ativa ? 700 : 500,
                                    cursor: 'pointer',
                                }}
                            >
                                <T20Icon name={forma.icone} size={13} color={ativa ? '#ffb74d' : '#999'} />
                                Forma {forma.label}
                            </button>
                        );
                    })}
                    {formaLicantropiaAtiva && (
                        <button
                            type="button"
                            onClick={toggleLicantropia}
                            style={{
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 5,
                                padding: '5px 10px',
                                borderRadius: 6,
                                border: '1px solid #553333',
                                background: '#2a1c1c',
                                color: '#ef9a9a',
                                fontSize: '0.75rem',
                                cursor: 'pointer',
                            }}
                        >
                            <T20Icon name="fechar" size={12} />
                            Desativar Licantropia
                        </button>
                    )}
                </div>

                <div style={{ color: '#888', fontSize: '0.72rem', lineHeight: 1.4 }}>
                    {formaLicantropiaAtiva
                        ? `Forma ${formaLicantropiaAtiva.label}: ${formaLicantropiaAtiva.resumo}`
                        : 'Maldição de licantropia inativa. Ative ou escolha uma forma (Humana, Híbrida ou Lupina) para aplicar os modificadores.'}
                </div>
            </div>
        </div>
    );
};
