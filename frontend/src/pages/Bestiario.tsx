import React, { useEffect, useState, useMemo } from 'react';
import { fetchAmeacas, fetchParceirosBestiario } from '../services/api';
import type { Ameaca } from '../types';
import { MonsterCard } from '../components/MonsterCard';
import { ConstrutorAmeacaModal } from '../components/ConstrutorAmeacaModal';
import { Link } from 'react-router-dom';
import { T20Icon } from '../components/T20Icon';

type LivroFiltro = '' | 'Ameaças de Arton' | 'Bestiário de Arton' | 'Customizadas';

interface ParceiroCatalogoItem {
    nome: string;
    tipo?: string;
    categoria?: string;
    pagina?: number | string;
    descricao?: string;
    iniciante?: string;
    veterano?: string;
    mestre?: string;
    restricao?: string;
    ameaca_id?: string;
    fonte?: string;
}

function obterLivroCategoria(a: Ameaca): Exclude<LivroFiltro, ''> {
    const anyA = a as any;
    const id = String(a._id || '');
    const livro = String(a.fonte?.livro || anyA.origem || '').toLowerCase();
    const isCustom =
        id.startsWith('custom-') ||
        Boolean(anyA.fonte?.custom) ||
        (Array.isArray(anyA.tags) && anyA.tags.includes('Custom')) ||
        livro.includes('manual de criação');

    if (isCustom) return 'Customizadas';
    if (livro.includes('bestiário') || livro.includes('bestiario')) return 'Bestiário de Arton';
    return 'Ameaças de Arton';
}

function ndParaValorOrdenacao(nd: string): number {
    if (nd === '1/4') return 0.25;
    if (nd === '1/2') return 0.5;
    if (nd === 'S') return 22;
    if (nd === 'S+') return 25;
    const n = parseFloat(nd);
    return Number.isNaN(n) ? 99 : n;
}

function normalizarParceirosPayload(data: any): ParceiroCatalogoItem[] {
    if (!data) return [];
    const listaBruta = Array.isArray(data)
        ? data
        : Array.isArray(data.parceiros)
            ? data.parceiros
            : Array.isArray(data.catalogo)
                ? data.catalogo
                : null;

    if (listaBruta) {
        return listaBruta.map((item: any) => ({
            nome: item.nome || item.criatura || 'Parceiro',
            tipo: item.tipo || item.categoria,
            categoria: item.categoria,
            pagina: item.pagina,
            descricao: item.descricao || item.efeito || (typeof item.parceiro === 'string' ? item.parceiro : ''),
            iniciante: item.iniciante || item.beneficios?.iniciante,
            veterano: item.veterano || item.beneficios?.veterano,
            mestre: item.mestre || item.beneficios?.mestre,
            restricao: item.restricao || item.requisito,
            ameaca_id: item.ameaca_id || item._id,
            fonte: item.fonte,
        }));
    }

    const objFonte = (data.parceiros && typeof data.parceiros === 'object') ? data.parceiros : data;
    if (objFonte && typeof objFonte === 'object') {
        return Object.entries(objFonte)
            .filter(([k, v]) => k !== 'fonte' && v && typeof v === 'object')
            .map(([k, v]: [string, any]) => ({
                nome: v.nome || v.criatura || k,
                tipo: v.tipo || v.categoria,
                categoria: v.categoria,
                pagina: v.pagina,
                descricao: v.descricao || v.efeito || '',
                iniciante: v.iniciante || v.beneficios?.iniciante,
                veterano: v.veterano || v.beneficios?.veterano,
                mestre: v.mestre || v.beneficios?.mestre,
                restricao: v.restricao || v.requisito,
                ameaca_id: v.ameaca_id || v._id,
                fonte: v.fonte,
            }));
    }
    return [];
}

