import { gerarPDF, gerarODT, gerarXLSX } from '../utils/gerarPDF';
import { ToggleRestricaoDeuses, REGRA_DEUSES_LIVRES, FONTE_DEUSES_MENORES, obterDeusHerancaSuraggel, obterDeusLinhagemAbencoada } from '../components/ToggleRestricaoDeuses';
import { useState, useEffect, useMemo } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import '../Ficha.css';
import { useFicha } from '../hooks/useFicha';

// Componentes Modulares
import { PowerSelectorModal } from '../components/PowerSelectorModal';
import { CondicoesRaciais } from '../components/CondicoesRaciais';
import { AbilityConfigModal } from '../components/AbilityConfigModal';
import { LevelUpModal } from '../components/LevelUpModal';
import { GrimorioModal } from '../components/GrimorioModal';
import { FullGrimorioModal } from '../components/FullGrimorioModal';
import { SpellDetailsModal, recalcularSpellRollConfig, type SpellRollConfig } from '../components/SpellDetailsModal';
import { SpellSummary } from '../components/SpellSummary';
import { AttributeCard } from '../components/AttributeCard';
import { SkillList } from '../components/SkillList';
import { StatusBars } from '../components/StatusBars';
import { RacialAttributeModal } from '../components/RacialAttributeModal';
import { EntitySelectorModal, type EntityItem } from '../components/EntitySelectorModal';
import { AbilityCard } from '../components/AbilityCard';
import { EquipamentoCard } from '../components/EquipamentoCard';
import { AttackList } from '../components/AttackList';
import { T20Icon, getEfeitoVisual } from '../components/T20Icon';
import { formatarResumoDeus, formatarTooltipDeus } from '../utils/deusTooltip';
import { formatarResumoClasse, formatarDescricaoClasse, formatarTooltipClasse } from '../utils/classeTooltip';
import { formatarResumoOrigem, formatarTooltipOrigem } from '../utils/origemTooltip';
import {
    SUPLEMENTOS_OFICIAIS,
    TODOS_SUPLEMENTOS_IDS,
    entidadePermitidaPorSuplementos,
} from '../utils/suplementos';
import { SeletorSuplementos } from '../components/SeletorSuplementos';
import { RetratoPersonagemModal } from '../components/RetratoPersonagemModal';
import { AnotacoesCard } from '../components/AnotacoesCard';
import { ToquesFinaisTab, TABELA_TAMANHO_TOOLTIP } from '../components/ToquesFinaisTab';
import { DistincoesPanel } from '../components/suplementos/DistincoesPanel';
import { MelhorAmigoPanel } from '../components/suplementos/MelhorAmigoPanel';
import { RegrasOpcionaisPanel } from '../components/suplementos/RegrasOpcionaisPanel';
import { RacasAbertasConfig } from '../components/RacasAbertasConfig';
import { REGRA_RACAS_ABERTAS, calcularSlotsRaca } from '../utils/racasAbertas';
import { ehMetodoCompra, obterPontosMetodo } from '../utils/geracaoAtributos';
import {
    calcularNivelTotal,
    obterClassesElegiveisPoder,
    classeBloqueadaPorVariante,
    calcularDeusesPermitidosMulticlasse,
} from '../utils/multiclasse';
import { DuendeHelperModal } from '../components/suplementos/DuendeHelperModal';
import { GolemConfigModal } from '../components/GolemConfigModal';
import { SuraggelConfigModal } from '../components/SuraggelConfigModal';
import { Roll20InstallModal } from '../components/Roll20InstallModal';
import { useRoll20Bridge } from '../utils/roll20Bridge';

// Tipos
import type { Magia } from '../types';

const MAPA_ATTR_KEY: Record<string, string> = { 'forca': 'for', 'destreza': 'des', 'constituicao': 'con', 'inteligencia': 'int', 'sabedoria': 'sab', 'carisma': 'car' };
const TABELA_CUSTO: Record<string, number> = { "-1": -1, "0": 0, "1": 1, "2": 2, "3": 4, "4": 7 };

const extrairPoderesDaClasse = (dadosHabilidadesClasse: any, nomeClasse: string) => {
    return Object.values(dadosHabilidadesClasse || {})
        // @ts-ignore
        .filter((h: any) => h.classe === nomeClasse && h.tipo && h.tipo.includes("Poder de"))
        .map((h: any) => ({
            nome: h.nome,
            tipo: h.tipo,
            categoria: h.classe,
            fonte: h.fonte,
            descricao: h.descricao,
            requisitos: h.requisitos || []
        }));
};

