import { useEffect, useState } from 'react';
import { ToggleRestricaoDeuses, REGRA_DEUSES_LIVRES, FONTE_DEUSES_MENORES, deusPermitidoParaPersonagem, obterDeusHerancaSuraggel, obterDeusLinhagemAbencoada } from '../../ToggleRestricaoDeuses';
import { SelectionModal } from '../SelectionModal';
import { T20Icon } from '../../T20Icon';
import { formatarTooltipDeus } from '../../../utils/deusTooltip';
import { formatarTooltipOrigem } from '../../../utils/origemTooltip';
import { SeletorSuplementos } from '../../SeletorSuplementos';
import { GolemConfigModal } from '../../GolemConfigModal';
import { SuraggelConfigModal } from '../../SuraggelConfigModal';
import {
    TODOS_SUPLEMENTOS_IDS,
    entidadePermitidaPorSuplementos,
} from '../../../utils/suplementos';
import type { WizardStepProps } from '../../../types/wizard';

type ModalAberto = 'raca' | 'origem' | 'deus' | null;

export function StepConceito({ ficha, updateFicha, listaRacas, listaOrigens, listaDeuses, dadosRacas, dadosOrigens, dadosDeuses }: WizardStepProps) {
    const [modal, setModal] = useState<ModalAberto>(null);
    const [golemModal, setGolemModal] = useState<{ aberto: boolean; passo: 'versao' | 'configurar' }>({
        aberto: false,
        passo: 'versao',
    });
    const [suraggelModal, setSuraggelModal] = useState<{ aberto: boolean; raca: string }>({
        aberto: false,
        raca: 'Suraggel (Aggelus)',
    });

    const suplementosAtivos = (ficha.suplementos_ativos && ficha.suplementos_ativos.length > 0)
        ? ficha.suplementos_ativos
        : TODOS_SUPLEMENTOS_IDS;

    const deusesLivres = (ficha.regras_opcionais_ativas || []).includes(REGRA_DEUSES_LIVRES);
    const alternarDeusesLivres = (ativo: boolean) => {
        const atuais = ficha.regras_opcionais_ativas || [];
        const semFlag = atuais.filter((r: string) => r !== REGRA_DEUSES_LIVRES);
        updateFicha({ regras_opcionais_ativas: ativo ? [...semFlag, REGRA_DEUSES_LIVRES] : semFlag }, true);
    };
    const incluirDeusesMenores = suplementosAtivos.includes(FONTE_DEUSES_MENORES);
    const alternarDeusesMenores = (ativo: boolean) => {
        const semFlag = suplementosAtivos.filter((s: string) => s !== FONTE_DEUSES_MENORES);
        updateFicha({ suplementos_ativos: ativo ? [...semFlag, FONTE_DEUSES_MENORES] : semFlag }, true);
    };

    const deusHerancaPlanar = obterDeusHerancaSuraggel({ ...ficha, suplementos_ativos: suplementosAtivos });
    const deusLinhagemAbencoada = obterDeusLinhagemAbencoada(ficha);
    const getDeusesPermitidos = () => {
        const raca = ficha.cabecalho.raca;
        const classe = ficha.classes[0]?.nome || '';
        const base = listaDeuses.filter(nomeDeus =>
            deusPermitidoParaPersonagem(nomeDeus, dadosDeuses[nomeDeus], raca, classe, deusesLivres, deusHerancaPlanar, deusLinhagemAbencoada)
        );
        return base.filter(d => entidadePermitidaPorSuplementos(dadosDeuses[d]?.fonte, suplementosAtivos));
    };

    const racaLower = (ficha.cabecalho.raca || '').toLowerCase();
    const ehGolem = racaLower === 'golem' || racaLower === 'golem desperto' || racaLower === 'mashin';
    const ehGolemDesperto = racaLower === 'golem desperto';
    const ehSuraggel = ficha.cabecalho.raca === 'Suraggel (Aggelus)' || ficha.cabecalho.raca === 'Suraggel (Sulfure)';
    const temAmeacasAtivo = suplementosAtivos.includes('Ameaças de Arton');
    const temDeusesAtivo = suplementosAtivos.includes('Deuses de Arton');

    useEffect(() => {
        if (ehGolem && modal === 'origem') {
            setModal(null);
        }
    }, [ehGolem, modal]);

    const CardSelecao = ({ rotulo, valor, placeholder, onOpen, cor, desabilitado }: any) => (
        <div
            onClick={() => !desabilitado && onOpen()}
            style={{
                background: '#1a1a1a', border: `1px solid ${valor ? '#444' : '#5a4a1a'}`,
                borderRadius: 10, padding: '16px 20px',
                cursor: desabilitado ? 'not-allowed' : 'pointer',
                opacity: desabilitado ? 0.55 : 1,
                display: 'flex', justifyContent: 'space-between', alignItems: 'center'
            }}
        >
            <div>
                <div style={{ fontSize: '0.8rem', color: '#888', marginBottom: 4 }}>{rotulo}</div>
                <div style={{ fontSize: '1.1rem', color: valor ? cor || '#fff' : '#666' }}>
                    {valor || placeholder}
                </div>
            </div>
            {!desabilitado && <span style={{ color: '#ffd700', fontSize: '1.2rem' }}>▸</span>}
        </div>
    );

    return (
        <div>
            <h2 style={{ color: '#ffd700', marginBottom: '20px', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="nota" size={22} /> Passo 1: Conceito do Personagem
            </h2>
            <p style={{ color: '#aaa', marginBottom: '22px' }}>
                Defina a identidade básica do seu herói. Clique nos cards para abrir a seleção.
            </p>

            {/* Toggle de Livros / Suplementos Ativos na Ficha */}
            <div style={{ maxWidth: 700, marginBottom: 20 }}>
                <SeletorSuplementos
                    suplementosAtivos={ficha.suplementos_ativos}
                    onChange={(novos) => updateFicha({ suplementos_ativos: novos }, true)}
                />
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', maxWidth: 700 }}>
                <div>
                    <label style={{ display: 'block', marginBottom: 8, color: '#ccc' }}>Nome do Personagem</label>
                    <input
                        type="text"
                        value={ficha.cabecalho.nome}
                        onChange={e => updateFicha({ cabecalho: { ...ficha.cabecalho, nome: e.target.value } })}
                        placeholder="Ex: Thorin, Elara, Zephyr..."
                        style={{ width: '100%', padding: 12, background: '#1a1a1a', border: '1px solid #555', borderRadius: 8, color: '#fff', fontSize: '1rem' }}
                    />
                </div>

                <CardSelecao rotulo="RAÇA" valor={ficha.cabecalho.raca} placeholder="Escolher raça..." onOpen={() => setModal('raca')} />
                {ehGolemDesperto && (
                    <button
                        type="button"
                        onClick={() => setGolemModal({ aberto: true, passo: 'configurar' })}
                        style={{
                            padding: '10px 14px',
                            borderRadius: 8,
                            background: 'rgba(123, 31, 162, 0.16)',
                            border: '1px solid rgba(206, 147, 216, 0.5)',
                            color: '#f3e5f5',
                            cursor: 'pointer',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            fontSize: '0.86rem',
                            fontWeight: 600,
                        }}
                    >
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: 7 }}>
                            <T20Icon name="config" size={14} color="#ce93d8" />
                            Configurar Golem Desperto
                            {ficha.golem_config && (
                                <span style={{ color: '#ffd700', fontWeight: 700 }}>
                                    ({ficha.golem_config.chassi} • {ficha.golem_config.fonte_energia} • {ficha.golem_config.tamanho})
                                </span>
                            )}
                        </span>
                        <span style={{ color: '#ffd700' }}>Editar</span>
                    </button>
                )}
                {ehSuraggel && temDeusesAtivo && (
                    <button
                        type="button"
                        onClick={() => setSuraggelModal({ aberto: true, raca: ficha.cabecalho.raca })}
                        style={{
                            padding: '10px 14px',
                            borderRadius: 8,
                            background: 'rgba(123, 31, 162, 0.16)',
                            border: '1px solid rgba(206, 147, 216, 0.5)',
                            color: '#f3e5f5',
                            cursor: 'pointer',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            fontSize: '0.86rem',
                            fontWeight: 600,
                        }}
                    >
                        <span style={{ display: 'inline-flex', alignItems: 'center', gap: 7 }}>
                            <T20Icon name="raca" size={14} color="#ce93d8" />
                            Configurar Herança Planar
                            {ficha.suraggel_config?.heranca && ficha.suraggel_config.heranca !== 'classica' ? (
                                <span style={{ color: '#ffd700', fontWeight: 700 }}>
                                    ({ficha.suraggel_config.heranca.replace(/_/g, ' ')})
                                </span>
                            ) : (
                                <span style={{ color: '#b8c0dc', fontWeight: 500 }}>
                                    (Clássica)
                                </span>
                            )}
                        </span>
                        <span style={{ color: '#ffd700' }}>Editar</span>
                    </button>
                )}
                <CardSelecao
                    rotulo="ORIGEM"
                    valor={ehGolem ? 'Sem origem (Golem)' : ficha.cabecalho.origem}
                    placeholder="Escolher origem..."
                    onOpen={() => setModal('origem')}
                    desabilitado={ehGolem}
                />
                <CardSelecao
                    rotulo="DIVINDADE (OPCIONAL)"
                    valor={ficha.cabecalho.deus}
                    placeholder="Sem devoção"
                    onOpen={() => setModal('deus')}
                    cor="#ffd700"
                />
            </div>

            <SelectionModal
                isOpen={modal === 'raca'}
                onClose={() => setModal(null)}
                title="Escolha sua Raça"
                icon="raca"
                selected={ficha.cabecalho.raca === 'Golem Desperto' ? 'Golem' : ficha.cabecalho.raca}
                filtroAtributos
                items={listaRacas
                    .filter(r => r !== 'Golem Desperto')
                    .filter(r => entidadePermitidaPorSuplementos(dadosRacas[r]?.fonte, suplementosAtivos))
                    .map(r => {
                        const meta = dadosRacas[r] || {};
                        const tags = Object.entries(meta.attrs || {}).map(([k, v]: any) => `${k} ${v > 0 ? '+' + v : v}`);
                        if (meta.escolhas) tags.push(`+1 em ${meta.escolhas} livre(s)`);
                        if (r === 'Golem' && temAmeacasAtivo) tags.push('2 versões: JdA / Desperto');
                        if ((r === 'Suraggel (Aggelus)' || r === 'Suraggel (Sulfure)') && temDeusesAtivo) {
                            tags.push('22 Heranças Planares');
                        }
                        return {
                            nome: r,
                            descricao: meta.descricao,
                            fonte: meta.fonte || 'T20 JdA',
                            tags,
                            attrsBonus: meta.attrs || {},
                            escolhasAttrs: meta.escolhas || 0,
                        };
                    })}
                onSelect={nome => {
                    if (nome === 'Golem' && temAmeacasAtivo) {
                        setModal(null);
                        setGolemModal({ aberto: true, passo: 'versao' });
                        return;
                    }
                    if ((nome === 'Suraggel (Aggelus)' || nome === 'Suraggel (Sulfure)') && temDeusesAtivo) {
                        setModal(null);
                        setSuraggelModal({ aberto: true, raca: nome });
                        return;
                    }
                    const racaEhGolem = ['golem', 'golem desperto', 'mashin'].includes(nome.toLowerCase());
                    updateFicha({
                        cabecalho: {
                            ...ficha.cabecalho,
                            raca: nome,
                            ...(racaEhGolem ? { origem: '' } : {}),
                        },
                        ...(racaEhGolem ? { escolhas_origem: [] } : {}),
                        escolhas_atributos_raciais: [],
                        atributos_raciais_abertos: {},
                        golem_config: null,
                        suraggel_config: null,
                    }, true);
                }}
            />
            <GolemConfigModal
                aberto={golemModal.aberto}
                passoInicial={golemModal.passo}
                configInicial={ficha.golem_config}
                onFechar={() => setGolemModal(prev => ({ ...prev, aberto: false }))}
                onEscolherClassico={() => {
                    setGolemModal(prev => ({ ...prev, aberto: false }));
                    updateFicha({ cabecalho: { ...ficha.cabecalho, raca: 'Golem', origem: '' }, escolhas_origem: [], escolhas_atributos_raciais: [], atributos_raciais_abertos: {}, golem_config: null, suraggel_config: null }, true);
                }}
                onConfirmarDesperto={cfg => {
                    setGolemModal(prev => ({ ...prev, aberto: false }));
                    updateFicha({ cabecalho: { ...ficha.cabecalho, raca: 'Golem Desperto', origem: '' }, escolhas_origem: [], escolhas_atributos_raciais: [], atributos_raciais_abertos: {}, golem_config: cfg, suraggel_config: null }, true);
                }}
            />
            <SuraggelConfigModal
                aberto={suraggelModal.aberto}
                raca={suraggelModal.raca}
                configInicial={ficha.cabecalho.raca === suraggelModal.raca ? ficha.suraggel_config : null}
                onFechar={() => setSuraggelModal(prev => ({ ...prev, aberto: false }))}
                onConfirmar={cfg => {
                    const racaFinal = suraggelModal.raca;
                    setSuraggelModal(prev => ({ ...prev, aberto: false }));
                    updateFicha({ cabecalho: { ...ficha.cabecalho, raca: racaFinal }, escolhas_atributos_raciais: [], atributos_raciais_abertos: {}, golem_config: null, suraggel_config: cfg }, true);
                }}
            />
            <SelectionModal
                isOpen={modal === 'origem'}
                onClose={() => setModal(null)}
                title="Escolha sua Origem"
                icon="origem"
                selected={ficha.cabecalho.origem}
                items={listaOrigens
                    .filter(o => entidadePermitidaPorSuplementos(dadosOrigens[o]?.fonte, suplementosAtivos))
                    .map(o => {
                        const info = dadosOrigens[o];
                        const tags: string[] = [];
                        if (info?.regional || info?.qtd_escolhas === 0) {
                            if (info?.regiao) tags.push(info.regiao);
                            tags.push('Benefício Único');
                            if (Array.isArray(info?.pericias_fixas) && info.pericias_fixas.length > 0) {
                                tags.push(...info.pericias_fixas);
                            }
                        } else {
                            tags.push(`Escolha ${info?.qtd_escolhas ?? 2}`);
                        }
                        return {
                            nome: o,
                            tags,
                            descricao: info?.beneficio_texto || info?.descricao,
                            tooltip: formatarTooltipOrigem(o, info),
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })}
                onSelect={nome => updateFicha({ cabecalho: { ...ficha.cabecalho, origem: nome }, escolhas_origem: [] }, true)}
            />
            <SelectionModal
                isOpen={modal === 'deus'}
                onClose={() => setModal(null)}
                title="Escolha sua Divindade"
                icon="deus"
                selected={ficha.cabecalho.deus}
                extraHeader={
                    <ToggleRestricaoDeuses
                        ativo={deusesLivres}
                        onChange={alternarDeusesLivres}
                        incluirMenores={incluirDeusesMenores}
                        onToggleMenores={alternarDeusesMenores}
                    />
                }
                items={[
                    { nome: '', descricao: 'Remover devoção' },
                    ...getDeusesPermitidos().map(d => {
                        const info = dadosDeuses[d];
                        const tags: string[] = [];
                        if (deusHerancaPlanar && d.toLowerCase() === deusHerancaPlanar.toLowerCase()) {
                            tags.push('Liberado pela Herança Planar');
                        }
                        if (deusLinhagemAbencoada && d.toLowerCase() === deusLinhagemAbencoada.toLowerCase()) {
                            tags.push('Liberado pela Linhagem Abençoada');
                        }
                        if (info?.titulo) tags.push(info.titulo);
                        if (info?.energia) tags.push(`Energia: ${info.energia}`);
                        tags.push(`Arma: ${info?.arma || 'Nenhuma'}`);
                        return {
                            nome: d,
                            tags,
                            descricao: info?.crencas || info?.descricao,
                            tooltip: formatarTooltipDeus(d, info),
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })
                ]}
                onSelect={nome => updateFicha({ cabecalho: { ...ficha.cabecalho, deus: nome } }, true)}
            />
        </div>
    );
}