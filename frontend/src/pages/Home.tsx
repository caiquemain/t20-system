import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { fetchPersonagens, createPersonagem, deletePersonagem } from '../services/api';
import { T20Icon } from '../components/T20Icon';
import { ChangelogSection } from '../components/ChangelogSection';
import { CHANGELOG } from '../data/changelog';
import { useRoll20Bridge } from '../utils/roll20Bridge';
import { Roll20InstallModal } from '../components/Roll20InstallModal';
import { BackupModal } from '../components/BackupModal';
import { adiarLembreteBackup, verificarLembreteBackup } from '../utils/backupService';
import '../Ficha.css';

const Home = () => {
    const navigate = useNavigate();
    const [personagens, setPersonagens] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const roll20 = useRoll20Bridge();
    const [modalRoll20Aberto, setModalRoll20Aberto] = useState(false);
    const [modalBackupAberto, setModalBackupAberto] = useState(false);
    const [abaBackupInicial, setAbaBackupInicial] = useState<'local' | 'drive'>('local');
    const [lembreteTick, setLembreteTick] = useState(0);

    const carregarPersonagens = async () => {
        try {
            const res = await fetchPersonagens();
            setPersonagens(res.data);
        } catch (error) {
            console.error("Erro ao listar personagens", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        carregarPersonagens();
    }, []);

    const handleNovoPersonagem = async () => {
        const novaFicha = {
            cabecalho: { nome: "Novo Aventureiro", raca: "Humano", origem: "Acólito", nivel_total: 1 },
            classes: [{ nome: "Guerreiro", nivel: 1 }],
            atributos_base: { forca: 0, destreza: 0, constituicao: 0, inteligencia: 0, sabedoria: 0, carisma: 0 }
        };
        try {
            // @ts-ignore
            const res = await createPersonagem(novaFicha);
            navigate(`/ficha/${res.data._id}`);
        } catch (error) {
            console.error("Erro ao criar", error);
            alert("Erro ao criar personagem.");
        }
    };

    const handleDeletar = async (e: React.MouseEvent, id: string) => {
        e.stopPropagation();
        if (confirm("Tem certeza que deseja apagar esta ficha?")) {
            await deletePersonagem(id);
            carregarPersonagens();
        }
    };

    return (
        <div className="ficha-container" style={{ maxWidth: '800px', margin: '0 auto', paddingTop: '40px' }}>
            {/* Header com criação rápida */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: '30px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                    <h1 style={{ color: '#ffd700', margin: 0 }}>Grimório T20</h1>
                    <a
                        href="#changelog-section"
                        style={{
                            fontFamily: 'var(--font-leitura)',
                            fontSize: '0.75rem',
                            fontWeight: 600,
                            color: '#ffd700',
                            background: 'rgba(255, 215, 0, 0.12)',
                            border: '1px solid rgba(255, 215, 0, 0.45)',
                            borderRadius: 999,
                            padding: '3px 10px',
                            textDecoration: 'none',
                        }}
                        title="Ver novidades desta versão"
                    >
                        {CHANGELOG[0].versao} • Novidades
                    </a>
                    <button
                        type="button"
                        onClick={() => setModalRoll20Aberto(true)}
                        style={{
                            fontSize: '0.76rem',
                            fontWeight: 700,
                            padding: '4px 10px',
                            borderRadius: '999px',
                            background: roll20.instalada && !roll20.desatualizada
                                ? 'rgba(76, 175, 80, 0.14)'
                                : 'rgba(156, 39, 176, 0.18)',
                            border: roll20.instalada && !roll20.desatualizada
                                ? '1px solid rgba(129, 199, 132, 0.5)'
                                : '1px solid rgba(206, 147, 216, 0.55)',
                            color: roll20.instalada && !roll20.desatualizada ? '#81c784' : '#e1bee7',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: 5,
                        }}
                        title="Instalar ou atualizar a extensão T20 → Roll20 Bridge"
                    >
                        <T20Icon name="roll20" size={12} color={roll20.instalada && !roll20.desatualizada ? '#81c784' : '#ce93d8'} />
                        {roll20.instalada
                            ? (roll20.desatualizada ? 'Atualizar Roll20' : `Roll20 v${roll20.versaoInstalada}`)
                            : 'Extensão Roll20'}
                    </button>
                    <button
                        type="button"
                        onClick={() => {
                            setAbaBackupInicial('local');
                            setModalBackupAberto(true);
                        }}
                        style={{
                            fontSize: '0.76rem',
                            fontWeight: 700,
                            padding: '4px 10px',
                            borderRadius: '999px',
                            background: 'rgba(255, 215, 0, 0.12)',
                            border: '1px solid rgba(255, 215, 0, 0.45)',
                            color: '#ffd700',
                            cursor: 'pointer',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: 5,
                        }}
                        title="Fazer backup ou restaurar fichas, históricos e ameaças customizadas (.json ou Google Drive)"
                    >
                        <T20Icon name="harddrive" size={12} color="#ffd700" />
                        Backup
                    </button>
                </div>
                <button className="btn-action" onClick={handleNovoPersonagem} style={{ fontSize: '1rem', padding: '10px 20px' }}>
                    + Novo Personagem (Rápido)
                </button>
            </div>

            {(() => {
                // lembreteTick força reavaliação após exportar/adiar
                void lembreteTick;
                const lembrete = !loading ? verificarLembreteBackup(personagens.length) : { precisaBackup: false, diasSemBackup: null, ultimoBackupEm: null };
                if (!lembrete.precisaBackup) return null;
                return (
                    <div
                        style={{
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            flexWrap: 'wrap',
                            gap: 10,
                            padding: '10px 14px',
                            marginBottom: 20,
                            borderRadius: 10,
                            background: 'rgba(255, 193, 7, 0.1)',
                            border: '1px solid rgba(255, 193, 7, 0.4)',
                            color: '#ffe082',
                            fontSize: '0.84rem',
                        }}
                    >
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <T20Icon name="alerta" size={15} color="#ffd54f" />
                            <span>
                                {lembrete.diasSemBackup === null
                                    ? 'Você ainda não fez backup das suas fichas. Salve uma cópia em arquivo (.json) para não perder nada.'
                                    : `Faz ${lembrete.diasSemBackup} dias desde o seu último backup. Vale salvar uma cópia atualizada!`}
                            </span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                            <button
                                type="button"
                                onClick={() => {
                                    setAbaBackupInicial('local');
                                    setModalBackupAberto(true);
                                }}
                                style={{
                                    background: '#ffd700',
                                    color: '#111827',
                                    border: 'none',
                                    borderRadius: 6,
                                    padding: '5px 10px',
                                    fontWeight: 700,
                                    fontSize: '0.78rem',
                                    cursor: 'pointer',
                                }}
                            >
                                Fazer Backup agora
                            </button>
                            <button
                                type="button"
                                onClick={() => {
                                    adiarLembreteBackup(7);
                                    setLembreteTick(t => t + 1);
                                }}
                                style={{
                                    background: 'transparent',
                                    color: '#cbd5e1',
                                    border: '1px solid rgba(148, 163, 184, 0.35)',
                                    borderRadius: 6,
                                    padding: '5px 9px',
                                    fontSize: '0.76rem',
                                    cursor: 'pointer',
                                }}
                            >
                                Lembrar depois
                            </button>
                        </div>
                    </div>
                );
            })()}

            {/* Card de destaque do Wizard */}
            <div
                onClick={() => navigate('/wizard')}
                style={{
                    background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
                    border: '2px solid #ffd700',
                    borderRadius: '12px',
                    padding: '25px',
                    marginBottom: '20px',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '20px',
                    transition: 'all 0.3s ease',
                    boxShadow: '0 4px 20px rgba(255, 215, 0, 0.2)'
                }}
                onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.boxShadow = '0 8px 30px rgba(255, 215, 0, 0.4)';
                }}
                onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 20px rgba(255, 215, 0, 0.2)';
                }}
            >
                <div style={{
                    fontSize: '3rem',
                    background: 'rgba(255, 215, 0, 0.1)',
                    borderRadius: '12px',
                    width: '70px',
                    height: '70px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0
                }}>
                    <T20Icon name="magia" size={34} color="#ffd700" />
                </div>
                <div style={{ flex: 1 }}>
                    <h2 style={{ color: '#ffd700', margin: '0 0 5px 0', fontSize: '1.4rem' }}>
                        Criar Novo Personagem
                    </h2>
                    <p style={{ color: '#aaa', margin: 0, fontSize: '0.95rem' }}>
                        Wizard passo a passo guiado, com transparência total dos bônus
                    </p>
                </div>
                <div style={{ color: '#ffd700', display: 'flex', alignItems: 'center' }}><T20Icon name="avancar" size={24} /></div>
            </div>

            {/* --- CARD DO BESTIÁRIO --- */}
            <div
                onClick={() => navigate('/bestiario')}
                style={{
                    background: 'linear-gradient(135deg, #2e1a1a 0%, #3e1616 100%)',
                    border: '2px solid #d32f2f',
                    borderRadius: '12px',
                    padding: '25px',
                    marginBottom: '30px',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '20px',
                    transition: 'all 0.3s ease',
                    boxShadow: '0 4px 20px rgba(211, 47, 47, 0.2)'
                }}
                onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.boxShadow = '0 8px 30px rgba(211, 47, 47, 0.4)';
                }}
                onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 20px rgba(211, 47, 47, 0.2)';
                }}
            >
                <div style={{
                    fontSize: '3rem',
                    background: 'rgba(211, 47, 47, 0.1)',
                    borderRadius: '12px',
                    width: '70px',
                    height: '70px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0
                }}>
                    <T20Icon name="bestiario" size={34} color="#ef5350" />
                </div>
                <div style={{ flex: 1 }}>
                    <h2 style={{ color: '#d32f2f', margin: '0 0 5px 0', fontSize: '1.4rem' }}>
                        Bestiário de Arton
                    </h2>
                    <p style={{ color: '#aaa', margin: 0, fontSize: '0.95rem' }}>
                        Consulte monstros, ameaças e envie fichas direto para o Roll20
                    </p>
                </div>
                <div style={{ color: '#d32f2f', display: 'flex', alignItems: 'center' }}><T20Icon name="avancar" size={24} /></div>
            </div>

            {/* --- CARD DO GRIMÓRIO --- */}
            <div
                onClick={() => navigate('/grimorio')}
                style={{
                    background: 'linear-gradient(135deg, #2e1a2e 0%, #3e163e 100%)',
                    border: '2px solid #9c27b0',
                    borderRadius: '12px',
                    padding: '25px',
                    marginBottom: '30px',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '20px',
                    transition: 'all 0.3s ease',
                    boxShadow: '0 4px 20px rgba(156, 39, 176, 0.2)'
                }}
                onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-3px)';
                    e.currentTarget.style.boxShadow = '0 8px 30px rgba(156, 39, 176, 0.4)';
                }}
                onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 4px 20px rgba(156, 39, 176, 0.2)';
                }}
            >
                <div style={{
                    fontSize: '3rem',
                    background: 'rgba(156, 39, 176, 0.1)',
                    borderRadius: '12px',
                    width: '70px',
                    height: '70px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0
                }}>
                    <T20Icon name="pergaminho" size={34} color="#ce93d8" />
                </div>
                <div style={{ flex: 1 }}>
                    <h2 style={{ color: '#ce93d8', margin: '0 0 5px 0', fontSize: '1.4rem' }}>
                        Grimório de Magias
                    </h2>
                    <p style={{ color: '#aaa', margin: 0, fontSize: '0.95rem' }}>
                        Consulte todas as magias do livro básico por escola, círculo e tipo
                    </p>
                </div>
                <div style={{ color: '#ce93d8', display: 'flex', alignItems: 'center' }}><T20Icon name="avancar" size={24} /></div>
            </div>

            {/* Lista de personagens */}
            <h2 style={{ color: '#ccc', marginBottom: '15px', fontSize: '1.1rem', borderBottom: '1px solid #333', paddingBottom: '10px', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <T20Icon name="grimorio" size={18} /> Meus Personagens
            </h2>

            {loading ? (
                <div className="loading-screen">Carregando fichas...</div>
            ) : (
                <div className="char-list" style={{ display: 'grid', gap: '15px' }}>
                    {personagens.map((p) => {
                        const classeDisplay = p.classes && p.classes.length > 0
                            ? p.classes.map((c: any) => `${c.nome} ${c.nivel}`).join(' / ')
                            : 'Nível 1';

                        return (
                            <div
                                key={p._id}
                                onClick={() => navigate(`/ficha/${p._id}`)}
                                style={{
                                    background: '#252525',
                                    padding: '20px',
                                    borderRadius: '8px',
                                    border: '1px solid #333',
                                    cursor: 'pointer',
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                    transition: 'transform 0.2s'
                                }}
                                onMouseEnter={(e) => e.currentTarget.style.transform = 'scale(1.01)'}
                                onMouseLeave={(e) => e.currentTarget.style.transform = 'scale(1)'}
                            >
                                <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                                    <div
                                        style={{
                                            width: 48,
                                            height: 48,
                                            borderRadius: 8,
                                            border: `1px solid ${p.cabecalho?.imagem_url ? '#d4af37' : '#3a3a42'}`,
                                            background: '#18181c',
                                            overflow: 'hidden',
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            flexShrink: 0,
                                        }}
                                    >
                                        {p.cabecalho?.imagem_url ? (
                                            <img
                                                src={p.cabecalho.imagem_url}
                                                alt={p.cabecalho?.nome || 'Personagem'}
                                                style={{ width: '100%', height: '100%', objectFit: 'cover' }}
                                            />
                                        ) : (
                                            <T20Icon name="usuario" size={22} color="#64748b" />
                                        )}
                                    </div>
                                    <div>
                                        <h3 style={{ margin: '0 0 5px 0', color: '#e0e0e0' }}>
                                            {p.cabecalho?.nome || "Sem Nome"}
                                        </h3>
                                        <span style={{ color: '#888', fontSize: '0.9rem' }}>
                                            {p.cabecalho?.raca} • {classeDisplay}
                                        </span>
                                    </div>
                                </div>
                                <div style={{ display: 'flex', gap: '10px' }}>
                                    <button
                                        onClick={(e) => {
                                            e.stopPropagation();
                                            navigate(`/wizard/${p._id}`);
                                        }}
                                        title="Editar no Wizard"
                                        style={{
                                            background: 'transparent',
                                            border: '1px solid #ffd700',
                                            color: '#ffd700',
                                            padding: '5px 10px',
                                            borderRadius: '4px',
                                            cursor: 'pointer',
                                            fontSize: '0.85rem',
                                            display: 'inline-flex',
                                            alignItems: 'center'
                                        }}
                                    >
                                        <T20Icon name="editar" size={15} />
                                    </button>
                                    <button
                                        onClick={(e) => handleDeletar(e, p._id)}
                                        style={{
                                            background: 'transparent',
                                            border: '1px solid #d32f2f',
                                            color: '#d32f2f',
                                            padding: '5px 10px',
                                            borderRadius: '4px',
                                            cursor: 'pointer'
                                        }}
                                    >
                                        Excluir
                                    </button>
                                </div>
                            </div>
                        );
                    })}

                    {personagens.length === 0 && (
                        <p style={{ textAlign: 'center', color: '#666', marginTop: 20 }}>
                            Nenhum personagem encontrado. Crie o primeiro usando o Wizard acima!
                        </p>
                    )}
                </div>
            )}

            <ChangelogSection />
            <Roll20InstallModal
                aberto={modalRoll20Aberto}
                onFechar={() => setModalRoll20Aberto(false)}
                instalada={roll20.instalada}
                versaoInstalada={roll20.versaoInstalada}
                desatualizada={roll20.desatualizada}
            />
            <BackupModal
                aberto={modalBackupAberto}
                abaInicial={abaBackupInicial}
                qtdPersonagensAtual={personagens.length}
                onFechar={() => {
                    setModalBackupAberto(false);
                    setLembreteTick(t => t + 1);
                }}
                onRestaurado={() => {
                    carregarPersonagens();
                    setLembreteTick(t => t + 1);
                }}
            />
        </div>
    );
};

export default Home;
