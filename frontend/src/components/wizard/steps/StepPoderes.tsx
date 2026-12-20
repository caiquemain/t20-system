import { useMemo, useState } from 'react';
import type { WizardStepProps } from '../../../types/wizard';
import type { Habilidade } from '../../../types';
import { PowerSelectorModal } from '../../PowerSelectorModal';
import { EscolhasDinamicasPanel } from '../../EscolhasDinamicasPanel';
import { T20Icon } from '../../T20Icon';
import { entidadePermitidaPorSuplementos } from '../../../utils/suplementos';

const FONT_BODY = "'Inter Variable', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif";

const ehPoderDeSlotClasse = (h: any): boolean => {
    const tipo = (h?.tipo || '').toString();
    const fonte = (h?.fonte || '').toString();
    if (fonte.startsWith('Origem:') || fonte.startsWith('Habilidade:') || fonte.startsWith('Devoção:') || fonte.startsWith('Escolha:')) {
        return false;
    }
    return tipo.includes('Poder de') || tipo.includes('Poder Geral') || tipo === 'Poder da Tormenta';
};

const PODERES_REPETIVEIS = new Set([
    'Aumento de Atributo',
    'Conhecimento Mágico',
    'Foco em Arma',
    'Foco em Magia',
    'Especialização em Arma',
    'Aumentar Repertório',
    'Segredos da Natureza',
    'Orar',
]);

const CLASSES_DOIS_CONCEDIDOS = new Set(['Clérigo', 'Frade', 'Paladino', 'Druida']);

