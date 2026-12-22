export type TamanhoEnum = "Minúsculo" | "Pequeno" | "Médio" | "Grande" | "Enorme" | "Colossal";

export interface XP {
    atual: number;
    proximo_nivel: number;
}

export interface Cabecalho {
    nome: string;
    jogador: string;
    raca: string;
    origem: string;
    deus: string;
    divindade?: string;
    fundamentalista?: boolean;
    nivel_total: number;
    xp: XP;
    imagem_url?: string;
}

export interface ClasseInfo {
    nome: string;
    nivel: number;
    subclasse?: string;
    primaria: boolean;
}

export interface Descricao {
    idade?: number | string | null;
    faixa_etaria?: string;
    alinhamento?: string;
    altura?: string;
    tamanho: TamanhoEnum;
    genero?: string;
    idiomas: string[];
    aparencia?: string;
    personalidade?: string;
    historia?: string;
    anotacoes?: string;
}

export interface Atributos {
    [key: string]: number;
    forca: number;
    destreza: number;
    constituicao: number;
    inteligencia: number;
    sabedoria: number;
    carisma: number;
}

// --- INTERFACES DE DETALHES ---
export interface DetalhesCalculo {
    inicial: number;
    nivel: number;
    outros: number;
    con?: number;
    atributo?: number;
    habilidades?: number;
}

export interface DetalhesPV {
    inicial: number;
    nivel: number;
    con: number;
    outros: number;
    habilidades?: number;
}

export interface DetalhesPM {
    inicial: number;
    nivel: number;
    atributo: number;
    outros: number;
    habilidades?: number;
}

export interface DetalhesDeslocamento {
    base: number;
    armadura: number;
    outros: number;
}

export interface StatusBarra {
    atual: number;
    maximo: number;
    temporario: number;
    calculo?: DetalhesCalculo;
    detalhes_pv?: DetalhesPV;
    detalhes_pm?: DetalhesPM;
}

export interface ModificadorDetalhes {
    base: number;
    des_mod: number;
    armadura: number;
    escudo: number;
    outros: number;
}

export interface Defesa {
    total: number;
    detalhes: ModificadorDetalhes;
}

// --- 1. NOVA INTERFACE BUFF ---
export interface Buff {
    origem: string;
    atributo: string;
    valor: number;
    duracao?: string;
}

export interface SituacionalItem {
    id: string;
    habilidade: string;
    rotulo: string;
    mods: Record<string, any>;
    custo_pm: number;
    automatico: boolean;
    rolagem?: string | null;
    requer?: string | null;
    requisito_ok: boolean;
    ativo: boolean;
}

export interface Status {
    pv: StatusBarra;
    pm: StatusBarra;
    defesa: Defesa;
    rd: string[]; // Lista de strings ("Fogo 10")
    deslocamento: number;
    detalhes_deslocamento?: DetalhesDeslocamento;
    efeitos_ativos?: string[];
    situacionais?: SituacionalItem[];
    buffs?: Buff[];
    proficiencias: string[];
    imunidades: string[];
    sentidos: string[];
    vulnerabilidades: string[];
    descanso_calc?: {
        ruim: number;
        normal: number;
        confortavel: number;
        luxuosa: number;
        bonus_categoria: number;
        minimo_nivel: boolean;
    };
}

export interface PericiaInfo {
    treino: number;
    bonus_nivel: number;
    atributo_valor: number;
    outros: number;
    total: number;
    bonus_automatico?: number;
    atributo_selecionado?: string;
    atributos_possiveis?: string[];
    fontes_atributos?: Record<string, string[]>;
    atributo_override?: string;
    fontes_bonus?: string[];
}

export interface Ataque {
    nome: string;
    bonus_ataque: number;
    dano: string;
    critico: string;
    tipo: string;
    alcance: string;
    cd_fontes?: string[];
    dano_fontes?: string[];
    cura_bonus_fixo?: number;
    cura_bonus_por_dado?: number;
    critico_fontes?: string[];
}

