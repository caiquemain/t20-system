import React, { useState, useMemo, useEffect } from 'react';
import { T20Icon } from './T20Icon';
import type { Item } from '../types';

interface EquipamentoInicialModalProps {
    aberto: boolean;
    onFechar: () => void;
    ficha: any;
    dadosEquipamentos: any;
    dadosOrigens?: any;
    dadosClasses?: any;
    onAplicar: (novosItens: Item[], dinheiroTp: number | null, substituir: boolean) => void;
}

const DINHEIRO_TABELA_3_1: Record<number, number> = {
    2: 300, 3: 600, 4: 1000, 5: 2000, 6: 3000,
    7: 5000, 8: 7000, 9: 10000, 10: 13000, 11: 19000,
    12: 27000, 13: 36000, 14: 49000, 15: 66000, 16: 88000,
    17: 110000, 18: 150000, 19: 200000, 20: 260000,
};

function normalizarTexto(s: string): string {
    return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim();
}

export const EquipamentoInicialModal: React.FC<EquipamentoInicialModalProps> = ({
    aberto,
    onFechar,
    ficha,
    dadosEquipamentos,
    dadosOrigens,
    dadosClasses,
    onAplicar,
}) => {
    const armas = dadosEquipamentos?.armas || {};
    const armaduras = dadosEquipamentos?.armaduras || {};
    const gerais = dadosEquipamentos?.gerais || {};
    const dinheiroTabela = dadosEquipamentos?.dinheiro_inicial || DINHEIRO_TABELA_3_1;

    const classeNome: string = ficha?.classes?.[0]?.nome || '';
    const classeInfo = dadosClasses?.[classeNome];
    const ehArcanista =
        classeNome === 'Arcanista' || classeInfo?.variante_de === 'Arcanista';

    const nivel = Math.max(
        Number(ficha?.classes?.[0]?.nivel || 1),
        Number(ficha?.cabecalho?.nivel_total || 1),
    );

    const profs: string[] = useMemo(() => {
        const set = new Set<string>();
        (ficha?.proficiencias || []).forEach((p: string) => set.add(p));
        (classeInfo?.proficiencias || []).forEach((p: string) => set.add(p));
        return Array.from(set);
    }, [ficha?.proficiencias, classeInfo]);

    const temMarciais = profs.some((p) => normalizarTexto(p).includes('marciais'));
    const temPesadas = profs.some((p) => normalizarTexto(p).includes('pesadas'));
    const temEscudos = profs.some((p) => normalizarTexto(p).includes('escudo'));

    const origemNome: string = ficha?.cabecalho?.origem || '';
    const textoItensOrigem: string = dadosOrigens?.[origemNome]?.itens || '';

    const armasSimples = useMemo(
        () =>
            Object.entries(armas)
                .filter(([, d]: [string, any]) => d.categoria === 'Simples')
                .sort(([a], [b]) => a.localeCompare(b)),
        [armas],
    );

    const armasMarciais = useMemo(
        () =>
            Object.entries(armas)
                .filter(([, d]: [string, any]) => d.categoria === 'Marcial')
                .sort(([a], [b]) => a.localeCompare(b)),
        [armas],
    );

    const armadurasIniciais = useMemo(() => {
        const base = ['Armadura de couro', 'Couro batido', 'Gibão de peles'];
        if (temPesadas) base.push('Brunea');
        return base.filter((n) => !!armaduras[n]);
    }, [armaduras, temPesadas]);

    // Estado das escolhas
    const [incluirKitBase, setIncluirKitBase] = useState(true);
    const [incluirOrigem, setIncluirOrigem] = useState(true);
    const [armaSimples, setArmaSimples] = useState('Adaga');
    const [armaMarcial, setArmaMarcial] = useState('Espada longa');
    const [armaduraEscolhida, setArmaduraEscolhida] = useState(
        ehArcanista ? '' : 'Armadura de couro',
    );
    const [incluirEscudo, setIncluirEscudo] = useState(temEscudos);
    const [aplicarDinheiro, setAplicarDinheiro] = useState(true);
    const [dadosRolados, setDadosRolados] = useState<number[]>([]);
    const [dinheiroTp, setDinheiroTp] = useState<number>(
        nivel === 1 ? 0 : Number(dinheiroTabela[nivel] || DINHEIRO_TABELA_3_1[nivel] || 0),
    );
    const [substituirInventario, setSubstituirInventario] = useState(false);

    useEffect(() => {
        if (!aberto) return;
        setArmaduraEscolhida(ehArcanista ? '' : temPesadas ? 'Brunea' : 'Armadura de couro');
        setIncluirEscudo(temEscudos);
        if (nivel === 1) {
            setDadosRolados([]);
            setDinheiroTp(0);
        } else {
            const val = Number(dinheiroTabela[nivel] || DINHEIRO_TABELA_3_1[nivel] || 0);
            setDinheiroTp(val);
            setDadosRolados([]);
        }
    }, [aberto, ehArcanista, temPesadas, temEscudos, nivel, dinheiroTabela]);

    // Parser de itens da origem contra o catálogo
    const itensOrigemParseados = useMemo<Item[]>(() => {
        if (!textoItensOrigem) return [];
        const limpo = textoItensOrigem.replace(/\.$/, '').trim();
        if (!limpo) return [];
        const partes = limpo
            .split(/,\s*|\s+e\s+(?=[A-ZÁÀÂÃÉÊÍÓÔÕÚÇa-záàâãéêíóôõúç])/i)
            .map((p) => p.trim())
            .filter(Boolean);

        const mapaNorm = new Map<string, { nome: string; tipo: string; espaco: number }>();
        Object.entries(armas).forEach(([k, v]: [string, any]) =>
            mapaNorm.set(normalizarTexto(k), { nome: k, tipo: 'Arma', espaco: v.espacos ?? 1 }),
        );
        Object.entries(armaduras).forEach(([k, v]: [string, any]) =>
            mapaNorm.set(normalizarTexto(k), { nome: k, tipo: 'Armadura', espaco: v.espacos ?? 1 }),
        );
        Object.entries(gerais).forEach(([k, v]: [string, any]) =>
            mapaNorm.set(normalizarTexto(k), { nome: k, tipo: 'Geral', espaco: v.espacos ?? 1 }),
        );

        return partes.map((parte) => {
            const norm = normalizarTexto(parte);
            const matchDireto = mapaNorm.get(norm);
            if (matchDireto) {
                return {
                    nome: matchDireto.nome,
                    qtd: 1,
                    espaco: matchDireto.espaco,
                    tipo: matchDireto.tipo,
                    equipado: false,
                    descricao: `Origem: ${origemNome}`,
                };
            }
            // Tenta casar prefixo (ex.: "Traje de sacerdote" ou "Um instrumento musical")
            const semArtigo = norm.replace(/^(um|uma|dois|duas|três|tres)\s+/, '');
            const matchSemArtigo = mapaNorm.get(semArtigo);
            if (matchSemArtigo) {
                return {
                    nome: matchSemArtigo.nome,
                    qtd: 1,
                    espaco: matchSemArtigo.espaco,
                    tipo: matchSemArtigo.tipo,
                    equipado: false,
                    descricao: `Origem: ${origemNome}`,
                };
            }
            const nomeFormatado = parte.charAt(0).toUpperCase() + parte.slice(1);
            return {
                nome: nomeFormatado,
                qtd: 1,
                espaco: norm.includes('traje') ? 0 : 1,
                tipo: 'Geral',
                equipado: false,
                descricao: `Item da Origem (${origemNome})`,
            };
        });
    }, [textoItensOrigem, origemNome, armas, armaduras, gerais]);

    const rolar4d6 = () => {
        const rolls = [0, 0, 0, 0].map(() => Math.floor(Math.random() * 6) + 1);
        setDadosRolados(rolls);
        setDinheiroTp(rolls.reduce((a, b) => a + b, 0));
    };

    const handleConfirmar = () => {
        const novos: Item[] = [];

        if (incluirKitBase) {
            novos.push(
                { nome: 'Mochila', qtd: 1, espaco: 0, tipo: 'Geral', equipado: false, descricao: 'Kit Inicial (0 espaços)' },
                { nome: 'Saco de dormir', qtd: 1, espaco: 1, tipo: 'Geral', equipado: false, descricao: 'Kit Inicial' },
                { nome: 'Traje de viajante', qtd: 1, espaco: 0, tipo: 'Geral', equipado: false, descricao: 'Kit Inicial (0 espaços)' },
            );
        }

        if (incluirOrigem && itensOrigemParseados.length > 0) {
            novos.push(...itensOrigemParseados);
        }

        if (armaSimples && armas[armaSimples]) {
            novos.push({
                nome: armaSimples,
                qtd: 1,
                espaco: armas[armaSimples].espacos ?? 1,
                tipo: 'Arma',
                equipado: !temMarciais,
                descricao: 'Arma Simples Inicial',
            });
        }

        if (temMarciais && armaMarcial && armas[armaMarcial]) {
            novos.push({
                nome: armaMarcial,
                qtd: 1,
                espaco: armas[armaMarcial].espacos ?? 1,
                tipo: 'Arma',
                equipado: true,
                descricao: 'Arma Marcial Inicial',
            });
        }

        if (!ehArcanista && armaduraEscolhida && armaduras[armaduraEscolhida]) {
            novos.push({
                nome: armaduraEscolhida,
                qtd: 1,
                espaco: armaduras[armaduraEscolhida].espacos ?? 2,
                tipo: 'Armadura',
                equipado: true,
                descricao: 'Armadura Inicial',
            });
        }

        if (temEscudos && incluirEscudo && armaduras['Escudo leve']) {
            novos.push({
                nome: 'Escudo leve',
                qtd: 1,
                espaco: armaduras['Escudo leve'].espacos ?? 1,
                tipo: 'Armadura',
                equipado: true,
                descricao: 'Escudo Inicial',
            });
        }

        onAplicar(novos, aplicarDinheiro ? dinheiroTp : null, substituirInventario);
        onFechar();
    };

    if (!aberto) return null;

    const selectStyle: React.CSSProperties = {
        width: '100%',
        marginTop: 0,
        padding: '8px 10px',
        borderRadius: 5,
        background: '#2a2a2a',
        color: '#fff',
        border: '1px solid #444',
        fontSize: '0.88rem',
    };

    const boxStyle: React.CSSProperties = {
        background: 'rgba(255,255,255,0.03)',
        border: '1px solid #333',
        borderRadius: 6,
        padding: 12,
        marginBottom: 12,
    };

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
                    maxWidth: 640,
                    maxHeight: '90vh',
                    overflowY: 'auto',
                    color: '#eee',
                }}
                onClick={(e) => e.stopPropagation()}
            >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                    <h2 style={{ margin: 0, fontSize: '1.15rem', display: 'inline-flex', alignItems: 'center', gap: 8, color: '#ffd700' }}>
                        <T20Icon name="mochila" size={20} color="#ffd700" />
                        Equipamento Inicial (T20 JdA p. 140)
                    </h2>
                    <button
                        onClick={onFechar}
                        aria-label="Fechar"
                        style={{ background: 'transparent', border: 'none', color: '#aaa', cursor: 'pointer', display: 'inline-flex', alignItems: 'center' }}
                    >
                        <T20Icon name="fechar" size={18} />
                    </button>
                </div>

                {/* Kit Base */}
                <div style={boxStyle}>
                    <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 600, cursor: 'pointer', fontSize: '0.92rem', margin: 0 }}>
                        <input
                            type="checkbox"
                            checked={incluirKitBase}
                            onChange={(e) => setIncluirKitBase(e.target.checked)}
                        />
                        Kit Base do Aventureiro
                    </label>
                    <p style={{ margin: '6px 0 0 24px', fontSize: '0.82rem', color: '#aaa' }}>
                        Mochila (0 esp.), Saco de dormir (1 esp.) e Traje de viajante (0 esp.).
                    </p>
                </div>

                {/* Itens da Origem */}
                {origemNome && (
                    <div style={boxStyle}>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 600, cursor: 'pointer', fontSize: '0.92rem', margin: 0 }}>
                            <input
                                type="checkbox"
                                checked={incluirOrigem}
                                onChange={(e) => setIncluirOrigem(e.target.checked)}
                                disabled={!textoItensOrigem}
                            />
                            Itens da Origem ({origemNome})
                        </label>
                        {textoItensOrigem ? (
                            <p style={{ margin: '6px 0 0 24px', fontSize: '0.82rem', color: '#bbb' }}>
                                {textoItensOrigem}
                            </p>
                        ) : (
                            <p style={{ margin: '6px 0 0 24px', fontSize: '0.8rem', color: '#777' }}>
                                Esta origem não fornece itens iniciais específicos.
                            </p>
                        )}
                    </div>
                )}

                {/* Armas */}
                <div style={boxStyle}>
                    <div style={{ fontWeight: 600, fontSize: '0.92rem', marginBottom: 8 }}>Armas Iniciais</div>
                    <div style={{ display: 'grid', gridTemplateColumns: temMarciais ? '1fr 1fr' : '1fr', gap: 10 }}>
                        <div>
                            <label style={{ display: 'block', fontSize: '0.78rem', color: '#aaa', marginBottom: 4 }}>
                                Arma Simples (1 à escolha)
                            </label>
                            <select value={armaSimples} onChange={(e) => setArmaSimples(e.target.value)} style={selectStyle}>
                                <option value="">Nenhuma</option>
                                {armasSimples.map(([nome, d]: [string, any]) => (
                                    <option key={nome} value={nome}>
                                        {nome} ({d.dano || '—'}, {d.empunhadura})
                                    </option>
                                ))}
                            </select>
                        </div>

                        {temMarciais && (
                            <div>
                                <label style={{ display: 'block', fontSize: '0.78rem', color: '#80deea', marginBottom: 4 }}>
                                    Arma Marcial (proficiência detectada)
                                </label>
                                <select value={armaMarcial} onChange={(e) => setArmaMarcial(e.target.value)} style={selectStyle}>
                                    <option value="">Nenhuma</option>
                                    {armasMarciais.map(([nome, d]: [string, any]) => (
                                        <option key={nome} value={nome}>
                                            {nome} ({d.dano || '—'}, {d.empunhadura})
                                        </option>
                                    ))}
                                </select>
                            </div>
                        )}
                    </div>
                </div>

                {/* Armadura e Escudo */}
                <div style={boxStyle}>
                    <div style={{ fontWeight: 600, fontSize: '0.92rem', marginBottom: 8 }}>Armadura &amp; Escudo</div>
                    {ehArcanista ? (
                        <p style={{ margin: 0, fontSize: '0.82rem', color: '#ffb74d' }}>
                            Exceção (T20 p. 140): <strong>Arcanistas</strong> começam sem armadura.
                        </p>
                    ) : (
                        <div style={{ marginBottom: temEscudos ? 10 : 0 }}>
                            <label style={{ display: 'block', fontSize: '0.78rem', color: '#aaa', marginBottom: 4 }}>
                                Armadura Inicial {temPesadas ? '(inclui Brunea por proficiência em Pesadas)' : ''}
                            </label>
                            <select
                                value={armaduraEscolhida}
                                onChange={(e) => setArmaduraEscolhida(e.target.value)}
                                style={selectStyle}
                            >
                                <option value="">Nenhuma</option>
                                {armadurasIniciais.map((nome) => {
                                    const d = armaduras[nome];
                                    return (
                                        <option key={nome} value={nome}>
                                            {nome} (+{d.bonus_defesa} Def, Pen {d.penalidade_armadura})
                                        </option>
                                    );
                                })}
                            </select>
                        </div>
                    )}

                    {temEscudos && (
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.85rem', cursor: 'pointer', marginTop: 8 }}>
                            <input
                                type="checkbox"
                                checked={incluirEscudo}
                                onChange={(e) => setIncluirEscudo(e.target.checked)}
                            />
                            Incluir <strong>Escudo leve</strong> (+1 Def, proficiência em Escudos)
                        </label>
                    )}
                </div>

                {/* Dinheiro Inicial */}
                <div style={boxStyle}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8, gap: 8, flexWrap: 'wrap' }}>
                        <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontWeight: 600, cursor: 'pointer', fontSize: '0.92rem', margin: 0 }}>
                            <input
                                type="checkbox"
                                checked={aplicarDinheiro}
                                onChange={(e) => setAplicarDinheiro(e.target.checked)}
                            />
                            Dinheiro Inicial — Nível {nivel} ({nivel === 1 ? 'T$ 4d6' : 'Tabela 3-1'})
                        </label>
                        {nivel === 1 && aplicarDinheiro && (
                            <button
                                type="button"
                                onClick={rolar4d6}
                                style={{
                                    background: '#b71c1c',
                                    color: '#fff',
                                    border: '1px solid #ff5252',
                                    borderRadius: 5,
                                    padding: '5px 12px',
                                    fontSize: '0.82rem',
                                    fontWeight: 700,
                                    cursor: 'pointer',
                                    display: 'inline-flex',
                                    alignItems: 'center',
                                    gap: 6,
                                }}
                            >
                                <T20Icon name="dado" size={15} /> Rolar T$ 4d6
                            </button>
                        )}
                    </div>

                    {aplicarDinheiro && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap', marginLeft: 24 }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                                <span style={{ color: '#ffd700', fontWeight: 700 }}>T$</span>
                                <input
                                    type="number"
                                    min={0}
                                    value={dinheiroTp}
                                    onChange={(e) => setDinheiroTp(Math.max(0, Number(e.target.value) || 0))}
                                    style={{
                                        width: 110,
                                        marginTop: 0,
                                        padding: '6px 8px',
                                        borderRadius: 4,
                                        background: '#2a2a2a',
                                        border: '1px solid #555',
                                        color: '#ffd700',
                                        fontWeight: 700,
                                        fontSize: '0.95rem',
                                    }}
                                />
                            </div>
                            {dadosRolados.length > 0 && (
                                <div style={{ display: 'flex', alignItems: 'center', gap: 5, fontSize: '0.82rem' }}>
                                    {dadosRolados.map((d, idx) => (
                                        <span
                                            key={idx}
                                            style={{
                                                display: 'inline-flex',
                                                alignItems: 'center',
                                                justifyContent: 'center',
                                                width: 24,
                                                height: 24,
                                                borderRadius: 4,
                                                background: '#2e2e32',
                                                border: '1px solid #ffd700',
                                                color: '#ffd700',
                                                fontWeight: 700,
                                            }}
                                        >
                                            {d}
                                        </span>
                                    ))}
                                    <span style={{ color: '#aaa' }}>= T$ {dinheiroTp}</span>
                                </div>
                            )}
                            {nivel >= 2 && (
                                <span style={{ fontSize: '0.78rem', color: '#80deea' }}>
                                    Valor oficial da Tabela 3-1 para Nível {nivel}
                                </span>
                            )}
                        </div>
                    )}
                </div>

                {/* Opção substituir */}
                <label style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: '0.82rem', color: '#bbb', marginBottom: 16, cursor: 'pointer' }}>
                    <input
                        type="checkbox"
                        checked={substituirInventario}
                        onChange={(e) => setSubstituirInventario(e.target.checked)}
                    />
                    Substituir itens atuais do inventário (desmarque para apenas adicionar)
                </label>

                <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                    <button
                        type="button"
                        onClick={onFechar}
                        style={{
                            background: '#333',
                            border: '1px solid #555',
                            color: '#ddd',
                            padding: '8px 16px',
                            borderRadius: 5,
                            cursor: 'pointer',
                        }}
                    >
                        Cancelar
                    </button>
                    <button
                        type="button"
                        onClick={handleConfirmar}
                        style={{
                            background: '#2e7d32',
                            border: 'none',
                            color: '#fff',
                            padding: '8px 18px',
                            borderRadius: 5,
                            cursor: 'pointer',
                            fontWeight: 700,
                        }}
                    >
                        Aplicar Equipamento Inicial
                    </button>
                </div>
            </div>
        </div>
    );
};