function Ficha() {
    const { id } = useParams();
    const navigate = useNavigate();
    const roll20 = useRoll20Bridge();
    const [modalRoll20Aberto, setModalRoll20Aberto] = useState(false);
    const [showLivrosModal, setShowLivrosModal] = useState(false);
    const [showRetratoModal, setShowRetratoModal] = useState(false);
    const [enviandoRoll20, setEnviandoRoll20] = useState(false);
    const [feedbackRoll20, setFeedbackRoll20] = useState<string | null>(null);

    const {
        ficha, setFicha, loading,
        dadosClasses, dadosOrigens, dadosRacas, dadosEquipamentos, dadosHabilidadesClasse, dadosMagias,
        listaRacas, listaClasses, listaOrigens, listaTodasPericias, listaPoderes,
        listaDeuses, dadosDeuses, dadosHabilidades,
        dadosHabilidadesRaciais, dadosDistincoes,
        showHabilidadesPanel, setShowHabilidadesPanel,
        habilidadesEmEdicao, setHabilidadesEmEdicao,
        origemBeneficiosEmEdicao, setOrigemBeneficiosEmEdicao,
        classPowersEmEdicao, setClassPowersEmEdicao,
        subclasseEmEdicao, setSubclasseEmEdicao,
        devocaoEmEdicao, setDevocaoEmEdicao,
        fundamentalistaEmEdicao, setFundamentalistaEmEdicao,
        linhagemEmEdicao, setLinhagemEmEdicao, tipoDanoEmEdicao, setTipoDanoEmEdicao, deusLinhagemEmEdicao, setDeusLinhagemEmEdicao, poderesEscolhasEmEdicao, setPoderesEscolhasEmEdicao,
        dadosEscolhas,
        updateFicha, handleAtributoBaseChange, montarHabilidadesParaPanel, handleSaveEscolhas
    } = useFicha(id);

    const [escolhasRaciais, setEscolhasRaciais] = useState<string[]>([]);
    const [showRacialModal, setShowRacialModal] = useState(false);
    const [activeTab, setActiveTab] = useState<'atributos' | 'efeitos' | 'descricao' | 'suplementos'>('atributos');
    const [showDuendeHelper, setShowDuendeHelper] = useState(false);
    const [golemModal, setGolemModal] = useState<{ aberto: boolean; passo: 'versao' | 'configurar' }>({
        aberto: false,
        passo: 'versao',
    });
    const [suraggelModal, setSuraggelModal] = useState<{ aberto: boolean; raca: string }>({
        aberto: false,
        raca: 'Suraggel (Aggelus)',
    });

    const [showGrimorio, setShowGrimorio] = useState(false);
    const [showLevelUpModal, setShowLevelUpModal] = useState(false);
    const [selectorAtivo, setSelectorAtivo] = useState<'raca' | 'origem' | 'deus' | 'classe' | 'multiclasse' | null>(null);
    const [showFullGrimorio, setShowFullGrimorio] = useState(false);
    const [viewSpell, setViewSpell] = useState<Magia | null>(null);
    const [spellConfigs, setSpellConfigs] = useState<Record<string, SpellRollConfig>>({});

    const [isFlying, setIsFlying] = useState(false);
    const [isAquatic, setIsAquatic] = useState(false);
    const [exportandoPdf, setExportandoPdf] = useState(false);
    const [exportandoOdt, setExportandoOdt] = useState(false);
    const [exportandoXlsx, setExportandoXlsx] = useState(false);

    const [selectorModalOpen, setSelectorModalOpen] = useState(false);
    const [selectorConfig, setSelectorConfig] = useState<any>({});
    const [showHistorico, setShowHistorico] = useState(false);
    const [historicoData, setHistoricoData] = useState<any[]>([]);
    const [loadingHistorico, setLoadingHistorico] = useState(false);

    useEffect(() => {
        if (ficha) {
            setEscolhasRaciais(ficha.escolhas_atributos_raciais || []);
        }
    }, [ficha?.cabecalho.raca, ficha?.escolhas_atributos_raciais]);

    useEffect(() => {
        if (!ficha || selectorAtivo !== 'origem') return;
        const rLow = (ficha.cabecalho.raca || '').toLowerCase();
        const bloq = ['golem', 'golem desperto', 'mashin'].includes(rLow)
            || (ficha.habilidades || []).some((h: any) => h.efeitos?.sem_origem || h.escolhas_aplicadas?.sem_origem);
        if (bloq) {
            setSelectorAtivo(null);
        }
    }, [ficha, selectorAtivo]);

    useEffect(() => {
        if (ficha?.combate?.spell_configs && typeof ficha.combate.spell_configs === 'object') {
            setSpellConfigs(ficha.combate.spell_configs as Record<string, SpellRollConfig>);
        }
    }, [id, ficha?.combate?.spell_configs]);

    const spellConfigsEfetivos = useMemo(() => {
        if (!ficha) return spellConfigs;
        const magiasPorNome = new Map((ficha.combate?.magias || []).map((m: any) => [m.nome, m]));
        const out: Record<string, SpellRollConfig> = {};
        for (const [nome, cfg] of Object.entries(spellConfigs)) {
            const magia = magiasPorNome.get(nome);
            out[nome] = magia ? recalcularSpellRollConfig(magia, ficha, cfg) : cfg;
        }
        return out;
    }, [spellConfigs, ficha]);

    const handleSpellConfigChange = (nomeMagia: string, cfg: SpellRollConfig) => {
        const atual = spellConfigs[nomeMagia];
        const mesmoInput = atual
            && JSON.stringify(atual.aprimoramentosQtd || {}) === JSON.stringify(cfg.aprimoramentosQtd || {})
            && JSON.stringify(atual.metamagiasAtivas || {}) === JSON.stringify(cfg.metamagiasAtivas || {})
            && Boolean(atual.comoRitual) === Boolean(cfg.comoRitual)
            && Boolean(atual.truqueAtivo) === Boolean(cfg.truqueAtivo)
            && (atual.gifUrl || '') === (cfg.gifUrl || '')
            && (atual.gifPosicao || 'topo') === (cfg.gifPosicao || 'topo');
        if (mesmoInput) return;

        const temAlgumAtivo = cfg.truqueAtivo
            || cfg.comoRitual
            || Boolean((cfg.gifUrl || '').trim())
            || Object.values(cfg.aprimoramentosQtd || {}).some(v => Number(v) > 0)
            || Object.values(cfg.metamagiasAtivas || {}).some(Boolean);
        if (!atual && !temAlgumAtivo) return;
        const next = { ...spellConfigs };
        if (temAlgumAtivo) {
            next[nomeMagia] = cfg;
        } else {
            delete next[nomeMagia];
        }
        setSpellConfigs(next);
        if (ficha) {
            updateFicha({ combate: { ...ficha.combate, spell_configs: next } }, true);
        }
    };

    const handleSelecionarEntidade = (tipo: 'raca' | 'origem' | 'deus' | 'classe', nome: string) => {
        if (!ficha) return;
        
        if (tipo === 'raca') {
            const supsAtivos = (ficha.suplementos_ativos && ficha.suplementos_ativos.length > 0)
                ? ficha.suplementos_ativos
                : TODOS_SUPLEMENTOS_IDS;
            if (nome === 'Golem' && supsAtivos.includes('Ameaças de Arton')) {
                setSelectorAtivo(null);
                setGolemModal({ aberto: true, passo: 'versao' });
                return;
            }
            if ((nome === 'Suraggel (Aggelus)' || nome === 'Suraggel (Sulfure)') && supsAtivos.includes('Deuses de Arton')) {
                setSelectorAtivo(null);
                setSuraggelModal({ aberto: true, raca: nome });
                return;
            }
            // Lógica exata do onChange original: limpa escolhas raciais e perícias de racial
            const periciasLimpas = { ...(ficha.pericias || {}) };
            const chavesPericia = ['pericia_escolha', 'pericia_1', 'pericia_2', 'pericia_bonus_0', 'pericia_bonus_1', 'memoria_postuma'];
            (ficha.habilidades || []).forEach((h: any) => {
                if (!(h.tipo || '').includes('Racial')) return;
                chavesPericia.forEach(k => {
                    const v = h.escolhas_aplicadas?.[k];
                    if (typeof v === 'string' && v && periciasLimpas[v]) {
                        periciasLimpas[v] = { ...periciasLimpas[v], treino: 0 };
                    }
                });
            });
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
                pericias: periciasLimpas
            }, true);
        }
        
        if (tipo === 'origem') {
            updateFicha({
                cabecalho: { ...ficha.cabecalho, origem: nome },
                escolhas_origem: []
            }, true);
        }
        
        if (tipo === 'deus') {
            updateFicha({ cabecalho: { ...ficha.cabecalho, deus: nome } }, true);
        }
        
        if (tipo === 'classe') {
            const novasClasses = [...ficha.classes];
            novasClasses[0] = { ...novasClasses[0], nome: nome, subclasse: undefined };
            updateFicha({ classes: novasClasses, pericias: {} }, true);
        }
        
        setSelectorAtivo(null);
    };

    const handleUpdateInventario = (novoInventario: any) => {
        updateFicha({ inventario: novoInventario }, true);
    };

    const handleSalvarAtributosRaciais = () => {
        updateFicha({ escolhas_atributos_raciais: escolhasRaciais });
        setShowRacialModal(false);
    };

    const abrirSeletor = (tipo: string, titulo: string, listaRestrita: string[] = [], categoriaFixa: string | undefined = undefined, onConfirm?: (val: string) => void, itensBloqueados: string[] = []) => {
        setSelectorConfig({ tipo: tipo === 'ambos' ? 'ambos' : tipo, titulo, listaRestrita, categoriaFixa, itensBloqueados, callback: (val: string) => { if (onConfirm) onConfirm(val); setSelectorModalOpen(false); } });
        setSelectorModalOpen(true);
    };

    const handleAtivarHabilidade = (custo: number, nome: string) => {
        if (!ficha) return;

        const habilidade = ficha.habilidades.find(h => h.nome === nome);
        const efeitosRaw = (habilidade?.efeitos as any) || {};
        const efeitosAtivaveis = efeitosRaw.habilidade_ativavel || {};
        const modificadores = efeitosAtivaveis.modificadores || [];

        const statusAny = ficha.status as any;
        const buffsAtuais: any[] = statusAny.buffs || [];
        const jaEstaAtivo = buffsAtuais.some((b: any) => b.origem === nome);

        let novosBuffs = [...buffsAtuais];
        let pmAtual = ficha.status.pm.atual;

        if (jaEstaAtivo) {
            novosBuffs = novosBuffs.filter((b: any) => b.origem !== nome);
            if (nome === "Asas de Borboleta") setIsFlying(false);
            if (nome === "Transformação Anfíbia") setIsAquatic(false);
            console.log(`❌ ${nome} desativado.`);
        } else {
            if (pmAtual < custo) {
                alert("Pontos de Mana insuficientes!");
                return;
            }
            pmAtual -= custo;

            if (modificadores.length > 0) {
                modificadores.forEach((mod: any) => {
                    novosBuffs.push({
                        origem: nome,
                        atributo: mod.atributo,
                        valor: mod.valor,
                        duracao: efeitosAtivaveis.duracao || "Cena"
                    });
                });
            } else {
                // Buff MARCADOR: habilidades ativáveis SEM modificadores
                // numéricos (Transformação Anfíbia, Asas de Borboleta)
                // precisam de um buff para que jaEstaAtivo detecte a
                // desativação no próximo clique
                novosBuffs.push({
                    origem: nome,
                    atributo: "marcador_ativacao",
                    valor: 0,
                    duracao: efeitosAtivaveis.duracao || "Cena"
                });
            }
            if (nome === "Asas de Borboleta") setIsFlying(true);
            if (nome === "Transformação Anfíbia") setIsAquatic(true);

            console.log(`⚡ ${nome} ativado!`);
        }

        updateFicha({
            status: {
                ...ficha.status,
                pm: { ...ficha.status.pm, atual: pmAtual },
                // @ts-ignore
                buffs: novosBuffs
            }
        }, true);
    };

    
    // ─── LEVEL-UP ASSISTIDO (modal 2 etapas + grava histórico) ───
    const handleLevelUp = () => {
        if (!ficha || !id) return;
        const nivelAtual = calcularNivelTotal(ficha.classes);
        if (nivelAtual >= 20) {
            alert("Nível 20 é o máximo do T20!");
            return;
        }
        setShowLevelUpModal(true);
    };

    const handleConfirmLevelUp = async (classeAlvo?: string) => {
        if (!ficha || !id) return null;
        const snapshotAntes = {
            pvAntes: ficha.status?.pv?.maximo ?? 0,
            pmAntes: ficha.status?.pm?.maximo ?? 0,
            circuloAntes: ficha.combate?.circulo_maximo ?? 0,
            habsAntes: (ficha.habilidades || []).map(h => h.nome),
        };
        try {
            const { subirNivelPersonagem, fetchPersonagem } = await import('../services/api');
            const resp = await subirNivelPersonagem(id, ficha, classeAlvo);
            if (resp?.data && resp.data.cabecalho) {
                setFicha(resp.data);
            } else {
                const atualizada = await fetchPersonagem(id);
                if (atualizada?.data) {
                    setFicha(atualizada.data);
                }
            }
            return snapshotAntes;
        } catch (err) {
            alert("Erro ao subir de nível: " + (err as Error).message);
            return null;
        }
    };


    const carregarHistorico = async () => {
        if (!id) return;
        setLoadingHistorico(true);
        try {
            const { fetchHistoricoPersonagem } = await import('../services/api');
            const resp = await fetchHistoricoPersonagem(id);
            setHistoricoData(resp.data || []);
        } catch (err) {
            console.error("Erro ao carregar histórico:", err);
            setHistoricoData([]);
        } finally {
            setLoadingHistorico(false);
        }
    };

    const handleRestaurarEvento = async (eventoId: string) => {
        if (!id) return;
        const evento = historicoData.find(e => e.id === eventoId);
        if (!evento) return;
        if (!confirm(`Restaurar ficha ao nível ${evento.nivel}?\n\nResumo: ${(evento.resumo || []).join(', ')}\n\nIsso criará um novo evento de restauração no histórico.`)) return;
        try {
            const { restaurarEventoHistorico } = await import('../services/api');
            await restaurarEventoHistorico(id, eventoId);
            alert("✅ Ficha restaurada com sucesso!");
            window.location.reload();
        } catch (err) {
            alert("Erro ao restaurar: " + (err as Error).message);
        }
    };

    const handleMostrarHistorico = () => {
        setShowHistorico(true);
        carregarHistorico();
    };

