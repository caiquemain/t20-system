export type TipoMudanca = 'novidade' | 'correcao' | 'melhoria';

export interface ItemChangelog {
    tipo: TipoMudanca;
    titulo: string;
    detalhe: string;
}

export interface VersaoChangelog {
    versao: string;
    data: string;
    destaque: string;
    itens: ItemChangelog[];
}

export const CHANGELOG: VersaoChangelog[] = [
    {
        versao: 'v2.5.0',
        data: '02/12/2026',
        destaque: 'Equipamento Inicial, Loja (Mercado de Arton), Itens Superiores & Revisão do Wizard',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Equipamento Inicial & Rolagem T$ 4d6 / Tabela 3-1',
                detalhe: 'Modal Kit Inicial (na Ficha e no Wizard) com Mochila/Traje (0 esp.), itens da Origem, armas e proteções por proficiência (exceção Arcanista), rolagem T$ 4d6 no 1º nível e tabela oficial para níveis 2–20.',
            },
            {
                tipo: 'novidade',
                titulo: 'Sistema de Loja (Mercado de Arton) separado de Loot',
                detalhe: 'Compre itens, encomende melhorias na Forja (pagando a diferença das Tabelas 3-7 e 3-9) ou venda por 50% com conversão automática de TO/T$/TC e Barganha — mantendo "+ Adicionar" sem custo para tesouros.',
            },
            {
                tipo: 'novidade',
                titulo: 'Itens Superiores & Materiais Especiais (Tabelas 3-7 a 3-9)',
                detalhe: 'Configure até 4 melhorias e material especial por item com impacto automático em ataque, dano, passo de dano, crítico, Defesa, penalidade, deslocamento, RD, CD/limite de PM e perícias (1.370 testes).',
            },
            {
                tipo: 'novidade',
                titulo: 'Painel editável de moedas TC/T$/TO e limites de uso',
                detalhe: 'Edição direta de Tibares (1 espaço por 1.000 moedas) e contadores de itens empunhados (2) e vestidos (4) conforme T20 JdA p. 141.',
            },
            {
                tipo: 'correcao',
                titulo: 'Revisão completa do Wizard (Nível 2+, Variantes & Concedidos)',
                detalhe: 'Nível inicial sincronizado com nivel_total, exibição de habilidades automáticas por nível, suporte a classes variantes, poderes repetíveis, preservação de escolhas e 2+ Poderes Concedidos para classes divinas.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Layout de modais de equipamento e ícones padronizados',
                detalhe: 'Corrigido o estiramento global de checkboxes nos modais, reorganizado o seletor de melhorias em grid de 2 colunas e padronizados todos os botões com T20Icon.',
            },
        ],
    },
    {
        versao: 'v2.4.0',
        data: '01/12/2026',
        destaque: 'Validação Total dos 6 Livros, Deuses Menores & Correções de Combate',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Guia de Deuses Menores (60 divindades)',
                detalhe: 'Novo checkbox no modal de Devoção para liberar Deuses Menores, com regras oficiais de Status Divino (teto de círculo divino e +PM para classes divinas).',
            },
            {
                tipo: 'novidade',
                titulo: 'Regra de mesa: divindades sem restrição',
                detalhe: 'Opção no modal de Devoção para remover restrições de raça/classe por ficha.',
            },
            {
                tipo: 'novidade',
                titulo: 'Validação completa de todos os suplementos',
                detalhe: 'T20 JdA, Ameaças, Atlas (66 Origens Regionais), Heróis (14 variantes, Treinador, 36 Distinções, 73 Complicações), Deuses (Frade, 75 concedidos) e Deuses Menores auditados (1.364 testes).',
            },
            {
                tipo: 'correcao',
                titulo: 'Dano da arma por tamanho e deslocamento de armadura pesada',
                detalhe: 'Personagens Minúsculos reduzem 1 passo no dano da arma (1d8 → 1d6), Grandes sobem 1 passo, e armaduras pesadas (ex.: Brunea) aplicam −3m no deslocamento.',
            },
            {
                tipo: 'correcao',
                titulo: 'Download de PDF online e limite de Aumento de Atributo',
                detalhe: 'Corrigido erro ao exportar PDF online e aplicado limite de 1× por patamar por atributo em Aumento de Atributo.',
            },
            {
                tipo: 'correcao',
                titulo: 'Magias de cura, Mago Branco, Aura Restauradora e F5',
                detalhe: 'Mago Branco (−1 PM e +1 PV/dado), Aura Restauradora (+1 PV/dado), redução de PM aplicada após aprimoramentos e aprimoramentos salvos na ficha ao recarregar.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Tipografia híbrida, novo favicon d20 e alinhamentos',
                detalhe: 'Tormenta nos títulos e Inter com números tabulares nas descrições/valores; corrigido alinhamento dos cards de Defesa/Deslocamento e botões − / +.',
            },
        ],
    },
    {
        versao: 'v2.3.0',
        data: '30/11/2026',
        destaque: 'Crítico Auditável, Motor Situacional & Filtros de Raça',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Destaque e tooltip de crítico modificado',
                detalhe: 'Críticos alterados por poderes ganham selo dourado, indicador ▲ e breakdown de origem na tooltip.',
            },
            {
                tipo: 'novidade',
                titulo: 'Toggles situacionais na ficha',
                detalhe: 'Bônus condicionais de combate, perícias, RD e CD ativáveis direto na aba Efeitos & Condições.',
            },
            {
                tipo: 'novidade',
                titulo: 'Filtro de raças por atributo',
                detalhe: 'Filtre raças por +FOR, +DES, +CON, +INT, +SAB, +CAR ou Livre no Wizard e na Ficha.',
            },
            {
                tipo: 'correcao',
                titulo: 'Escolhas raciais livres e bônus de ataque completo',
                detalhe: 'Galokk/Moreau com escolhas livres corrigidas e ataques exibindo o bônus total com Luta/Pontaria/Atuação.',
            },
        ],
    },
    {
        versao: 'v2.2.0',
        data: '27/11/2026',
        destaque: 'Magias de Cura & PV Temporário na Barra de Ataques',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Cura e PV Temporário na barra de Ataques',
                detalhe: 'Magias de cura e PV temp aparecem com badges dedicados, auditoria da fórmula e botão para aplicar direto no PV.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Bestiário e poderes repetíveis',
                detalhe: 'Suporte a poderes repetíveis por classe (ex.: Conhecimento Mágico no Frade) e melhorias no Bestiário.',
            },
        ],
    },
];
