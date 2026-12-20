import React, { useState, useMemo, useEffect } from 'react';
import { T20Icon, type IconName } from './T20Icon';
import { EquipamentoInicialModal } from './EquipamentoInicialModal';
import { LojaModal } from './LojaModal';
import type { Item } from '../types';
import {
    SUB_ESCOLHAS_ITEM,
    alternarEncanto,
    calcularPrecoEncantos,
    contarPontosEncantos,
    limiteEncantosDaFicha,
    listarEncantosCompativeis,
    motivoBloqueioEncanto,
    obterOpcoesSubEscolha,
} from '../utils/encantosUtils';

interface EquipamentoCardProps {
    inventario: any;
    dadosEquipamentos: any;
    onUpdateInventario: (novoInventario: any) => void;
    ficha?: any;
    dadosOrigens?: any;
    dadosClasses?: any;
}

const ICONE_GERAL: Record<string, IconName> = {
    Aventura: 'mochila',
    Alquímico: 'pocao',
    Símbolo: 'efeito',
    Ferramenta: 'ferramenta',
    Esotérico: 'magia',
    Vestuário: 'armadura',
};

const INCOMPATIVEIS: Record<string, string> = {
    Precisa: 'Maciça',
    Maciça: 'Precisa',
    Delicada: 'Reforçada',
    Reforçada: 'Delicada',
};

const PRECO_MELHORIAS_FALLBACK: Record<number, number> = {
    1: 300,
    2: 3000,
    3: 9000,
    4: 18000,
};

const COSMETICOS_VESTIDOS = new Set(['traje de viajante', 'mochila', 'saco de dormir']);