export interface Aprimoramento {
    custo: string;
    descricao: string;
}

export interface Magia {
    nome: string;
    circulo: number;
    escola: string;
    execucao: string;
    tipo?: string;
    alcance: string;
    alvo?: string;
    alvo_area?: string;
    duracao: string;
    resistencia: string;
    custo_pm: number;
    descricao: string;
    fonte?: string; // Adicionado para compatibilidade
    fonte_origem?: string;
  isento_armadura?: boolean;
  aprimoramentos?: Aprimoramento[];
  rolagem?: { formula: string; tipo: 'dano' | 'cura' | 'pv_temp' | string; tipo_dano?: string };
}

export interface Combate {
    ataques: Ataque[];
    magias: Magia[];
    cd_magias: number;
    cd_magias_calc?: {
        base: number;
        total: number;
        fontes: { fonte: string; categoria?: string; valor: number; descricao?: string }[];
    };
    bba: number;
    iniciativa: number;
                    bonus_dano_dado_tipo?: Record<string, number>;
reducao_pm_tipo?: Record<string, number>;
custo_arcano_metade?: boolean;
magias_calc?: any;
circulo_maximo: number;
    circulo_maximo_por_tipo?: Record<string, number>;
    limite_magias: number;
    limite_magias_por_circulo?: Record<string, number>;
    fluxo_de_mana?: number;
    foco_vital?: number;
    bonus_ataque_arma?: Record<string, number>;
    spell_configs?: Record<string, any>;
    attack_gifs?: Record<string, string>;
    bonus_dano_arma?: Record<string, number>;
    passo_dano_arremesso?: number;
}

export interface Item {
    nome: string;
    qtd: number;
    espaco: number;
    equipado: boolean;
    local?: string;
    descricao?: string;
    tipo?: string;
    melhorias?: string[];
    material_especial?: string | null;
    encantos?: string[];
    opcoes_melhorias?: Record<string, string>;
}

export interface Dinheiro {
    tl: number;
    tp: number;
    to: number;
}

export interface Inventario {
    dinheiro: Dinheiro;
    equipamentos: Item[];
    carga_total: number;
    carga_maxima: number;
}

export interface HabilidadeAtivavel {
    custo: number;
    acao?: string;
    alcance?: string;
    duracao?: string;
    resistencia?: string;
    efeito?: string;
    gatilho?: string;
    restricao?: string;
    nome_acumulo?: string;
    reducao_se_acumular?: number;
    // Tipagem para os modificadores matemáticos no JSON
    modificadores?: { atributo: string; valor: number; }[];
}

export interface Habilidade {
    nome: string;
    tipo: string;
    descricao: string;
    fonte?: string;
    nivel?: number;
    nivel_obtido?: number | null;
    requisitos?: string[];
    escolhas_aplicadas?: Record<string, any>;
    precisaEscolha?: boolean;

    // Campos de efeitos
    efeitos?: {
        habilidade_ativavel?: HabilidadeAtivavel;
        [key: string]: any;
    };

    // --- 3. Atalho para modificadores (opcional, mas ajuda o TS) ---
    modificadores?: { atributo: string; valor: number; }[];
}

export interface DistincaoPersonagem {
    nome: string;
    admitido: boolean;
    marca?: string;
    poderes: string[];
    fonte?: string;
}

export interface ComplicacaoPersonagem {
    nome: string;
    descricao?: string;
    poder_bonus?: string;
    fonte?: string;
}

export interface GolemConfig {
    chassi: string;
    fonte_energia: string;
    elemento?: string | null;
    tamanho: string;
}

export interface SuraggelConfig {
    heranca: string; // 'classica' | id de uma das 22 Heranças Planares
    escolhas: {
        atributo?: string;
        forma_selvagem?: string;
        pericias?: string[];
        magia?: string;
        atributo_chave?: 'Int' | 'Car';
        habilidade_elfica?: string;
        proficiencia_tipo?: 'marciais' | 'exoticas';
        armas_exoticas?: string[];
    };
}

