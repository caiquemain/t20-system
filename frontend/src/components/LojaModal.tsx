import React, { useState, useMemo } from 'react';
import { T20Icon, type IconName } from './T20Icon';
import type { Item, Dinheiro } from '../types';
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
import { entidadePermitidaPorSuplementos } from '../utils/suplementos';

interface LojaModalProps {
    aberto: boolean;
    onFechar: () => void;
    inventario: any;
    dadosEquipamentos: any;
    onUpdateInventario: (novoInventario: any) => void;
    ficha?: any;
}

const PRECO_MELHORIAS_FALLBACK: Record<number, number> = {
    0: 0,
    1: 300,
    2: 3000,
    3: 9000,
    4: 18000,
};

const INCOMPATIVEIS: Record<string, string> = {
    Precisa: 'Maciça',
    Maciça: 'Precisa',
    Delicada: 'Reforçada',
    Reforçada: 'Delicada',
};

const ICONE_GERAL: Record<string, IconName> = {
    Aventura: 'mochila',
    Alquímico: 'pocao',
    Símbolo: 'efeito',
    Ferramenta: 'ferramenta',
    Esotérico: 'magia',
    Vestuário: 'armadura',
};

function saldoTotalTc(d: Dinheiro): number {
    return (
        Math.max(0, Math.floor(Number(d?.to || 0))) * 100 +
        Math.max(0, Math.floor(Number(d?.tp || 0))) * 10 +
        Math.max(0, Math.floor(Number(d?.tl || 0)))
    );
}

function debitarMoedas(d: Dinheiro, custoTibar: number): Dinheiro | null {
    const custoTc = Math.max(0, Math.round(custoTibar * 10));
    const totalTc = saldoTotalTc(d);
    if (totalTc < custoTc) return null;

    let to = Math.max(0, Math.floor(Number(d?.to || 0)));
    let tp = Math.max(0, Math.floor(Number(d?.tp || 0)));
    let tl = Math.max(0, Math.floor(Number(d?.tl || 0)));

    // Se tp + tl não bastam, converte apenas o mínimo necessário de TO em T$
    const cobreEPrata = tp * 10 + tl;
    if (cobreEPrata < custoTc) {
        const faltaTc = custoTc - cobreEPrata;
        const toNecessarios = Math.ceil(faltaTc / 100);
        to -= toNecessarios;
        tp += toNecessarios * 10;
    }

    // Deduz do pool tp+tl
    const restantePoolTc = tp * 10 + tl - custoTc;
    tp = Math.floor(restantePoolTc / 10);
    tl = restantePoolTc % 10;

    return { tl, tp, to };
}

function creditarMoedas(d: Dinheiro, valorTibar: number): Dinheiro {
    const ganhoTc = Math.max(0, Math.round(valorTibar * 10));
    const tp = Math.max(0, Math.floor(Number(d?.tp || 0))) + Math.floor(ganhoTc / 10);
    const tlTotal = Math.max(0, Math.floor(Number(d?.tl || 0))) + (ganhoTc % 10);
    return {
        to: Math.max(0, Math.floor(Number(d?.to || 0))),
        tp: tp + Math.floor(tlTotal / 10),
        tl: tlTotal % 10,
    };
}

function formatarTibar(val: number): string {
    if (Number.isInteger(val)) return `T$ ${val.toLocaleString('pt-BR')}`;
    return `T$ ${val.toLocaleString('pt-BR', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}`;
}

function parsePrecoCatalogo(raw: any): number {
    if (typeof raw === 'number' && !Number.isNaN(raw)) return raw;
    if (typeof raw === 'string') {
        const limpo = raw.replace(/[^\d.,]/g, '').replace('.', '').replace(',', '.');
        const num = parseFloat(limpo);
        return Number.isNaN(num) ? 0 : num;
    }
    return 0;
}