export const EquipamentoCard: React.FC<EquipamentoCardProps> = ({
    inventario,
    dadosEquipamentos,
    onUpdateInventario,
    ficha,
    dadosOrigens,
    dadosClasses,
}) => {
    const [modalAberto, setModalAberto] = useState(false);
    const [modalLojaAberto, setModalLojaAberto] = useState(false);
    const [modalKitAberto, setModalKitAberto] = useState(false);
    const [modalGerenciarAberto, setModalGerenciarAberto] = useState(false);
    const [itemMelhoriaIdx, setItemMelhoriaIdx] = useState<number | null>(null);
    const [melhoriasTemp, setMelhoriasTemp] = useState<string[]>([]);
    const [materialTemp, setMaterialTemp] = useState<string>('');
    const [encantosTemp, setEncantosTemp] = useState<string[]>([]);
    const [opcoesTemp, setOpcoesTemp] = useState<Record<string, string>>({});
    const [abaMelhoriaModal, setAbaMelhoriaModal] = useState<'melhorias' | 'encantos'>('melhorias');
    const [buscaEncanto, setBuscaEncanto] = useState('');
    const [filtroFonteEncanto, setFiltroFonteEncanto] = useState<'todos' | 'T20 JdA' | 'Heróis de Arton'>('todos');
    const [busca, setBusca] = useState('');
    const [filtroCategoria, setFiltroCategoria] = useState('todas');
    const [filtroProposito, setFiltroProposito] = useState('todos');
    const [filtroTipo, setFiltroTipo] = useState('todos');
    const [filtroGeral, setFiltroGeral] = useState('todos');
    const [tt, setTt] = useState<any>(null);

    useEffect(() => {
        setTt(null);
    }, [modalAberto, modalLojaAberto, modalKitAberto, modalGerenciarAberto, itemMelhoriaIdx]);

    useEffect(() => {
        if (!tt) return;
        const esconder = () => setTt(null);
        const onKey = (e: KeyboardEvent) => {
            if (e.key === 'Escape') setTt(null);
        };
        window.addEventListener('scroll', esconder, true);
        window.addEventListener('pointerdown', esconder, true);
        window.addEventListener('blur', esconder);
        window.addEventListener('keydown', onKey);
        return () => {
            window.removeEventListener('scroll', esconder, true);
            window.removeEventListener('pointerdown', esconder, true);
            window.removeEventListener('blur', esconder);
            window.removeEventListener('keydown', onKey);
        };
    }, [tt]);

    const { equipamentos = [], carga_total = 0, carga_maxima = 0, sobrecargado = false } = inventario || {};
    const dinheiro = inventario?.dinheiro || { tl: 0, tp: 0, to: 0 };
    const armas = dadosEquipamentos?.armas || {};
    const armaduras = dadosEquipamentos?.armaduras || {};
    const gerais = dadosEquipamentos?.gerais || {};
    const artefatos = dadosEquipamentos?.artefatos || {};
    const catalogoMelhorias = dadosEquipamentos?.melhorias || {};
    const catalogoMateriais = dadosEquipamentos?.materiais_especiais || {};
    const precoMelhorias = dadosEquipamentos?.preco_melhorias || {};
    const precoEncantos = dadosEquipamentos?.preco_encantos || {};
    const limiteEncantos = limiteEncantosDaFicha(ficha?.habilidades);

    const totalMoedas =
        Math.max(0, Number(dinheiro.tl || 0)) +
        Math.max(0, Number(dinheiro.tp || 0)) +
        Math.max(0, Number(dinheiro.to || 0));
    const espacosMoedas = Math.floor(totalMoedas / 1000);

    // Determina se um item geral pode ser equipado/vestido (Esotérico, Vestuário, Mochila especial, Símbolo)
    const itemGeralEquipavel = (item: Item) => {
        const g = gerais[item.nome];
        if (!g) return false;
        const sub = g.subcategoria || '';
        const low = (item.nome || '').toLowerCase();
        if (COSMETICOS_VESTIDOS.has(low)) return false;
        return (
            sub === 'Esotérico' ||
            sub === 'Vestuário' ||
            sub === 'Símbolo' ||
            low === 'mochila de aventureiro' ||
            low === 'mochila de carga' ||
            (item.melhorias && item.melhorias.length > 0)
        );
    };

    // Limites T20 (p.141)
    const empunhados = equipamentos.filter((i: Item) => {
        if (!i.equipado) return false;
        const a = armas[i.nome];
        const arm = armaduras[i.nome];
        const g = gerais[i.nome];
        return Boolean(a?.proposito || arm?.tipo_armadura === 'Escudo' || g?.subcategoria === 'Esotérico');
    }).length;

    const armadurasVestidas = equipamentos.filter((i: Item) => {
        const cat = armaduras[i.nome];
        return i.equipado && cat && cat.tipo_armadura !== 'Escudo';
    }).length;

    const escudosEmpunhados = equipamentos.filter((i: Item) => {
        const cat = armaduras[i.nome];
        return i.equipado && cat?.tipo_armadura === 'Escudo';
    }).length;

    const limiteVestidos =
        4 +
        (ficha?.habilidades || []).reduce(
            (acc: number, h: any) => acc + Number(h?.efeitos?.itens_vestidos_bonus || 0),
            0,
        );

    const itensVestidos = equipamentos.filter((i: Item) => {
        if (!i.equipado) return false;
        if (COSMETICOS_VESTIDOS.has((i.nome || '').toLowerCase())) return false;
        const arm = armaduras[i.nome];
        const g = gerais[i.nome];
        if (arm && arm.tipo_armadura !== 'Escudo') return true;
        if (g && g.subcategoria !== 'Esotérico') return true;
        return false;
    }).length;

    const corCarga = sobrecargado ? '#ff5252' : carga_total > carga_maxima * 0.8 ? '#ffa726' : '#66bb6a';
    const percentual = carga_maxima > 0 ? Math.min(100, (carga_total / carga_maxima) * 100) : 0;

    // Filtros mutuamente excludentes (armas x armaduras x gerais)
    const modoArmadura = filtroTipo !== 'todos';
    const modoArma = filtroCategoria !== 'todas' || filtroProposito !== 'todos';
    const modoGeral = filtroGeral !== 'todos';

    const catalogoItens = useMemo(() => {
        const itens: any[] = [];
        const termo = busca.trim().toLowerCase();
        if (!modoGeral) {
            if (!modoArmadura) {
                Object.entries(armas).forEach(([nome, d]: [string, any]) => {
                    if (filtroCategoria !== 'todas' && d.categoria !== filtroCategoria) return;
                    if (filtroProposito !== 'todos' && d.proposito !== filtroProposito) return;
                    if (termo && !nome.toLowerCase().includes(termo)) return;
                    itens.push({ nome, d, tipoCat: 'arma' });
                });
            }
            if (!modoArma) {
                Object.entries(armaduras).forEach(([nome, d]: [string, any]) => {
                    if (filtroTipo !== 'todos' && d.tipo_armadura !== filtroTipo) return;
                    if (termo && !nome.toLowerCase().includes(termo)) return;
                    itens.push({ nome, d, tipoCat: 'armadura' });
                });
            }
        }
        if (!modoArma && !modoArmadura) {
            Object.entries(gerais).forEach(([nome, d]: [string, any]) => {
                if (modoGeral && d.subcategoria !== filtroGeral) return;
                if (termo && !nome.toLowerCase().includes(termo)) return;
                itens.push({ nome, d, tipoCat: 'geral' });
            });
        }
        return itens;
    }, [armas, armaduras, gerais, filtroCategoria, filtroProposito, filtroTipo, filtroGeral, busca, modoArmadura, modoArma, modoGeral]);

    const adicionarItem = (nome: string, tipoCat: string) => {
        const cat = armas[nome] || armaduras[nome] || gerais[nome];
        if (!cat) return;
        const low = nome.toLowerCase();
        const espacoInicial = low === 'mochila' || low === 'traje de viajante' ? 0 : (cat.espacos ?? 1);
        const novoItem: Item = {
            nome,
            qtd: 1,
            espaco: espacoInicial,
            descricao: '',
            tipo: tipoCat === 'arma' ? 'Arma' : tipoCat === 'armadura' ? 'Armadura' : 'Geral',
            equipado: false,
            melhorias: [],
            material_especial: null,
        };
        onUpdateInventario({ ...inventario, equipamentos: [...equipamentos, novoItem] });
        setModalAberto(false);
    };

    const atualizarMoeda = (campo: 'tl' | 'tp' | 'to', valor: number) => {
        onUpdateInventario({
            ...inventario,
            dinheiro: {
                ...dinheiro,
                [campo]: Math.max(0, Math.floor(valor || 0)),
            },
        });
    };

    const handleAplicarKitInicial = (novosItens: Item[], dinheiroTp: number | null, substituir: boolean) => {
        const listaFinal = substituir ? novosItens : [...equipamentos, ...novosItens];
        const novoDinheiro =
            dinheiroTp !== null
                ? { ...dinheiro, tp: substituir ? dinheiroTp : (dinheiro.tp || 0) + dinheiroTp }
                : dinheiro;
        onUpdateInventario({
            ...inventario,
            equipamentos: listaFinal,
            dinheiro: novoDinheiro,
        });
    };

    const toggleEquipado = (index: number) => {
        const novos = [...equipamentos];
        const item = { ...novos[index] };
        const a = armas[item.nome];
        const arm = armaduras[item.nome];
        const g = gerais[item.nome];
        if (g && !itemGeralEquipavel(item)) return;
        if (!a && !arm && !g) return;

        if (!item.equipado) {
            if ((a?.proposito || g?.subcategoria === 'Esotérico') && empunhados >= 2) {
                alert('Limite de 2 itens empunhados (1 por mão, T20 p. 141).');
                return;
            }
            if (arm?.tipo_armadura && arm.tipo_armadura !== 'Escudo' && armadurasVestidas >= 1) {
                alert('Limite de 1 armadura vestida.');
                return;
            }
            if (arm?.tipo_armadura === 'Escudo' && escudosEmpunhados >= 1) {
                alert('Limite de 1 escudo empunhado.');
                return;
            }
            const seraVestido = (arm && arm.tipo_armadura !== 'Escudo') || (g && g.subcategoria !== 'Esotérico');
            if (seraVestido && itensVestidos >= limiteVestidos) {
                alert(`Limite de ${limiteVestidos} itens vestidos simultaneamente (T20 p. 141).`);
                return;
            }
        }
        item.equipado = !item.equipado;
        novos[index] = item;
        onUpdateInventario({ ...inventario, equipamentos: novos });
    };

    const removerItem = (index: number) => {
        onUpdateInventario({ ...inventario, equipamentos: equipamentos.filter((_: any, i: number) => i !== index) });
    };

    const alterarQuantidade = (index: number, delta: number) => {
        const novos = [...equipamentos];
        const item = { ...novos[index] };
        item.qtd = Math.max(1, item.qtd + delta);
        novos[index] = item;
        onUpdateInventario({ ...inventario, equipamentos: novos });
    };

    // --- Lógica de Melhorias & Material Especial ---
    const getCategoriasItem = (item: Item): string[] => {
        if (armas[item.nome]) return ['Arma'];
        const arm = armaduras[item.nome];
        if (arm) {
            if (arm.tipo_armadura === 'Escudo') return ['Escudo'];
            if (arm.tipo_armadura === 'Pesada') return ['Armadura', 'Armadura Pesada'];
            return ['Armadura', 'Armadura Leve'];
        }
        const g = gerais[item.nome];
        if (g?.subcategoria) return [g.subcategoria];
        return ['Ferramenta', 'Vestuário'];
    };

    const getChavePrecoMaterial = (item: Item): string => {
        if (armas[item.nome]) return 'Arma';
        const arm = armaduras[item.nome];
        if (arm) {
            if (arm.tipo_armadura === 'Escudo') return 'Escudo';
            if (arm.tipo_armadura === 'Pesada') return 'Armadura Pesada';
            return 'Armadura Leve';
        }
        const g = gerais[item.nome];
        if (g?.subcategoria === 'Esotérico') return 'Esotérico';
        return 'Arma';
    };

    const abrirModalMelhorias = (index: number) => {
        const it = equipamentos[index];
        setItemMelhoriaIdx(index);
        setMelhoriasTemp([...(it.melhorias || [])]);
        setMaterialTemp(it.material_especial || '');
        setEncantosTemp([...(it.encantos || [])]);
        setOpcoesTemp({ ...(it.opcoes_melhorias || {}) });
        setAbaMelhoriaModal('melhorias');
        setBuscaEncanto('');
        setFiltroFonteEncanto('todos');
    };

    const mostrarTooltipChip = (
        e: React.MouseEvent<HTMLElement>,
        titulo: string,
        linhas: string[],
        corBorda: string = '#ffd700',
    ) => {
        const rect = e.currentTarget.getBoundingClientRect();
        const abaixo = rect.top < 140;
        setTt({
            x: Math.min(window.innerWidth - 160, Math.max(160, rect.left + rect.width / 2)),
            top: abaixo ? rect.bottom + 8 : rect.top - 8,
            abaixo,
            conteudo: (
                <div style={{
                    background: '#16161a',
                    border: `1px solid ${corBorda}`,
                    borderRadius: 6,
                    padding: '8px 11px',
                    maxWidth: 300,
                    boxShadow: '0 6px 20px rgba(0,0,0,0.75)',
                    color: '#ddd',
                    fontSize: '0.76rem',
                    lineHeight: 1.4,
                }}>
                    <div style={{ fontWeight: 700, color: corBorda, marginBottom: 4 }}>{titulo}</div>
                    {linhas.filter(Boolean).map((l, idx) => (
                        <div key={idx} style={{ marginTop: idx > 0 ? 4 : 0 }}>{l}</div>
                    ))}
                </div>
            ),
        });
    };

    const getInfoEncantoDoItem = (item: Item, nomeEnc: string) => {
        const { catalogoCat } = listarEncantosCompativeis(item, dadosEquipamentos);
        return catalogoCat[nomeEnc] || null;
    };

    const itemEmMelhoria: Item | null = itemMelhoriaIdx !== null ? equipamentos[itemMelhoriaIdx] : null;

    const { catalogoCat: catalogoEncantosItem, lista: encantosCompativeis } = useMemo(
        () => listarEncantosCompativeis(itemEmMelhoria, dadosEquipamentos),
        [itemEmMelhoria, dadosEquipamentos],
    );

    const pontosEncantosTemp = useMemo(
        () => contarPontosEncantos(encantosTemp, catalogoEncantosItem),
        [encantosTemp, catalogoEncantosItem],
    );

    const encantosFiltrados = useMemo(() => {
        const q = buscaEncanto.trim().toLowerCase();
        return encantosCompativeis.filter((info) => {
            if (filtroFonteEncanto !== 'todos' && info.fonte !== filtroFonteEncanto) return false;
            if (!q) return true;
            return (
                info.nome.toLowerCase().includes(q) ||
                info.efeito.toLowerCase().includes(q) ||
                info.descricao.toLowerCase().includes(q)
            );
        });
    }, [encantosCompativeis, buscaEncanto, filtroFonteEncanto]);

    const toggleEncanto = (nome: string) => {
        setEncantosTemp((prev) => alternarEncanto(nome, prev, catalogoEncantosItem, limiteEncantos));
    };

    const melhoriasCompativeis = useMemo(() => {
        if (!itemEmMelhoria) return [];
        const cats = new Set(getCategoriasItem(itemEmMelhoria));
        return Object.entries(catalogoMelhorias)
            .filter(([, info]: [string, any]) => {
                const mcats: string[] = info.categorias || [];
                return mcats.some((c) => cats.has(c));
            })
            .sort(([a], [b]) => a.localeCompare(b));
    }, [itemEmMelhoria, catalogoMelhorias]);

    const toggleMelhoria = (nome: string, info: any) => {
        if (melhoriasTemp.includes(nome)) {
            // Remove também melhorias que dependam desta
            const next = melhoriasTemp.filter((m) => {
                if (m === nome) return false;
                const reqs: string[] = catalogoMelhorias[m]?.requisitos || [];
                return !reqs.includes(nome);
            });
            setMelhoriasTemp(next);
            if (nome === 'Material especial') setMaterialTemp('');
            return;
        }
        if (melhoriasTemp.length >= 4) return;
        const inc = INCOMPATIVEIS[nome];
        if (inc && melhoriasTemp.includes(inc)) return;
        const reqs: string[] = info?.requisitos || [];
        for (const r of reqs) {
            if (r === 'Outra melhoria' && melhoriasTemp.length === 0) return;
            if (r !== 'Outra melhoria' && !melhoriasTemp.includes(r)) return;
        }
        setMelhoriasTemp([...melhoriasTemp, nome]);
    };

    const handleChangeMaterial = (mat: string) => {
        setMaterialTemp(mat);
        if (mat && !melhoriasTemp.includes('Material especial')) {
            if (melhoriasTemp.length < 4) {
                setMelhoriasTemp([...melhoriasTemp, 'Material especial']);
            }
        } else if (!mat && melhoriasTemp.includes('Material especial')) {
            setMelhoriasTemp(melhoriasTemp.filter((m) => m !== 'Material especial'));
        }
    };

    const salvarMelhorias = () => {
        if (itemMelhoriaIdx === null) return;
        const novos = [...equipamentos];
        const melsFinais = materialTemp
            ? Array.from(new Set([...melhoriasTemp, 'Material especial'])).slice(0, 4)
            : melhoriasTemp.filter((m) => m !== 'Material especial');
        const ativosSet = new Set([...melsFinais, ...encantosTemp]);
        const opcoesLimpas: Record<string, string> = {};
        Object.entries(opcoesTemp).forEach(([k, v]) => {
            if (ativosSet.has(k) && String(v || '').trim()) {
                opcoesLimpas[k] = String(v).trim();
            }
        });
        novos[itemMelhoriaIdx] = {
            ...novos[itemMelhoriaIdx],
            melhorias: melsFinais,
            material_especial: materialTemp || null,
            encantos: encantosTemp,
            opcoes_melhorias: opcoesLimpas,
        };
        onUpdateInventario({ ...inventario, equipamentos: novos });
        setItemMelhoriaIdx(null);
    };

    const custoEstimadoMelhorias = useMemo(() => {
        if (!itemEmMelhoria) return 0;
        const qtd = melhoriasTemp.length;
        const tabEntry = precoMelhorias[qtd] || precoMelhorias[String(qtd)];
        let total = tabEntry?.aumento_preco ?? PRECO_MELHORIAS_FALLBACK[qtd] ?? 0;
        if (materialTemp && catalogoMateriais[materialTemp]) {
            const chave = getChavePrecoMaterial(itemEmMelhoria);
            const pMat = catalogoMateriais[materialTemp]?.precos?.[chave];
            if (typeof pMat === 'number') total += pMat;
        }
        total += calcularPrecoEncantos(encantosTemp, catalogoEncantosItem, precoEncantos);
        return total;
    }, [itemEmMelhoria, melhoriasTemp, materialTemp, encantosTemp, catalogoEncantosItem, precoMelhorias, precoEncantos, catalogoMateriais]);

    const getBadgeEstado = (item: Item) => {
        const a = armas[item.nome];
        const arm = armaduras[item.nome];
        const g = gerais[item.nome];
        if (!item.equipado) return { label: 'Guardado', cor: '#555' };
        if (a?.proposito) return { label: 'Empunhada', cor: '#ff9800' };
        if (arm?.tipo_armadura === 'Escudo') return { label: 'Empunhado', cor: '#ff9800' };
        if (arm?.tipo_armadura) return { label: 'Vestida', cor: '#4caf50' };
        if (g?.subcategoria === 'Esotérico') return { label: 'Empunhado', cor: '#9c27b0' };
        return { label: 'Vestido', cor: '#4caf50' };
    };

    const mostrarTooltip = (e: React.MouseEvent<HTMLDivElement>, conteudo: React.ReactNode) => {
        const r = e.currentTarget.getBoundingClientRect();
        const abaixo = r.top < 340;
        setTt({
            conteudo,
            x: Math.min(Math.max(r.left + r.width / 2, 130), window.innerWidth - 130),
            top: abaixo ? r.bottom + 8 : r.top - 8,
            abaixo,
        });
    };
    const esconderTooltip = () => setTt(null);

    const tooltipArma = (d: any) => (
        <div className="equip-tooltip-box">
            <div className="tooltip-row"><span>Preço</span><span>T$ {d.preco}</span></div>
            {d.dano && <div className="tooltip-row"><span>Dano</span><span>{d.dano} {d.tipo}</span></div>}
            <div className="tooltip-row"><span>Crítico</span><span>{d.critico}</span></div>
            <div className="tooltip-row"><span>Alcance</span><span>{d.alcance || '—'}</span></div>
            <div className="tooltip-row"><span>Empunhadura</span><span>{d.empunhadura}</span></div>
            <div className="tooltip-row"><span>Espaços</span><span>{d.espacos}</span></div>
            {(d.habilidades || []).map((h: string) => (
                <div key={h} className="tooltip-row source-row">
                    <span>↳ {h.charAt(0).toUpperCase() + h.slice(1)}</span>
                    <span>{h === 'versátil' && d.versatil ? d.versatil : '✓'}</span>
                </div>
            ))}
            {d.arremessavel && <div className="tooltip-row source-row"><span>↳ Arremessável</span><span>✓</span></div>}
            <div className="tooltip-total"><span>{d.categoria}</span><span>{d.proposito}</span></div>
        </div>
    );

    const tooltipArmadura = (d: any) => (
        <div className="equip-tooltip-box">
            <div className="tooltip-row"><span>Preço</span><span>T$ {d.preco}</span></div>
            <div className="tooltip-row"><span>Bônus Defesa</span><span>+{d.bonus_defesa}</span></div>
            <div className="tooltip-row"><span>Penalidade</span><span>{d.penalidade_armadura}</span></div>
            <div className="tooltip-row"><span>Espaços</span><span>{d.espacos}</span></div>
            {d.tipo_armadura === 'Pesada' && (
                <>
                    <div className="tooltip-row source-row"><span>↳ Sem DES na Defesa</span><span>✗</span></div>
                    <div className="tooltip-row source-row"><span>↳ Deslocamento</span><span>−3m</span></div>
                </>
            )}
            {d.extras && <div className="tooltip-row source-row"><span>↳ {d.extras}</span><span>✓</span></div>}
            <div className="tooltip-total"><span>{d.tipo_armadura === 'Escudo' ? 'Escudo' : 'Armadura'}</span><span>{d.tipo_armadura}</span></div>
        </div>
    );

    const tooltipGeral = (d: any) => (
        <div className="equip-tooltip-box">
            <div className="tooltip-row"><span>Preço</span><span>T$ {d.preco}</span></div>
            <div className="tooltip-row"><span>Espaços</span><span>{d.espacos}</span></div>
            {d.notas && <div className="tooltip-row source-row"><span>↳ {d.notas}</span><span>•</span></div>}
            <div className="tooltip-total"><span>Item Geral</span><span>{d.subcategoria}</span></div>
        </div>
    );

    const tooltipDe = (tipoCat: string, d: any) =>
        tipoCat === 'arma' ? tooltipArma(d) : tipoCat === 'armadura' ? tooltipArmadura(d) : tooltipGeral(d);

    const iconeDe = (tipoCat: string, d: any): IconName =>
        tipoCat === 'arma' ? 'espada' : tipoCat === 'armadura' ? 'armadura' : (ICONE_GERAL[d.subcategoria] || 'mochila');

    const selectStyle = { padding: '6px 10px', borderRadius: 4, background: '#333', color: 'white', border: '1px solid #444', fontSize: '0.8rem' };
    const limpaConflitantes = (qual: 'arma' | 'armadura' | 'geral') => {
        if (qual !== 'arma') { setFiltroCategoria('todas'); setFiltroProposito('todos'); }
        if (qual !== 'armadura') setFiltroTipo('todos');
        if (qual !== 'geral') setFiltroGeral('todos');
    };

    const coinInputStyle: React.CSSProperties = {
        width: 68,
        padding: '4px 6px',
        marginTop: 0,
        borderRadius: 4,
        background: '#1e1e1e',
        border: '1px solid #444',
        color: '#fff',
        fontSize: '0.82rem',
        fontWeight: 700,
        textAlign: 'right',
    };

    return (
        <>
            <style>{`
                .equip-tooltip-box {
                    width: 240px; background-color: #1a1a1a;
                    border: 1px solid #ffd700; border-radius: 6px;
                    padding: 10px; box-shadow: 0 5px 20px rgba(0, 0, 0, 0.9);
                }
                .equip-tooltip-box .source-row {
                    font-size: 0.7rem; color: #888;
                    border-bottom: none; margin-bottom: 1px; padding-left: 5px;
                }
            `}</style>

            <div className="section-card" style={{ marginBottom: 0, display: 'flex', flexDirection: 'column' }}>
                <h3 className="section-title" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 8 }}>
                    <span style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                        <T20Icon name="mochila" size={18} /> Equipamento
                    </span>
                    <button
                        className="btn-action"
                        onClick={() => setModalGerenciarAberto(true)}
                        title="Abrir modal para equipar, guardar, melhorar ou remover itens"
                        style={{ padding: '5px 10px', fontSize: '0.78rem', background: '#263238', border: '1px solid #607d8b', display: 'inline-flex', alignItems: 'center', gap: 5 }}
                    >
                        <T20Icon name="config" size={13} /> Gerenciar ({equipamentos.length})
                    </button>
                </h3>

                {/* Botões de acesso rápido (Loja, Kit Inicial, + Adicionar) bem no começo */}
                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 12 }}>
                    <button
                        className="btn-action"
                        onClick={() => setModalLojaAberto(true)}
                        title="Comprar itens, encomendar melhorias na forja ou vender equipamentos usando seus Tibares"
                        style={{ flex: 1, minWidth: 90, padding: '6px 10px', fontSize: '0.78rem', background: '#4a3800', border: '1px solid #ffd700', color: '#ffd700', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 5 }}
                    >
                        <T20Icon name="loja" size={14} color="#ffd700" /> Loja
                    </button>
                    {ficha && (
                        <button
                            className="btn-action"
                            onClick={() => setModalKitAberto(true)}
                            title="Adicionar kit base, itens da origem, armas, armadura e rolar T$ inicial (p. 140)"
                            style={{ flex: 1, minWidth: 95, padding: '6px 10px', fontSize: '0.78rem', background: '#2d3748', border: '1px solid #4a5568', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 5 }}
                        >
                            <T20Icon name="mochila" size={14} /> Kit Inicial
                        </button>
                    )}
                    <button
                        className="btn-action"
                        onClick={() => setModalAberto(true)}
                        title="Adicionar item sem custo (tesouro, recompensa de aventura ou loot)"
                        style={{ flex: 1, minWidth: 95, padding: '6px 10px', fontSize: '0.78rem', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 5 }}
                    >
                        <T20Icon name="adicionar" size={14} /> Adicionar
                    </button>
                </div>

                {/* Barra de Carga + Limites de Uso (T20 p. 141) */}
                <div style={{ marginBottom: 12 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 5, flexWrap: 'wrap', gap: 6 }}>
                        <span style={{ fontSize: '0.84rem', fontWeight: 'bold' }}>
                            CARGA: {carga_total} / {carga_maxima}
                            {espacosMoedas > 0 && (
                                <span style={{ fontSize: '0.72rem', color: '#ffd700', fontWeight: 400, marginLeft: 5 }}>
                                    (+{espacosMoedas} esp.)
                                </span>
                            )}
                        </span>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.72rem', color: '#aaa' }}>
                            <span>Emp: <strong style={{ color: empunhados > 2 ? '#ff5252' : '#eee' }}>{empunhados}/2</strong></span>
                            <span>·</span>
                            <span>Vest: <strong style={{ color: itensVestidos > limiteVestidos ? '#ff5252' : '#eee' }}>{itensVestidos}/{limiteVestidos}</strong></span>
                            {sobrecargado && (
                                <span style={{ background: '#ff5252', color: 'white', padding: '1px 6px', borderRadius: 4, fontSize: '0.68rem', fontWeight: 'bold' }}>
                                    SOBRECARGA
                                </span>
                            )}
                        </div>
                    </div>
                    <div style={{ width: '100%', height: 7, background: '#1a1a1a', borderRadius: 4, overflow: 'hidden' }}>
                        <div style={{ width: `${percentual}%`, height: '100%', background: corCarga, transition: 'all 0.3s' }} />
                    </div>
                </div>

                {/* Painel Editável de Moedas (TC / T$ / TO — T20 p. 140) */}
                <div
                    style={{
                        background: 'rgba(0,0,0,0.32)',
                        padding: '8px 10px',
                        borderRadius: 6,
                        marginBottom: 12,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        flexWrap: 'wrap',
                        gap: 8,
                        fontSize: '0.8rem',
                    }}
                >
                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#cd7f32', margin: 0 }} title="Tibar de Cobre (1/10 de T$)">
                        <strong>TC</strong>
                        <input
                            type="number"
                            min={0}
                            value={dinheiro.tl ?? 0}
                            onChange={(e) => atualizarMoeda('tl', Number(e.target.value))}
                            style={{ ...coinInputStyle, width: 58 }}
                        />
                    </label>
                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#e0e0e0', margin: 0 }} title="Tibar de Prata (moeda padrão)">
                        <strong>T$</strong>
                        <input
                            type="number"
                            min={0}
                            value={dinheiro.tp ?? 0}
                            onChange={(e) => atualizarMoeda('tp', Number(e.target.value))}
                            style={{ ...coinInputStyle, width: 64, borderColor: '#888' }}
                        />
                    </label>
                    <label style={{ display: 'inline-flex', alignItems: 'center', gap: 4, color: '#ffd700', margin: 0 }} title="Tibar de Ouro (vale T$ 10)">
                        <strong>TO</strong>
                        <input
                            type="number"
                            min={0}
                            value={dinheiro.to ?? 0}
                            onChange={(e) => atualizarMoeda('to', Number(e.target.value))}
                            style={{ ...coinInputStyle, width: 58, color: '#ffd700' }}
                        />
                    </label>
                </div>

                {/* Lista Limpa com botão rápido Equipar/Guardar (clique na linha ou em Gerenciar para quantidade, melhorias e remoção) */}
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6, maxHeight: 300, overflowY: 'auto', paddingRight: 2, flex: 1 }}>
                    {equipamentos.length === 0 ? (
                        <p style={{ color: '#666', textAlign: 'center', padding: 14, margin: 0, fontSize: '0.82rem' }}>
                            Nenhum item no inventário.
                        </p>
                    ) : (
                        equipamentos.map((item: Item, i: number) => {
                            const cat = armas[item.nome] || armaduras[item.nome] || gerais[item.nome];
                            const ehGeral = !!gerais[item.nome];
                            const podeEquipar = Boolean(armas[item.nome] || armaduras[item.nome] || itemGeralEquipavel(item));
                            const badge = getBadgeEstado(item);
                            const iconName: IconName = ehGeral
                                ? (ICONE_GERAL[cat?.subcategoria] || 'mochila')
                                : (armas[item.nome] ? 'espada' : 'armadura');
                            const mels = (item.melhorias || []).filter((m) => m !== 'Material especial');
                            const encs = item.encantos || [];
                            const mat = item.material_especial || '';
                            const espacoExibido =
                                (item.nome || '').toLowerCase() === 'mochila' ||
                                (item.nome || '').toLowerCase() === 'traje de viajante' ||
                                encs.includes('Compacto')
                                    ? 0
                                    : (cat?.espacos ?? item.espaco);

                            return (
                                <div
                                    key={i}
                                    onClick={() => setModalGerenciarAberto(true)}
                                    title="Clique para gerenciar (quantidade, melhorias, encantos ou remover)"
                                    style={{
                                        background: 'rgba(0,0,0,0.28)',
                                        padding: '7px 10px',
                                        borderRadius: 4,
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: 8,
                                        cursor: 'pointer',
                                        border: '1px solid transparent',
                                        transition: 'border-color 0.15s',
                                    }}
                                    onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#444'; }}
                                    onMouseLeave={(e) => { e.currentTarget.style.borderColor = 'transparent'; }}
                                >
                                    <T20Icon name={artefatos[item.nome] ? 'efeito' : iconName} size={15} color={artefatos[item.nome] ? '#ce93d8' : '#bbb'} />
                                    <div style={{ flex: 1, minWidth: 0 }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: 5, flexWrap: 'wrap' }}>
                                            <strong style={{ fontSize: '0.86rem', color: artefatos[item.nome] ? '#f3e5f5' : '#eee' }}>
                                                {item.nome}{item.qtd > 1 ? ` ×${item.qtd}` : ''}
                                            </strong>
                                            {artefatos[item.nome] && (
                                                <span
                                                    onMouseEnter={(e) => {
                                                        const art = artefatos[item.nome];
                                                        mostrarTooltipChip(
                                                            e,
                                                            item.nome,
                                                            [
                                                                `${art.subtipo || 'Artefato'} · ${art.fonte || 'T20 JdA'}`,
                                                                art.descricao || item.descricao || '',
                                                            ],
                                                            '#ce93d8',
                                                        );
                                                    }}
                                                    onMouseLeave={() => setTt(null)}
                                                    style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: 'rgba(156, 39, 176, 0.28)', border: '1px solid #ce93d8', color: '#f3e5f5', cursor: 'help' }}
                                                >
                                                    Artefato
                                                </span>
                                            )}
                                            {item.equipado && (
                                                <span style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: badge.cor, color: 'white' }}>
                                                    {badge.label}
                                                </span>
                                            )}
                                            {mat && (
                                                <span
                                                    onMouseEnter={(e) => {
                                                        const efMat = catalogoMateriais[mat]?.efeitos;
                                                        const txtMat = efMat
                                                            ? String(efMat[armas[item.nome] ? 'Arma' : armaduras[item.nome] ? 'Armadura/Escudo' : 'Esotérico'] || Object.values(efMat)[0] || '')
                                                            : '';
                                                        mostrarTooltipChip(e, `Material: ${mat}`, [txtMat || 'Material especial'], '#64b5f6');
                                                    }}
                                                    onMouseLeave={() => setTt(null)}
                                                    style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: '#1565c0', color: '#e3f2fd', cursor: 'help' }}
                                                >
                                                    {mat}
                                                </span>
                                            )}
                                            {mels.length > 0 && (
                                                <span
                                                    onMouseEnter={(e) => {
                                                        const opcs = item.opcoes_melhorias || {};
                                                        const linhas = mels.map((m) => {
                                                            const ef = catalogoMelhorias[m]?.efeito || '';
                                                            const opc = opcs[m] ? ` [${opcs[m]}]` : '';
                                                            return `• ${m}${opc}: ${ef}`;
                                                        });
                                                        mostrarTooltipChip(e, `Melhorias (${mels.length})`, linhas, '#ffd700');
                                                    }}
                                                    onMouseLeave={() => setTt(null)}
                                                    style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: '#4a3800', border: '1px solid #ffd700', color: '#ffd700', cursor: 'help' }}
                                                >
                                                    +{mels.length}
                                                </span>
                                            )}
                                            {encs.length > 0 && (
                                                <span
                                                    onMouseEnter={(e) => {
                                                        const opcs = item.opcoes_melhorias || {};
                                                        const linhas = encs.map((enc) => {
                                                            const info = getInfoEncantoDoItem(item, enc);
                                                            const opc = opcs[enc] ? ` [${opcs[enc]}]` : '';
                                                            return `• ${enc}${opc}: ${info?.descricao || info?.efeito || 'Encanto mágico'}`;
                                                        });
                                                        mostrarTooltipChip(e, `Encantos Mágicos (${encs.length})`, linhas, '#ce93d8');
                                                    }}
                                                    onMouseLeave={() => setTt(null)}
                                                    style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: 'rgba(156, 39, 176, 0.25)', border: '1px solid #ce93d8', color: '#e1bee7', cursor: 'help' }}
                                                >
                                                    {encs.length} enc.
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                    <span style={{ fontSize: '0.73rem', color: '#888', whiteSpace: 'nowrap' }}>{espacoExibido} esp</span>
                                    {podeEquipar && (
                                        <button
                                            type="button"
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                toggleEquipado(i);
                                            }}
                                            style={{
                                                background: item.equipado ? '#ff9800' : '#4caf50',
                                                border: 'none',
                                                color: 'white',
                                                padding: '3px 9px',
                                                borderRadius: 3,
                                                cursor: 'pointer',
                                                fontSize: '0.74rem',
                                                fontWeight: 600,
                                                whiteSpace: 'nowrap',
                                            }}
                                        >
                                            {item.equipado ? 'Guardar' : 'Equipar'}
                                        </button>
                                    )}
                                </div>
                            );
                        })
                    )}
                </div>
            </div>

            {/* Modal Gerenciar Equipamento (Equipar, Guardar, Quantidade, Melhorias, Remover) */}
            {modalGerenciarAberto && (
                <div
                    style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.82)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 9998, padding: 16 }}
                    onClick={() => setModalGerenciarAberto(false)}
                >
                    <div
                        style={{ background: '#1c1c1e', border: '1px solid #ffd700', borderRadius: 10, padding: 20, width: '100%', maxWidth: 740, maxHeight: '88vh', display: 'flex', flexDirection: 'column', color: '#eee', overflow: 'hidden' }}
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 12, flexShrink: 0, flexWrap: 'wrap' }}>
                            <h2 style={{ margin: 0, fontSize: '1.12rem', color: '#ffd700', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                                <T20Icon name="mochila" size={20} color="#ffd700" />
                                Gerenciar Equipamento
                            </h2>
                            <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                                <button
                                    className="btn-action"
                                    onClick={() => setModalLojaAberto(true)}
                                    style={{ padding: '6px 10px', fontSize: '0.78rem', background: '#4a3800', border: '1px solid #ffd700', color: '#ffd700', display: 'inline-flex', alignItems: 'center', gap: 5 }}
                                >
                                    <T20Icon name="loja" size={14} color="#ffd700" /> Loja
                                </button>
                                {ficha && (
                                    <button
                                        className="btn-action"
                                        onClick={() => setModalKitAberto(true)}
                                        style={{ padding: '6px 10px', fontSize: '0.78rem', background: '#2d3748', border: '1px solid #4a5568', display: 'inline-flex', alignItems: 'center', gap: 5 }}
                                    >
                                        <T20Icon name="mochila" size={14} /> Kit Inicial
                                    </button>
                                )}
                                <button
                                    className="btn-action"
                                    onClick={() => setModalAberto(true)}
                                    style={{ padding: '6px 10px', fontSize: '0.78rem', display: 'inline-flex', alignItems: 'center', gap: 5 }}
                                >
                                    <T20Icon name="adicionar" size={14} /> Adicionar
                                </button>
                            </div>
                        </div>

                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, padding: '8px 12px', background: '#141416', borderRadius: 6, border: '1px solid #333', fontSize: '0.82rem', flexShrink: 0, flexWrap: 'wrap', gap: 8 }}>
                            <span>
                                Carga: <strong style={{ color: corCarga }}>{carga_total} / {carga_maxima}</strong>
                                {espacosMoedas > 0 && <span style={{ color: '#ffd700', marginLeft: 6 }}>(+{espacosMoedas} esp. moedas)</span>}
                            </span>
                            <span style={{ color: '#aaa' }}>
                                Empunhados: <strong style={{ color: empunhados > 2 ? '#ff5252' : '#eee' }}>{empunhados}/2</strong>
                                {' · '}
                                Vestidos: <strong style={{ color: itensVestidos > limiteVestidos ? '#ff5252' : '#eee' }}>{itensVestidos}/{limiteVestidos}</strong>
                            </span>
                        </div>

                        <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 8, paddingRight: 4 }}>
                            {equipamentos.length === 0 ? (
                                <p style={{ color: '#777', textAlign: 'center', padding: 30, margin: 0 }}>
                                    Nenhum item no inventário. Use os botões acima para comprar na Loja, aplicar o Kit Inicial ou adicionar loot.
                                </p>
                            ) : (
                                equipamentos.map((item: Item, i: number) => {
                                    const cat = armas[item.nome] || armaduras[item.nome] || gerais[item.nome];
                                    const ehGeral = !!gerais[item.nome];
                                    const podeEquipar = Boolean(armas[item.nome] || armaduras[item.nome] || itemGeralEquipavel(item));
                                    const badge = getBadgeEstado(item);
                                    const iconName: IconName = ehGeral
                                        ? (ICONE_GERAL[cat?.subcategoria] || 'mochila')
                                        : (armas[item.nome] ? 'espada' : 'armadura');
                                    const mels = item.melhorias || [];
                                    const encs = item.encantos || [];
                                    const mat = item.material_especial || '';
                                    const espacoExibido =
                                        (item.nome || '').toLowerCase() === 'mochila' ||
                                        (item.nome || '').toLowerCase() === 'traje de viajante' ||
                                        encs.includes('Compacto')
                                            ? 0
                                            : (cat?.espacos ?? item.espaco);

                                    return (
                                        <div key={i} style={{ background: '#242428', border: '1px solid #35353a', padding: '10px 12px', borderRadius: 6, display: 'flex', alignItems: 'center', gap: 10 }}>
                                            <T20Icon name={artefatos[item.nome] ? 'efeito' : iconName} size={18} color={artefatos[item.nome] ? '#ce93d8' : '#ccc'} />
                                            <div style={{ flex: 1, minWidth: 0 }}>
                                                <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                                    <strong style={{ fontSize: '0.93rem', color: artefatos[item.nome] ? '#f3e5f5' : undefined }}>{item.nome}</strong>
                                                    {artefatos[item.nome] && (
                                                        <span
                                                            onMouseEnter={(e) => {
                                                                const art = artefatos[item.nome];
                                                                mostrarTooltipChip(
                                                                    e,
                                                                    item.nome,
                                                                    [
                                                                        `${art.subtipo || 'Artefato'} · ${art.fonte || 'T20 JdA'}`,
                                                                        art.descricao || item.descricao || '',
                                                                    ],
                                                                    '#ce93d8',
                                                                );
                                                            }}
                                                            onMouseLeave={() => setTt(null)}
                                                            style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: 3, background: 'rgba(156, 39, 176, 0.28)', border: '1px solid #ce93d8', color: '#f3e5f5', cursor: 'help' }}
                                                        >
                                                            Artefato · {artefatos[item.nome].fonte}
                                                        </span>
                                                    )}
                                                    <span style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: 3, background: badge.cor, color: 'white' }}>
                                                        {badge.label}
                                                    </span>
                                                    {mat && (
                                                        <span
                                                            onMouseEnter={(e) => {
                                                                const efMat = catalogoMateriais[mat]?.efeitos;
                                                                const txtMat = efMat
                                                                    ? String(efMat[armas[item.nome] ? 'Arma' : armaduras[item.nome] ? 'Armadura/Escudo' : 'Esotérico'] || Object.values(efMat)[0] || '')
                                                                    : '';
                                                                mostrarTooltipChip(e, `Material: ${mat}`, [txtMat || 'Material especial'], '#64b5f6');
                                                            }}
                                                            onMouseLeave={() => setTt(null)}
                                                            style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: 3, background: '#1565c0', color: '#e3f2fd', fontWeight: 600, cursor: 'help' }}
                                                        >
                                                            {mat}
                                                        </span>
                                                    )}
                                                    {mels
                                                        .filter((m) => m !== 'Material especial')
                                                        .map((m) => {
                                                            const sub = (item.opcoes_melhorias || {})[m];
                                                            return (
                                                                <span
                                                                    key={m}
                                                                    onMouseEnter={(e) => {
                                                                        const infoM = catalogoMelhorias[m];
                                                                        const linhas = [infoM?.efeito || 'Melhoria de item superior'];
                                                                        if (sub) linhas.push(`Configurado: ${sub}`);
                                                                        if (infoM?.fonte && infoM.fonte !== 'T20 JdA') linhas.push(`Fonte: ${infoM.fonte}`);
                                                                        mostrarTooltipChip(e, m, linhas, '#ffd700');
                                                                    }}
                                                                    onMouseLeave={() => setTt(null)}
                                                                    style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: 3, background: '#4a3800', border: '1px solid #ffd700', color: '#ffd700', cursor: 'help' }}
                                                                >
                                                                    {sub ? `${m}: ${sub}` : m}
                                                                </span>
                                                            );
                                                        })}
                                                    {encs.map((enc) => {
                                                        const sub = (item.opcoes_melhorias || {})[enc];
                                                        return (
                                                            <span
                                                                key={enc}
                                                                onMouseEnter={(e) => {
                                                                    const infoE = getInfoEncantoDoItem(item, enc);
                                                                    const linhas = [infoE?.descricao || infoE?.efeito || 'Encanto mágico'];
                                                                    if (sub) linhas.push(`Configurado: ${sub}`);
                                                                    if (infoE?.fonte) linhas.push(`Fonte: ${infoE.fonte}`);
                                                                    mostrarTooltipChip(e, enc, linhas, '#ce93d8');
                                                                }}
                                                                onMouseLeave={() => setTt(null)}
                                                                style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: 3, background: 'rgba(156, 39, 176, 0.25)', border: '1px solid #ce93d8', color: '#e1bee7', cursor: 'help' }}
                                                            >
                                                                {sub ? `${enc}: ${sub}` : enc}
                                                            </span>
                                                        );
                                                    })}
                                                </div>
                                                <div style={{ fontSize: '0.76rem', color: '#999', marginTop: 2 }}>
                                                    {cat?.dano && <span>{cat.dano} {cat.tipo} · </span>}
                                                    {cat?.bonus_defesa && <span>+{cat.bonus_defesa} Def · </span>}
                                                    {ehGeral && cat?.notas && <span>{cat.notas} · </span>}
                                                    {!cat && item.descricao && <span>{item.descricao} · </span>}
                                                    {espacoExibido} espaço(s)
                                                </div>
                                            </div>
                                            <div style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                                                <button className="btn-step" onClick={() => alterarQuantidade(i, -1)} style={{ background: '#333', border: 'none', color: 'white', width: 26, height: 26, borderRadius: 4, cursor: 'pointer' }}>−</button>
                                                <span style={{ fontSize: '0.9rem', minWidth: 22, textAlign: 'center' }}>{item.qtd}</span>
                                                <button className="btn-step" onClick={() => alterarQuantidade(i, 1)} style={{ background: '#333', border: 'none', color: 'white', width: 26, height: 26, borderRadius: 4, cursor: 'pointer' }}>+</button>
                                            </div>
                                            <button
                                                onClick={() => abrirModalMelhorias(i)}
                                                title="Editar melhorias, material especial e encantos mágicos sem custo (tesouro / recompensa)"
                                                style={{
                                                    background: encs.length > 0 ? 'rgba(156, 39, 176, 0.35)' : mels.length > 0 || mat ? '#6d4c00' : '#333',
                                                    border: encs.length > 0 ? '1px solid #ce93d8' : mels.length > 0 || mat ? '1px solid #ffd700' : '1px solid #444',
                                                    color: encs.length > 0 ? '#e1bee7' : '#ffd700',
                                                    height: 28,
                                                    padding: '0 8px',
                                                    borderRadius: 4,
                                                    cursor: 'pointer',
                                                    fontSize: '0.76rem',
                                                    display: 'inline-flex',
                                                    alignItems: 'center',
                                                    gap: 4,
                                                }}
                                            >
                                                <T20Icon name="ferramenta" size={13} color={encs.length > 0 ? '#ce93d8' : '#ffd700'} />
                                                {(mels.length + encs.length) > 0 && <span>{mels.length + encs.length}</span>}
                                            </button>
                                            {podeEquipar && (
                                                <button onClick={() => toggleEquipado(i)} style={{ background: item.equipado ? '#ff9800' : '#4caf50', border: 'none', color: 'white', padding: '5px 11px', borderRadius: 4, cursor: 'pointer', fontSize: '0.8rem', fontWeight: 600 }}>
                                                    {item.equipado ? 'Guardar' : 'Equipar'}
                                                </button>
                                            )}
                                            <button onClick={() => removerItem(i)} title="Remover item" style={{ background: '#ff5252', border: 'none', color: 'white', width: 28, height: 28, borderRadius: 4, cursor: 'pointer', display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
                                                <T20Icon name="excluir" size={14} />
                                            </button>
                                        </div>
                                    );
                                })
                            )}
                        </div>

                        <div style={{ display: 'flex', justifyContent: 'flex-end', borderTop: '1px solid #333', paddingTop: 12, marginTop: 12, flexShrink: 0 }}>
                            <button onClick={() => setModalGerenciarAberto(false)} style={{ background: '#333', border: '1px solid #555', color: '#eee', padding: '8px 18px', borderRadius: 5, cursor: 'pointer', fontWeight: 600 }}>
                                Fechar
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Adicionar Item */}
            {modalAberto && (
                <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.8)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 9999 }} onClick={() => setModalAberto(false)}>
                    <div style={{ background: '#1e1e1e', borderRadius: 8, padding: 20, maxWidth: '90%', maxHeight: '90vh', width: '850px', display: 'flex', flexDirection: 'column', border: '1px solid #ffd700' }} onClick={(e) => e.stopPropagation()}>
                        <h2 style={{ margin: '0 0 15px 0', display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
                            <T20Icon name="mochila" size={20} color="#ffd700" /> Adicionar Item
                        </h2>

                        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', marginBottom: 15 }}>
                            <input value={busca} onChange={(e) => setBusca(e.target.value)} placeholder="Buscar item..." className="input-dark" style={{ flex: 1, minWidth: 180 }} />
                            <select value={filtroCategoria} onChange={(e) => { setFiltroCategoria(e.target.value); if (e.target.value !== 'todas') limpaConflitantes('arma'); }} style={selectStyle}>
                                <option value="todas">Armas: todas</option>
                                <option value="Simples">Simples</option>
                                <option value="Marcial">Marcial</option>
                                <option value="Exótica">Exótica</option>
                                <option value="Fogo">De Fogo</option>
                            </select>
                            <select value={filtroProposito} onChange={(e) => { setFiltroProposito(e.target.value); if (e.target.value !== 'todos') limpaConflitantes('arma'); }} style={selectStyle}>
                                <option value="todos">Propósito: todos</option>
                                <option value="Corpo a Corpo">Corpo a Corpo</option>
                                <option value="À Distância">À Distância</option>
                            </select>
                            <select value={filtroTipo} onChange={(e) => { setFiltroTipo(e.target.value); if (e.target.value !== 'todos') limpaConflitantes('armadura'); }} style={selectStyle}>
                                <option value="todos">Armaduras: todas</option>
                                <option value="Leve">Armadura Leve</option>
                                <option value="Pesada">Armadura Pesada</option>
                                <option value="Escudo">Escudo</option>
                            </select>
                            <select value={filtroGeral} onChange={(e) => { setFiltroGeral(e.target.value); if (e.target.value !== 'todos') limpaConflitantes('geral'); }} style={selectStyle}>
                                <option value="todos">Gerais: todos</option>
                                <option value="Aventura">Aventura</option>
                                <option value="Alquímico">Alquímico</option>
                                <option value="Esotérico">Esotérico</option>
                                <option value="Vestuário">Vestuário</option>
                                <option value="Símbolo">Símbolo</option>
                                <option value="Ferramenta">Ferramenta</option>
                            </select>
                        </div>

                        <div style={{ flex: 1, overflowY: 'auto', marginBottom: 15, paddingTop: 4 }} onScroll={() => setTt(null)}>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 12, rowGap: 16 }}>
                                {catalogoItens.map(({ nome, d, tipoCat }) => (
                                    <div key={nome}
                                        onClick={() => adicionarItem(nome, tipoCat)}
                                        style={{ background: '#252525', padding: 12, borderRadius: 6, cursor: 'pointer', border: '2px solid #333', transition: 'all 0.2s' }}
                                        onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#ffd700'; mostrarTooltip(e, tooltipDe(tipoCat, d)); }}
                                        onMouseLeave={(e) => { e.currentTarget.style.borderColor = '#333'; esconderTooltip(); }}>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                                            <T20Icon name={iconeDe(tipoCat, d)} size={18} color="#ccc" />
                                            <strong style={{ fontSize: '0.9rem' }}>{nome}</strong>
                                        </div>
                                        <div style={{ fontSize: '0.8rem', color: '#80deea', marginBottom: 4 }}>
                                            {tipoCat === 'arma' ? (d.dano ? `${d.dano} ${d.tipo || ''}` : 'Sem dano')
                                                : tipoCat === 'armadura' ? `+${d.bonus_defesa} Defesa`
                                                : (d.notas || d.subcategoria)}
                                        </div>
                                        <div style={{ fontSize: '0.75rem', color: '#888' }}>
                                            {tipoCat === 'arma' ? `${d.categoria} · ${d.empunhadura} · ${d.espacos} esp`
                                                : tipoCat === 'armadura' ? `${d.tipo_armadura} · ${d.espacos} esp`
                                                : `${d.subcategoria} · ${d.espacos} esp`}
                                        </div>
                                    </div>
                                ))}
                                {catalogoItens.length === 0 && (
                                    <p style={{ color: '#666', gridColumn: '1 / -1', textAlign: 'center' }}>Nenhum item com esses filtros</p>
                                )}
                            </div>
                        </div>

                        <button onClick={() => setModalAberto(false)} style={{ background: '#ff5252', border: 'none', color: 'white', padding: '8px 16px', borderRadius: 4, cursor: 'pointer', fontSize: '0.9rem', alignSelf: 'flex-end' }}>
                            Fechar
                        </button>
                    </div>
                </div>
            )}

            {/* Modal Melhorias, Material Especial & Encantos Mágicos (Sem Custo / Tesouro) */}
            {itemEmMelhoria && (
                <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.82)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 10000, padding: 16 }} onClick={() => setItemMelhoriaIdx(null)}>
                    <div style={{ background: '#1c1c1e', border: `1px solid ${abaMelhoriaModal === 'encantos' ? '#ce93d8' : '#ffd700'}`, borderRadius: 10, padding: 20, width: '100%', maxWidth: 720, maxHeight: '88vh', display: 'flex', flexDirection: 'column', color: '#eee', overflow: 'hidden' }} onClick={(e) => e.stopPropagation()}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10, flexShrink: 0, gap: 10, flexWrap: 'wrap' }}>
                            <h3 style={{ margin: 0, color: abaMelhoriaModal === 'encantos' ? '#ce93d8' : '#ffd700', fontSize: '1.05rem', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                                <T20Icon name={abaMelhoriaModal === 'encantos' ? 'magia' : 'ferramenta'} size={18} color={abaMelhoriaModal === 'encantos' ? '#ce93d8' : '#ffd700'} />
                                {itemEmMelhoria.nome}
                            </h3>
                            <div style={{ display: 'flex', gap: 6 }}>
                                <button
                                    type="button"
                                    onClick={() => setAbaMelhoriaModal('melhorias')}
                                    style={{
                                        padding: '6px 12px',
                                        borderRadius: 6,
                                        cursor: 'pointer',
                                        fontSize: '0.8rem',
                                        fontWeight: 700,
                                        background: abaMelhoriaModal === 'melhorias' ? 'rgba(255, 215, 0, 0.16)' : '#252528',
                                        border: abaMelhoriaModal === 'melhorias' ? '1px solid #ffd700' : '1px solid #444',
                                        color: abaMelhoriaModal === 'melhorias' ? '#ffd700' : '#bbb',
                                    }}
                                >
                                    Melhorias ({melhoriasTemp.length}/4)
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setAbaMelhoriaModal('encantos')}
                                    style={{
                                        padding: '6px 12px',
                                        borderRadius: 6,
                                        cursor: 'pointer',
                                        fontSize: '0.8rem',
                                        fontWeight: 700,
                                        background: abaMelhoriaModal === 'encantos' ? 'rgba(156, 39, 176, 0.25)' : '#252528',
                                        border: abaMelhoriaModal === 'encantos' ? '1px solid #ce93d8' : '1px solid #444',
                                        color: abaMelhoriaModal === 'encantos' ? '#e1bee7' : '#bbb',
                                    }}
                                >
                                    Encantos Mágicos ({pontosEncantosTemp}/{limiteEncantos})
                                </button>
                            </div>
                        </div>

                        {abaMelhoriaModal === 'melhorias' ? (
                            <>
                                {/* Material Especial */}
                                {Object.keys(catalogoMateriais).length > 0 && (
                                    <div style={{ background: 'rgba(255,255,255,0.03)', border: '1px solid #333', borderRadius: 6, padding: 10, marginBottom: 12, flexShrink: 0 }}>
                                        <label style={{ display: 'block', fontSize: '0.8rem', color: '#80deea', fontWeight: 600, marginBottom: 6 }}>
                                            Material Especial (conta como 1 melhoria — Tabela 3-9)
                                        </label>
                                        <select
                                            value={materialTemp}
                                            onChange={(e) => handleChangeMaterial(e.target.value)}
                                            style={{ width: '100%', margin: 0, padding: '8px 10px', borderRadius: 5, background: '#2a2a2e', color: '#fff', border: '1px solid #444', fontSize: '0.86rem' }}
                                        >
                                            <option value="">Nenhum (material comum)</option>
                                            {Object.entries(catalogoMateriais).map(([nomeMat, infoMat]: [string, any]) => {
                                                const chave = getChavePrecoMaterial(itemEmMelhoria);
                                                const preco = infoMat?.precos?.[chave];
                                                if (preco === null) return null;
                                                return (
                                                    <option key={nomeMat} value={nomeMat}>
                                                        {nomeMat}{typeof preco === 'number' ? ` (+T$ ${preco.toLocaleString('pt-BR')})` : ''}
                                                    </option>
                                                );
                                            })}
                                        </select>
                                        {materialTemp && catalogoMateriais[materialTemp]?.efeitos && (
                                            <p style={{ margin: '6px 0 0 0', fontSize: '0.78rem', color: '#bbb' }}>
                                                {catalogoMateriais[materialTemp].efeitos[
                                                    armas[itemEmMelhoria.nome]
                                                        ? 'Arma'
                                                        : armaduras[itemEmMelhoria.nome]
                                                            ? 'Armadura/Escudo'
                                                            : 'Esotérico'
                                                ] || Object.values(catalogoMateriais[materialTemp].efeitos)[0]}
                                            </p>
                                        )}
                                    </div>
                                )}

                                {/* Lista de Melhorias em Grid 2 Colunas */}
                                <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(270px, 1fr))', gap: 8, alignContent: 'start', marginBottom: 12, paddingRight: 4 }}>
                                    {melhoriasCompativeis
                                        .filter(([nome]) => nome !== 'Material especial')
                                        .map(([nome, info]: [string, any]) => {
                                            const ativo = melhoriasTemp.includes(nome);
                                            const inc = INCOMPATIVEIS[nome];
                                            const bloqueadoInc = Boolean(inc && melhoriasTemp.includes(inc));
                                            const reqs: string[] = info?.requisitos || [];
                                            const reqFaltando = reqs.find((r) =>
                                                r === 'Outra melhoria' ? melhoriasTemp.length === 0 : !melhoriasTemp.includes(r),
                                            );
                                            const desabilitado = !ativo && (melhoriasTemp.length >= 4 || bloqueadoInc || Boolean(reqFaltando));

                                            return (
                                                <label
                                                    key={nome}
                                                    style={{
                                                        display: 'flex',
                                                        alignItems: 'flex-start',
                                                        gap: 10,
                                                        padding: '9px 11px',
                                                        borderRadius: 6,
                                                        background: ativo ? 'rgba(255, 215, 0, 0.12)' : '#242428',
                                                        border: ativo ? '1px solid #ffd700' : '1px solid #35353a',
                                                        opacity: desabilitado ? 0.45 : 1,
                                                        cursor: desabilitado ? 'not-allowed' : 'pointer',
                                                        margin: 0,
                                                    }}
                                                >
                                                    <input
                                                        type="checkbox"
                                                        checked={ativo}
                                                        disabled={desabilitado}
                                                        onChange={() => toggleMelhoria(nome, info)}
                                                        style={{ width: 16, height: 16, marginTop: 2, flexShrink: 0 }}
                                                    />
                                                    <div style={{ flex: 1, minWidth: 0 }}>
                                                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                                            <span style={{ fontSize: '0.86rem', fontWeight: 600, color: ativo ? '#ffd700' : '#eee' }}>
                                                                {nome}
                                                            </span>
                                                            {info.fonte && info.fonte !== 'T20 JdA' && (
                                                                <span style={{ fontSize: '0.64rem', color: '#888' }}>{info.fonte}</span>
                                                            )}
                                                        </div>
                                                        <div style={{ fontSize: '0.75rem', color: '#aaa', lineHeight: 1.35, marginTop: 2 }}>{info.efeito}</div>
                                                        {reqFaltando && <div style={{ fontSize: '0.71rem', color: '#ff9800', marginTop: 3 }}>Requer: {reqFaltando}</div>}
                                                        {bloqueadoInc && <div style={{ fontSize: '0.71rem', color: '#ff5252', marginTop: 3 }}>Incompatível com {inc}</div>}
                                                        {ativo && SUB_ESCOLHAS_ITEM[nome] && (() => {
                                                            const cfgSub = SUB_ESCOLHAS_ITEM[nome];
                                                            const opcsSub = obterOpcoesSubEscolha(nome, ficha, dadosEquipamentos);
                                                            return (
                                                                <div style={{ marginTop: 6 }} onClick={(e) => e.stopPropagation()}>
                                                                    <div style={{ fontSize: '0.7rem', color: '#ffd700', marginBottom: 3, fontWeight: 600 }}>{cfgSub.rotulo}</div>
                                                                    {opcsSub.length > 0 ? (
                                                                        <select
                                                                            value={opcoesTemp[nome] || ''}
                                                                            onChange={(e) => setOpcoesTemp((prev) => ({ ...prev, [nome]: e.target.value }))}
                                                                            style={{ width: '100%', margin: 0, padding: '5px 7px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ffd700', color: '#fff', fontSize: '0.78rem' }}
                                                                        >
                                                                            <option value="">{cfgSub.placeholder}</option>
                                                                            {opcsSub.map((op) => (
                                                                                <option key={op} value={op}>{op}</option>
                                                                            ))}
                                                                        </select>
                                                                    ) : (
                                                                        <input
                                                                            type="text"
                                                                            value={opcoesTemp[nome] || ''}
                                                                            onChange={(e) => setOpcoesTemp((prev) => ({ ...prev, [nome]: e.target.value }))}
                                                                            placeholder={cfgSub.placeholder}
                                                                            style={{ width: '100%', margin: 0, padding: '5px 7px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ffd700', color: '#fff', fontSize: '0.78rem' }}
                                                                        />
                                                                    )}
                                                                </div>
                                                            );
                                                        })()}
                                                    </div>
                                                </label>
                                            );
                                        })}
                                </div>
                            </>
                        ) : (
                            <>
                                {/* Filtro e Busca de Encantos Mágicos */}
                                <div style={{ display: 'flex', gap: 8, marginBottom: 10, flexShrink: 0, flexWrap: 'wrap' }}>
                                    <input
                                        type="text"
                                        value={buscaEncanto}
                                        onChange={(e) => setBuscaEncanto(e.target.value)}
                                        placeholder="Buscar encanto por nome ou efeito..."
                                        style={{ flex: 1, minWidth: 200, margin: 0, padding: '7px 10px', borderRadius: 5, background: '#26262a', border: '1px solid #444', color: '#eee', fontSize: '0.84rem' }}
                                    />
                                    <select
                                        value={filtroFonteEncanto}
                                        onChange={(e) => setFiltroFonteEncanto(e.target.value as any)}
                                        style={{ margin: 0, padding: '7px 10px', borderRadius: 5, background: '#26262a', border: '1px solid #444', color: '#eee', fontSize: '0.82rem', width: 'auto' }}
                                    >
                                        <option value="todos">Todos os livros ({encantosCompativeis.length})</option>
                                        <option value="T20 JdA">T20 JdA</option>
                                        <option value="Heróis de Arton">Heróis de Arton</option>
                                    </select>
                                </div>

                                <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: 8, alignContent: 'start', marginBottom: 12, paddingRight: 4 }}>
                                    {encantosFiltrados.map((info) => {
                                        const ativo = encantosTemp.includes(info.nome);
                                        const motivo = motivoBloqueioEncanto(info.nome, encantosTemp, catalogoEncantosItem, limiteEncantos);
                                        const desabilitado = !ativo && Boolean(motivo);
                                        return (
                                            <label
                                                key={info.nome}
                                                style={{
                                                    display: 'flex',
                                                    alignItems: 'flex-start',
                                                    gap: 10,
                                                    padding: '9px 11px',
                                                    borderRadius: 6,
                                                    background: ativo ? 'rgba(156, 39, 176, 0.18)' : '#242428',
                                                    border: ativo ? '1px solid #ce93d8' : '1px solid #35353a',
                                                    opacity: desabilitado ? 0.45 : 1,
                                                    cursor: desabilitado ? 'not-allowed' : 'pointer',
                                                    margin: 0,
                                                }}
                                            >
                                                <input
                                                    type="checkbox"
                                                    checked={ativo}
                                                    disabled={desabilitado}
                                                    onChange={() => toggleEncanto(info.nome)}
                                                    style={{ width: 16, height: 16, marginTop: 2, flexShrink: 0 }}
                                                />
                                                <div style={{ flex: 1, minWidth: 0 }}>
                                                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                                        <span style={{ fontSize: '0.86rem', fontWeight: 600, color: ativo ? '#e1bee7' : '#eee' }}>
                                                            {info.nome}
                                                        </span>
                                                        {info.conta_como >= 2 && (
                                                            <span style={{ fontSize: '0.66rem', padding: '1px 5px', borderRadius: 3, background: 'rgba(255, 152, 0, 0.2)', border: '1px solid rgba(255, 152, 0, 0.5)', color: '#ffb74d', fontWeight: 700 }}>
                                                                2 pts
                                                            </span>
                                                        )}
                                                        <span style={{ fontSize: '0.65rem', color: '#888' }}>{info.fonte}</span>
                                                    </div>
                                                    <div style={{ fontSize: '0.74rem', color: '#aaa', lineHeight: 1.35, marginTop: 2 }}>
                                                        {info.descricao || info.efeito}
                                                    </div>
                                                    {motivo && <div style={{ fontSize: '0.71rem', color: '#ff9800', marginTop: 3 }}>{motivo}</div>}
                                                    {ativo && SUB_ESCOLHAS_ITEM[info.nome] && (() => {
                                                        const cfgSub = SUB_ESCOLHAS_ITEM[info.nome];
                                                        const opcsSub = obterOpcoesSubEscolha(info.nome, ficha, dadosEquipamentos);
                                                        return (
                                                            <div style={{ marginTop: 6 }} onClick={(e) => e.stopPropagation()}>
                                                                <div style={{ fontSize: '0.7rem', color: '#ce93d8', marginBottom: 3, fontWeight: 600 }}>{cfgSub.rotulo}</div>
                                                                {opcsSub.length > 0 ? (
                                                                    <select
                                                                        value={opcoesTemp[info.nome] || ''}
                                                                        onChange={(e) => setOpcoesTemp((prev) => ({ ...prev, [info.nome]: e.target.value }))}
                                                                        style={{ width: '100%', margin: 0, padding: '5px 7px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ce93d8', color: '#fff', fontSize: '0.78rem' }}
                                                                    >
                                                                        <option value="">{cfgSub.placeholder}</option>
                                                                        {opcsSub.map((op) => (
                                                                            <option key={op} value={op}>{op}</option>
                                                                        ))}
                                                                    </select>
                                                                ) : (
                                                                    <input
                                                                        type="text"
                                                                        value={opcoesTemp[info.nome] || ''}
                                                                        onChange={(e) => setOpcoesTemp((prev) => ({ ...prev, [info.nome]: e.target.value }))}
                                                                        placeholder={cfgSub.placeholder}
                                                                        style={{ width: '100%', margin: 0, padding: '5px 7px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ce93d8', color: '#fff', fontSize: '0.78rem' }}
                                                                    />
                                                                )}
                                                            </div>
                                                        );
                                                    })()}
                                                </div>
                                            </label>
                                        );
                                    })}
                                </div>
                            </>
                        )}

                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #333', paddingTop: 12, flexShrink: 0, gap: 10, flexWrap: 'wrap' }}>
                            <div style={{ fontSize: '0.84rem', color: '#ffd700' }}>
                                Valor de referência: <strong>+T$ {custoEstimadoMelhorias.toLocaleString('pt-BR')}</strong>
                            </div>
                            <div style={{ display: 'flex', gap: 8 }}>
                                <button onClick={() => setItemMelhoriaIdx(null)} style={{ background: '#333', border: '1px solid #555', color: '#ddd', padding: '7px 14px', borderRadius: 5, cursor: 'pointer' }}>
                                    Cancelar
                                </button>
                                <button onClick={salvarMelhorias} style={{ background: '#2e7d32', border: 'none', color: '#fff', padding: '7px 16px', borderRadius: 5, cursor: 'pointer', fontWeight: 700 }}>
                                    Salvar Alterações
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Modal Loja (Compra, Forja e Venda com Moedas) */}
            <LojaModal
                aberto={modalLojaAberto}
                onFechar={() => setModalLojaAberto(false)}
                inventario={inventario}
                dadosEquipamentos={dadosEquipamentos}
                onUpdateInventario={onUpdateInventario}
                ficha={ficha}
            />

            {/* Modal Equipamento Inicial */}
            {ficha && (
                <EquipamentoInicialModal
                    aberto={modalKitAberto}
                    onFechar={() => setModalKitAberto(false)}
                    ficha={ficha}
                    dadosEquipamentos={dadosEquipamentos}
                    dadosOrigens={dadosOrigens}
                    dadosClasses={dadosClasses}
                    onAplicar={handleAplicarKitInicial}
                />
            )}

            {tt && (
                <div style={{
                    position: 'fixed',
                    left: tt.x,
                    top: tt.top,
                    transform: tt.abaixo ? 'translateX(-50%)' : 'translate(-50%, -100%)',
                    zIndex: 10050,
                    pointerEvents: 'none',
                }}>
                    {tt.conteudo}
                </div>
            )}
        </>
    );
};