export interface Personagem {
    _id?: string;
    usuario_id: string;

    cabecalho: Cabecalho;
    classes: ClasseInfo[];
    descricao: Descricao;

    suplementos_ativos?: string[];
    regras_opcionais_ativas?: string[];
    metodo_atributos?: string;
    lesoes_atuais?: number;
    custo_de_vida_nivel?: 'pobre' | 'medio' | 'rico' | 'luxuoso' | null;
    distincoes?: DistincaoPersonagem[];
    complicacoes?: ComplicacaoPersonagem[];
    papel_grupo?: string | null;
    objetivo_heroico?: Record<string, any> | null;
    melhores_amigos?: Record<string, any>[];

    atributos_base: Atributos;
    atributos: Atributos;

    modificadores_raciais: Record<string, number>;
    modificadores_envelhecimento: Record<string, number>;
    modificadores_outros: Record<string, number>;

    escolhas_atributos_raciais: string[];
    atributos_raciais_abertos?: Record<string, number>;
    escolhas_origem: string[];
    condicoes_ativas?: string[];
    engenhosidade_pericia?: string | null;
    golem_config?: GolemConfig | null;
    suraggel_config?: SuraggelConfig | null;

    status: Status;
    pericias: Record<string, PericiaInfo>;
    proficiencias: string[];
    combate: Combate;

    habilidades: Habilidade[];
    inventario: Inventario;
}

// --- TIPOS DE DADOS ESTÁTICOS ---
export interface DadosRaca {
    attrs: Record<string, number>;
    escolhas: number;
    tamanho: string;
    habilidades: string[];
    fonte?: string;
}

export interface DadosClasse {
    pv_ini: number;
    pv_niv: number;
    pm_ini: number;
    pm_niv: number;
    pericias_fixas: string[];
    pericias_lista: string[];
    qtd_escolhas: number;
    proficiencias: string[];
    habilidades: string[];
    fonte?: string;
}

export interface DadosOrigem {
    descricao: string;
    itens: string;
    qtd_escolhas: number;
    pericias_fixas: string[];
    beneficios_lista: string[];
    fonte?: string;
}

export interface DadosHabilidade {
    nome: string;
    tipo: string;
    classe?: string;
    nivel?: number;
    descricao: string;
    requisitos?: string[];
    efeitos?: any;
}
// --- TIPOS DE AMEAÇA (BESTIÁRIO) ---

export interface AtaqueAmeaca {
    nome: string;
    modalidade: "corpo a corpo" | "à distância";
    bonus_ataque: number;
    dano: string;
    tipo_dano: string;
    margem_critico: number;
    multiplicador_critico: number;
    pericia: string;
    descricao?: string | null;
}

export interface HabilidadeAmeaca {
    nome: string;
    tipo_acao: string;
    descricao: string;
    rolls?: string[];
    custo_pm?: number | null;
}

export interface Ameaca {
    _id?: string;
    nome: string;
    nd: string;
    tipo: string;
    subtipo?: string | null;
    tamanho: TamanhoEnum;
    papel: "solo" | "lacaio" | "especial";
    iniciativa: number;
    percepcao: number;
    sentidos: string[];
    defesa: number;
    fortitude: number;
    reflexos: number;
    vontade: number;
    pontos_de_vida: number;
    pontos_de_mana?: number | null;
    deslocamento: string;
    atributos: {
        forca: number | null;
        destreza: number | null;
        constituicao: number | null;
        inteligencia: number | null;
        sabedoria: number | null;
        carisma: number | null;
    };
    ataques: AtaqueAmeaca[];
    habilidades: HabilidadeAmeaca[];
    magias: Magia[];
    pericias: { nome: string; bonus: number; observacao?: string }[];
    tesouro?: string | null;
    fonte?: { livro: string; pagina: number };
}
