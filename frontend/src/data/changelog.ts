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
        versao: 'v2.24.2',
        data: '02/01/2027',
        destaque: 'Mestre em Arma, Campeão & Seletor de Arma Específica',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Seletor de arma para Foco em Arma, Especialização em Arma e Mestre em Arma',
                detalhe: 'Os poderes com escolha de arma agora exibem seletor com busca (respeitando os livros ativos) na Ficha e no Wizard, atualizado ao vivo ao trocar poderes.',
            },
            {
                tipo: 'correcao',
                titulo: '+1 passo de dano real em Mestre em Arma e Campeão',
                detalhe: 'Mestre em Arma e Campeão (Guerreiro nv 20) agora sobem de fato o passo de dano da arma (inclusive armas duplas/adaptáveis e ataques naturais), acumulam com Adamante e exibem o lembrete dos 2 PM para rerrolar ataque.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Acúmulo de Foco em Arma e modal de habilidades mais limpo',
                detalhe: 'Foco em Arma agora acumula corretamente com Tradição de Heredrimm (Anão), e o seletor duplicado abaixo dos slots de poder foi removido em favor dos cards unificados.',
            },
        ],
    },
    {
        versao: 'v2.24.1',
        data: '02/01/2027',
        destaque: 'Atributo no Dano de Armas & Ataques Naturais (T20 JdA + Suplementos)',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Força aplicada no dano de armas corpo a corpo, arremesso e ataques naturais',
                detalhe: 'Armas corpo a corpo, de arremesso, ataques naturais e armas de disparo com puxada pesada (Arco longo, Funda, Arco de guerra e Balestra) agora somam Força (inclusive negativa) no dano com auditoria completa no tooltip.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Substituições de atributo no dano e Estilo de Disparo',
                detalhe: 'Acuidade com Arma, Armas Leves e Ágeis (DES), Armeiro (INT), Abençoar Arma (SAB), Clava-grão (+SAB/+2), Arremesso Potente (FOR no ataque) e Estilo de Disparo (DES, INT com Balística ou SAB com Tradição de Ayrelynn) integrados ao cálculo de dano.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Fórmula consolidada e destaque visual de penalidades',
                detalhe: 'Bônus numéricos fixos de modificadores situacionais agora consolidam em um único valor na fórmula (ex.: 3d6+1d6+15) e penalidades de dano aparecem em vermelho no tooltip de auditoria.',
            },
        ],
    },
    {
        versao: 'v2.24.0',
        data: '22/12/2026',
        destaque: 'Troca de Atributo-Chave em Perícias Completa (Auditoria dos 7 Livros)',
        itens: [
            {
                tipo: 'novidade',
                titulo: '5 passivas e 2 escolhas permanentes no motor de regras',
                detalhe: 'Canção Divina (Atuação SAB, Despedaçar e toggle para magias de Bardo em SAB), Retórica Impecável (Nobreza CAR), Disfarce Mental (Enganação INT), Ciências Médicas (Cura INT ou +2), Tradição da Cura (Ofício alquimista SAB ou +2), Falatório Criativo (Goblin) e Gênio Inovador (Inventor nv 17).',
            },
            {
                tipo: 'novidade',
                titulo: '5 toggles situacionais (incluindo equipamento)',
                detalhe: 'Língua dos Becos (1 PM: perícias de CAR → FOR), Sarado (Diplomacia → FOR), Lógica Gnômica (3 PM: perícias exceto ataque → INT), Disfarce Mental sob Disfarce Ilusório (INT) e Leque equipado (Vontade → CAR).',
            },
            {
                tipo: 'correcao',
                titulo: 'Correções em Acrobático, Vitalidade das Fadas e Familiar Rato',
                detalhe: 'Acrobático agora libera DES em Atletismo, Vitalidade das Fadas soma Carisma em Fortitude (em vez de trocar), Familiar Rato respeita Magia Instintiva (SAB) de Eiradaan e o tooltip da perícia exibe a origem de cada atributo alternativo.',
            },
        ],
    },
    {
        versao: 'v2.23.0',
        data: '20/12/2026',
        destaque: 'Multiclasse Completo (T20 JdA v1.3, p. 33 & 97 + Heróis de Arton, p. 22)',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Subir de nível escolhendo classe ou abrindo Multiclasse',
                detalhe: 'O LevelUpModal, o endpoint /level-up e o cabeçalho da Ficha agora permitem subir qualquer classe existente ou adicionar uma nova classe (com bloqueio automático de conflito entre classe básica e variante).',
            },
            {
                tipo: 'novidade',
                titulo: 'Motor de regras completo para múltiplas classes',
                detalhe: 'PV/PM somando atributos-chave distintos sem duplicação (ex.: Feiticeiro + Paladino soma CAR uma única vez), proficiências e perícias iniciais apenas da primária, escalas de classe usando o nível da classe dona, soma de magias conhecidas e círculos máximos separados por tipo (Arcana/Divina).',
            },
            {
                tipo: 'melhoria',
                titulo: 'Poderes, devoções, Grimório e exibição unificada',
                detalhe: 'Slots de poder somam (nível – 1) por classe, a lista inclui poderes de todas as classes com nível 2+, a devoção aplica a intersecção mais restritiva entre as classes, o Grimório exibe selos de círculo por tipo e a Home/Ficha mostram "Classe A X / Classe B Y".',
            },
        ],
    },
    {
        versao: 'v2.22.0',
        data: '20/12/2026',
        destaque: 'Regras Opcionais Completas: Geração de Atributos, Combate, Lesões & Custo de Vida',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Métodos de Geração de Atributos no Wizard (JdA p. 17 & Heróis p. 280–281)',
                detalhe: 'Escolha entre Compra (5 / 10 / 15 pts), Khalmyr, Heroica (4d6 menor fora), Clássica (3d6), Épica (2d6+6), Valkaria (8+7d6) e Nimb (7d20), com rolagem automática e troca direta (swap) entre atributos.',
            },
            {
                tipo: 'novidade',
                titulo: 'Regras de combate automatizadas (Heróis de Arton, p. 296–304)',
                detalhe: 'Ativadas via toggle opt-in: Armas Leves e Ágeis (DES ataque/dano sem Acuidade), Mais Armas Ágeis (azagaia, bordão e lança), RD Combinada (soma armadura + escudo) e Lancinante Revisado (multiplica Dilacerante +10 pelo multiplicador de crítico).',
            },
            {
                tipo: 'novidade',
                titulo: 'Lesões, Custo de Vida, Devoção Ampla e Presets de Estilo de Jogo',
                detalhe: 'Contador de Lesões em Status Vitais (–2 cumulativo em todas as perícias, reduzindo 1 ou 2 ao descansar), destaque da condição padrão de Custo de Vida no menu Descansar, toggle Devoção Ampla e presets rápidos Tática / Épica / Velha Guarda (p. 328).',
            },
        ],
    },
    {
        versao: 'v2.21.0',
        data: '20/12/2026',
        destaque: 'Regra Opcional: Raças Abertas (Heróis de Arton, p. 281)',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Distribuição livre de modificadores raciais no motor de regras',
                detalhe: 'Nova regra opt-in racas_abertas permite aplicar cada modificador da raça em qualquer atributo sem repetir (ex.: Anão distribui +2, +1 e –1; Aggelus +2 e +1; Ogro +3, +2, –1 e –1).',
            },
            {
                tipo: 'novidade',
                titulo: 'Suporte unificado a raças híbridas e Golem Desperto',
                detalhe: 'Atributos fixos e escolhas variáveis (Lefou, Osteon, Humano, Moreau, etc.) e modificadores líquidos de chassi + tamanho do Golem Desperto são unificados em slots livres sem dupla contagem. Duende permanece intacto (atributos via Dons).',
            },
            {
                tipo: 'melhoria',
                titulo: 'Configuração no Wizard, na Ficha e em Regras Opcionais',
                detalhe: 'Novo seletor com troca automática entre atributos ocupados, restauração para o padrão da raça, validação anti-duplicata no backend e reset automático ao trocar de raça.',
            },
        ],
    },
    {
        versao: 'v2.20.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 6 (Final): Errata Numérica T20 JdA v1.3',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Preços oficiais da Tabela 3-9 (T20 JdA v1.3, p. 167)',
                detalhe: 'Corrigidos os preços adicionais de Matéria Vermelha (Esotérico: T$ 1.500 → T$ 3.000) e Mitral (Armadura Leve: T$ 3.000 → T$ 1.500).',
            },
            {
                tipo: 'correcao',
                titulo: 'Chaves de preço normalizadas para materiais de Ameaças de Arton',
                detalhe: 'Casco de monstro, Lanajuste e Prata agora também expõem chaves canônicas (Arma, Armadura Leve, Armadura Pesada, Escudo, Esotérico) em /dados/equipamentos para exibição correta na Loja.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Conferência numérica integral dos 7/7 livros concluída',
                detalhe: 'Trava de regressão automatizada cobrindo as 14 classes, 17 raças, 44 armas, 12 armaduras/escudos, 258 magias, melhorias, encantos e dinheiro inicial (Tabela 3-1) — 0 lacunas em todos os livros.',
            },
        ],
    },
    {
        versao: 'v2.19.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 5: Limpeza Completa de OCR em 5 Catálogos (~340 descrições)',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Descrições restauradas direto dos livros oficiais (.md)',
                detalhe: 'Corrigidas todas as descrições truncadas, vazamentos de cabeçalho/marca d\'água e palavras quebradas em Equipamentos de Heróis (265), Deuses Menores (49 — restaurando bônus numéricos faltantes), Distinções de Heróis (17), Itens Mágicos de Heróis (13) e Equipamentos de Deuses (14).',
            },
        ],
    },
    {
        versao: 'v2.18.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 4: Regras Opcionais & Capangas, Veículos e Bases',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Regras Opcionais: Lesões, Parceiros Vulneráveis e Custo de Vida',
                detalhe: 'Adicionadas Lesões (Heróis de Arton v1.1, p. 304), Parceiros Vulneráveis (T20 JdA, p. 262) e Custo de Vida (T20 JdA, p. 277 — Pobre/Médio/Rico/Luxuoso) ao catálogo e ao painel opt-in da ficha.',
            },
            {
                tipo: 'novidade',
                titulo: 'Guia de Capangas, Veículos & Bases (Heróis de Arton v1.1, pp. 240–244)',
                detalhe: 'Novo endpoint /dados/capangas-veiculos-bases e modal de consulta com 3 abas: 6 grupos de capangas, 5 veículos com regras de pilotagem/atropelamento e Bases completas (6 portes, 6 tipos, 41 cômodos e 25 mobílias com busca).',
            },
        ],
    },
    {
        versao: 'v2.17.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 3: Familiares, Mascotes & Poderes de Montarias (Ameaças de Arton)',
        itens: [
            {
                tipo: 'novidade',
                titulo: '26 Familiares Arcanos unificados (JdA + Ameaças + Bestiário)',
                detalhe: 'Adicionados os 10 familiares de Ameaças de Arton (Dragão Filhote, Aquin\'ne, T\'peel, Pakk, Estirge, Chibi-Kabuto, Homúnculo, Tentacute, Asa-Assassina e Stagh) e consolidados os 6 do Bestiário de Arton com benefícios estruturados e endpoint /dados/familiares.',
            },
            {
                tipo: 'novidade',
                titulo: '4 Novos Poderes de Montarias (Ameaças de Arton v1.0, p. 223)',
                detalhe: 'Integrados Adestrar Montaria (+2 Adestramento), Combate Montado (toggle situacional +2 ataque/dano), Dois Como Um e Resistência Montada ao catálogo geral de poderes.',
            },
            {
                tipo: 'novidade',
                titulo: '9 Mascotes/Parceiros & Dragão Jovem Montaria (/dados/parceiros-ameacas)',
                detalhe: 'Adicionadas fichas de parceiro (Iniciante/Veterano/Mestre) para Dragão Jovem, Bogum, Escudeiro, Fofo, Gambá, Homúnculo, Kill\'bone, Tentacute e Asa-Assassina, além da regra oficial de Treinando Montarias Selvagens.',
            },
        ],
    },
    {
        versao: 'v2.16.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 2: Catálogo Completo de 20 Artefatos Oficiais',
        itens: [
            {
                tipo: 'novidade',
                titulo: '6 Artefatos Divinos de Deuses de Arton 1.1',
                detalhe: 'Adicionados A Armadura Risonha, O Cálice dos Deuses, Holy Avenger, Rhumnam (a Espada-Pistola), A Toga do Reitor e A Coroa da União Púrpura ao catálogo oficial.',
            },
            {
                tipo: 'novidade',
                titulo: '8 Artefatos de Heróis de Arton v1.1 + 2 de Ameaças de Arton',
                detalhe: 'Adicionados A Armadura de Crânio Negro, O Escudo Impérvio, O Kailash, Lorde Enxame, O Monóculo da Verdade, Slash Calliber, A Vingança de Khinlanas e Wakizashi da Morte, além de consolidar Amuleto do Abutre e Rompedor da Realidade (total: 20 artefatos).',
            },
            {
                tipo: 'melhoria',
                titulo: 'API /dados/artefatos e integração no Mercado & Inventário',
                detalhe: 'Novo endpoint /dados/artefatos, categoria "Artefatos" no Mercado (adição sem custo em T$ e bloqueio de venda) respeitando os suplementos ativos, e badge/tooltip dedicado no inventário.',
            },
        ],
    },
    {
        versao: 'v2.15.0',
        data: '20/12/2026',
        destaque: 'Pente-Fino Lote 1: Raças de Heróis, 60/60 Deuses Menores & Devoção Oficial',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Filtro de livro corrigido para as 5 raças de Heróis de Arton',
                detalhe: 'Duende, Eiradaan, Galokk, Meio-Elfo e Sátiro agora possuem fonte oficial "Heróis de Arton" e respeitam corretamente a ativação/desativação do suplemento.',
            },
            {
                tipo: 'novidade',
                titulo: '60/60 Poderes Concedidos no Guia de Deuses Menores v1.1',
                detalhe: 'Adicionados e limpos os 6 poderes que faltavam: Poder da Amizade (Artaphan), Selo Impedidor (Dahriol), Alcançar os Céus (Hydora), Sombras Venenosas (Mzzileyn), Ego (Sckhar) e Véu de Toris (Toris), além de padronizar Conjurar Cristal e Domínio do Medo.',
            },
            {
                tipo: 'novidade',
                titulo: 'Exceções oficiais de devoção (Deuses de Arton 1.1, p. 32)',
                detalhe: 'Humano, Meio-Elfo, Meio-Orc, Minauro, Moreau e Finntroll agora são livres para qualquer divindade; Clérigo e Frade são livres para Deuses Maiores e Menores; Feiticeiro de Linhagem Abençoada agora escolhe seu Deus Maior e tem devoção liberada automaticamente.',
            },
        ],
    },
    {
        versao: 'v2.14.1',
        data: '20/12/2026',
        destaque: 'Correções no Golem & Golem Desperto (Origem, Chassi & Fonte de Energia)',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Chassi e Fonte de Energia não travam mais em Ferro / Elemental',
                detalhe: 'O modal GolemConfigModal (e o SuraggelConfigModal) agora só reinicializam o estado ao abrir, evitando que autosaves resetem a seleção enquanto você configura. Também foi adicionada guarda de sequência de salvamento em useFicha.ts e renderização via portal.',
            },
            {
                tipo: 'correcao',
                titulo: 'Origem bloqueada corretamente e sem abrir/fechar sozinha no Golem',
                detalhe: 'Golem, Golem Desperto e Mashin agora bloqueiam Origem de forma otimista imediata na Ficha e no Wizard (limpando origem/escolhas antigas), fecham o seletor caso esteja aberto e exibem o aviso de Propósito de Criação no Passo 5.',
            },
            {
                tipo: 'correcao',
                titulo: 'Fonte de Energia Sagrada e Elemental no motor de regras',
                detalhe: 'Fonte Sagrada agora habilita corretamente a escolha de 1 magia divina de 1º círculo (Sabedoria) via magia_adicional_escolha; Fonte Elemental removeu o seletor duplicado no AbilityConfigModal.',
            },
        ],
    },
    {
        versao: 'v2.14.0',
        data: '20/12/2026',
        destaque: 'Suraggel Variantes: 22 Heranças Planares (Deuses de Arton 1.1)',
        itens: [
            {
                tipo: 'novidade',
                titulo: '22 Heranças Planares para Aggelus e Sulfure',
                detalhe: 'Com o suplemento Deuses de Arton ativo, escolha entre a habilidade clássica (Luz Sagrada / Sombras Profanas) ou qualquer uma das 22 Heranças Planares (Al-Gazara, Arbória, Chacina, Deathok, Drashantyr, Kundali, Magika, Nivenciuén, Odisseia, Ordine, Pelágia, Pyra, Ramknal, Serena, Skerry, Solaris, Sombria, Sora, Terápolis, Venomia, Vitalia e Werra).',
            },
            {
                tipo: 'novidade',
                titulo: 'Modal configurador com rolagem 1d6 e sub-escolhas completas',
                detalhe: 'Inclui busca por plano/divindade, botão de rolar 1d6 para Al-Gazara, troca rápida das 2 perícias de Deathok, seleção de magia arcana de 1º círculo (Magika), Forma Selvagem (Arbória/Chacina), habilidade élfica (Nivenciuén) e proficiência marciais ou 2 exóticas (Werra).',
            },
            {
                tipo: 'novidade',
                titulo: 'Exceção oficial de devoção planar (Deuses de Arton, p. 32)',
                detalhe: 'Suraggel sempre podem ser devotos da divindade ligada à sua Herança Planar no Wizard e na Ficha, mesmo sem a regra opcional de deuses livres, com selo identificador.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Automação mecânica e toggles situacionais (0 lacunas)',
                detalhe: 'Todos os bônus fixos (PV por patamar, PM, RD elemental, Defesa, carga, ataque com armas, descanso e perícias) e toggles situacionais (Solaris, Sombria, Serena, Kundali, Venomia e outros) estão integrados ao motor de regras.',
            },
        ],
    },
    {
        versao: 'v2.13.1',
        data: '20/12/2026',
        destaque: 'Correção completa do Mashin (Atributos, Habilidades de Golem & 10 Maravilhas Mecânicas)',
        itens: [
            {
                tipo: 'correcao',
                titulo: 'Mashin (raça isolada) com todas as regras oficiais de Golem',
                detalhe: 'Agora aplica FOR +1, CAR –1 (além dos +1 em 2 atributos), Criatura Artificial, Fonte Elemental, Propósito de Criação (bloqueando Origem), longevidade ×5, devoções (Tanna-Toh/Wynna) e poderes raciais de Golem.',
            },
            {
                tipo: 'correcao',
                titulo: 'Golem Desperto (chassi Mashin) + 10 Maravilhas Mecânicas oficiais',
                detalhe: 'Chassi Mashin agora injeta Maravilha Mecânica automaticamente, todas as 10 maravilhas exibem descrição, custo em PM e efeitos reais, e escolher uma maravilha reduz corretamente de 2 para 1 perícia treinada.',
            },
        ],
    },
    {
        versao: 'v2.13.0',
        data: '20/12/2026',
        destaque: 'Dois Golens Oficiais: Golem Clássico (T20 JdA) & Golem Desperto Modular (Ameaças de Arton)',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Seletor Automático: Golem Clássico (JdA) vs. Golem Desperto (Ameaças)',
                detalhe: 'Ao escolher Golem no Wizard ou na Ficha com ambos os livros ativos, um modal comparativo pergunta qual versão você deseja usar antes de montar a ficha.',
            },
            {
                tipo: 'novidade',
                titulo: 'Configurador Modular do Golem Desperto (9 Chassis, 4 Fontes e 3 Tamanhos)',
                detalhe: 'Inclui Barro, Bronze, Carne, Espelhos, Ferro, Gelo Eterno, Pedra, Sucata e Mashin (Médio fixo), Fontes Alquímica, Elemental, Sagrada e Vapor (com bloqueios oficiais), tamanhos Pequeno/Médio/Grande, preview ao vivo e botão Configurar Golem na Ficha.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Motor de Regras, Poderes Raciais, Devoções & 1.412 Testes',
                detalhe: 'Atributos cumulativos (base + chassi + tamanho), 2 escolhas livres para Bronze/Mashin, RD/imunidades, suporte a poderes de Heróis de Arton e devoções (Tanna-Toh/Wynna), com 1.412 testes passando e 0 lacunas na auditoria.',
            },
        ],
    },
    {
        versao: 'v2.12.0',
        data: '20/12/2026',
        destaque: 'Sistema de Backup & Restauração (.json), Prévia Segura, Desfazer & Lembrete na Home',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Backup Completo (.json) & Individual (.t20.json)',
                detalhe: 'Exporte e importe personagens, histórico de level-up e ameaças customizadas pela Home ou baixe uma ficha individual direto na barra de exportação da Ficha (funciona em localStorage e MongoDB).',
            },
            {
                tipo: 'novidade',
                titulo: 'Restauração Segura com Prévia, Recálculo & Desfazer',
                detalhe: 'Validação Pydantic + recálculo automático no motor, checkboxes por categoria, 3 estratégias (Mesclar criando cópia, Atualizar existentes e Substituir tudo preservando o seed oficial) e snapshot automático com botão Desfazer restauração.',
            },
            {
                tipo: 'novidade',
                titulo: 'Lembrete Discreto de Backup (> 7 dias)',
                detalhe: 'A Home avisa de forma não invasiva quando há fichas alteradas sem backup recente, com opção de adiar por 7 dias.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Google Drive (ainda não disponível por hora)',
                detalhe: 'A aba do Google Drive já está preparada no modal de Backup, mas a integração direta ainda não está disponível por hora. Use o arquivo local (.json) para seus backups.',
            },
        ],
    },
    {
        versao: 'v2.11.0',
        data: '10/12/2026',
        destaque: 'Suplemento Bestiário de Arton Completo: 5 Raças, 181 Ameaças, Chefes Finais, Licantropia & Parceiros',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Bestiário de Arton como 6º Livro Oficial + 5 Novas Raças Jogáveis',
                detalhe: 'Adicionados Elfo-do-Gelo, Lâmia, Manotauro, Salamandra e Vampiro (com Bênçãos Vampíricas, Natureza Não Viva e bloqueio de Constituição nas escolhas raciais) controlados pelo filtro de suplementos.',
            },
            {
                tipo: 'novidade',
                titulo: 'Licantropia (3 Formas) & Dieta de Sangue (Vampiro)',
                detalhe: 'Novos toggles na aba Efeitos & Condições para ativar Licantropia (Humana, Híbrida e Lupina) em qualquer raça e alternar a Dieta de Sangue do Vampiro (Humanoide, Espírito, Monstro, Animal) com cálculo automático.',
            },
            {
                tipo: 'novidade',
                titulo: '181 Novas Ameaças (466 no total), Filtro por Livro & Aba Parceiros/Familiares',
                detalhe: 'Bestiário atualizado com 181 criaturas do Bestiário de Arton, sincronização idempotente no banco, filtro por livro, badges nos cards, seção Parceiro nos detalhes, 6 novos Familiares Arcanos e catálogo dos 26 Parceiros da Tabela A-2.',
            },
            {
                tipo: 'novidade',
                titulo: 'Construtor de Chefes Finais (Mestre da Fonte & Vilão Modular)',
                detalhe: 'Crie chefes épicos no Construtor de Ameaças escolhendo 6 Fontes de Poder + 4 Emanações ou 13 Partes Modulares com PV, PM, RD e Maior que a Morte aplicados automaticamente.',
            },
            {
                tipo: 'novidade',
                titulo: 'Novos Poderes, Magias e Equipamentos',
                detalhe: 'Incluídos Controlar Licantropia, Alma da Fornalha, magias Megalon e Conjurar Noggs, Machado de Lenha (Arma Simples que ignora 5 RD de objetos/construtos) e Veneno Ósseo.',
            },
            {
                tipo: 'correcao',
                titulo: 'Exportação Excel (.xlsx) com RD e Validação de 1.402 Testes',
                detalhe: 'Corrigida a formatação de Reduções de Dano (RD) na planilha de auditoria (.xlsx) e adicionada suíte de 4 camadas cobrindo fuzzing, 466 criaturas, regras específicas, chefes finais e exportações.',
            },
        ],
    },
    {
        versao: 'v2.10.0',
        data: '04/12/2026',
        destaque: 'ODT em 2 Páginas, Revisão de Proficiências, Troca de Atributo por Arma & Alma de Mudança',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Exportação ODT Compacta em 2 Páginas (ODT | 2 Pág.)',
                detalhe: 'Nova opção no cabeçalho da Ficha que organiza a ficha em 2 páginas equilibradas (Equipamentos na Pág. 1; Habilidades em 2–3 colunas, Grimório em 2 colunas e Anotações na Pág. 2) sem marcações de cálculo.',
            },
            {
                tipo: 'novidade',
                titulo: 'Troca de Atributo de Ataque por Arma (Adaga, Acuidade, Arma Mágica, Armeiro/Balística)',
                detalhe: 'Seletor compacto FOR/DES/INT/SAB na coluna Teste de Ataques para trocar o atributo apenas daquela arma sem alterar Luta/Pontaria nas demais.',
            },
            {
                tipo: 'novidade',
                titulo: 'Painel Interativo em Alma de Mudança (Valkaria)',
                detalhe: 'Troque até Sabedoria poderes por aventura direto no card da habilidade, com modal filtrado por pré-requisitos/livros, Desfazer e Nova aventura.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Tooltips de Auditoria Completa em Atributos e Ataques + Ataques sem Rolagem',
                detalhe: 'Atributos agora usam PortalTooltip com todas as fontes (Base, Racial, Poderes, Itens), Ataques detalham Atributo/Nível/Treinamento/Melhorias e a tabela de Ataques não tem mais rolagem horizontal.',
            },
            {
                tipo: 'correcao',
                titulo: 'Revisão Completa de Proficiências (30 classes e 63 raças)',
                detalhe: 'Armas Simples e Armaduras Leves agora são proficientes por padrão (T20 JdA p.142/152), multiclasse não herda proficiências da classe secundária, Hobgoblin aplica +2 dano com marciais repetidas e o poder geral Proficiência aplica sua escolha.',
            },
            {
                tipo: 'correcao',
                titulo: 'PM de Aumento de Atributo (Arcanista), Botão Racial e ODT',
                detalhe: 'Aumento de Atributo de Arcanista agora entra nos PM máximos, botão Atributos Raciais oculta ao completar as escolhas e corrigido texto de Defesa/Limite de PM no ODT.',
            },
        ],
    },
    {
        versao: 'v2.9.0',
        data: '04/12/2026',
        destaque: 'Retrato do Personagem (com Zoom/Enquadramento), Anotações na Ficha & Redesign Dinâmico do ODT',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Retrato do Personagem com Zoom e Enquadramento',
                detalhe: 'Clique no retrato no cabeçalho da Ficha para fazer upload ou colar URL, arrastar a foto, ajustar zoom (1×–3×) e posição — exibido na Ficha, na Home e embutido no .odt.',
            },
            {
                tipo: 'novidade',
                titulo: 'Card de Anotações de Sessão na Aba Principal da Ficha',
                detalhe: 'Espaço expansível logo abaixo de Grimório/Equipamentos sincronizado com a aba Descrição, salvo automaticamente e exportado no ODT/PDF.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Ficha .odt Redesenhada e Dinâmica (Tema Tormenta20)',
                detalhe: 'Banner hero carmesim/dourado com retrato embutido, cards PV/PM/Defesa em destaque, Perícias em 2 colunas compactas, Encantos/Melhorias nos itens, Grimório só para conjuradores e quadro pautado de Anotações.',
            },
        ],
    },
    {
        versao: 'v2.8.1',
        data: '04/12/2026',
        destaque: 'Controle de Livros na Ficha, Filtro de Suplementos em Poderes/Magias & Correções do Wizard',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Controle de Livros Permitidos direto na Ficha (Livros X/5)',
                detalhe: 'Novo botão no cabeçalho da Ficha com atalhos rápidos Só JdA e Todos para restringir ou liberar suplementos a qualquer momento, além do Passo 1 do Wizard.',
            },
            {
                tipo: 'correcao',
                titulo: 'Filtro de Livros agora restringe Poderes e Magias (#25)',
                detalhe: 'Poderes gerais, poderes de classe, poderes concedidos e magias de livros desmarcados ficam ocultos em todos os seletores do Wizard e da Ficha.',
            },
            {
                tipo: 'correcao',
                titulo: 'Magias Bônus (ex.: Tatuagem Mística) fora da cota de classe (#23)',
                detalhe: 'Magias concedidas por raça/habilidades agora aparecem como +N bônus e não bloqueiam o aviso de novas magias ao subir de nível no LevelUpModal e no Wizard.',
            },
            {
                tipo: 'correcao',
                titulo: 'Tooltips flutuantes não ficam mais presos na tela (#28)',
                detalhe: 'Tooltips de equipamentos, chips e magias agora fecham automaticamente ao clicar, fechar modais, rolar a página, pressionar Esc ou trocar de janela.',
            },
            {
                tipo: 'correcao',
                titulo: 'Poderes de Classe no Wizard & Pacote Firefox pronto para Mozilla AMO',
                detalhe: 'Corrigida a listagem da categoria Classe no seletor Poder de Nível do Wizard e ajustado manifest.firefox.json com 0 erros e 0 alertas na validação da Mozilla.',
            },
        ],
    },
    {
        versao: 'v2.8.0',
        data: '03/12/2026',
        destaque: 'Roll20 Bridge v1.1.0: Botão Nativo, Instalador, Menu Único (T20-Menu) & Auto-Desconto de PM',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Integração Nativa do Roll20 Bridge + Instalador (Chrome / Edge / Firefox)',
                detalhe: 'Botão Roll20 direto na Ficha, no Bestiário e na Home com detecção automática do navegador e da extensão, suporte à produção e modal passo a passo com pacotes dedicados para Chrome/Edge e Mozilla Firefox.',
            },
            {
                tipo: 'novidade',
                titulo: 'Macro Único T20-Menu + Submenu de Perícias Treinadas',
                detalhe: 'Apenas 1 macro global (T20-Menu) e 1 Token Action por ficha, abrindo um Chat Menu sussurrado com Testes, Ataques, Magias, Especiais e submenu de Perícias, limpando macros antigos automaticamente.',
            },
            {
                tipo: 'novidade',
                titulo: 'Auto-Desconto de PM no Roll20 (com Desfazer)',
                detalhe: 'Cards com Custo em PM (Magias, habilidades e Ameaças) descontam automaticamente de PM temporários e depois PM normais — funciona com ou sem barra ligada no token, avisa se faltar PM e traz botão Desfazer por 8s.',
            },
            {
                tipo: 'correcao',
                titulo: 'Sintaxe de Crítico (cs>), Resistências e Delta de Ameaças no Roll20',
                detalhe: 'Corrigido 1d20cs> no acerto de PJs e Ameaças, sincronizados Iniciativa/Fort/Ref/Von/Percepção de Ameaças, ajustado bônus de ataque na ficha e blindada a extensão contra recarregamentos de aba.',
            },
        ],
    },
    {
        versao: 'v2.7.0',
        data: '03/12/2026',
        destaque: 'Encantos Mágicos (130), Sub-escolhas de Melhorias/Encantos, Tooltips & 19 Melhorias de Suplementos',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Sistema Completo de Encantos Mágicos (T20 JdA + Heróis de Arton)',
                detalhe: '130 encantos (51 Armas, 45 Armaduras/Escudos, 26 Esotéricos e 8 Acessórios) com limite oficial (3 pts, 4 com Obra-Prima), pré-requisitos, busca por livro, edição gratuita (loot) e cobrança da Tabela 8-7 na Forja da Loja.',
            },
            {
                tipo: 'novidade',
                titulo: 'Cálculo Automático na Ficha e nas Macros do Roll20',
                detalhe: 'Formidável/Magnífica/Energética, dados elementais sem multiplicar no crítico, Ameaçadora antes de Precisa/Mitral, Dilacerante (+10 crítico), Lancinante, Defesa, RD, Perícias, CD de Esotéricos e Compacto (1.383 testes).',
            },
            {
                tipo: 'novidade',
                titulo: 'Sub-escolhas Inline em 11 Melhorias e Encantos',
                detalhe: 'Configure direto no card: Injeção alquímica, Injetora, Harmonizada, Harmonizado (−1 PM automático), Anticriatura, Conjuradora, Ajudante (+2 perícia automático), Devotado, Inscrito, Canônico e Inquisidor.',
            },
            {
                tipo: 'melhoria',
                titulo: 'Tooltips ricos em todos os chips de Equipamento',
                detalhe: 'Passe o mouse em Material Especial, Melhorias e Encantos (na lista compacta e em Gerenciar Equipamento) para ver a descrição completa, fonte e escolha configurada.',
            },
            {
                tipo: 'correcao',
                titulo: '19 melhorias de suplementos destravadas na interface',
                detalhe: 'Normalizadas categorias e pré-requisitos de melhorias de Heróis, Deuses e Ameaças de Arton (Penetrante, Guarda +1 Def, Farpada, Pressurizada, Inscrito +1 res., Conduíte, Injetora, Potencializador e outras).',
            },
        ],
    },
    {
        versao: 'v2.6.1',
        data: '02/12/2026',
        destaque: 'Foco em Magia, Especialização em Magia & Força da Natureza na Ficha e no Roll20',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Seletor Inline e Roll20 para Foco em Magia (−1 PM cumulativo)',
                detalhe: 'Escolha a magia diretamente no card de Foco em Magia (com suporte a múltiplas instâncias independentes), com badge nos detalhes da magia e redução automática nas macros interativas do Roll20.',
            },
            {
                tipo: 'novidade',
                titulo: 'Especialização em Magia (+2 CD) e Força da Natureza (−2 PM)',
                detalhe: 'Seletor inline no card para Especialização em Magia (somando +2 na CD da ficha e do Roll20) e redução de −2 PM de Força da Natureza conectada às macros do Roll20 (1.377 testes).',
            },
        ],
    },
    {
        versao: 'v2.6.0',
        data: '02/12/2026',
        destaque: 'Roll20 Bridge Interativo, GIFs em Magias/Ataques, Habilidades Interativas & Layout 1760px',
        itens: [
            {
                tipo: 'novidade',
                titulo: 'Macros Interativas de Magia no Roll20 (Modo Combinável)',
                detalhe: 'As macros de magia agora perguntam cada aprimoramento na hora da conjuração (quantidade para escaláveis, Sim/Não para fixos e Truque), calculando automaticamente PM com reduções e escalando dados e bônus por dado.',
            },
            {
                tipo: 'novidade',
                titulo: 'GIFs em Magias e Ataques no Roll20 (Acima ou Abaixo)',
                detalhe: 'Configure URLs de GIF com prévia em magias e ataques, escolha exibir o GIF acima ou abaixo da rolagem da magia e veja Fontes e Aprimoramentos ativos organizados em lista no chat do Roll20.',
            },
            {
                tipo: 'novidade',
                titulo: 'Seletores Inline para Versiculário e Aspecto da Primavera',
                detalhe: 'Escolha as magias preparadas do dia direto no card da habilidade com contador X/Y, badge discreto nos detalhes da magia e redução de PM sincronizada no backend, frontend e Roll20.',
            },
            {
                tipo: 'novidade',
                titulo: 'Mecânicas Conectadas (Líder Enérgico, Ostentação, Abençoar Arma, Invenção Potente e Educação Privilegiada)',
                detalhe: 'Carisma somado em Iniciativa, 5º item vestido, proficiência na arma da divindade, +2 CD de engenhocas/itens e escolha de 2 perícias de Nobre integrados ao motor (1.376 testes).',
            },
            {
                tipo: 'melhoria',
                titulo: 'Layout da Ficha em 1760px, Equipamento 50/50 e Ataques sem scroll',
                detalhe: 'Equipamento alinhado lado a lado com o Grimório, modal Gerenciar Equipamento com botão rápido Equipar/Guardar e tabela de Ataques compactada para eliminar barra de rolagem horizontal.',
            },
            {
                tipo: 'correcao',
                titulo: 'Limpeza de chips técnicos no AbilityCard e suporte a itens de 0,5 espaço',
                detalhe: 'Removido o vazamento de chaves internas de efeitos nos cards de habilidade (mantendo o badge Nv X) e corrigido Item.espaco para aceitar valores decimais sem erro 422.',
            },
        ],
    },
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