const Bestiario: React.FC = () => {
    const [ameacas, setAmeacas] = useState<Ameaca[]>([]);
    const [loading, setLoading] = useState(true);
    const [abaAtiva, setAbaAtiva] = useState<'criaturas' | 'parceiros'>('criaturas');

    const [busca, setBusca] = useState('');
    const [filtroLivro, setFiltroLivro] = useState<LivroFiltro>('');
    const [filtroND, setFiltroND] = useState('');
    const [filtroTipo, setFiltroTipo] = useState('');
    const [agruparPorTema, setAgruparPorTema] = useState(true);
    const [abrirConstrutor, setAbrirConstrutor] = useState(false);

    const [parceirosCatalogo, setParceirosCatalogo] = useState<ParceiroCatalogoItem[]>([]);
    const [loadingParceiros, setLoadingParceiros] = useState(false);
    const [parceirosCarregados, setParceirosCarregados] = useState(false);
    const [buscaParceiro, setBuscaParceiro] = useState('');
    const [filtroTipoParceiro, setFiltroTipoParceiro] = useState('');

    useEffect(() => {
        fetchAmeacas()
            .then(res => {
                setAmeacas(res.data || []);
                setLoading(false);
            })
            .catch(err => {
                console.error('Erro ao carregar bestiário:', err);
                setLoading(false);
            });
    }, []);

    useEffect(() => {
        if (abaAtiva !== 'parceiros' || parceirosCarregados) return;
        setLoadingParceiros(true);
        fetchParceirosBestiario()
            .then(res => {
                setParceirosCatalogo(normalizarParceirosPayload(res.data));
                setParceirosCarregados(true);
            })
            .catch(() => {
                setParceirosCatalogo([]);
                setParceirosCarregados(true);
            })
            .finally(() => setLoadingParceiros(false));
    }, [abaAtiva, parceirosCarregados]);

    const contagemLivros = useMemo(() => {
        const counts: Record<Exclude<LivroFiltro, ''>, number> = {
            'Ameaças de Arton': 0,
            'Bestiário de Arton': 0,
            Customizadas: 0,
        };
        ameacas.forEach(a => {
            counts[obterLivroCategoria(a)] += 1;
        });
        return counts;
    }, [ameacas]);

    const ameacasPorLivro = useMemo(() => {
        if (!filtroLivro) return ameacas;
        return ameacas.filter(a => obterLivroCategoria(a) === filtroLivro);
    }, [ameacas, filtroLivro]);

    const ndsUnicos = useMemo(
        () =>
            Array.from(new Set(ameacasPorLivro.map(a => a.nd))).sort(
                (a, b) => ndParaValorOrdenacao(a) - ndParaValorOrdenacao(b)
            ),
        [ameacasPorLivro]
    );

    const obterTema = (a: Ameaca): string => {
        if (obterLivroCategoria(a) === 'Customizadas') return 'Criaturas Customizadas';
        return (a.tipo || 'Outros').trim();
    };

    const temasComContagem = useMemo(() => {
        const map = new Map<string, number>();
        ameacasPorLivro.forEach(a => {
            const t = obterTema(a);
            map.set(t, (map.get(t) || 0) + 1);
        });
        return Array.from(map.entries()).sort((a, b) => {
            if (a[0] === 'Criaturas Customizadas') return -1;
            if (b[0] === 'Criaturas Customizadas') return 1;
            return a[0].localeCompare(b[0], 'pt-BR');
        });
    }, [ameacasPorLivro]);

    const ameacasFiltradas = useMemo(() => {
        const q = busca.trim().toLowerCase();
        return ameacasPorLivro.filter(a => {
            const tema = obterTema(a);
            const livroCat = obterLivroCategoria(a);
            const matchBusca =
                !q ||
                a.nome.toLowerCase().includes(q) ||
                (a.tipo || '').toLowerCase().includes(q) ||
                (a.subtipo || '').toLowerCase().includes(q) ||
                tema.toLowerCase().includes(q) ||
                livroCat.toLowerCase().includes(q);
            const matchND = filtroND ? a.nd === filtroND : true;
            const matchTipo = filtroTipo ? tema === filtroTipo : true;
            return matchBusca && matchND && matchTipo;
        });
    }, [ameacasPorLivro, busca, filtroND, filtroTipo]);

    const gruposPorTema = useMemo(() => {
        const map = new Map<string, Ameaca[]>();
        ameacasFiltradas.forEach(a => {
            const t = obterTema(a);
            if (!map.has(t)) map.set(t, []);
            map.get(t)!.push(a);
        });
        return Array.from(map.entries()).sort((a, b) => {
            if (a[0] === 'Criaturas Customizadas') return -1;
            if (b[0] === 'Criaturas Customizadas') return 1;
            return a[0].localeCompare(b[0], 'pt-BR');
        });
    }, [ameacasFiltradas]);

    // Fallback: se o endpoint de parceiros ainda estiver vazio, extrai das ameaças que têm campo `parceiro`
    const parceirosEfetivos = useMemo<ParceiroCatalogoItem[]>(() => {
        const mapaAmeacaPorNome = new Map<string, string>();
        ameacas.forEach(a => {
            if (a._id && a.nome) {
                mapaAmeacaPorNome.set(a.nome.trim().toLowerCase(), a._id);
            }
        });

        if (parceirosCatalogo.length > 0) {
            return parceirosCatalogo.map(p => ({
                ...p,
                ameaca_id: p.ameaca_id || mapaAmeacaPorNome.get(p.nome.trim().toLowerCase()),
            }));
        }

        const derivados: ParceiroCatalogoItem[] = [];
        ameacas.forEach(a => {
            const p = (a as any).parceiro;
            if (!p) return;
            if (typeof p === 'string') {
                derivados.push({
                    nome: a.nome,
                    tipo: 'Parceiro',
                    pagina: a.fonte?.pagina,
                    descricao: p,
                    ameaca_id: a._id,
                    fonte: a.fonte?.livro,
                });
            } else if (typeof p === 'object') {
                derivados.push({
                    nome: p.nome || a.nome,
                    tipo: p.tipo || p.categoria || 'Parceiro',
                    pagina: p.pagina || a.fonte?.pagina,
                    descricao: p.descricao || p.efeito || '',
                    iniciante: p.iniciante || p.beneficios?.iniciante,
                    veterano: p.veterano || p.beneficios?.veterano,
                    mestre: p.mestre || p.beneficios?.mestre,
                    restricao: p.restricao || p.requisito,
                    ameaca_id: a._id,
                    fonte: a.fonte?.livro,
                });
            }
        });
        return derivados;
    }, [parceirosCatalogo, ameacas]);

    const parceirosFiltrados = useMemo(() => {
        const q = buscaParceiro.trim().toLowerCase();
        return parceirosEfetivos.filter(p => {
            const matchBusca =
                !q ||
                p.nome.toLowerCase().includes(q) ||
                (p.tipo || '').toLowerCase().includes(q) ||
                (p.descricao || '').toLowerCase().includes(q) ||
                (p.iniciante || '').toLowerCase().includes(q) ||
                (p.veterano || '').toLowerCase().includes(q) ||
                (p.mestre || '').toLowerCase().includes(q);
            const matchCat =
                !filtroTipoParceiro ||
                (p.tipo || p.categoria || '').toLowerCase().includes(filtroTipoParceiro.toLowerCase());
            return matchBusca && matchCat;
        });
    }, [parceirosEfetivos, buscaParceiro, filtroTipoParceiro]);

    const OPCOES_LIVRO: { id: LivroFiltro; label: string; cor: string; count: number }[] = [
        { id: '', label: 'Todos', cor: '#ffd700', count: ameacas.length },
        { id: 'Ameaças de Arton', label: 'Ameaças de Arton', cor: '#ce93d8', count: contagemLivros['Ameaças de Arton'] },
        { id: 'Bestiário de Arton', label: 'Bestiário de Arton', cor: '#4db6ac', count: contagemLivros['Bestiário de Arton'] },
        { id: 'Customizadas', label: 'Customizadas', cor: '#fbbf24', count: contagemLivros.Customizadas },
    ];

    return (
        <div style={{ width: '100%', maxWidth: '2200px', margin: '0 auto', padding: '0 40px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '18px', marginTop: '40px', flexWrap: 'wrap', gap: '12px' }}>
                <h1 style={{ color: '#d32f2f', margin: 0, display: 'inline-flex', alignItems: 'center', gap: '10px' }}>
                    <T20Icon name="bestiario" size={28} /> Bestiário & Ameaças de Arton
                </h1>
                <div style={{ display: 'flex', gap: '10px', alignItems: 'center', flexWrap: 'wrap' }}>
                    <button
                        onClick={() => setAbrirConstrutor(true)}
                        style={{
                            background: '#d32f2f',
                            color: '#fff',
                            border: 'none',
                            padding: '10px 16px',
                            borderRadius: '8px',
                            fontWeight: 'bold',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '6px',
                        }}
                    >
                        <T20Icon name="adicionar" size={16} /> Criar Ameaça (Manual Oficial)
                    </button>
                    <Link to="/" style={{ color: '#aaa', textDecoration: 'none', padding: '10px', border: '1px solid #444', borderRadius: '8px', display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                        <T20Icon name="voltar" size={16} /> Voltar para Home
                    </Link>
                </div>
            </div>

            {/* Abas: Criaturas vs Catálogo de Parceiros */}
            <div style={{ display: 'flex', gap: '8px', marginBottom: '18px', flexWrap: 'wrap' }}>
                <button
                    type="button"
                    onClick={() => setAbaAtiva('criaturas')}
                    style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '7px',
                        padding: '9px 16px',
                        borderRadius: '8px',
                        border: `1px solid ${abaAtiva === 'criaturas' ? '#d32f2f' : '#3a3a3a'}`,
                        background: abaAtiva === 'criaturas' ? 'rgba(211, 47, 47, 0.2)' : '#1a1a1a',
                        color: abaAtiva === 'criaturas' ? '#ffcdd2' : '#aaa',
                        fontWeight: 700,
                        cursor: 'pointer',
                    }}
                >
                    <T20Icon name="monstro" size={16} />
                    Criaturas ({ameacasFiltradas.length})
                </button>
                <button
                    type="button"
                    onClick={() => setAbaAtiva('parceiros')}
                    style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '7px',
                        padding: '9px 16px',
                        borderRadius: '8px',
                        border: `1px solid ${abaAtiva === 'parceiros' ? '#00897b' : '#3a3a3a'}`,
                        background: abaAtiva === 'parceiros' ? 'rgba(0, 105, 92, 0.28)' : '#1a1a1a',
                        color: abaAtiva === 'parceiros' ? '#80cbc4' : '#aaa',
                        fontWeight: 700,
                        cursor: 'pointer',
                    }}
                >
                    <T20Icon name="habilidade" size={16} />
                    Parceiros & Familiares (Bestiário)
                </button>
            </div>

            {abrirConstrutor && (
                <ConstrutorAmeacaModal
                    onClose={() => setAbrirConstrutor(false)}
                    onCreated={(nova) => {
                        setAmeacas(prev => [nova, ...prev]);
                        setAbrirConstrutor(false);
                    }}
                />
            )}

            {abaAtiva === 'criaturas' ? (
                <>
                    {/* Barra de Pesquisa + Filtros + Livro + Agrupamento por Tema */}
                    <div style={{
                        marginBottom: '26px',
                        padding: '15px 20px',
                        background: '#1a1a1a',
                        borderRadius: '8px',
                        border: '1px solid #333',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '12px',
                    }}>
                        {/* Filtro rápido por Livro */}
                        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
                            <span style={{ fontSize: '0.78rem', color: '#999', display: 'inline-flex', alignItems: 'center', gap: 5, marginRight: 4 }}>
                                <T20Icon name="grimorio" size={14} color="#4db6ac" /> Livro:
                            </span>
                            {OPCOES_LIVRO.map(op => {
                                const ativo = filtroLivro === op.id;
                                return (
                                    <button
                                        key={op.id || 'todos'}
                                        type="button"
                                        onClick={() => setFiltroLivro(op.id)}
                                        style={{
                                            fontSize: '0.78rem',
                                            padding: '5px 12px',
                                            borderRadius: 999,
                                            border: `1px solid ${ativo ? op.cor : '#3a3a3a'}`,
                                            background: ativo ? `${op.cor}22` : '#222',
                                            color: ativo ? op.cor : '#bbb',
                                            cursor: 'pointer',
                                            fontWeight: ativo ? 700 : 500,
                                        }}
                                    >
                                        {op.label} ({op.count})
                                    </button>
                                );
                            })}
                        </div>

                        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', alignItems: 'center' }}>
                            <input
                                type="text"
                                placeholder="Buscar monstro por nome, tipo ou tema..."
                                value={busca}
                                onChange={e => setBusca(e.target.value)}
                                style={{
                                    flex: '2 1 250px',
                                    minWidth: '250px',
                                    padding: '12px',
                                    background: '#252525',
                                    border: '1px solid #444',
                                    color: '#fff',
                                    borderRadius: '6px',
                                    outline: 'none',
                                    boxSizing: 'border-box'
                                }}
                            />
                            <select
                                value={filtroLivro}
                                onChange={e => setFiltroLivro(e.target.value as LivroFiltro)}
                                style={{
                                    flex: '1 1 170px',
                                    minWidth: '170px',
                                    padding: '12px',
                                    background: '#252525',
                                    border: '1px solid #444',
                                    color: '#fff',
                                    borderRadius: '6px',
                                    cursor: 'pointer',
                                    outline: 'none',
                                    boxSizing: 'border-box'
                                }}
                            >
                                <option value="">Todos os Livros</option>
                                <option value="Ameaças de Arton">Ameaças de Arton ({contagemLivros['Ameaças de Arton']})</option>
                                <option value="Bestiário de Arton">Bestiário de Arton ({contagemLivros['Bestiário de Arton']})</option>
                                <option value="Customizadas">Customizadas ({contagemLivros.Customizadas})</option>
                            </select>
                            <select
                                value={filtroND}
                                onChange={e => setFiltroND(e.target.value)}
                                style={{
                                    flex: '1 1 140px',
                                    minWidth: '140px',
                                    padding: '12px',
                                    background: '#252525',
                                    border: '1px solid #444',
                                    color: '#fff',
                                    borderRadius: '6px',
                                    cursor: 'pointer',
                                    outline: 'none',
                                    boxSizing: 'border-box'
                                }}
                            >
                                <option value="">Todos os NDs</option>
                                {ndsUnicos.map(nd => <option key={nd} value={nd}>ND {nd}</option>)}
                            </select>
                            <select
                                value={filtroTipo}
                                onChange={e => setFiltroTipo(e.target.value)}
                                style={{
                                    flex: '1 1 180px',
                                    minWidth: '180px',
                                    padding: '12px',
                                    background: '#252525',
                                    border: '1px solid #444',
                                    color: '#fff',
                                    borderRadius: '6px',
                                    cursor: 'pointer',
                                    outline: 'none',
                                    boxSizing: 'border-box'
                                }}
                            >
                                <option value="">Todos os Temas / Tipos</option>
                                {temasComContagem.map(([tema, qtd]) => (
                                    <option key={tema} value={tema}>{tema} ({qtd})</option>
                                ))}
                            </select>
                            <button
                                type="button"
                                onClick={() => setAgruparPorTema(v => !v)}
                                style={{
                                    padding: '11px 14px',
                                    borderRadius: '6px',
                                    border: `1px solid ${agruparPorTema ? '#d32f2f' : '#444'}`,
                                    background: agruparPorTema ? 'rgba(211, 47, 47, 0.2)' : '#252525',
                                    color: agruparPorTema ? '#ffcdd2' : '#ccc',
                                    fontWeight: 600,
                                    cursor: 'pointer',
                                    whiteSpace: 'nowrap',
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    gap: '6px',
                                }}
                            >
                                <T20Icon name={agruparPorTema ? 'filtro' : 'lista'} size={15} />
                                {agruparPorTema ? 'Agrupado por Tema' : 'Lista Corrida'}
                            </button>
                        </div>

                        {/* Chips rápidos de Tema */}
                        <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', alignItems: 'center' }}>
                            <button
                                type="button"
                                onClick={() => setFiltroTipo('')}
                                style={{
                                    fontSize: '0.76rem',
                                    padding: '4px 10px',
                                    borderRadius: 999,
                                    border: `1px solid ${filtroTipo === '' ? '#ffd700' : '#444'}`,
                                    background: filtroTipo === '' ? 'rgba(255, 215, 0, 0.16)' : '#222',
                                    color: filtroTipo === '' ? '#ffd700' : '#aaa',
                                    cursor: 'pointer',
                                    fontWeight: filtroTipo === '' ? 700 : 400,
                                }}
                            >
                                Todos ({ameacasPorLivro.length})
                            </button>
                            {temasComContagem.map(([tema, qtd]) => {
                                const ativo = filtroTipo === tema;
                                return (
                                    <button
                                        key={tema}
                                        type="button"
                                        onClick={() => setFiltroTipo(ativo ? '' : tema)}
                                        style={{
                                            fontSize: '0.76rem',
                                            padding: '4px 10px',
                                            borderRadius: 999,
                                            border: `1px solid ${ativo ? '#d32f2f' : '#3a3a3a'}`,
                                            background: ativo ? 'rgba(211, 47, 47, 0.25)' : '#222',
                                            color: ativo ? '#ffcdd2' : '#bbb',
                                            cursor: 'pointer',
                                            fontWeight: ativo ? 700 : 400,
                                        }}
                                    >
                                        {tema} ({qtd})
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    {loading ? (
                        <p style={{ color: '#888' }}>Carregando monstros...</p>
                    ) : ameacasFiltradas.length === 0 ? (
                        <p style={{ color: '#888', textAlign: 'center', marginTop: 40 }}>Nenhuma criatura encontrada com esses filtros.</p>
                    ) : agruparPorTema && !filtroTipo ? (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '28px', paddingBottom: '50px' }}>
                            {gruposPorTema.map(([tema, lista]) => (
                                <section key={tema}>
                                    <div style={{
                                        display: 'flex',
                                        justifyContent: 'space-between',
                                        alignItems: 'center',
                                        borderBottom: '1px solid #333',
                                        paddingBottom: '6px',
                                        marginBottom: '14px',
                                    }}>
                                        <h2 style={{ margin: 0, color: tema === 'Criaturas Customizadas' ? '#ffd700' : '#ef9a9a', fontSize: '1.15rem' }}>
                                            {tema} <span style={{ color: '#888', fontSize: '0.85rem', fontWeight: 'normal' }}>({lista.length})</span>
                                        </h2>
                                    </div>
                                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(290px, 1fr))', gap: '20px' }}>
                                        {lista.map(a => <MonsterCard key={a._id || a.nome} ameaca={a} />)}
                                    </div>
                                </section>
                            ))}
                        </div>
                    ) : (
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(290px, 1fr))', gap: '20px', paddingBottom: '50px' }}>
                            {ameacasFiltradas.map(a => <MonsterCard key={a._id || a.nome} ameaca={a} />)}
                        </div>
                    )}
                </>
            ) : (
                /* ABA PARCEIROS & FAMILIARES DO BESTIÁRIO */
                <div style={{ paddingBottom: '50px' }}>
                    <div style={{
                        marginBottom: '20px',
                        padding: '15px 20px',
                        background: '#1a1a1a',
                        borderRadius: '8px',
                        border: '1px solid #00695c',
                        display: 'flex',
                        gap: '12px',
                        flexWrap: 'wrap',
                        alignItems: 'center',
                    }}>
                        <input
                            type="text"
                            placeholder="Buscar parceiro por nome, tipo ou benefício..."
                            value={buscaParceiro}
                            onChange={e => setBuscaParceiro(e.target.value)}
                            style={{
                                flex: '2 1 260px',
                                minWidth: '240px',
                                padding: '10px 12px',
                                background: '#252525',
                                border: '1px solid #444',
                                color: '#fff',
                                borderRadius: '6px',
                                outline: 'none',
                            }}
                        />
                        <select
                            value={filtroTipoParceiro}
                            onChange={e => setFiltroTipoParceiro(e.target.value)}
                            style={{
                                flex: '1 1 180px',
                                minWidth: '180px',
                                padding: '10px 12px',
                                background: '#252525',
                                border: '1px solid #444',
                                color: '#fff',
                                borderRadius: '6px',
                                cursor: 'pointer',
                            }}
                        >
                            <option value="">Todos os Tipos de Parceiro</option>
                            <option value="Montaria">Montaria</option>
                            <option value="Especial">Especial</option>
                            <option value="Familiar">Familiar</option>
                            <option value="Engenh">Engenhômato</option>
                        </select>
                    </div>

                    {loadingParceiros ? (
                        <p style={{ color: '#888' }}>Carregando catálogo de parceiros...</p>
                    ) : parceirosFiltrados.length === 0 ? (
                        <div style={{ padding: 30, textAlign: 'center', color: '#888', border: '1px dashed #444', borderRadius: 8 }}>
                            Nenhum parceiro encontrado para o filtro atual.
                        </div>
                    ) : (
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))', gap: '16px' }}>
                            {parceirosFiltrados.map((p, idx) => (
                                <div
                                    key={`${p.nome}-${idx}`}
                                    style={{
                                        background: '#1a2021',
                                        border: '1px solid #00695c',
                                        borderRadius: '8px',
                                        padding: '16px',
                                        display: 'flex',
                                        flexDirection: 'column',
                                        gap: '8px',
                                    }}
                                >
                                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                                        <div>
                                            <h3 style={{ margin: 0, color: '#80cbc4', fontSize: '1.05rem', display: 'inline-flex', alignItems: 'center', gap: 6 }}>
                                                <T20Icon name="habilidade" size={15} color="#4db6ac" />
                                                {p.nome}
                                            </h3>
                                            {p.tipo && (
                                                <div style={{ fontSize: '0.75rem', color: '#b2dfdb', marginTop: 2 }}>
                                                    {p.tipo}
                                                </div>
                                            )}
                                        </div>
                                        <span style={{ fontSize: '0.68rem', color: '#4db6ac', border: '1px solid #00695c', borderRadius: 4, padding: '2px 6px', whiteSpace: 'nowrap' }}>
                                            {p.pagina ? `Bestiário p. ${p.pagina}` : (p.fonte || 'Bestiário')}
                                        </span>
                                    </div>

                                    {p.restricao && (
                                        <div style={{ fontSize: '0.76rem', color: '#ffcc80', background: 'rgba(255, 167, 38, 0.1)', borderRadius: 4, padding: '4px 8px' }}>
                                            Restrição: {p.restricao}
                                        </div>
                                    )}

                                    {p.descricao && (
                                        <p style={{ margin: 0, fontSize: '0.82rem', color: '#d0d7d8', lineHeight: 1.45 }}>
                                            {p.descricao}
                                        </p>
                                    )}

                                    {(p.iniciante || p.veterano || p.mestre) && (
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: 4, fontSize: '0.78rem', color: '#cbd5e1', borderTop: '1px solid #2b3c3d', paddingTop: 8 }}>
                                            {p.iniciante && <div><strong style={{ color: '#81c784' }}>Iniciante:</strong> {p.iniciante}</div>}
                                            {p.veterano && <div><strong style={{ color: '#64b5f6' }}>Veterano:</strong> {p.veterano}</div>}
                                            {p.mestre && <div><strong style={{ color: '#ffd54f' }}>Mestre:</strong> {p.mestre}</div>}
                                        </div>
                                    )}

                                    {p.ameaca_id && (
                                        <div style={{ marginTop: 'auto', paddingTop: 6 }}>
                                            <Link
                                                to={`/ameaca/${p.ameaca_id}`}
                                                style={{ fontSize: '0.78rem', color: '#80cbc4', textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: 4 }}
                                            >
                                                <T20Icon name="avancar" size={13} /> Abrir ficha da criatura
                                            </Link>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
};

export default Bestiario;