export const LojaModal: React.FC<LojaModalProps> = ({
    aberto,
    onFechar,
    inventario,
    dadosEquipamentos,
    onUpdateInventario,
    ficha,
}) => {
    const [aba, setAba] = useState<'comprar' | 'forja' | 'vender'>('comprar');
    const [busca, setBusca] = useState('');
    const [categoria, setCategoria] = useState<'todos' | 'arma' | 'armadura' | 'geral' | 'artefato'>('todos');
    const [multiplicador, setMultiplicador] = useState<number>(1);
    const [feedback, setFeedback] = useState<{ tipo: 'ok' | 'erro'; texto: string } | null>(null);

    // Estado da aba Forja
    const [itemForjaIdx, setItemForjaIdx] = useState<number>(0);
    const [melsForja, setMelsForja] = useState<string[]>([]);
    const [matForja, setMatForja] = useState<string>('');
    const [encantosForja, setEncantosForja] = useState<string[]>([]);
    const [opcoesForja, setOpcoesForja] = useState<Record<string, string>>({});
    const [subAbaForja, setSubAbaForja] = useState<'melhorias' | 'encantos'>('melhorias');
    const [buscaEncantoForja, setBuscaEncantoForja] = useState('');
    const [filtroFonteEncantoForja, setFiltroFonteEncantoForja] = useState<'todos' | 'T20 JdA' | 'Heróis de Arton'>('todos');

    const equipamentos: Item[] = inventario?.equipamentos || [];
    const dinheiro: Dinheiro = inventario?.dinheiro || { tl: 0, tp: 0, to: 0 };
    const armas = dadosEquipamentos?.armas || {};
    const armaduras = dadosEquipamentos?.armaduras || {};
    const gerais = dadosEquipamentos?.gerais || {};
    const artefatos = dadosEquipamentos?.artefatos || {};
    const catalogoMelhorias = dadosEquipamentos?.melhorias || {};
    const catalogoMateriais = dadosEquipamentos?.materiais_especiais || {};
    const precoMelhorias = dadosEquipamentos?.preco_melhorias || {};
    const precoEncantos = dadosEquipamentos?.preco_encantos || {};
    const limiteEncantos = limiteEncantosDaFicha(ficha?.habilidades);

    const totalTibarDisponivel = saldoTotalTc(dinheiro) / 10;

    const mostrarAviso = (tipo: 'ok' | 'erro', texto: string) => {
        setFeedback({ tipo, texto });
        window.setTimeout(() => setFeedback(null), 3500);
    };

    const getPrecoMelhoriaQtd = (qtd: number): number => {
        const entry = precoMelhorias[qtd] || precoMelhorias[String(qtd)];
        return entry?.aumento_preco ?? PRECO_MELHORIAS_FALLBACK[qtd] ?? 0;
    };

    const getChavePrecoMaterial = (nomeItem: string): string => {
        if (armas[nomeItem]) return 'Arma';
        const arm = armaduras[nomeItem];
        if (arm) {
            if (arm.tipo_armadura === 'Escudo') return 'Escudo';
            if (arm.tipo_armadura === 'Pesada') return 'Armadura Pesada';
            return 'Armadura Leve';
        }
        if (gerais[nomeItem]?.subcategoria === 'Esotérico') return 'Esotérico';
        return 'Arma';
    };

    const getCategoriasItem = (nomeItem: string): string[] => {
        if (armas[nomeItem]) return ['Arma'];
        const arm = armaduras[nomeItem];
        if (arm) {
            if (arm.tipo_armadura === 'Escudo') return ['Escudo'];
            if (arm.tipo_armadura === 'Pesada') return ['Armadura', 'Armadura Pesada'];
            return ['Armadura', 'Armadura Leve'];
        }
        const g = gerais[nomeItem];
        if (g?.subcategoria) return [g.subcategoria];
        return ['Ferramenta', 'Vestuário'];
    };

    const catalogoCompra = useMemo(() => {
        const termo = busca.trim().toLowerCase();
        const lista: { nome: string; d: any; tipoCat: 'arma' | 'armadura' | 'geral' | 'artefato'; precoBase: number }[] = [];

        if (categoria === 'todos' || categoria === 'arma') {
            Object.entries(armas).forEach(([nome, d]: [string, any]) => {
                if (termo && !nome.toLowerCase().includes(termo)) return;
                lista.push({ nome, d, tipoCat: 'arma', precoBase: parsePrecoCatalogo(d.preco) });
            });
        }
        if (categoria === 'todos' || categoria === 'armadura') {
            Object.entries(armaduras).forEach(([nome, d]: [string, any]) => {
                if (termo && !nome.toLowerCase().includes(termo)) return;
                lista.push({ nome, d, tipoCat: 'armadura', precoBase: parsePrecoCatalogo(d.preco) });
            });
        }
        if (categoria === 'todos' || categoria === 'geral') {
            Object.entries(gerais).forEach(([nome, d]: [string, any]) => {
                if (termo && !nome.toLowerCase().includes(termo)) return;
                lista.push({ nome, d, tipoCat: 'geral', precoBase: parsePrecoCatalogo(d.preco) });
            });
        }
        if (categoria === 'artefato') {
            Object.entries(artefatos).forEach(([nome, d]: [string, any]) => {
                if (!entidadePermitidaPorSuplementos(d?.fonte, ficha?.suplementos_ativos)) return;
                if (termo && !nome.toLowerCase().includes(termo) && !String(d?.descricao || '').toLowerCase().includes(termo)) return;
                lista.push({ nome, d, tipoCat: 'artefato', precoBase: 0 });
            });
        }
        return lista.sort((a, b) => a.nome.localeCompare(b.nome));
    }, [armas, armaduras, gerais, artefatos, ficha?.suplementos_ativos, busca, categoria]);

    const adicionarArtefato = (nome: string, d: any) => {
        const novoItem: Item = {
            nome,
            qtd: 1,
            espaco: 1,
            descricao: d?.descricao || '',
            tipo: 'Artefato',
            equipado: false,
            melhorias: [],
            material_especial: null,
        };
        onUpdateInventario({
            ...inventario,
            equipamentos: [...equipamentos, novoItem],
        });
        mostrarAviso('ok', `Artefato adicionado ao inventário: ${nome} (sem custo em T$).`);
    };

    const comprarItem = (nome: string, tipoCat: 'arma' | 'armadura' | 'geral', d: any, precoFinal: number) => {
        const novoDinheiro = debitarMoedas(dinheiro, precoFinal);
        if (!novoDinheiro) {
            mostrarAviso('erro', `Saldo insuficiente para comprar ${nome} (${formatarTibar(precoFinal)}).`);
            return;
        }
        const low = nome.toLowerCase();
        const espacoInicial = low === 'mochila' || low === 'traje de viajante' ? 0 : (d.espacos ?? 1);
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
        onUpdateInventario({
            ...inventario,
            equipamentos: [...equipamentos, novoItem],
            dinheiro: novoDinheiro,
        });
        mostrarAviso('ok', `Comprado: ${nome} por ${formatarTibar(precoFinal)}.`);
    };

    const ehArtefatoItem = (item: Item): boolean =>
        item.tipo === 'Artefato' || Boolean(artefatos[item.nome]);

    const calcularValorVendaUnitario = (item: Item): number => {
        if (ehArtefatoItem(item)) return 0;
        const cat = armas[item.nome] || armaduras[item.nome] || gerais[item.nome];
        const precoBase = parsePrecoCatalogo(cat?.preco);
        const mels = item.melhorias || [];
        let totalItem = precoBase + getPrecoMelhoriaQtd(mels.length);
        if (item.material_especial && catalogoMateriais[item.material_especial]) {
            const pMat = catalogoMateriais[item.material_especial]?.precos?.[getChavePrecoMaterial(item.nome)];
            if (typeof pMat === 'number') totalItem += pMat;
        }
        const encs = item.encantos || [];
        if (encs.length > 0) {
            const { catalogoCat } = listarEncantosCompativeis(item, dadosEquipamentos);
            totalItem += calcularPrecoEncantos(encs, catalogoCat, precoEncantos);
        }
        // Regra T20 JdA p.140: venda pela metade do preço (barganha +20% opcional se multiplicador < 1)
        const fatorVenda = multiplicador < 1 ? 0.6 : 0.5;
        return Math.round(totalItem * fatorVenda * 10) / 10;
    };

    const venderItem = (idx: number) => {
        const item = equipamentos[idx];
        if (!item) return;
        if (ehArtefatoItem(item)) {
            mostrarAviso('erro', `${item.nome} é um Artefato e não possui valor comercial de venda.`);
            return;
        }
        const valorVenda = calcularValorVendaUnitario(item);
        const novos = [...equipamentos];
        if ((item.qtd || 1) > 1) {
            novos[idx] = { ...item, qtd: item.qtd - 1 };
        } else {
            novos.splice(idx, 1);
        }
        const novoDinheiro = creditarMoedas(dinheiro, valorVenda);
        onUpdateInventario({
            ...inventario,
            equipamentos: novos,
            dinheiro: novoDinheiro,
        });
        mostrarAviso('ok', `Vendido: ${item.nome} (+${formatarTibar(valorVenda)}).`);
    };

    // --- Forja ---
    const selecionarItemForja = (idx: number) => {
        setItemForjaIdx(idx);
        const it = equipamentos[idx];
        setMelsForja([...(it?.melhorias || [])]);
        setMatForja(it?.material_especial || '');
        setEncantosForja([...(it?.encantos || [])]);
        setOpcoesForja({ ...(it?.opcoes_melhorias || {}) });
        setBuscaEncantoForja('');
        setFiltroFonteEncantoForja('todos');
    };

    const itemForja: Item | undefined = equipamentos[itemForjaIdx];

    const { catalogoCat: catalogoEncantosForja, lista: encantosCompativeisForja } = useMemo(
        () => listarEncantosCompativeis(itemForja, dadosEquipamentos),
        [itemForja, dadosEquipamentos],
    );

    const pontosEncantosForja = useMemo(
        () => contarPontosEncantos(encantosForja, catalogoEncantosForja),
        [encantosForja, catalogoEncantosForja],
    );

    const encantosFiltradosForja = useMemo(() => {
        const q = buscaEncantoForja.trim().toLowerCase();
        return encantosCompativeisForja.filter((info) => {
            if (filtroFonteEncantoForja !== 'todos' && info.fonte !== filtroFonteEncantoForja) return false;
            if (!q) return true;
            return (
                info.nome.toLowerCase().includes(q) ||
                info.efeito.toLowerCase().includes(q) ||
                info.descricao.toLowerCase().includes(q)
            );
        });
    }, [encantosCompativeisForja, buscaEncantoForja, filtroFonteEncantoForja]);

    const toggleEncantoForja = (nome: string) => {
        setEncantosForja((prev) => alternarEncanto(nome, prev, catalogoEncantosForja, limiteEncantos));
    };

    const abrirAbaForja = () => {
        setAba('forja');
        if (equipamentos.length > 0) {
            const idxValido = itemForjaIdx < equipamentos.length ? itemForjaIdx : 0;
            selecionarItemForja(idxValido);
        }
    };

    const melhoriasCompativeisForja = useMemo(() => {
        if (!itemForja) return [];
        const cats = new Set(getCategoriasItem(itemForja.nome));
        return Object.entries(catalogoMelhorias)
            .filter(([, info]: [string, any]) => (info.categorias || []).some((c: string) => cats.has(c)))
            .sort(([a], [b]) => a.localeCompare(b));
    }, [itemForja, catalogoMelhorias]);

    const toggleMelhoriaForja = (nome: string, info: any) => {
        if (melsForja.includes(nome)) {
            const next = melsForja.filter((m) => {
                if (m === nome) return false;
                const reqs: string[] = catalogoMelhorias[m]?.requisitos || [];
                return !reqs.includes(nome);
            });
            setMelsForja(next);
            if (nome === 'Material especial') setMatForja('');
            return;
        }
        if (melsForja.length >= 4) return;
        const inc = INCOMPATIVEIS[nome];
        if (inc && melsForja.includes(inc)) return;
        const reqs: string[] = info?.requisitos || [];
        for (const r of reqs) {
            if (r === 'Outra melhoria' && melsForja.length === 0) return;
            if (r !== 'Outra melhoria' && !melsForja.includes(r)) return;
        }
        setMelsForja([...melsForja, nome]);
    };

    const handleChangeMatForja = (mat: string) => {
        setMatForja(mat);
        if (mat && !melsForja.includes('Material especial')) {
            if (melsForja.length < 4) setMelsForja([...melsForja, 'Material especial']);
        } else if (!mat && melsForja.includes('Material especial')) {
            setMelsForja(melsForja.filter((m) => m !== 'Material especial'));
        }
    };

    const custoForja = useMemo(() => {
        if (!itemForja) return 0;
        const melsAntes = (itemForja.melhorias || []).length;
        const melsDepois = melsForja.length;
        const diffMelhorias = Math.max(0, getPrecoMelhoriaQtd(melsDepois) - getPrecoMelhoriaQtd(melsAntes));

        let custoMat = 0;
        if (matForja && matForja !== (itemForja.material_especial || '')) {
            const pMat = catalogoMateriais[matForja]?.precos?.[getChavePrecoMaterial(itemForja.nome)];
            if (typeof pMat === 'number') custoMat = pMat;
        }

        const precoEncAntes = calcularPrecoEncantos(itemForja.encantos || [], catalogoEncantosForja, precoEncantos);
        const precoEncDepois = calcularPrecoEncantos(encantosForja, catalogoEncantosForja, precoEncantos);
        const diffEncantos = Math.max(0, precoEncDepois - precoEncAntes);

        return Math.round((diffMelhorias + custoMat + diffEncantos) * multiplicador * 10) / 10;
    }, [itemForja, melsForja, matForja, encantosForja, catalogoEncantosForja, precoEncantos, multiplicador, catalogoMateriais]);

    const confirmarForja = () => {
        if (!itemForja) return;
        const novoDinheiro = debitarMoedas(dinheiro, custoForja);
        if (!novoDinheiro) {
            mostrarAviso('erro', `Saldo insuficiente para forjar/encantar (${formatarTibar(custoForja)}).`);
            return;
        }
        const novos = [...equipamentos];
        const melsFinais = matForja
            ? Array.from(new Set([...melsForja, 'Material especial'])).slice(0, 4)
            : melsForja.filter((m) => m !== 'Material especial');
        const ativosSet = new Set([...melsFinais, ...encantosForja]);
        const opcoesLimpas: Record<string, string> = {};
        Object.entries(opcoesForja).forEach(([k, v]) => {
            if (ativosSet.has(k) && String(v || '').trim()) {
                opcoesLimpas[k] = String(v).trim();
            }
        });
        novos[itemForjaIdx] = {
            ...itemForja,
            melhorias: melsFinais,
            material_especial: matForja || null,
            encantos: encantosForja,
            opcoes_melhorias: opcoesLimpas,
        };
        onUpdateInventario({
            ...inventario,
            equipamentos: novos,
            dinheiro: novoDinheiro,
        });
        mostrarAviso('ok', `Alterações aplicadas em ${itemForja.nome} por ${formatarTibar(custoForja)}.`);
    };

    if (!aberto) return null;

    const iconeDe = (tipoCat: string, d: any): IconName => {
        if (tipoCat === 'artefato') {
            const sub = String(d?.subtipo || '').toLowerCase();
            if (sub === 'arma') return 'espada';
            if (sub === 'armadura' || sub === 'escudo') return 'armadura';
            return 'efeito';
        }
        return tipoCat === 'arma' ? 'espada' : tipoCat === 'armadura' ? 'armadura' : (ICONE_GERAL[d?.subcategoria] || 'mochila');
    };

    const tabBtnStyle = (ativa: boolean): React.CSSProperties => ({
        padding: '8px 14px',
        borderRadius: 6,
        border: ativa ? '1px solid #ffd700' : '1px solid #333',
        background: ativa ? 'rgba(255, 215, 0, 0.14)' : '#252528',
        color: ativa ? '#ffd700' : '#bbb',
        fontWeight: 600,
        fontSize: '0.84rem',
        cursor: 'pointer',
        display: 'inline-flex',
        alignItems: 'center',
        gap: 6,
    });

    return (
        <div
            style={{
                position: 'fixed',
                inset: 0,
                background: 'rgba(0,0,0,0.82)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                zIndex: 10000,
                padding: 16,
            }}
            onClick={onFechar}
        >
            <div
                style={{
                    background: '#1c1c1e',
                    border: '1px solid #ffd700',
                    borderRadius: 10,
                    padding: 20,
                    width: '100%',
                    maxWidth: 880,
                    maxHeight: '90vh',
                    display: 'flex',
                    flexDirection: 'column',
                    color: '#eee',
                    overflow: 'hidden',
                }}
                onClick={(e) => e.stopPropagation()}
            >
                {/* Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, marginBottom: 14, flexShrink: 0, flexWrap: 'wrap' }}>
                    <h2 style={{ margin: 0, fontSize: '1.15rem', color: '#ffd700', display: 'inline-flex', alignItems: 'center', gap: 8 }}>
                        <T20Icon name="loja" size={20} color="#ffd700" />
                        Mercado de Arton (Troca &amp; Comércio)
                    </h2>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12, background: '#141416', border: '1px solid #333', borderRadius: 6, padding: '6px 12px', fontSize: '0.84rem' }}>
                        <T20Icon name="moedas" size={16} color="#ffd700" />
                        <span style={{ color: '#ffd700', fontWeight: 700 }}>{dinheiro.to ?? 0} TO</span>
                        <span style={{ color: '#e0e0e0', fontWeight: 700 }}>{dinheiro.tp ?? 0} T$</span>
                        <span style={{ color: '#cd7f32', fontWeight: 700 }}>{dinheiro.tl ?? 0} TC</span>
                        <span style={{ color: '#888', fontSize: '0.76rem' }}>
                            (Total: {formatarTibar(totalTibarDisponivel)})
                        </span>
                    </div>
                </div>

                {/* Abas + Regra de Mercado/Barganha */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10, marginBottom: 12, flexWrap: 'wrap', flexShrink: 0 }}>
                    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                        <button type="button" onClick={() => setAba('comprar')} style={tabBtnStyle(aba === 'comprar')}>
                            <T20Icon name="loja" size={14} /> Comprar Itens
                        </button>
                        <button type="button" onClick={abrirAbaForja} style={tabBtnStyle(aba === 'forja')}>
                            <T20Icon name="ferramenta" size={14} /> Forja (Melhorias)
                        </button>
                        <button type="button" onClick={() => setAba('vender')} style={tabBtnStyle(aba === 'vender')}>
                            <T20Icon name="moedas" size={14} /> Vender ({equipamentos.length})
                        </button>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                        <span style={{ fontSize: '0.78rem', color: '#aaa' }}>Preços:</span>
                        <select
                            value={String(multiplicador)}
                            onChange={(e) => setMultiplicador(Number(e.target.value))}
                            style={{ width: 'auto', margin: 0, padding: '6px 10px', fontSize: '0.8rem', borderRadius: 5, background: '#2a2a2e', color: '#fff', border: '1px solid #444' }}
                        >
                            <option value="1">Padrão da Guilda (100%)</option>
                            <option value="0.8">Barganha — Diplomacia (−20%)</option>
                            <option value="1.25">Escassez / Ermos (+25%)</option>
                            <option value="1.5">Território Hostil (+50%)</option>
                        </select>
                    </div>
                </div>

                {feedback && (
                    <div
                        style={{
                            padding: '8px 12px',
                            borderRadius: 6,
                            marginBottom: 10,
                            fontSize: '0.84rem',
                            flexShrink: 0,
                            background: feedback.tipo === 'ok' ? 'rgba(46, 125, 50, 0.2)' : 'rgba(211, 47, 47, 0.2)',
                            border: `1px solid ${feedback.tipo === 'ok' ? '#4caf50' : '#ff5252'}`,
                            color: feedback.tipo === 'ok' ? '#a5d6a7' : '#ff8a80',
                        }}
                    >
                        {feedback.texto}
                    </div>
                )}

                {/* ABA 1: COMPRAR */}
                {aba === 'comprar' && (
                    <>
                        <div style={{ display: 'flex', gap: 10, marginBottom: 12, flexShrink: 0, flexWrap: 'wrap' }}>
                            <input
                                value={busca}
                                onChange={(e) => setBusca(e.target.value)}
                                placeholder="Buscar item para comprar..."
                                style={{ flex: 1, minWidth: 200, margin: 0, padding: '8px 12px', fontSize: '0.88rem', borderRadius: 6, background: '#26262a', border: '1px solid #444', color: '#fff' }}
                            />
                            <select
                                value={categoria}
                                onChange={(e) => setCategoria(e.target.value as any)}
                                style={{ width: 'auto', margin: 0, padding: '8px 12px', fontSize: '0.84rem', borderRadius: 6, background: '#26262a', border: '1px solid #444', color: '#fff' }}
                            >
                                <option value="todos">Todas as categorias</option>
                                <option value="arma">Armas</option>
                                <option value="armadura">Armaduras &amp; Escudos</option>
                                <option value="geral">Itens Gerais</option>
                                <option value="artefato">Artefatos</option>
                            </select>
                        </div>

                        <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', paddingRight: 4 }}>
                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: 10 }}>
                                {catalogoCompra.map(({ nome, d, tipoCat, precoBase }) => {
                                    const ehArt = tipoCat === 'artefato';
                                    const precoFinal = ehArt ? 0 : Math.round(precoBase * multiplicador * 10) / 10;
                                    const podePagar = ehArt || totalTibarDisponivel >= precoFinal;
                                    return (
                                        <div
                                            key={nome}
                                            style={{
                                                background: ehArt ? 'rgba(156, 39, 176, 0.08)' : '#242428',
                                                border: ehArt ? '1px solid #9c27b0' : '1px solid #35353a',
                                                borderRadius: 6,
                                                padding: 12,
                                                display: 'flex',
                                                flexDirection: 'column',
                                                justifyContent: 'space-between',
                                                gap: 8,
                                            }}
                                        >
                                            <div>
                                                <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                                                    <T20Icon name={iconeDe(tipoCat, d)} size={16} color={ehArt ? '#ce93d8' : '#ccc'} />
                                                    <strong style={{ fontSize: '0.9rem', color: ehArt ? '#f3e5f5' : '#f5f5f5' }}>{nome}</strong>
                                                </div>
                                                {ehArt ? (
                                                    <>
                                                        <div style={{ fontSize: '0.72rem', color: '#ce93d8', marginBottom: 4, display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                                                            <span>{d.subtipo || 'Artefato'}</span>
                                                            <span>·</span>
                                                            <span>{d.fonte || 'T20 JdA'}</span>
                                                        </div>
                                                        <div style={{ fontSize: '0.75rem', color: '#cfd8dc', lineHeight: 1.38 }}>
                                                            {d.descricao}
                                                        </div>
                                                    </>
                                                ) : (
                                                    <>
                                                        <div style={{ fontSize: '0.76rem', color: '#80deea', marginBottom: 3 }}>
                                                            {tipoCat === 'arma'
                                                                ? `${d.dano || 'Sem dano'} ${d.tipo || ''} · ${d.critico || ''}`
                                                                : tipoCat === 'armadura'
                                                                    ? `+${d.bonus_defesa} Def · Pen ${d.penalidade_armadura}`
                                                                    : d.notas || d.subcategoria}
                                                        </div>
                                                        <div style={{ fontSize: '0.73rem', color: '#888' }}>
                                                            {d.espacos ?? 1} esp.
                                                        </div>
                                                    </>
                                                )}
                                            </div>
                                            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #323238', paddingTop: 8 }}>
                                                <span style={{ color: ehArt ? '#ce93d8' : '#ffd700', fontWeight: 700, fontSize: ehArt ? '0.76rem' : '0.86rem' }}>
                                                    {ehArt ? 'Sem preço (Artefato)' : formatarTibar(precoFinal)}
                                                </span>
                                                <button
                                                    type="button"
                                                    disabled={!podePagar}
                                                    onClick={() => (ehArt ? adicionarArtefato(nome, d) : comprarItem(nome, tipoCat, d, precoFinal))}
                                                    style={{
                                                        padding: '5px 12px',
                                                        borderRadius: 4,
                                                        border: 'none',
                                                        background: ehArt ? '#7b1fa2' : podePagar ? '#2e7d32' : '#333',
                                                        color: podePagar ? '#fff' : '#777',
                                                        fontWeight: 700,
                                                        fontSize: '0.78rem',
                                                        cursor: podePagar ? 'pointer' : 'not-allowed',
                                                    }}
                                                >
                                                    {ehArt ? 'Adicionar Artefato' : 'Comprar'}
                                                </button>
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        </div>
                    </>
                )}

                {/* ABA 2: FORJA (MELHORIAS PAGAS) */}
                {aba === 'forja' && (
                    <div style={{ flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column', gap: 12 }}>
                        {equipamentos.length === 0 ? (
                            <p style={{ color: '#888', textAlign: 'center', padding: 30 }}>
                                Você não possui itens no inventário para melhorar.
                            </p>
                        ) : (
                            <>
                                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, flexShrink: 0 }}>
                                    <div>
                                        <label style={{ display: 'block', fontSize: '0.78rem', color: '#aaa', marginBottom: 4 }}>
                                            Item para melhorar / encantar
                                        </label>
                                        <select
                                            value={itemForjaIdx}
                                            onChange={(e) => selecionarItemForja(Number(e.target.value))}
                                            style={{ margin: 0, padding: '8px 10px', fontSize: '0.86rem', borderRadius: 6, background: '#26262a', border: '1px solid #444', color: '#fff' }}
                                        >
                                            {equipamentos.map((it, idx) => (
                                                <option key={idx} value={idx}>
                                                    {it.nome} ({(it.melhorias || []).length}/4 mel. · {(it.encantos || []).length} enc.)
                                                </option>
                                            ))}
                                        </select>
                                    </div>
                                    <div>
                                        <label style={{ display: 'block', fontSize: '0.78rem', color: '#80deea', marginBottom: 4 }}>
                                            Material Especial (Tabela 3-9)
                                        </label>
                                        <select
                                            value={matForja}
                                            onChange={(e) => handleChangeMatForja(e.target.value)}
                                            style={{ margin: 0, padding: '8px 10px', fontSize: '0.86rem', borderRadius: 6, background: '#26262a', border: '1px solid #444', color: '#fff' }}
                                        >
                                            <option value="">Nenhum (material comum)</option>
                                            {itemForja &&
                                                Object.entries(catalogoMateriais).map(([nomeMat, infoMat]: [string, any]) => {
                                                    const preco = infoMat?.precos?.[getChavePrecoMaterial(itemForja.nome)];
                                                    if (preco === null) return null;
                                                    return (
                                                        <option key={nomeMat} value={nomeMat}>
                                                            {nomeMat}
                                                            {typeof preco === 'number' ? ` (+T$ ${preco.toLocaleString('pt-BR')})` : ''}
                                                        </option>
                                                    );
                                                })}
                                        </select>
                                    </div>
                                </div>

                                {/* Sub-abas: Melhorias Mundanas vs Encantos Mágicos */}
                                <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap', flexShrink: 0 }}>
                                    <button
                                        type="button"
                                        onClick={() => setSubAbaForja('melhorias')}
                                        style={{
                                            padding: '6px 12px',
                                            borderRadius: 6,
                                            cursor: 'pointer',
                                            fontSize: '0.8rem',
                                            fontWeight: 700,
                                            background: subAbaForja === 'melhorias' ? 'rgba(255, 215, 0, 0.16)' : '#252528',
                                            border: subAbaForja === 'melhorias' ? '1px solid #ffd700' : '1px solid #444',
                                            color: subAbaForja === 'melhorias' ? '#ffd700' : '#bbb',
                                        }}
                                    >
                                        Melhorias ({melsForja.length}/4)
                                    </button>
                                    <button
                                        type="button"
                                        onClick={() => setSubAbaForja('encantos')}
                                        style={{
                                            padding: '6px 12px',
                                            borderRadius: 6,
                                            cursor: 'pointer',
                                            fontSize: '0.8rem',
                                            fontWeight: 700,
                                            background: subAbaForja === 'encantos' ? 'rgba(156, 39, 176, 0.25)' : '#252528',
                                            border: subAbaForja === 'encantos' ? '1px solid #ce93d8' : '1px solid #444',
                                            color: subAbaForja === 'encantos' ? '#e1bee7' : '#bbb',
                                        }}
                                    >
                                        Encantos Mágicos ({pontosEncantosForja}/{limiteEncantos}) — Tab. 8-7
                                    </button>
                                    {subAbaForja === 'encantos' && (
                                        <>
                                            <input
                                                type="text"
                                                value={buscaEncantoForja}
                                                onChange={(e) => setBuscaEncantoForja(e.target.value)}
                                                placeholder="Buscar encanto..."
                                                style={{ flex: 1, minWidth: 160, margin: 0, padding: '6px 10px', borderRadius: 5, background: '#26262a', border: '1px solid #444', color: '#eee', fontSize: '0.82rem' }}
                                            />
                                            <select
                                                value={filtroFonteEncantoForja}
                                                onChange={(e) => setFiltroFonteEncantoForja(e.target.value as any)}
                                                style={{ margin: 0, padding: '6px 10px', borderRadius: 5, background: '#26262a', border: '1px solid #444', color: '#eee', fontSize: '0.8rem', width: 'auto' }}
                                            >
                                                <option value="todos">Todos ({encantosCompativeisForja.length})</option>
                                                <option value="T20 JdA">T20 JdA</option>
                                                <option value="Heróis de Arton">Heróis de Arton</option>
                                            </select>
                                        </>
                                    )}
                                </div>

                                {subAbaForja === 'melhorias' ? (
                                    <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 8, alignContent: 'start' }}>
                                        {melhoriasCompativeisForja
                                            .filter(([nome]) => nome !== 'Material especial')
                                            .map(([nome, info]: [string, any]) => {
                                                const ativo = melsForja.includes(nome);
                                                const inc = INCOMPATIVEIS[nome];
                                                const bloqueadoInc = Boolean(inc && melsForja.includes(inc));
                                                const reqs: string[] = info?.requisitos || [];
                                                const reqFaltando = reqs.find((r) =>
                                                    r === 'Outra melhoria' ? melsForja.length === 0 : !melsForja.includes(r),
                                                );
                                                const desabilitado = !ativo && (melsForja.length >= 4 || bloqueadoInc || Boolean(reqFaltando));
                                                return (
                                                    <label
                                                        key={nome}
                                                        style={{
                                                            display: 'flex',
                                                            alignItems: 'flex-start',
                                                            gap: 10,
                                                            padding: '9px 10px',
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
                                                            onChange={() => toggleMelhoriaForja(nome, info)}
                                                            style={{ width: 16, height: 16, marginTop: 2, flexShrink: 0 }}
                                                        />
                                                        <div style={{ flex: 1, minWidth: 0 }}>
                                                            <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                                                <span style={{ fontSize: '0.84rem', fontWeight: 600, color: ativo ? '#ffd700' : '#eee' }}>
                                                                    {nome}
                                                                </span>
                                                                {info.fonte && info.fonte !== 'T20 JdA' && (
                                                                    <span style={{ fontSize: '0.64rem', color: '#888' }}>{info.fonte}</span>
                                                                )}
                                                            </div>
                                                            <div style={{ fontSize: '0.74rem', color: '#aaa', lineHeight: 1.35 }}>{info.efeito}</div>
                                                            {reqFaltando && <div style={{ fontSize: '0.7rem', color: '#ff9800', marginTop: 2 }}>Requer: {reqFaltando}</div>}
                                                            {bloqueadoInc && <div style={{ fontSize: '0.7rem', color: '#ff5252', marginTop: 2 }}>Incompatível com {inc}</div>}
                                                            {ativo && SUB_ESCOLHAS_ITEM[nome] && (() => {
                                                                const cfgSub = SUB_ESCOLHAS_ITEM[nome];
                                                                const opcsSub = obterOpcoesSubEscolha(nome, ficha, dadosEquipamentos);
                                                                return (
                                                                    <div style={{ marginTop: 6 }} onClick={(e) => e.stopPropagation()}>
                                                                        <div style={{ fontSize: '0.68rem', color: '#ffd700', marginBottom: 3, fontWeight: 600 }}>{cfgSub.rotulo}</div>
                                                                        {opcsSub.length > 0 ? (
                                                                            <select
                                                                                value={opcoesForja[nome] || ''}
                                                                                onChange={(e) => setOpcoesForja((prev) => ({ ...prev, [nome]: e.target.value }))}
                                                                                style={{ width: '100%', margin: 0, padding: '4px 6px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ffd700', color: '#fff', fontSize: '0.76rem' }}
                                                                            >
                                                                                <option value="">{cfgSub.placeholder}</option>
                                                                                {opcsSub.map((op) => (
                                                                                    <option key={op} value={op}>{op}</option>
                                                                                ))}
                                                                            </select>
                                                                        ) : (
                                                                            <input
                                                                                type="text"
                                                                                value={opcoesForja[nome] || ''}
                                                                                onChange={(e) => setOpcoesForja((prev) => ({ ...prev, [nome]: e.target.value }))}
                                                                                placeholder={cfgSub.placeholder}
                                                                                style={{ width: '100%', margin: 0, padding: '4px 6px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ffd700', color: '#fff', fontSize: '0.76rem' }}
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
                                ) : (
                                    <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: 8, alignContent: 'start' }}>
                                        {encantosFiltradosForja.map((info) => {
                                            const ativo = encantosForja.includes(info.nome);
                                            const motivo = motivoBloqueioEncanto(info.nome, encantosForja, catalogoEncantosForja, limiteEncantos);
                                            const desabilitado = !ativo && Boolean(motivo);
                                            return (
                                                <label
                                                    key={info.nome}
                                                    style={{
                                                        display: 'flex',
                                                        alignItems: 'flex-start',
                                                        gap: 10,
                                                        padding: '9px 10px',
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
                                                        onChange={() => toggleEncantoForja(info.nome)}
                                                        style={{ width: 16, height: 16, marginTop: 2, flexShrink: 0 }}
                                                    />
                                                    <div style={{ flex: 1, minWidth: 0 }}>
                                                        <div style={{ display: 'flex', alignItems: 'center', gap: 6, flexWrap: 'wrap' }}>
                                                            <span style={{ fontSize: '0.84rem', fontWeight: 600, color: ativo ? '#e1bee7' : '#eee' }}>
                                                                {info.nome}
                                                            </span>
                                                            {info.conta_como >= 2 && (
                                                                <span style={{ fontSize: '0.64rem', padding: '1px 5px', borderRadius: 3, background: 'rgba(255, 152, 0, 0.2)', border: '1px solid rgba(255, 152, 0, 0.5)', color: '#ffb74d', fontWeight: 700 }}>
                                                                    2 pts
                                                                </span>
                                                            )}
                                                            <span style={{ fontSize: '0.64rem', color: '#888' }}>{info.fonte}</span>
                                                        </div>
                                                        <div style={{ fontSize: '0.73rem', color: '#aaa', lineHeight: 1.35 }}>{info.descricao || info.efeito}</div>
                                                        {motivo && <div style={{ fontSize: '0.7rem', color: '#ff9800', marginTop: 2 }}>{motivo}</div>}
                                                        {ativo && SUB_ESCOLHAS_ITEM[info.nome] && (() => {
                                                            const cfgSub = SUB_ESCOLHAS_ITEM[info.nome];
                                                            const opcsSub = obterOpcoesSubEscolha(info.nome, ficha, dadosEquipamentos);
                                                            return (
                                                                <div style={{ marginTop: 6 }} onClick={(e) => e.stopPropagation()}>
                                                                    <div style={{ fontSize: '0.68rem', color: '#ce93d8', marginBottom: 3, fontWeight: 600 }}>{cfgSub.rotulo}</div>
                                                                    {opcsSub.length > 0 ? (
                                                                        <select
                                                                            value={opcoesForja[info.nome] || ''}
                                                                            onChange={(e) => setOpcoesForja((prev) => ({ ...prev, [info.nome]: e.target.value }))}
                                                                            style={{ width: '100%', margin: 0, padding: '4px 6px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ce93d8', color: '#fff', fontSize: '0.76rem' }}
                                                                        >
                                                                            <option value="">{cfgSub.placeholder}</option>
                                                                            {opcsSub.map((op) => (
                                                                                <option key={op} value={op}>{op}</option>
                                                                            ))}
                                                                        </select>
                                                                    ) : (
                                                                        <input
                                                                            type="text"
                                                                            value={opcoesForja[info.nome] || ''}
                                                                            onChange={(e) => setOpcoesForja((prev) => ({ ...prev, [info.nome]: e.target.value }))}
                                                                            placeholder={cfgSub.placeholder}
                                                                            style={{ width: '100%', margin: 0, padding: '4px 6px', borderRadius: 4, background: '#1c1c20', border: '1px solid #ce93d8', color: '#fff', fontSize: '0.76rem' }}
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
                                )}

                                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid #333', paddingTop: 10, flexShrink: 0 }}>
                                    <div style={{ fontSize: '0.86rem', color: '#ffd700' }}>
                                        Custo ({melsForja.length}/4 mel. · {pontosEncantosForja}/{limiteEncantos} enc.): <strong>{formatarTibar(custoForja)}</strong>
                                    </div>
                                    <button
                                        type="button"
                                        disabled={custoForja > totalTibarDisponivel}
                                        onClick={confirmarForja}
                                        style={{
                                            padding: '8px 16px',
                                            borderRadius: 5,
                                            border: 'none',
                                            background: custoForja <= totalTibarDisponivel ? '#2e7d32' : '#444',
                                            color: '#fff',
                                            fontWeight: 700,
                                            cursor: custoForja <= totalTibarDisponivel ? 'pointer' : 'not-allowed',
                                        }}
                                    >
                                        Pagar e Aplicar
                                    </button>
                                </div>
                            </>
                        )}
                    </div>
                )}

                {/* ABA 3: VENDER (50% DO PREÇO — T20 JdA p.140) */}
                {aba === 'vender' && (
                    <div style={{ flex: 1, minHeight: 0, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 8 }}>
                        <p style={{ margin: '0 0 6px 0', fontSize: '0.8rem', color: '#aaa' }}>
                            Regra oficial (T20 p. 140): itens são vendidos pela metade do preço de tabela ({multiplicador < 1 ? '60% com Barganha' : '50%'}), incluindo melhorias, materiais especiais e encantos mágicos.
                        </p>
                        {equipamentos.length === 0 ? (
                            <p style={{ color: '#777', textAlign: 'center', padding: 30 }}>Nenhum item no inventário para vender.</p>
                        ) : (
                            equipamentos.map((item, idx) => {
                                const ehArt = ehArtefatoItem(item);
                                const valorVenda = calcularValorVendaUnitario(item);
                                return (
                                    <div
                                        key={idx}
                                        style={{
                                            background: '#242428',
                                            border: ehArt ? '1px solid #9c27b0' : '1px solid #35353a',
                                            borderRadius: 6,
                                            padding: '10px 12px',
                                            display: 'flex',
                                            justifyContent: 'space-between',
                                            alignItems: 'center',
                                            gap: 10,
                                        }}
                                    >
                                        <div>
                                            <div style={{ fontWeight: 600, fontSize: '0.9rem', color: '#f5f5f5' }}>
                                                {item.nome} {item.qtd > 1 ? `×${item.qtd}` : ''}
                                            </div>
                                            <div style={{ fontSize: '0.75rem', color: ehArt ? '#ce93d8' : '#999' }}>
                                                {ehArt
                                                    ? `${artefatos[item.nome]?.subtipo || 'Artefato'} · ${artefatos[item.nome]?.fonte || 'Artefato'}`
                                                    : `${item.material_especial ? `${item.material_especial} · ` : ''}${(item.melhorias || []).filter((m) => m !== 'Material especial').join(', ') || 'Item comum'}`}
                                            </div>
                                        </div>
                                        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                                            {ehArt ? (
                                                <span style={{ color: '#ce93d8', fontWeight: 600, fontSize: '0.8rem' }}>
                                                    Artefato (sem valor de venda)
                                                </span>
                                            ) : (
                                                <>
                                                    <span style={{ color: '#81c784', fontWeight: 700, fontSize: '0.88rem' }}>
                                                        +{formatarTibar(valorVenda)}
                                                    </span>
                                                    <button
                                                        type="button"
                                                        onClick={() => venderItem(idx)}
                                                        style={{
                                                            padding: '6px 12px',
                                                            borderRadius: 4,
                                                            border: '1px solid #66bb6a',
                                                            background: 'rgba(76, 175, 80, 0.16)',
                                                            color: '#a5d6a7',
                                                            fontWeight: 700,
                                                            fontSize: '0.8rem',
                                                            cursor: 'pointer',
                                                        }}
                                                    >
                                                        Vender 1 un.
                                                    </button>
                                                </>
                                            )}
                                        </div>
                                    </div>
                                );
                            })
                        )}
                    </div>
                )}

                {/* Footer */}
                <div style={{ display: 'flex', justifyContent: 'flex-end', borderTop: '1px solid #333', paddingTop: 12, marginTop: 12, flexShrink: 0 }}>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{
                            background: '#333',
                            border: '1px solid #555',
                            color: '#eee',
                            padding: '8px 18px',
                            borderRadius: 5,
                            cursor: 'pointer',
                            fontWeight: 600,
                        }}
                    >
                        Fechar Loja
                    </button>
                </div>
            </div>
        </div>
    );
};