export function StepPoderes({
    ficha,
    updateFicha,
    dadosClasses,
    dadosOrigens,
    dadosDeuses,
    dadosPoderesConcedidos,
    dadosHabilidadesClasse,
    dadosHabilidades,
    dadosHabilidadesRaciais,
    dadosMagias,
    dadosEscolhas,
    listaPoderes,
    listaTodasPericias,
}: WizardStepProps) {
    const [slotEmEdicao, setSlotEmEdicao] = useState<number | null>(null);

    const origemNome = ficha.cabecalho.origem || '';
    const infoOrigem = dadosOrigens[origemNome];
    const beneficiosOrigem: string[] = useMemo(() => {
        if (!infoOrigem) return [];
        if (Array.isArray(infoOrigem.beneficios_lista)) {
            return infoOrigem.beneficios_lista;
        }
        return [
            ...(Array.isArray(infoOrigem.pericias) ? infoOrigem.pericias : []),
            ...(Array.isArray(infoOrigem.poderes) ? infoOrigem.poderes : []),
        ];
    }, [infoOrigem]);
    const escolhasOrigem = Array.isArray(ficha.escolhas_origem) ? ficha.escolhas_origem : [];

    const classeNome = ficha.classes[0]?.nome || '';
    const classeBase = dadosClasses?.[classeNome]?.variante_de || '';
    const nivel = Math.max(
        1,
        Number(ficha.classes[0]?.nivel || 1),
        Number(ficha.cabecalho?.nivel_total || 1),
    );
    const slotsPoderes = Math.max(0, nivel - 1);

    const deusNome = ficha.cabecalho.deus || '';
    const infoDeus = dadosDeuses[deusNome];
    const poderesDeus: string[] = (Array.isArray(infoDeus?.poderes) ? infoDeus.poderes : []).filter(
        (nome: string) =>
            entidadePermitidaPorSuplementos(dadosPoderesConcedidos?.[nome]?.fonte, ficha.suplementos_ativos),
    );
    const ehDeusMenor = Boolean(infoDeus?.menor || infoDeus?.fonte === 'Guia de Deuses Menores');
    const ehDevotoEspecial =
        CLASSES_DOIS_CONCEDIDOS.has(classeNome) || (Boolean(classeBase) && CLASSES_DOIS_CONCEDIDOS.has(classeBase));
    const maxPoderesConcedidos = ehDeusMenor
        ? 1
        : (ehDevotoEspecial ? 2 : 1) + (ficha.cabecalho?.fundamentalista ? 1 : 0);

    const poderesConcedidosAtuais = useMemo(
        () =>
            (ficha.habilidades || [])
                .filter(h => (h.tipo || '').includes('Poder Concedido') || poderesDeus.includes(h.nome))
                .map(h => h.nome),
        [ficha.habilidades, poderesDeus]
    );

    const poderesClasseObjs = useMemo(
        () => (ficha.habilidades || []).filter(ehPoderDeSlotClasse),
        [ficha.habilidades]
    );
    const poderesClasseAtuais = useMemo(
        () => poderesClasseObjs.map(h => h.nome),
        [poderesClasseObjs]
    );

    const poderesDisponiveisModal = useMemo(() => {
        const vistos = new Set<string>();
        const daClasse = Object.values(dadosHabilidadesClasse || {})
            .filter((h: any) => {
                const mesmaClasse = h.classe === classeNome || (classeBase && h.classe === classeBase);
                return (
                    mesmaClasse &&
                    h.tipo &&
                    h.tipo.includes('Poder de') &&
                    entidadePermitidaPorSuplementos(h.fonte, ficha.suplementos_ativos)
                );
            })
            .filter((h: any) => {
                if (vistos.has(h.nome)) return false;
                vistos.add(h.nome);
                return true;
            })
            .map((h: any) => ({
                nome: h.nome,
                tipo: h.tipo,
                categoria: h.classe,
                fonte: h.fonte,
                descricao: h.descricao,
                requisitos: h.requisitos || [],
            }));
        const gerais = (listaPoderes || []).filter((p: any) => {
            if (!p?.nome || vistos.has(p.nome)) return false;
            if (!entidadePermitidaPorSuplementos(p.fonte, ficha.suplementos_ativos)) return false;
            if (p.is_general !== undefined) return p.is_general === true;
            const t = String(p.tipo || p.categoria || '');
            if (t.includes('Racial') || t.includes('Raça') || t.includes('Concedido') || t.includes('Origem') || t.includes('Classe') || t.includes('Poder de')) {
                return false;
            }
            return true;
        });
        gerais.forEach((p: any) => vistos.add(p.nome));
        return [...daClasse, ...gerais];
    }, [dadosHabilidadesClasse, classeNome, classeBase, listaPoderes, ficha.suplementos_ativos]);

    const handleToggleBeneficioOrigem = (beneficio: string) => {
        const jaTem = escolhasOrigem.includes(beneficio);
        let novas: string[];
        if (jaTem) {
            novas = escolhasOrigem.filter(b => b !== beneficio);
        } else {
            if (escolhasOrigem.length >= 2) return;
            novas = [...escolhasOrigem, beneficio];
        }
        updateFicha({ escolhas_origem: novas }, true);
    };

    const handleSelectPoderConcedido = (nomePoder: string) => {
        const semAntigos = (ficha.habilidades || []).filter(h => !(h.tipo || '').includes('Poder Concedido'));
        let selecionados: string[];
        if (poderesConcedidosAtuais.includes(nomePoder)) {
            selecionados = poderesConcedidosAtuais.filter(n => n !== nomePoder);
        } else if (maxPoderesConcedidos === 1) {
            selecionados = [nomePoder];
        } else {
            if (poderesConcedidosAtuais.length >= maxPoderesConcedidos) return;
            selecionados = [...poderesConcedidosAtuais, nomePoder];
        }
        const novos: Habilidade[] = selecionados.map(nome => {
            const dPoder = dadosPoderesConcedidos?.[nome];
            return {
                nome: dPoder?.nome || nome,
                tipo: 'Poder Concedido',
                descricao: dPoder?.descricao || 'Poder concedido pela divindade.',
                fonte: `Devoção: ${deusNome}`,
                efeitos: dPoder?.efeitos || {},
            };
        });
        updateFicha({ habilidades: [...semAntigos, ...novos] }, true);
    };

    const aplicarListaPoderesNivel = (novosNomes: string[]) => {
        const baseHabs = (ficha.habilidades || []).filter(h => !ehPoderDeSlotClasse(h));
        const allClasseHabs = Object.values(dadosHabilidadesClasse || {}) as any[];
        const novosPoderes: Habilidade[] = novosNomes
            .map((nome, idx) => {
                if (!nome) return null;
                const existente = poderesClasseObjs[idx];
                if (existente && existente.nome === nome) {
                    return existente;
                }
                let d = allClasseHabs.find(
                    x => x.nome === nome && (x.classe === classeNome || (classeBase && x.classe === classeBase))
                );
                if (!d) d = Object.values(dadosHabilidades || {}).find((x: any) => x.nome === nome);
                if (!d) d = allClasseHabs.find(x => x.nome === nome);
                return {
                    nome,
                    tipo: d?.tipo || 'Poder de Classe',
                    descricao: d?.descricao || 'Poder selecionado',
                    fonte: d?.classe || classeNome || 'Classe',
                    efeitos: d?.efeitos || {},
                    escolhas_aplicadas: {},
                } as Habilidade;
            })
            .filter(Boolean) as Habilidade[];
        updateFicha({ habilidades: [...baseHabs, ...novosPoderes] }, true);
    };

    const handleSelectPoderNivel = (valor: string) => {
        if (slotEmEdicao === null) return;
        const novosNomes = [...poderesClasseAtuais];
        while (novosNomes.length <= slotEmEdicao) novosNomes.push('');
        novosNomes[slotEmEdicao] = valor;
        aplicarListaPoderesNivel(novosNomes);
        setSlotEmEdicao(null);
    };

    const handleRemoverPoderNivel = (idx: number) => {
        const novosNomes = poderesClasseAtuais.filter((_, i) => i !== idx);
        aplicarListaPoderesNivel(novosNomes);
    };

    return (
        <div style={{ fontFamily: FONT_BODY, textTransform: 'none', display: 'flex', flexDirection: 'column', gap: 24 }}>
            <div>
                <h2 style={{ color: '#ffd700', marginBottom: 8, fontFamily: 'Tormenta, serif', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                    <T20Icon name="efeito" size={22} /> Passo 5: Origem, Devoção & Poderes
                </h2>
                <p style={{ color: '#94a3b8', margin: 0, fontSize: '0.92rem' }}>
                    Escolha os benefícios da sua origem, o poder concedido da sua divindade e os poderes de classe ou gerais ganhos por nível.
                </p>
            </div>

            {/* 1. Benefícios de Origem */}
            <div style={{ background: '#1a1d2e', border: '1px solid #32385a', borderRadius: 10, padding: 18 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                    <h3 style={{ margin: 0, color: '#ffd700', fontSize: '1rem', fontFamily: 'Tormenta, serif' }}>
                        Benefícios de Origem {origemNome ? `(${origemNome})` : ''}
                    </h3>
                    {beneficiosOrigem.length > 0 && !['golem', 'golem desperto', 'mashin'].includes((ficha.cabecalho?.raca || '').toLowerCase()) && (
                        <span style={{ fontSize: '0.82rem', color: escolhasOrigem.length === 2 ? '#81c784' : '#ffb74d', fontWeight: 700 }}>
                            {escolhasOrigem.length} / 2 escolhidos
                        </span>
                    )}
                </div>
                {(['golem', 'golem desperto', 'mashin'].includes((ficha.cabecalho?.raca || '').toLowerCase())
                    || (ficha.habilidades || []).some(h => h.efeitos?.sem_origem)) ? (
                    <div style={{
                        background: 'rgba(211, 47, 47, 0.12)',
                        border: '1px dashed #ef5350',
                        borderRadius: 8,
                        padding: '12px 14px',
                        color: '#ffcdd2',
                        fontSize: '0.86rem',
                        display: 'flex',
                        alignItems: 'center',
                        gap: 8,
                    }}>
                        <T20Icon name="imunidade" size={16} color="#ef5350" />
                        <span>
                            <strong>Origem Bloqueada — Propósito de Criação:</strong> {ficha.cabecalho?.raca} não escolhe Origem e recebe <strong>+1 Poder Geral</strong> no lugar.
                        </span>
                    </div>
                ) : infoOrigem?.regional ? (
                    <div style={{
                        background: 'rgba(46, 125, 50, 0.14)',
                        border: '1px solid #2e7d32',
                        borderRadius: 8,
                        padding: '12px 14px',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: 6,
                    }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                            <span style={{ color: '#81c784', fontWeight: 700, fontSize: '0.88rem' }}>
                                Benefício Único Regional (Automático)
                            </span>
                            {infoOrigem.regiao && (
                                <span style={{ fontSize: '0.72rem', padding: '2px 8px', borderRadius: 999, background: 'rgba(46,125,50,0.35)', color: '#dcedc8' }}>
                                    {infoOrigem.regiao}
                                </span>
                            )}
                        </div>
                        <p style={{ color: '#e2e8f0', fontSize: '0.85rem', margin: 0, lineHeight: 1.45 }}>
                            {infoOrigem.beneficio_texto || infoOrigem.descricao}
                        </p>
                        {infoOrigem.itens && (
                            <p style={{ color: '#94a3b8', fontSize: '0.78rem', margin: 0 }}>
                                <strong>Itens iniciais:</strong> {infoOrigem.itens}
                            </p>
                        )}
                    </div>
                ) : beneficiosOrigem.length === 0 ? (
                    <p style={{ color: '#94a3b8', fontSize: '0.86rem', margin: 0 }}>
                        {origemNome === 'Amnésico'
                            ? 'Amnésico recebe Lembranças Graduais automaticamente e escolhe benefícios com o mestre.'
                            : 'Nenhuma origem selecionada (ou raça sem origem).'}
                    </p>
                ) : (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                        {beneficiosOrigem.map(ben => {
                            const ativo = escolhasOrigem.includes(ben);
                            const bloqueado = !ativo && escolhasOrigem.length >= 2;
                            return (
                                <button
                                    key={ben}
                                    type="button"
                                    disabled={bloqueado}
                                    onClick={() => handleToggleBeneficioOrigem(ben)}
                                    style={{
                                        padding: '8px 14px',
                                        borderRadius: 8,
                                        border: ativo ? '2px solid #ffd700' : '1px solid #3a4066',
                                        background: ativo ? 'rgba(255, 215, 0, 0.15)' : '#121524',
                                        color: ativo ? '#fff' : bloqueado ? '#555' : '#cbd5e1',
                                        cursor: bloqueado ? 'not-allowed' : 'pointer',
                                        fontWeight: ativo ? 700 : 500,
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: 6,
                                    }}
                                >
                                    {ativo && <T20Icon name="check" size={14} color="#ffd700" />}
                                    {ben}
                                </button>
                            );
                        })}
                    </div>
                )}
            </div>

            {/* 1.5 Escolhas Interativas de Raça & Origem Regional (Suplementos) */}
            <EscolhasDinamicasPanel
                ficha={ficha}
                habilidades={ficha.habilidades || []}
                dadosEscolhas={dadosEscolhas}
                dadosHabilidadesClasse={dadosHabilidadesClasse}
                dadosMagias={dadosMagias}
                listaPoderes={listaPoderes}
                onChangeEscolha={(habNome, chave, valor) => {
                    const novas = (ficha.habilidades || []).map((h: any) =>
                        h.nome === habNome
                            ? {
                                ...h,
                                escolhas_aplicadas: {
                                    ...(h.escolhas_aplicadas || {}),
                                    [chave]: valor,
                                },
                            }
                            : h
                    );
                    updateFicha({ habilidades: novas }, true);
                }}
            />

            {/* 2. Poder Concedido da Divindade */}
            {deusNome && poderesDeus.length > 0 && (
                <div style={{ background: '#1a1d2e', border: '1px solid #32385a', borderRadius: 10, padding: 18 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                        <h3 style={{ margin: 0, color: '#ffd700', fontSize: '1rem', fontFamily: 'Tormenta, serif' }}>
                            Poder{maxPoderesConcedidos > 1 ? 'es' : ''} Concedido{maxPoderesConcedidos > 1 ? 's' : ''} — {deusNome}
                        </h3>
                        <span style={{ fontSize: '0.82rem', color: poderesConcedidosAtuais.length === maxPoderesConcedidos ? '#81c784' : '#ffb74d', fontWeight: 700 }}>
                            {poderesConcedidosAtuais.length} / {maxPoderesConcedidos} escolhido{maxPoderesConcedidos > 1 ? 's' : ''}
                        </span>
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 10 }}>
                        {poderesDeus.map(nomeP => {
                            const ativo = poderesConcedidosAtuais.includes(nomeP);
                            const bloqueado = !ativo && maxPoderesConcedidos > 1 && poderesConcedidosAtuais.length >= maxPoderesConcedidos;
                            const desc = dadosPoderesConcedidos?.[nomeP]?.descricao || '';
                            return (
                                <button
                                    key={nomeP}
                                    type="button"
                                    disabled={bloqueado}
                                    onClick={() => handleSelectPoderConcedido(nomeP)}
                                    style={{
                                        textAlign: 'left',
                                        padding: 12,
                                        borderRadius: 8,
                                        border: ativo ? '2px solid #ffd700' : '1px solid #3a4066',
                                        background: ativo ? 'rgba(255, 215, 0, 0.14)' : '#121524',
                                        cursor: bloqueado ? 'not-allowed' : 'pointer',
                                        opacity: bloqueado ? 0.5 : 1,
                                    }}
                                >
                                    <div style={{ color: ativo ? '#ffd700' : '#f1f5f9', fontWeight: 700, fontSize: '0.92rem', marginBottom: 4 }}>
                                        {nomeP}
                                    </div>
                                    <div style={{ color: '#94a3b8', fontSize: '0.78rem', lineHeight: 1.4 }}>
                                        {desc}
                                    </div>
                                </button>
                            );
                        })}
                    </div>
                </div>
            )}

            {/* 3. Poderes de Classe / Gerais por Nível */}
            <div style={{ background: '#1a1d2e', border: '1px solid #32385a', borderRadius: 10, padding: 18 }}>
                <h3 style={{ margin: '0 0 12px', color: '#ffd700', fontSize: '1rem', fontFamily: 'Tormenta, serif' }}>
                    Poderes de Nível ({poderesClasseAtuais.length} / {slotsPoderes})
                </h3>
                {slotsPoderes === 0 ? (
                    <p style={{ color: '#94a3b8', fontSize: '0.86rem', margin: 0 }}>
                        No 1º nível você ainda não possui slots de poder de classe. Eles são liberados a partir do 2º nível!
                    </p>
                ) : (
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                        {Array.from({ length: slotsPoderes }).map((_, i) => {
                            const atual = poderesClasseAtuais[i] || '';
                            return (
                                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                                    <span style={{ width: 55, color: '#94a3b8', fontSize: '0.85rem', fontWeight: 600 }}>Nível {i + 2}</span>
                                    <div style={{ flex: 1, padding: '10px 12px', background: '#121524', border: '1px solid #3a4066', borderRadius: 6, color: atual ? '#fff' : '#64748b' }}>
                                        {atual || 'Nenhum poder selecionado'}
                                    </div>
                                    <button
                                        type="button"
                                        onClick={() => setSlotEmEdicao(i)}
                                        style={{ padding: '9px 14px', borderRadius: 6, border: 'none', background: atual ? '#2e7d32' : '#1976d2', color: '#fff', fontWeight: 700, cursor: 'pointer' }}
                                    >
                                        {atual ? 'Trocar' : 'Escolher'}
                                    </button>
                                    {atual && (
                                        <button
                                            type="button"
                                            title="Remover poder deste slot"
                                            onClick={() => handleRemoverPoderNivel(i)}
                                            style={{ padding: '9px 11px', borderRadius: 6, border: '1px solid #ff5252', background: 'rgba(255,82,82,0.15)', color: '#ff8a80', fontWeight: 700, cursor: 'pointer' }}
                                        >
                                            ✕
                                        </button>
                                    )}
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>

            <PowerSelectorModal
                isOpen={slotEmEdicao !== null}
                onClose={() => setSlotEmEdicao(null)}
                onSelect={handleSelectPoderNivel}
                ficha={ficha}
                listaPoderes={poderesDisponiveisModal}
                listaRestrita={poderesDisponiveisModal.map(p => p.nome)}
                listaPericias={listaTodasPericias}
                dadosMagias={dadosMagias}
                dadosHabilidades={dadosHabilidades}
                dadosHabilidadesRaciais={dadosHabilidadesRaciais}
                tipoEscolha="poder"
                titulo={slotEmEdicao !== null ? `Poder de Nível ${slotEmEdicao + 2}` : 'Escolher Poder'}
                itensBloqueados={poderesClasseAtuais.filter(
                    (nome, idx) => idx !== slotEmEdicao && !PODERES_REPETIVEIS.has(nome),
                )}
            />
        </div>
    );
}