if (loading || !ficha) return <div className="loading-screen">Carregando grimório...</div>;

    const calcularPontosGastos = () => {
        let gastos = 0;
        Object.values(ficha.atributos_base).forEach(val => gastos += TABELA_CUSTO[String(val)] || 0);
        return gastos;
    };
    const ehCompraAtributos = ehMetodoCompra(ficha.metodo_atributos);
    const pontosTotalMetodo = obterPontosMetodo(ficha.metodo_atributos);
    const pontosRestantes = pontosTotalMetodo - calcularPontosGastos();

    const racaNome = ficha.cabecalho.raca;
    const infoRacaAtual = dadosRacas?.[racaNome] || { attrs: {}, escolhas: 0 };
    const chassiGolemAtual = ficha.golem_config?.chassi;
    const qtdEscolhasRacial =
        racaNome === 'Golem Desperto' && (chassiGolemAtual === 'bronze' || chassiGolemAtual === 'mashin')
            ? 2
            : (infoRacaAtual.escolhas || 0);
    const usaRacasAbertas = (ficha.regras_opcionais_ativas || []).includes(REGRA_RACAS_ABERTAS);
    const { slots: slotsRacaAberta } = calcularSlotsRaca(racaNome, dadosRacas, ficha.golem_config);
    const modoRacaAberta = usaRacasAbertas && slotsRacaAberta.length > 0;

    const toggleRacialChoice = (attrKey: string) => {
        const shortKey = MAPA_ATTR_KEY[attrKey];
        const exceto = new Set(((infoRacaAtual as any).escolhas_exceto || []).map((x: string) => x.toLowerCase()));
        if (exceto.has(shortKey) && !escolhasRaciais.includes(attrKey)) return;
        let novas = escolhasRaciais;
        if (escolhasRaciais.includes(attrKey)) {
            novas = escolhasRaciais.filter(k => k !== attrKey);
        } else if (escolhasRaciais.length < qtdEscolhasRacial) {
            novas = [...escolhasRaciais, attrKey];
        } else {
            alert(`Limite de ${qtdEscolhasRacial} escolhas raciais atingido.`);
            return;
        }
        setEscolhasRaciais(novas);
        // FONTE ÚNICA DE VERDADE: persiste já; o effect resincroniza do servidor
        updateFicha({ escolhas_atributos_raciais: novas }, true);
    };

    const poderesDaClasse = (() => {
        if (!ficha) return [];
        const elegiveis = obterClassesElegiveisPoder(ficha.classes);
        const listaBase = elegiveis.length > 0 ? elegiveis : ficha.classes.slice(0, 1);
        const vistos = new Set<string>();
        const out: any[] = [];
        for (const c of listaBase) {
            for (const p of extrairPoderesDaClasse(dadosHabilidadesClasse, c.nome)) {
                if (p?.nome && !vistos.has(p.nome)) {
                    vistos.add(p.nome);
                    out.push(p);
                }
            }
        }
        return out;
    })();
    const poderesDistincoesAdmitidas = (calcularNivelTotal(ficha.classes) >= 5)
        ? (ficha.distincoes || [])
            .filter(d => d.admitido)
            .flatMap(d => {
                const info = dadosDistincoes?.[d.nome];
                return (info?.poderes || []).map((p: any) => ({
                    nome: p.nome,
                    tipo: 'Poder de Distinção',
                    categoria: `Distinção: ${d.nome}`,
                    descricao: p.descricao || '',
                    requisitos: p.requisitos || [],
                }));
            })
        : [];
    const poderesMistos = [...listaPoderes, ...poderesDaClasse, ...poderesDistincoesAdmitidas];

    const handleTrocarPoderAlmaMudanca = (poderAntigo: string) => {
        if (!ficha) return;
        const deusNome = ficha.cabecalho?.deus || '';
        const poderesDeus: string[] = deusNome && dadosDeuses?.[deusNome]?.poderes
            ? (dadosDeuses[deusNome].poderes as any[]).map((p: any) => typeof p === 'string' ? p : p.nome).filter(Boolean)
            : [];
        const poderesTodasClasses = (ficha.classes || []).flatMap(c => extrairPoderesDaClasse(dadosHabilidadesClasse, c.nome));
        const nomesElegiveis = Array.from(new Set([
            ...listaPoderes.filter((p: any) => {
                if (p.is_general !== undefined) return p.is_general === true;
                const t = (p.tipo || p.categoria || '').toString();
                return !t.includes('Racial') && !t.includes('Raça') && !t.includes('Origem') && !t.includes('Concedido') && !t.includes('Classe') && !t.includes('Poder de');
            }).map((p: any) => p.nome),
            ...poderesTodasClasses.map((p: any) => p.nome),
            ...poderesDeus,
            ...poderesDistincoesAdmitidas.map((p: any) => p.nome),
        ])).filter(Boolean);

        const bloqueados = Array.from(new Set([
            'Alma de Mudança',
            poderAntigo,
            ...(ficha.habilidades || []).map(h => h.nome),
        ]));

        abrirSeletor(
            'poder',
            `Alma de Mudança — Trocar "${poderAntigo}" por:`,
            nomesElegiveis,
            undefined,
            (novoNome: string) => {
                const habs = [...(ficha.habilidades || [])];
                const idxAntigo = habs.findIndex(h => h.nome === poderAntigo);
                if (idxAntigo < 0) return;
                const habAntiga = habs[idxAntigo];

                const dadosNovo: any =
                    poderesMistos.find((p: any) => p.nome === novoNome) ||
                    poderesTodasClasses.find((p: any) => p.nome === novoNome) ||
                    dadosHabilidades?.[novoNome] ||
                    Object.values(dadosHabilidades || {}).find((h: any) => h.nome === novoNome) ||
                    Object.values(dadosHabilidadesClasse || {}).find((h: any) => h.nome === novoNome);

                const novaHab: any = {
                    nome: novoNome,
                    tipo: dadosNovo?.tipo || (dadosNovo?.categoria ? `Poder de ${dadosNovo.categoria}` : 'Poder Geral'),
                    descricao: dadosNovo?.descricao || '',
                    efeitos: dadosNovo?.efeitos || {},
                    escolhas_aplicadas: {},
                    nivel_obtido: habAntiga.nivel_obtido,
                };

                habs[idxAntigo] = novaHab;

                const idxAlma = habs.findIndex(h => h.nome === 'Alma de Mudança');
                if (idxAlma >= 0) {
                    const alma = habs[idxAlma];
                    const escAtual: any = { ...(alma.escolhas_aplicadas || {}) };
                    const trocasAtuais: any[] = Array.isArray(escAtual.trocas_alma_mudanca)
                        ? [...escAtual.trocas_alma_mudanca]
                        : [];
                    trocasAtuais.push({
                        antigo: poderAntigo,
                        novo: novoNome,
                        backup: habAntiga,
                    });
                    escAtual.trocas_alma_mudanca = trocasAtuais;
                    habs[idxAlma] = { ...alma, escolhas_aplicadas: escAtual };
                }

                updateFicha({ habilidades: habs }, true);
            },
            bloqueados
        );
    };

    const deusesLivres = (ficha?.regras_opcionais_ativas || []).includes(REGRA_DEUSES_LIVRES);
    const alternarDeusesLivres = (ativo: boolean) => {
        if (!ficha) return;
        const atuais = ficha.regras_opcionais_ativas || [];
        const semFlag = atuais.filter((r: string) => r !== REGRA_DEUSES_LIVRES);
        updateFicha({ regras_opcionais_ativas: ativo ? [...semFlag, REGRA_DEUSES_LIVRES] : semFlag }, true);
    };
    const incluirDeusesMenores = (ficha?.suplementos_ativos || []).includes(FONTE_DEUSES_MENORES);
    const alternarDeusesMenores = (ativo: boolean) => {
        if (!ficha) return;
        const atuais = ficha.suplementos_ativos || [];
        const semFlag = atuais.filter((s: string) => s !== FONTE_DEUSES_MENORES);
        updateFicha({ suplementos_ativos: ativo ? [...semFlag, FONTE_DEUSES_MENORES] : semFlag }, true);
    };
    const deusHerancaPlanar = obterDeusHerancaSuraggel(ficha);
    const deusLinhagemAbencoada = obterDeusLinhagemAbencoada(ficha);
    const getDeusesPermitidos = () => {
        if (!ficha) return [];
        const raca = ficha.cabecalho.raca;
        return calcularDeusesPermitidosMulticlasse(
            listaDeuses,
            dadosDeuses,
            raca,
            ficha.classes || [],
            deusesLivres,
            deusHerancaPlanar,
            deusLinhagemAbencoada,
        );
    };
    const deusesDisponiveis = getDeusesPermitidos();
        // 📖 Limite de magias conhecidas (badge do Grimório)
    const magiasManuais = (ficha.combate.magias || []).filter((m: any) => !String(m.fonte || '').startsWith('Habilidade:'));
    const limiteMagias = ficha.combate?.limite_magias ?? null;
    const limiteEstourado = limiteMagias !== null && magiasManuais.length > limiteMagias;

    const handleAprenderMagiaUnica = (novaMagia: Magia) => {
        if (!ficha) return;
        // 🔒 TRAVA T20: círculo máximo vem calculado do backend
        const circuloMax = ficha.combate?.circulo_maximo ?? 0;
                // 📖 TRAVA DE QUANTIDADE (backup do modal)
        const limite = ficha.combate?.limite_magias ?? null;
        if (limite !== null && limite !== undefined) {
            const manuais = (ficha.combate.magias || []).filter(
                (m: any) => !String(m.fonte || '').startsWith('Habilidade:')
            );
            const jaTem = manuais.some((m: any) => m.nome === novaMagia.nome);
            if (!jaTem && manuais.length >= limite) {
                alert(`📖 Você já conhece o máximo de magias para o seu nível (${limite}).\nNovas magias vêm com subida de nível ou poderes como Conhecimento Mágico.`);
                return;
            }
        }
        const circulo = parseInt(String(novaMagia.circulo)) || 1;
        if (circulo > circuloMax) {
            alert(`🔒 ${novaMagia.nome} é uma magia de ${circulo}º círculo.\nSeu círculo máximo atual é ${circuloMax}º (definido pela sua classe e nível).`);
            return;
        }
        const listaAtual = ficha.combate.magias || [];
        if (!listaAtual.some(m => m.nome === novaMagia.nome)) {
            const novaLista = [...listaAtual, novaMagia];
            updateFicha({ combate: { ...ficha.combate, magias: novaLista } }, true);
        }
    };

    const handleRemoverMagia = (nome: string) => {
        const novasMagias = ficha.combate.magias.filter((m: any) => m.nome !== nome);
        updateFicha({ combate: { ...ficha.combate, magias: novasMagias } }, true);
    };

    const origemNome = ficha.cabecalho.origem;
    const getDadosOrigem = (nome: string) => {
        if (!dadosOrigens) return null;
        if (dadosOrigens[nome]) return dadosOrigens[nome];
        const nomeNormalizado = nome.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
        const chaveEncontrada = Object.keys(dadosOrigens).find(k =>
            k.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase() === nomeNormalizado
        );
        return chaveEncontrada ? dadosOrigens[chaveEncontrada] : null;
    };
    const infoOrigem = getDadosOrigem(origemNome);
    const racaLowerAtual = (ficha.cabecalho.raca || '').toLowerCase();
    const origemBloqueada = ['golem', 'golem desperto', 'mashin'].includes(racaLowerAtual)
        || ficha.habilidades.some((h: any) => h.efeitos?.sem_origem || h.escolhas_aplicadas?.sem_origem);

    return (
        <div

        
 className="ficha-container">
            <LevelUpModal
                isOpen={showLevelUpModal}
                oculto={showHabilidadesPanel || showGrimorio}
                ficha={ficha}
                listaClasses={listaClasses}
                dadosClasses={dadosClasses}
                suplementosAtivos={ficha.suplementos_ativos}
                onClose={() => setShowLevelUpModal(false)}
                onConfirmLevelUp={handleConfirmLevelUp}
                onAbrirConfigHabilidades={montarHabilidadesParaPanel}
                onAbrirGrimorio={() => setShowGrimorio(true)}
            />

            <AbilityConfigModal
                isOpen={showHabilidadesPanel}
                onClose={() => setShowHabilidadesPanel(false)}
                onSave={handleSaveEscolhas}
                ficha={ficha}
                origemNome={origemNome}
                qtdEscolhasOrigem={infoOrigem?.qtd_escolhas ?? 2}
                listaBeneficiosOrigem={infoOrigem?.beneficios_lista || []}
                classeAtual={ficha.classes[0]?.nome}
                nivelAtual={ficha.classes[0]?.nivel || 1}
                dadosHabilidadesClasse={dadosHabilidadesClasse}
                listaPoderesGerais={listaPoderes}
                dadosOrigens={dadosOrigens}
                dadosDeuses={dadosDeuses}
                dadosMagias={dadosMagias}
                dadosHabilidadesRaciais={dadosHabilidadesRaciais}
             dadosEscolhas={dadosEscolhas}
             dadosDistincoes={dadosDistincoes}
                origemBeneficiosEmEdicao={origemBeneficiosEmEdicao}
                setOrigemBeneficiosEmEdicao={setOrigemBeneficiosEmEdicao}
                habilidadesEmEdicao={habilidadesEmEdicao}
                setHabilidadesEmEdicao={setHabilidadesEmEdicao}
                classPowersEmEdicao={classPowersEmEdicao}
                setClassPowersEmEdicao={setClassPowersEmEdicao}
                subclasseEmEdicao={subclasseEmEdicao}
                setSubclasseEmEdicao={setSubclasseEmEdicao}
                devocaoEmEdicao={devocaoEmEdicao}
                setDevocaoEmEdicao={setDevocaoEmEdicao}
                fundamentalistaEmEdicao={fundamentalistaEmEdicao}
                setFundamentalistaEmEdicao={setFundamentalistaEmEdicao}
             poderesEscolhasEmEdicao={poderesEscolhasEmEdicao}
             setPoderesEscolhasEmEdicao={setPoderesEscolhasEmEdicao}
             linhagemEmEdicao={linhagemEmEdicao}
             setLinhagemEmEdicao={setLinhagemEmEdicao}
             deusLinhagemEmEdicao={deusLinhagemEmEdicao}
             setDeusLinhagemEmEdicao={setDeusLinhagemEmEdicao}
             tipoDanoEmEdicao={tipoDanoEmEdicao}
             setTipoDanoEmEdicao={setTipoDanoEmEdicao}
                abrirSeletor={abrirSeletor}
            />

            <GrimorioModal
                    ficha={ficha}
                isOpen={showGrimorio}
                onClose={() => setShowGrimorio(false)}
                onAddMagia={handleAprenderMagiaUnica}
                dadosMagias={dadosMagias}
                magiasConhecidas={ficha.combate.magias || []}
                pmAtual={ficha.status.pm.atual}
                pmMaximo={ficha.status.pm.maximo}
                circuloMaximo={ficha.combate?.circulo_maximo ?? 0}
                limiteMagias={ficha.combate?.limite_magias ?? null}
                            />

            <FullGrimorioModal
                isOpen={showFullGrimorio}
                onClose={() => setShowFullGrimorio(false)}
                magias={ficha.combate.magias}
                onRemove={handleRemoverMagia}
                pmAtual={ficha.status.pm.atual}
                pmMaximo={ficha.status.pm.maximo}
            />

            <SpellDetailsModal ficha={ficha}
                magia={viewSpell}
                onClose={() => setViewSpell(null)}
                onRemove={() => { if (viewSpell) { handleRemoverMagia(viewSpell.nome); setViewSpell(null); } }}
                configInicial={viewSpell ? spellConfigsEfetivos[viewSpell.nome] : undefined}
                onConfigChange={handleSpellConfigChange}
            />

            <PowerSelectorModal
                isOpen={selectorModalOpen}
                onClose={() => setSelectorModalOpen(false)}
                onSelect={selectorConfig.callback}
                ficha={ficha}
                listaPoderes={poderesMistos}
                listaPericias={listaTodasPericias}
                dadosMagias={dadosMagias}
                dadosHabilidades={dadosHabilidades}
                tipoEscolha={selectorConfig.tipo}
                titulo={selectorConfig.titulo}
                listaRestrita={selectorConfig.listaRestrita}
                categoriaFixa={selectorConfig.categoriaFixa}
                itensBloqueados={selectorConfig.itensBloqueados}
                subclasse={subclasseEmEdicao}
            />

            <RacialAttributeModal
                isOpen={showRacialModal}
                onClose={() => setShowRacialModal(false)}
                onConfirm={handleSalvarAtributosRaciais}
                racaNome={racaNome}
                qtdEscolhas={qtdEscolhasRacial}
                escolhasAtuais={escolhasRaciais}
                onToggle={toggleRacialChoice}
                atributos={ficha.atributos}
                infoRacaAtual={infoRacaAtual}
            />

            {/* --- HEADER --- */}
            <header className="ficha-header">
                <div className="header-top-row">
                    <button className="btn-back" onClick={() => navigate('/')} style={{ display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                        <T20Icon name="voltar" size={15} /> Voltar
                    </button>

                    <button
                        type="button"
                        onClick={() => setShowRetratoModal(true)}
                        title={
                            ficha.cabecalho.imagem_url
                                ? 'Clique para alterar a imagem do personagem'
                                : 'Clique para adicionar uma imagem do personagem'
                        }
                        style={{
                            width: 46,
                            height: 46,
                            padding: 0,
                            borderRadius: 8,
                            border: `2px solid ${ficha.cabecalho.imagem_url ? '#d4af37' : '#3b4266'}`,
                            background: '#141622',
                            overflow: 'hidden',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            flexShrink: 0,
                        }}
                    >
                        {ficha.cabecalho.imagem_url ? (
                            <img
                                src={ficha.cabecalho.imagem_url}
                                alt={ficha.cabecalho.nome || 'Retrato'}
                                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                            />
                        ) : (
                            <T20Icon name="usuario" size={22} color="#64748b" />
                        )}
                    </button>

                    <input
                        className="input-nome"
                        placeholder="Nome do Personagem"
                        value={ficha.cabecalho.nome}
                        onChange={e => updateFicha({ cabecalho: { ...ficha.cabecalho, nome: e.target.value } })}
                    />

                    <div className="header-actions">
                        {(() => {
                            const supAtivos =
                                ficha.suplementos_ativos && ficha.suplementos_ativos.length > 0
                                    ? ficha.suplementos_ativos
                                    : TODOS_SUPLEMENTOS_IDS;
                            const qtdLivros = SUPLEMENTOS_OFICIAIS.filter((s) => supAtivos.includes(s.id)).length;
                            const restrito = qtdLivros < SUPLEMENTOS_OFICIAIS.length;
                            return (
                                <button
                                    type="button"
                                    onClick={() => setShowLivrosModal(true)}
                                    title="Configurar livros e suplementos permitidos nesta ficha"
                                    style={{
                                        padding: '8px 12px',
                                        backgroundColor: restrito ? 'rgba(183, 28, 28, 0.25)' : '#1e2438',
                                        color: restrito ? '#fecaca' : '#cbd5e1',
                                        border: `1px solid ${restrito ? '#b71c1c' : '#3b4266'}`,
                                        borderRadius: '4px',
                                        cursor: 'pointer',
                                        fontWeight: 'bold',
                                        display: 'inline-flex',
                                        alignItems: 'center',
                                        gap: '6px',
                                        fontSize: '0.84rem',
                                    }}
                                >
                                    <T20Icon name="grimorio" size={14} color={restrito ? '#fca5a5' : '#94a3b8'} />
                                    Livros ({qtdLivros}/{SUPLEMENTOS_OFICIAIS.length})
                                </button>
                            );
                        })()}
                        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                            <button
                                type="button"
                                disabled={enviandoRoll20}
                                onClick={async () => {
                                    if (!roll20.instalada) {
                                        setModalRoll20Aberto(true);
                                        return;
                                    }
                                    if (enviandoRoll20 || !ficha) return;
                                    setEnviandoRoll20(true);
                                    setFeedbackRoll20(null);
                                    try {
                                        const res = await roll20.enviarFicha(ficha);
                                        if (res.ok) {
                                            const info = res.macros ? ` (${res.macros} macros)` : '';
                                            setFeedbackRoll20(`Enviada${info}`);
                                            window.setTimeout(() => setFeedbackRoll20(null), 4000);
                                        } else {
                                            alert('Roll20 Bridge: ' + (res.err || 'Abra uma ficha no Roll20 primeiro.'));
                                        }
                                    } finally {
                                        setEnviandoRoll20(false);
                                    }
                                }}
                                title={
                                    roll20.instalada
                                        ? `Enviar ficha para o Roll20 (Extensão v${roll20.versaoInstalada})`
                                        : 'Instalar extensão T20 → Roll20 Bridge'
                                }
                                style={{
                                    padding: '8px 14px',
                                    backgroundColor: enviandoRoll20 ? '#555' : '#7b1fa2',
                                    color: 'white',
                                    border: roll20.desatualizada ? '1px solid #ffb74d' : '1px solid #ce93d8',
                                    borderRadius: '4px',
                                    cursor: enviandoRoll20 ? 'wait' : 'pointer',
                                    fontWeight: 'bold',
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    gap: '6px',
                                }}
                            >
                                <T20Icon name="roll20" size={15} color="#fff" />
                                {enviandoRoll20
                                    ? 'Enviando...'
                                    : feedbackRoll20
                                        ? feedbackRoll20
                                        : roll20.instalada
                                            ? 'Roll20'
                                            : 'Instalar Roll20'}
                            </button>
                            {roll20.instalada && (
                                <button
                                    type="button"
                                    onClick={() => setModalRoll20Aberto(true)}
                                    title={roll20.desatualizada ? 'Nova versão da extensão Roll20 disponível — clique para atualizar' : 'Ajuda / Reinstalar extensão Roll20'}
                                    style={{
                                        padding: '8px 9px',
                                        backgroundColor: roll20.desatualizada ? 'rgba(255, 152, 0, 0.2)' : '#2a2233',
                                        color: roll20.desatualizada ? '#ffb74d' : '#ce93d8',
                                        border: roll20.desatualizada ? '1px solid #ffb74d' : '1px solid #553366',
                                        borderRadius: '4px',
                                        cursor: 'pointer',
                                        fontSize: '0.76rem',
                                        fontWeight: 700,
                                    }}
                                >
                                    {roll20.desatualizada ? 'Atualizar' : '?'}
                                </button>
                            )}
                        </div>
                        <button
                            disabled={exportandoPdf}
                            onClick={async () => {
                                if (exportandoPdf) return;
                                setExportandoPdf(true);
                                try {
                                    await gerarPDF(ficha, id);
                                } finally {
                                    setExportandoPdf(false);
                                }
                            }}
                            style={{
                                padding: "8px 14px",
                                backgroundColor: exportandoPdf ? "#555" : "#2e7d32",
                                color: "white",
                                border: "none",
                                borderRadius: "4px",
                                cursor: exportandoPdf ? "wait" : "pointer",
                                fontWeight: "bold",
                                display: "inline-flex",
                                alignItems: "center",
                                gap: "6px",
                                opacity: exportandoPdf ? 0.8 : 1,
                            }}
                        >
                            <T20Icon name="pdf" size={15} /> {exportandoPdf ? "Gerando PDF..." : "Baixar PDF"}
                        </button>
                        <div style={{ display: 'inline-flex', alignItems: 'stretch' }}>
                            <button
                                disabled={exportandoOdt}
                                title="Exportar ficha completa editável para LibreOffice Writer (.odt)"
                                onClick={async () => {
                                    if (exportandoOdt) return;
                                    setExportandoOdt(true);
                                    try {
                                        await gerarODT(ficha, id, false);
                                    } finally {
                                        setExportandoOdt(false);
                                    }
                                }}
                                style={{
                                    padding: "8px 12px",
                                    backgroundColor: exportandoOdt ? "#555" : "#1565c0",
                                    color: "white",
                                    border: "none",
                                    borderRadius: "4px 0 0 4px",
                                    cursor: exportandoOdt ? "wait" : "pointer",
                                    fontWeight: "bold",
                                    display: "inline-flex",
                                    alignItems: "center",
                                    gap: "6px",
                                    opacity: exportandoOdt ? 0.8 : 1,
                                }}
                            >
                                <T20Icon name="pdf" size={15} /> {exportandoOdt ? "Gerando..." : "ODT"}
                            </button>
                            <button
                                disabled={exportandoOdt}
                                title="Exportar ficha compacta em 2 páginas (frente e verso) para LibreOffice Writer (.odt)"
                                onClick={async () => {
                                    if (exportandoOdt) return;
                                    setExportandoOdt(true);
                                    try {
                                        await gerarODT(ficha, id, true);
                                    } finally {
                                        setExportandoOdt(false);
                                    }
                                }}
                                style={{
                                    padding: "8px 9px",
                                    backgroundColor: exportandoOdt ? "#444" : "#0d47a1",
                                    color: "#dbeafe",
                                    border: "none",
                                    borderLeft: "1px solid rgba(255,255,255,0.22)",
                                    borderRadius: "0 4px 4px 0",
                                    cursor: exportandoOdt ? "wait" : "pointer",
                                    fontWeight: "bold",
                                    fontSize: "0.78rem",
                                    opacity: exportandoOdt ? 0.8 : 1,
                                }}
                            >
                                2 Pág.
                            </button>
                        </div>
                        <button
                            disabled={exportandoXlsx}
                            title="Exportar planilha Excel auditada com fórmulas automáticas (.xlsx)"
                            onClick={async () => {
                                if (exportandoXlsx) return;
                                setExportandoXlsx(true);
                                try {
                                    await gerarXLSX(ficha, id);
                                } finally {
                                    setExportandoXlsx(false);
                                }
                            }}
                            style={{
                                padding: "8px 14px",
                                backgroundColor: exportandoXlsx ? "#555" : "#2e7d32",
                                color: "white",
                                border: "none",
                                borderRadius: "4px",
                                cursor: exportandoXlsx ? "wait" : "pointer",
                                fontWeight: "bold",
                                display: "inline-flex",
                                alignItems: "center",
                                gap: "6px",
                                opacity: exportandoXlsx ? 0.8 : 1,
                            }}
                        >
                            <T20Icon name="nota" size={14} color="white" />
                            {exportandoXlsx ? "Gerando Excel..." : "Baixar Excel"}
                        </button>
                        <button
                            type="button"
                            title="Exportar esta ficha + histórico em JSON (.t20.json) para backup individual"
                            onClick={async () => {
                                const { exportarFichaIndividualJson } = await import('../utils/backupService');
                                await exportarFichaIndividualJson(ficha, id);
                            }}
                            style={{
                                padding: "8px 12px",
                                backgroundColor: "#1f2937",
                                color: "#ffd700",
                                border: "1px solid rgba(255, 215, 0, 0.45)",
                                borderRadius: "4px",
                                cursor: "pointer",
                                fontWeight: "bold",
                                display: "inline-flex",
                                alignItems: "center",
                                gap: "6px",
                            }}
                        >
                            <T20Icon name="download" size={14} color="#ffd700" />
                            JSON
                        </button>
                    </div>
                </div>

                <div className="header-sub">
                    <button
                        className="select-header"
                        onClick={() => setSelectorAtivo('raca')}
                        style={{ cursor: 'pointer', textAlign: 'left', background: 'rgba(30,30,50,0.6)', border: '1px solid #555', display: 'inline-flex', alignItems: 'center', gap: '5px' }}
                        title="Clique para trocar de raça"
                    >
                        <T20Icon name="raca" size={14} /> {ficha.cabecalho.raca} ▾
                    </button>
                    {ficha.cabecalho.raca === 'Golem Desperto' && (
                        <button
                            type="button"
                            onClick={() => setGolemModal({ aberto: true, passo: 'configurar' })}
                            style={{
                                cursor: 'pointer',
                                background: 'rgba(123, 31, 162, 0.22)',
                                border: '1px solid rgba(206, 147, 216, 0.55)',
                                color: '#f3e5f5',
                                borderRadius: 4,
                                padding: '2px 8px',
                                fontSize: '0.72rem',
                                fontWeight: 700,
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 4,
                            }}
                            title="Editar Chassi, Fonte de Energia e Tamanho do Golem Desperto"
                        >
                            <T20Icon name="config" size={12} color="#ce93d8" />
                            Configurar Golem
                        </button>
                    )}
                    {(ficha.cabecalho.raca === 'Suraggel (Aggelus)' || ficha.cabecalho.raca === 'Suraggel (Sulfure)')
                        && ((ficha.suplementos_ativos && ficha.suplementos_ativos.length > 0) ? ficha.suplementos_ativos : TODOS_SUPLEMENTOS_IDS).includes('Deuses de Arton') && (
                        <button
                            type="button"
                            onClick={() => setSuraggelModal({ aberto: true, raca: ficha.cabecalho.raca })}
                            style={{
                                cursor: 'pointer',
                                background: 'rgba(123, 31, 162, 0.22)',
                                border: '1px solid rgba(206, 147, 216, 0.55)',
                                color: '#f3e5f5',
                                borderRadius: 4,
                                padding: '2px 8px',
                                fontSize: '0.72rem',
                                fontWeight: 700,
                                display: 'inline-flex',
                                alignItems: 'center',
                                gap: 4,
                            }}
                            title="Configurar Herança Planar de Suraggel (Deuses de Arton, pp. 32, 36–37)"
                        >
                            <T20Icon name="config" size={12} color="#ce93d8" />
                            {ficha.suraggel_config?.heranca === 'deathok'
                                ? 'Trocar Perícias (Deathok)'
                                : 'Configurar Herança Planar'}
                        </button>
                    )}
                    <span>•</span>
                    <button
                        className="select-header"
                        onClick={() => !origemBloqueada && setSelectorAtivo('origem')}
                        disabled={origemBloqueada}
                        style={origemBloqueada ? { opacity: 0.6, cursor: 'not-allowed', color: '#ff5252', border: '1px solid #d32f2f', display: 'inline-flex', alignItems: 'center', gap: '5px' } : { cursor: 'pointer', textAlign: 'left', background: 'rgba(30,30,50,0.6)', border: '1px solid #555', display: 'inline-flex', alignItems: 'center', gap: '5px' }}
                        title={origemBloqueada ? 'Raça bloqueia origem (Golem)' : 'Clique para trocar de origem'}
                    >
                        <T20Icon name="origem" size={14} /> {origemBloqueada ? 'Sem Origem' : (ficha.cabecalho.origem || 'Selecionar...')} ▾
                    </button>
                    <span>•</span>
                    <button
                        className="select-header"
                        onClick={() => setSelectorAtivo('deus')}
                        style={{ cursor: 'pointer', textAlign: 'left', background: 'rgba(30,30,50,0.6)', border: '1px solid #555', color: '#ffd700', display: 'inline-flex', alignItems: 'center', gap: '5px' }}
                        title={
                            ficha.cabecalho.deus
                                ? formatarTooltipDeus(ficha.cabecalho.deus, (dadosDeuses as any)?.[ficha.cabecalho.deus]) || 'Clique para trocar de devoção'
                                : 'Clique para escolher uma devoção'
                        }
                    >
                        <T20Icon name="deus" size={14} /> {ficha.cabecalho.deus || 'Sem Devoção'} ▾
                    </button>
                    <span>•</span>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                        <button
                            className="select-header"
                            onClick={() => setSelectorAtivo('classe')}
                            style={{ cursor: 'pointer', textAlign: 'left', background: 'rgba(30,30,50,0.6)', border: '1px solid #555', color: '#90caf9', display: 'inline-flex', alignItems: 'center', gap: '5px' }}
                            title={
                                ficha.classes[0]?.nome
                                    ? formatarTooltipClasse(ficha.classes[0].nome, (dadosClasses as any)?.[ficha.classes[0].nome]) || 'Clique para trocar de classe'
                                    : 'Clique para trocar de classe'
                            }
                        >
                            <T20Icon name="classe" size={14} /> {ficha.classes[0]?.nome || 'Selecionar...'} ▾
                        </button>
                        {ficha.classes[0]?.subclasse && <span className="subclass-badge" title="Caminho / Subclasse">{ficha.classes[0].subclasse}</span>}
                        <input
                            className="input-nivel"
                            type="number"
                            min={1}
                            max={20}
                            value={ficha.classes[0]?.nivel || 1}
                            onChange={e => {
                                const val = Math.max(1, Math.min(20, parseInt(e.target.value) || 1));
                                const nc = ficha.classes.map((c, i) => (i === 0 ? { ...c, nivel: val } : c));
                                updateFicha({ classes: nc, cabecalho: { ...ficha.cabecalho, nivel_total: calcularNivelTotal(nc) } }, true);
                            }}
                        />

                        {ficha.classes.slice(1).map((cSec, offset) => {
                            const idxReal = offset + 1;
                            return (
                                <div
                                    key={`${cSec.nome}-${idxReal}`}
                                    style={{
                                        display: 'inline-flex', alignItems: 'center', gap: 4,
                                        background: 'rgba(40,40,64,0.75)', border: '1px solid #5c6bc0',
                                        borderRadius: 5, padding: '2px 6px', fontSize: '0.8rem', color: '#c5cae9',
                                    }}
                                    title={formatarTooltipClasse(cSec.nome, (dadosClasses as any)?.[cSec.nome]) || cSec.nome}
                                >
                                    <span>{cSec.nome}</span>
                                    {cSec.subclasse && <span className="subclass-badge">{cSec.subclasse}</span>}
                                    <button
                                        type="button"
                                        onClick={() => {
                                            const nc = ficha.classes.map((c, i) =>
                                                i === idxReal ? { ...c, nivel: Math.max(1, (c.nivel || 1) - 1) } : c
                                            );
                                            updateFicha({ classes: nc, cabecalho: { ...ficha.cabecalho, nivel_total: calcularNivelTotal(nc) } }, true);
                                        }}
                                        disabled={(cSec.nivel || 1) <= 1}
                                        style={{ width: 18, height: 18, lineHeight: '14px', padding: 0, background: '#262638', border: '1px solid #555', color: '#eee', borderRadius: 3, cursor: 'pointer' }}
                                    >−</button>
                                    <strong style={{ minWidth: 14, textAlign: 'center', color: '#ffd700' }}>{cSec.nivel || 1}</strong>
                                    <button
                                        type="button"
                                        onClick={() => {
                                            if (calcularNivelTotal(ficha.classes) >= 20) return;
                                            const nc = ficha.classes.map((c, i) =>
                                                i === idxReal ? { ...c, nivel: (c.nivel || 1) + 1 } : c
                                            );
                                            updateFicha({ classes: nc, cabecalho: { ...ficha.cabecalho, nivel_total: calcularNivelTotal(nc) } }, true);
                                        }}
                                        disabled={calcularNivelTotal(ficha.classes) >= 20}
                                        style={{ width: 18, height: 18, lineHeight: '14px', padding: 0, background: '#262638', border: '1px solid #555', color: '#eee', borderRadius: 3, cursor: 'pointer' }}
                                    >+</button>
                                    <button
                                        type="button"
                                        title={`Remover ${cSec.nome}`}
                                        onClick={() => {
                                            const nc = ficha.classes.filter((_, i) => i !== idxReal);
                                            updateFicha({ classes: nc, cabecalho: { ...ficha.cabecalho, nivel_total: calcularNivelTotal(nc) } }, true);
                                        }}
                                        style={{ marginLeft: 2, background: 'transparent', border: 'none', color: '#ef9a9a', cursor: 'pointer', fontSize: '0.85rem', padding: '0 2px' }}
                                    >×</button>
                                </div>
                            );
                        })}

                        {calcularNivelTotal(ficha.classes) < 20 && (
                            <button
                                type="button"
                                onClick={() => setSelectorAtivo('multiclasse')}
                                title="Adicionar 1º nível em outra classe (Multiclasse — T20 JdA p. 33)"
                                style={{
                                    padding: '3px 8px', background: 'rgba(255,215,0,0.12)',
                                    border: '1px solid rgba(255,215,0,0.45)', color: '#ffd700',
                                    borderRadius: 4, cursor: 'pointer', fontSize: '0.76rem', fontWeight: 600,
                                }}
                            >
                                + Multiclasse
                            </button>
                        )}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 5, marginLeft: 6 }}>
                        {ficha.classes.length > 1 && (
                            <span style={{ fontSize: '0.78rem', color: '#ffd700', fontWeight: 700, marginRight: 4 }}>
                                NV {calcularNivelTotal(ficha.classes)}
                            </span>
                        )}
                        <button
                            onClick={handleLevelUp}
                            style={{ padding: "4px 10px", backgroundColor: "#9c27b0", color: "white", border: "none", borderRadius: "4px", cursor: "pointer", fontWeight: "bold", fontSize: "0.85rem", display: "inline-flex", alignItems: "center", gap: "5px" }}
                            title="Sobe 1 nível e grava no histórico (level-up assistido)"
                        >
                            <T20Icon name="xp" size={14} /> Level Up
                        </button>
                    </div>

                    <div className="header-divider">|</div>
                    <div className="header-info-tag" title={TABELA_TAMANHO_TOOLTIP[ficha.descricao.tamanho || 'Médio'] || 'Tamanho'}>
                        <span className="tag-label">TAM</span>
                        <span className="tag-value" style={{ color: ficha.descricao.tamanho === 'Médio' ? '#fff' : '#ffeb3b' }}>
                            {ficha.descricao.tamanho || "Médio"}
                        </span>
                    </div>
                    <div className="header-info-tag" title="Deslocamento">
                        <span className="tag-label">DESL</span>
                        <span className="tag-value">{ficha.status.deslocamento}m</span>
                    </div>
                </div>
            </header>

            <div className="ficha-tabs" style={{ display: 'flex', gap: 10, padding: '0 20px', marginBottom: 15, borderBottom: '1px solid #333' }}>
                <button
                    className={`tab-btn ${activeTab === 'atributos' && !showHistorico ? 'active' : ''}`}
                    onClick={() => { setActiveTab('atributos'); setShowHistorico(false); }}
                    style={{ background: 'transparent', border: 'none', color: activeTab === 'atributos' && !showHistorico ? '#ffd700' : '#888', borderBottom: activeTab === 'atributos' && !showHistorico ? '2px solid #ffd700' : 'none', padding: '10px 20px', cursor: 'pointer', fontWeight: 'bold' }}
                >
                    ATRIBUTOS & PERÍCIAS
                </button>
                <button
                    className={`tab-btn ${activeTab === 'efeitos' && !showHistorico ? 'active' : ''}`}
                    onClick={() => { setActiveTab('efeitos'); setShowHistorico(false); }}
                    style={{ background: 'transparent', border: 'none', color: activeTab === 'efeitos' && !showHistorico ? '#2196f3' : '#888', borderBottom: activeTab === 'efeitos' && !showHistorico ? '2px solid #2196f3' : 'none', padding: '10px 20px', cursor: 'pointer', fontWeight: 'bold' }}
                >
                    EFEITOS & CONDIÇÕES
                </button>
                <button
                    className={`tab-btn ${activeTab === 'descricao' && !showHistorico ? 'active' : ''}`}
                    onClick={() => { setActiveTab('descricao'); setShowHistorico(false); }}
                    style={{ background: 'transparent', border: 'none', color: activeTab === 'descricao' && !showHistorico ? '#ffb74d' : '#888', borderBottom: activeTab === 'descricao' && !showHistorico ? '2px solid #ffb74d' : 'none', padding: '10px 20px', cursor: 'pointer', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: '6px' }}
                >
                    <T20Icon name="nota" size={15} /> DESCRIÇÃO
                </button>
                <button
                    className={`tab-btn ${activeTab === 'suplementos' && !showHistorico ? 'active' : ''}`}
                    onClick={() => { setActiveTab('suplementos'); setShowHistorico(false); }}
                    style={{ background: 'transparent', border: 'none', color: activeTab === 'suplementos' && !showHistorico ? '#ce93d8' : '#888', borderBottom: activeTab === 'suplementos' && !showHistorico ? '2px solid #ce93d8' : 'none', padding: '10px 20px', cursor: 'pointer', fontWeight: 'bold' }}
                >
                    SUPLEMENTOS
                </button>
                <button
                    className={`tab-btn ${showHistorico ? 'active' : ''}`}
                    onClick={handleMostrarHistorico}
                    style={{ background: 'transparent', border: 'none', color: showHistorico ? '#9c27b0' : '#888', borderBottom: showHistorico ? '2px solid #9c27b0' : 'none', padding: '10px 20px', cursor: 'pointer', fontWeight: 'bold', display: 'inline-flex', alignItems: 'center', gap: '6px' }}
                >
                    <T20Icon name="historico" size={15} /> HISTÓRICO
                </button>
                {ficha.cabecalho?.raca === 'Duende' && (
                    <button
                        type="button"
                        onClick={() => setShowDuendeHelper(true)}
                        style={{ marginLeft: 'auto', alignSelf: 'center', background: 'rgba(156,39,176,0.2)', border: '1px solid #ce93d8', color: '#f3e5f5', borderRadius: 4, padding: '5px 12px', cursor: 'pointer', fontSize: '0.78rem', fontWeight: 'bold' }}
                    >
                        ✨ Sonhos Malucos (Duende)
                    </button>
                )}
            </div>

            {!showHistorico && activeTab === 'atributos' && (
                <div className="ficha-grid">
                    <div className="col-stats">
                        <div className="section-card">
                            <h3 className="section-title">Atributos</h3>
                            <div className="points-panel">
                                {ehCompraAtributos ? (
                                    <>
                                        <span className="points-label">Pontos</span>
                                        <span className={`points-value ${pontosRestantes < 0 ? 'error' : ''}`}>{pontosRestantes} / {pontosTotalMetodo}</span>
                                    </>
                                ) : (
                                    <>
                                        <span className="points-label">Método</span>
                                        <span className="points-value" style={{ fontSize: '0.88rem', color: '#90caf9' }}>
                                            {String(ficha.metodo_atributos || '').replace(/_/g, ' ').toUpperCase()}
                                        </span>
                                    </>
                                )}
                            </div>
                            <RacasAbertasConfig ficha={ficha} dadosRacas={dadosRacas} onUpdate={updateFicha} compacto />
                            {!modoRacaAberta && qtdEscolhasRacial > 0 && escolhasRaciais.length < qtdEscolhasRacial && (
                                <button className="btn-config-racial pendente" onClick={() => setShowRacialModal(true)}>
                                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: '6px' }}><T20Icon name="raca" size={15} /> Atributos Raciais ({racaNome})</span>
                                    <span>{escolhasRaciais.length}/{qtdEscolhasRacial}</span>
                                </button>
                            )}
                            <div className="atributos-grid">
                                {Object.entries(ficha.atributos).map(([key, valTotalBackend]) => {
                                    // @ts-ignore
                                    const valBase = ficha.atributos_base[key];
                                    const shortKey = MAPA_ATTR_KEY[key];
                                    const racialFixo = modoRacaAberta
                                        ? (ficha.atributos_raciais_abertos?.[key] ?? ficha.modificadores_raciais?.[key] ?? 0)
                                        : (infoRacaAtual.attrs?.[shortKey] || 0);
                                    const excetoRacial = new Set(((infoRacaAtual as any).escolhas_exceto || []).map((x: string) => x.toLowerCase()));
                                    const isExcetoRacial = excetoRacial.has(shortKey);
                                    const bonusEscolha = (infoRacaAtual as any).bonus_por_escolha || 1;
                                    const isEscolhido = !modoRacaAberta && escolhasRaciais.includes(key);
                                    const racialTotal = racialFixo + (isEscolhido ? bonusEscolha : 0);
                                    const canChooseRacial = !modoRacaAberta && qtdEscolhasRacial > 0 && !isExcetoRacial;
                                    const isRacialDisabled = modoRacaAberta || isExcetoRacial || escolhasRaciais.length >= qtdEscolhasRacial;
                                    const outrosMods = (valTotalBackend - valBase - racialTotal);
                                    const valorTotalExibicao = valBase + racialTotal + outrosMods;

                                    return <AttributeCard key={key} attrKey={key} valBase={valBase} valTotal={valorTotalExibicao} attrCalc={(ficha as any).atributos_calc?.[key]} racialFixo={racialFixo} isRacialChosen={isEscolhido} canChooseRacial={canChooseRacial} isRacialDisabled={isRacialDisabled} bonusEscolha={bonusEscolha} minBase={ehCompraAtributos ? -1 : -3} maxBase={ehCompraAtributos ? 4 : 5} onBaseChange={(k, delta) => handleAtributoBaseChange(k, String(valBase + delta))} onToggleRacial={toggleRacialChoice} />;
                                })}
                            </div>
                        </div>

                        <StatusBars
                            ficha={ficha}
                            onUpdate={(data) => updateFicha(data, true)}
                            isFlying={isFlying}
                            isAquatic={isAquatic}
                            overrideDeslocamento={isFlying ? 12 : (isAquatic ? 12 : undefined)}
                        />
                    </div>

                    <div className="col-inventory">
                        <AttackList
                            ataques={(ficha.combate.ataques || []).map((a: any) => ({ ...a, teste: a.teste || '—' }))}
                            cdMagiasCalc={ficha.combate.cd_magias_calc}
                            fluxoDeMana={Boolean(ficha.combate.fluxo_de_mana)}
                            focoVital={Boolean(ficha.combate.foco_vital)}
                            spellConfigs={spellConfigsEfetivos}
                            attackGifs={ficha.combate.attack_gifs || {}}
                            onSaveAttackGif={(nomeAtaque, url) => {
                                const atual = { ...(ficha.combate.attack_gifs || {}) };
                                const limpo = url.trim();
                                if (limpo) atual[nomeAtaque] = limpo;
                                else delete atual[nomeAtaque];
                                updateFicha({ combate: { ...ficha.combate, attack_gifs: atual } }, true);
                            }}
                            onOpenSpell={(nomeMagia) => {
                                const encontrada = (ficha.combate.magias || []).find((m: Magia) => m.nome === nomeMagia);
                                if (encontrada) setViewSpell(encontrada);
                            }}
                            onAplicarCura={(valor, tipo) => {
                                if (tipo === 'cura') {
                                    const novoAtual = Math.min(ficha.status.pv.maximo, (ficha.status.pv.atual || 0) + valor);
                                    updateFicha({ status: { ...ficha.status, pv: { ...ficha.status.pv, atual: novoAtual } } }, true);
                                } else {
                                    const novoTemp = Math.max(ficha.status.pv.temporario || 0, valor);
                                    updateFicha({ status: { ...ficha.status, pv: { ...ficha.status.pv, temporario: novoTemp } } }, true);
                                }
                            }}
                            onTrocarAtributoAtaque={(nomeArma, novoAtributo) => {
                                const equipamentos = (ficha.inventario?.equipamentos || []).map((it: any) =>
                                    it.equipado && it.nome === nomeArma
                                        ? { ...it, atributo_ataque: novoAtributo }
                                        : it
                                );
                                updateFicha({ inventario: { ...ficha.inventario, equipamentos } }, true);
                            }}
                        />
                        <div className="section-card" style={{ marginTop: '20px' }}>
                            <h3 className="section-title" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                Habilidades
                                <button className="btn-toggle-racial" style={{ width: 'auto', padding: '4px 10px', fontSize: '0.8rem', margin: 0, display: 'inline-flex', alignItems: 'center', gap: '5px' }} onClick={montarHabilidadesParaPanel}>
                                    <T20Icon name="config" size={13} /> Configurar
                                </button>
                            </h3>
                            <div style={{ maxHeight: '720px', overflowY: 'auto', paddingRight: '5px' }}>
                                {ficha.habilidades.map((hab, i) => (
                                    <AbilityCard
                                        key={`${hab.nome}-${i}`}
                                        habilidade={{ ...hab, _ficha_habilidades: ficha.habilidades } as any}
                                        ficha={ficha}
                                        pmAtual={ficha.status.pm.atual}
                                        onAtivar={handleAtivarHabilidade}
                                        updateFicha={updateFicha}
                                        magiasConhecidas={(ficha.combate?.magias || []).map((m: any) => m.nome)}
                                        condicoesAtivas={ficha.condicoes_ativas || []}
                                        onTrocarPoder={handleTrocarPoderAlmaMudanca}
                                    />
                                ))}
                            </div>
                        </div>
                    </div>

                    <div className="col-skills">
                        <SkillList ficha={ficha} dadosClasses={dadosClasses} updateFicha={updateFicha} listaTodasPericias={listaTodasPericias} />
                    </div>
                </div>
            )}

            {!showHistorico && activeTab === 'efeitos' && (
                <div className="tab-content" style={{ padding: '0 20px 20px 20px' }}>
                    <div className="section-card">
                        <h3 className="section-title" style={{ color: '#2196f3', borderBottomColor: '#2196f3', display: 'flex', alignItems: 'center', gap: '8px' }}>
                            <T20Icon name="efeito" size={18} /> Efeitos Ativos & Condições
                        </h3>

                        <CondicoesRaciais ficha={ficha} updateFicha={updateFicha} />
                        {(!ficha.status.efeitos_ativos || ficha.status.efeitos_ativos.length === 0) ? (
                            <div style={{ padding: 40, textAlign: 'center', color: '#666', border: '1px dashed #444', borderRadius: 8, margin: 20 }}>
                                <p style={{ fontSize: '1.2rem', marginBottom: 10 }}>Nenhum efeito ativo</p>
                                <p style={{ fontSize: '0.9rem' }}>Suas habilidades passivas, magias duradouras ou condições aparecerão aqui.</p>
                            </div>
                        ) : (
                            <div className="effects-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 15, padding: 15 }}>
                                {ficha.status.efeitos_ativos.map((efeito: string, i: number) => {
                                    const { icon, color, bg } = getEfeitoVisual(efeito);
                                    const [titulo, desc] = efeito.includes(':') ? efeito.split(/:(.+)/) : [efeito, null];

                                    return (
                                        <div key={i} className="effect-card" style={{
                                            background: bg,
                                            border: `1px solid ${color}`,
                                            borderRadius: 8,
                                            padding: '15px',
                                            display: 'flex',
                                            flexDirection: 'column',
                                            gap: 5,
                                            boxShadow: '0 4px 10px rgba(0,0,0,0.2)'
                                        }}>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: 10, borderBottom: `1px solid ${color}44`, paddingBottom: 8, marginBottom: 5 }}>
                                                <T20Icon name={icon} size={20} color={color} />
                                                <span style={{ fontWeight: 'bold', fontSize: '1.1rem', color: '#fff' }}>{titulo.trim()}</span>
                                            </div>
                                            {desc && <p style={{ margin: 0, fontSize: '0.9rem', color: '#ddd', lineHeight: '1.4' }}>{desc.trim()}</p>}
                                        </div>
                                    );
                                })}
                            </div>
                        )}
                    </div>
                </div>
            )}

            {!showHistorico && activeTab === 'descricao' && (
                <div style={{ padding: '0 20px' }}>
                    <ToquesFinaisTab ficha={ficha} onUpdate={updateFicha} />
                </div>
            )}

            {!showHistorico && activeTab === 'suplementos' && (
                <div style={{ padding: '0 20px' }}>
                    <MelhorAmigoPanel ficha={ficha} onUpdate={updateFicha} />
                    <DistincoesPanel ficha={ficha} onUpdate={updateFicha} onAbrirPoderes={montarHabilidadesParaPanel} />
                    <RegrasOpcionaisPanel ficha={ficha} dadosRacas={dadosRacas} onUpdate={(d) => updateFicha(d, true)} />
                </div>
            )}

            {showDuendeHelper && (
                <DuendeHelperModal
                    ficha={ficha}
                    onUpdate={updateFicha}
                    onClose={() => setShowDuendeHelper(false)}
                />
            )}

            {/* --- SEÇÃO INFERIOR: GRIMÓRIO (ESQUERDA/CENTRO) + EQUIPAMENTO (DIREITA, COMO NO PDF) --- */}
            <div className="ficha-bottom-grid">
                <div className="section-card" style={{ marginBottom: 0 }}>
                    <div className="section-header">
                        <h3>GRIMÓRIO</h3>
                        <div className="header-actions">
                            <span style={{ fontSize: '0.8rem', color: '#aaa', marginRight: 10 }}>
                                PM: {ficha.status.pm.atual} / {ficha.status.pm.maximo}
                            </span>
                            <span style={{ fontSize: '0.8rem', color: '#ce93d8', marginRight: 10, display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                                <T20Icon name="magia" size={14} /> Círculo máx: {ficha.combate?.circulo_maximo ?? 0}º
                            </span>
                            <span style={{ fontSize: '0.8rem', color: limiteEstourado ? '#ff5252' : '#8bc34a', marginRight: 10, display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                                <T20Icon name="grimorio" size={14} /> Magias: {magiasManuais.length} / {limiteMagias ?? '∞'}
                            </span>
                            <button className="btn-small" onClick={() => setShowGrimorio(true)}>+ Adicionar</button>
                        </div>
                    </div>
                    <div style={{ padding: '15px' }}>
                        <SpellSummary
                            magias={ficha.combate.magias}
                            circuloMaximoPorTipo={ficha.combate.circulo_maximo_por_tipo}
                            onOpenDetalhes={() => setShowFullGrimorio(true)}
                            onSpellClick={(m) => setViewSpell(m)}
                        />
                    </div>
                </div>

                <EquipamentoCard
                    inventario={ficha.inventario}
                    dadosEquipamentos={dadosEquipamentos}
                    onUpdateInventario={handleUpdateInventario}
                    ficha={ficha}
                    dadosOrigens={dadosOrigens}
                    dadosClasses={dadosClasses}
                />
            </div>

            <div style={{ margin: '0 20px 20px' }}>
                <AnotacoesCard
                    anotacoes={ficha.descricao?.anotacoes || ''}
                    onSalvar={(novoTexto) =>
                        updateFicha(
                            {
                                descricao: {
                                    ...ficha.descricao,
                                    anotacoes: novoTexto,
                                },
                            },
                            true,
                        )
                    }
                />
            </div>
            {/* ── Modais de seleção de entidade (raça/origem/deus/classe) ── */}
            <EntitySelectorModal
                aberto={selectorAtivo === 'raca'}
                titulo="Escolha sua Raça"
                iconeTitulo="raca"
                selecionado={ficha.cabecalho.raca === 'Golem Desperto' ? 'Golem' : ficha.cabecalho.raca}
                filtroAtributos
                itens={listaRacas
                    .filter(r => r !== 'Golem Desperto')
                    .filter(r => entidadePermitidaPorSuplementos((dadosRacas as any)?.[r]?.fonte, ficha.suplementos_ativos))
                    .map((r): EntityItem => {
                        const meta: any = (dadosRacas as any)?.[r] || {};
                        const attrs = meta.attrs || {};
                        const bonus = Object.entries(attrs)
                            .filter(([, v]: any) => v !== 0)
                            .map(([k, v]: any) => `${v > 0 ? '+' : ''}${v} ${k.toUpperCase()}`)
                            .join(', ');
                        const escolhasTxt = meta.escolhas ? `${bonus ? ', ' : ''}+1 em ${meta.escolhas} atrib.` : '';
                        const sups = (ficha.suplementos_ativos && ficha.suplementos_ativos.length > 0)
                            ? ficha.suplementos_ativos
                            : TODOS_SUPLEMENTOS_IDS;
                        const extraGolem = r === 'Golem' && sups.includes('Ameaças de Arton') ? ' • 2 versões (JdA / Desperto)' : '';
                        const extraSuraggel = (r === 'Suraggel (Aggelus)' || r === 'Suraggel (Sulfure)') && sups.includes('Deuses de Arton')
                            ? ' • 22 Heranças Planares'
                            : '';
                        return {
                            nome: r,
                            icone: 'raca',
                            bonus: ((bonus + escolhasTxt) + extraGolem + extraSuraggel) || undefined,
                            fonte: meta.fonte || 'T20 JdA',
                            attrsBonus: attrs,
                            escolhasAttrs: meta.escolhas || 0,
                        };
                    })}
                onConfirm={(nome) => handleSelecionarEntidade('raca', nome)}
                onFechar={() => setSelectorAtivo(null)}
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

            <EntitySelectorModal
                aberto={selectorAtivo === 'origem'}
                titulo="Escolha sua Origem"
                iconeTitulo="origem"
                selecionado={ficha.cabecalho.origem}
                itens={listaOrigens
                    .filter(o => entidadePermitidaPorSuplementos((dadosOrigens as any)?.[o]?.fonte, ficha.suplementos_ativos))
                    .map((o): EntityItem => {
                        const info = (dadosOrigens as any)?.[o];
                        return {
                            nome: o,
                            icone: 'origem',
                            bonus: formatarResumoOrigem(info),
                            descricao: info?.beneficio_texto || info?.descricao,
                            tooltip: formatarTooltipOrigem(o, info),
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })}
                onConfirm={(nome) => handleSelecionarEntidade('origem', nome)}
                onFechar={() => setSelectorAtivo(null)}
            />

            <EntitySelectorModal
                aberto={selectorAtivo === 'deus'}
                titulo="Escolha sua Devoção"
                iconeTitulo="deus"
                selecionado={ficha.cabecalho.deus || ''}
                permitirVazio={true}
                labelVazio="Sem Devoção"
                extraHeader={
                    <ToggleRestricaoDeuses
                        ativo={deusesLivres}
                        onChange={alternarDeusesLivres}
                        incluirMenores={incluirDeusesMenores}
                        onToggleMenores={alternarDeusesMenores}
                    />
                }
                itens={deusesDisponiveis
                    .filter(d => entidadePermitidaPorSuplementos((dadosDeuses as any)?.[d]?.fonte, ficha.suplementos_ativos))
                    .map((d): EntityItem => {
                        const info = (dadosDeuses as any)?.[d];
                        const resumoBase = formatarResumoDeus(info);
                        const liberadoHeranca = Boolean(deusHerancaPlanar && d.toLowerCase() === deusHerancaPlanar.toLowerCase());
                        const liberadoLinhagem = Boolean(deusLinhagemAbencoada && d.toLowerCase() === deusLinhagemAbencoada.toLowerCase());
                        const tagsLiberacao: string[] = [];
                        if (liberadoHeranca) tagsLiberacao.push('Liberado pela Herança Planar');
                        if (liberadoLinhagem) tagsLiberacao.push('Liberado pela Linhagem Abençoada');
                        return {
                            nome: d,
                            icone: 'deus',
                            bonus: tagsLiberacao.length > 0
                                ? `${resumoBase ? `${resumoBase} • ` : ''}${tagsLiberacao.join(' • ')}`
                                : resumoBase,
                            descricao: info?.crencas || info?.descricao,
                            tooltip: formatarTooltipDeus(d, info),
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })}
                onConfirm={(nome) => handleSelecionarEntidade('deus', nome)}
                onFechar={() => setSelectorAtivo(null)}
            />

            <EntitySelectorModal
                aberto={selectorAtivo === 'classe'}
                titulo="Escolha sua Classe"
                iconeTitulo="classe"
                selecionado={ficha.classes[0]?.nome}
                itens={listaClasses
                    .filter(c => entidadePermitidaPorSuplementos((dadosClasses as any)?.[c]?.fonte, ficha.suplementos_ativos))
                    .map((c): EntityItem => {
                        const info = (dadosClasses as any)?.[c];
                        return {
                            nome: c,
                            icone: 'classe',
                            bonus: formatarResumoClasse(info),
                            descricao: formatarDescricaoClasse(info),
                            tooltip: formatarTooltipClasse(c, info),
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })}
                onConfirm={(nome) => handleSelecionarEntidade('classe', nome)}
                onFechar={() => setSelectorAtivo(null)}
            />

            <EntitySelectorModal
                aberto={selectorAtivo === 'multiclasse'}
                titulo="Adicionar Nova Classe (Multiclasse)"
                iconeTitulo="classe"
                selecionado=""
                itens={listaClasses
                    .filter(c => entidadePermitidaPorSuplementos((dadosClasses as any)?.[c]?.fonte, ficha.suplementos_ativos))
                    .filter(c => !classeBloqueadaPorVariante(c, ficha.classes, dadosClasses))
                    .map((c): EntityItem => {
                        const info = (dadosClasses as any)?.[c];
                        return {
                            nome: c,
                            icone: 'classe',
                            bonus: formatarResumoClasse(info),
                            descricao: formatarDescricaoClasse(info),
                            tooltip: `${formatarTooltipClasse(c, info)}\nRegra T20 JdA (p. 33): 1º nível em nova classe concede PV/PM subsequentes, sem proficiências nem perícias iniciais.`,
                            fonte: info?.fonte || 'T20 JdA',
                        };
                    })}
                onConfirm={(nome) => {
                    if (!nome || calcularNivelTotal(ficha.classes) >= 20) return;
                    const bloqueio = classeBloqueadaPorVariante(nome, ficha.classes, dadosClasses);
                    if (bloqueio) {
                        alert(bloqueio);
                        return;
                    }
                    const nc = [...ficha.classes, { nome, nivel: 1, primaria: false }];
                    updateFicha({ classes: nc, cabecalho: { ...ficha.cabecalho, nivel_total: calcularNivelTotal(nc) } }, true);
                    setSelectorAtivo(null);
                }}
                onFechar={() => setSelectorAtivo(null)}
            />

        {showHistorico && (
            <div className="tab-content" style={{ padding: '0 20px 20px 20px' }}>
                <div className="section-card">
                    <h3 className="section-title" style={{ color: '#9c27b0', borderBottomColor: '#9c27b0', display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <T20Icon name="historico" size={18} /> Linha do Tempo do Personagem
                    </h3>
                    {loadingHistorico ? (
                        <div style={{ padding: 40, textAlign: 'center', color: '#888' }}>
                            <p>Carregando histórico...</p>
                        </div>
                    ) : historicoData.length === 0 ? (
                        <div style={{ padding: 40, textAlign: 'center', color: '#666', border: '1px dashed #444', borderRadius: 8, margin: 20 }}>
                            <p style={{ fontSize: '1.2rem', marginBottom: 10 }}>Nenhum evento no histórico</p>
                            <p style={{ fontSize: '0.9rem' }}>
                                Use o botão <strong>Level Up</strong> no header para subir de nível e gravar eventos aqui.
                            </p>
                        </div>
                    ) : (
                        <div className="historico-timeline" style={{ padding: '20px 0' }}>
                            {historicoData.map((evento, _index) => {
                                const isRestauracao = evento.tipo === 'restauracao';
                                const color = isRestauracao ? '#ff9800' : '#9c27b0';
                                const icon = <T20Icon name={isRestauracao ? 'refresh' : 'xp'} size={18} color={color} />;
                                const bg = isRestauracao ? 'rgba(255, 152, 0, 0.1)' : 'rgba(156, 39, 176, 0.1)';
                                
                                return (
                                    <div
                                        key={evento.id}
                                        className="historico-event"
                                        style={{
                                            marginBottom: '20px',
                                            border: `2px solid ${color}`,
                                            borderRadius: '8px',
                                            padding: '15px',
                                            background: bg,
                                            position: 'relative',
                                            boxShadow: '0 2px 8px rgba(0,0,0,0.2)'
                                        }}
                                    >
                                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '10px' }}>
                                            <div>
                                                <div style={{ fontSize: '1.5rem', marginBottom: '5px' }}>
                                                    {icon} <strong style={{ color: color }}>Nível {evento.nivel}</strong>
                                                </div>
                                                <div style={{ fontSize: '0.85rem', color: '#888', marginTop: '4px' }}>
                                                    {new Date(evento.criado_em).toLocaleString('pt-BR')}
                                                </div>
                                            </div>
                                            <button
                                                onClick={() => handleRestaurarEvento(evento.id)}
                                                style={{
                                                    padding: '6px 12px',
                                                    backgroundColor: '#ff9800',
                                                    color: 'white',
                                                    border: 'none',
                                                    borderRadius: '4px',
                                                    cursor: 'pointer',
                                                    fontWeight: 'bold',
                                                    fontSize: '0.85rem'
                                                }}
                                                title="Restaurar ficha a este momento"
                                            >
                                                ⏪ Restaurar
                                            </button>
                                        </div>
                                        
                                        <div style={{ marginTop: '10px' }}>
                                            {evento.resumo.map((linha: string, i: number) => (
                                                <div key={i} style={{ fontSize: '0.9rem', color: '#ddd', marginBottom: '4px', paddingLeft: '10px', borderLeft: '2px solid ' + color + '44' }}>
                                                    {linha}
                                                </div>
                                            ))}
                                        </div>
                                        
                                        {isRestauracao && evento.escolhas?.evento_origem && (
                                            <div style={{ marginTop: '10px', fontSize: '0.8rem', color: '#888', fontStyle: 'italic' }}>
                                                ↩️ Restaurado do evento {evento.escolhas.evento_origem.substring(0, 8)}...
                                            </div>
                                        )}
                                    </div>
                                );
                            })}
                        </div>
                    )}
                </div>
            </div>
        )}
        {showLivrosModal && (
            <div
                style={{
                    position: 'fixed',
                    inset: 0,
                    background: 'rgba(0,0,0,0.78)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    zIndex: 10015,
                    padding: 16,
                }}
                onClick={() => setShowLivrosModal(false)}
            >
                <div
                    style={{
                        background: '#181a24',
                        border: '1px solid #3b4266',
                        borderRadius: 10,
                        padding: 20,
                        width: '100%',
                        maxWidth: 560,
                        color: '#eee',
                        boxShadow: '0 14px 40px rgba(0,0,0,0.7)',
                    }}
                    onClick={(e) => e.stopPropagation()}
                >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                        <h3 style={{ margin: 0, color: '#ffd700', fontSize: '1.05rem', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                            <T20Icon name="grimorio" size={18} color="#ffd700" />
                            Livros Permitidos nesta Ficha
                        </h3>
                        <button
                            type="button"
                            onClick={() => setShowLivrosModal(false)}
                            style={{ background: 'transparent', border: 'none', color: '#aaa', fontSize: '1.3rem', cursor: 'pointer', lineHeight: 1 }}
                        >
                            &times;
                        </button>
                    </div>
                    <p style={{ margin: '0 0 14px', fontSize: '0.84rem', color: '#94a3b8', lineHeight: 1.45 }}>
                        Os livros desmarcados ficam ocultos nos seletores de Raças, Classes, Origens, Deuses, Poderes e Magias desta ficha. Itens ou poderes que você já adicionou continuam preservados.
                    </p>
                    <SeletorSuplementos
                        suplementosAtivos={ficha.suplementos_ativos}
                        onChange={(novos) => updateFicha({ suplementos_ativos: novos }, true)}
                    />
                    <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 14 }}>
                        <button
                            type="button"
                            onClick={() => setShowLivrosModal(false)}
                            style={{
                                padding: '7px 16px',
                                borderRadius: 6,
                                border: 'none',
                                background: '#b71c1c',
                                color: '#fff',
                                fontWeight: 700,
                                cursor: 'pointer',
                                fontSize: '0.84rem',
                            }}
                        >
                            Concluir
                        </button>
                    </div>
                </div>
            </div>
        )}
        <RetratoPersonagemModal
            aberto={showRetratoModal}
            onFechar={() => setShowRetratoModal(false)}
            imagemAtual={ficha.cabecalho.imagem_url || ''}
            nomePersonagem={ficha.cabecalho.nome || 'Personagem'}
            onSalvar={(novaUrl) =>
                updateFicha({ cabecalho: { ...ficha.cabecalho, imagem_url: novaUrl } }, true)
            }
        />
        <Roll20InstallModal
            aberto={modalRoll20Aberto}
            onFechar={() => setModalRoll20Aberto(false)}
            instalada={roll20.instalada}
            versaoInstalada={roll20.versaoInstalada}
            desatualizada={roll20.desatualizada}
        />
     </div>
    );
}

        

export default Ficha;