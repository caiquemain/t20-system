import logging
from .utils import calcular_nivel_personagem
from .atributos import aplicar_bonus_atributos_raciais, calcular_atributos_finais, aplicar_escolhas_atributos_raciais
from .habilidades import (
    limpar_habilidades_fixas,
    garantir_habilidades_iniciais,
    sincronizar_poderes_habilidades,
    sincronizar_escolhas_de_caminho,
    processar_acumulo_habilidades,
    atualizar_efeitos_ativos
)
from .magias import sincronizar_magias_habilidades, validar_circulos_magias, validar_magias_conhecidas, sincronizar_magias_raciais
from .custo_magia import (
    calcular_custo_magia,
    calcular_cd_magia,
    calcular_cd_magias_ficha,
    calcular_limite_pm_magia,
    calcular_cd_concentracao,
    verificar_armadura_magia_arcana,
    pode_usar_aprimoramento,
    pode_anular_magia,
)
from .poderes_arcanista import aplicar_poderes_arcanista, sincronizar_ataques_magicos
from .recompensas import (
    calcular_xp_desafio,
    calcular_fabricacao_consumivel,
    calcular_fabricacao_item_permanente,
    calcular_estatisticas_item_magico,
)
from .jogando import (
    avaliar_teste,
    calcular_bonus_ajuda,
    pode_escolher_zero,
    calcular_cd_habilidade,
    combinar_multiplicadores,
    limitar_chance_falha,
    calcular_dano_recebido,
    calcular_limiar_morte,
    calcular_pv_objeto,
)
from .condicoes import (
    expandir_condicoes,
    aplicar_condicao_com_escalonamento,
    calcular_deslocamento_lento,
    calcular_efeitos_condicoes,
)
from .pericias import inicializar_pericias

# 1. ATUALIZADO: Importamos a nova função 'calcular_proficiencias_e_extras' daqui
from .status import (
    calcular_pv_pm,
    calcular_defesa_e_deslocamento,
    calcular_reducoes_dano,
    calcular_proficiencias_e_extras,
    calcular_furia,
    calcular_inspiracao,
    calcular_marca_presa,
    calcular_cavaleiro,
    calcular_clerigo,
    calcular_ataque_especial,
    calcular_inventor,
    calcular_ataque_furtivo,
    calcular_briga,
    calcular_nobre,
    calcular_paladino,
    calcular_descanso,
)

# 2. ATUALIZADO: Removemos 'calcular_proficiencias_e_sentidos' daqui (pois movida para status)
from .inventario import sincronizar_carga, sincronizar_ataques_equipamento, calcular_penalidade_armadura
from .combate import sincronizar_ataques

from ..models import Personagem

logger = logging.getLogger("RegrasT20")


def atualizar_ficha(ficha: Personagem) -> Personagem:
    logger.info(f"🔄 INICIANDO ATUALIZAÇÃO: {ficha.cabecalho.nome}")

    # 1. Limpeza Inteligente:
    memoria_escolhas = limpar_habilidades_fixas(ficha)
    ficha.status.proficiencias = []
    ficha.status.imunidades = []
    ficha.status.sentidos = []

    # 2. Cálculos Básicos
    ficha.cabecalho.nivel_total = calcular_nivel_personagem(ficha)
    ficha = aplicar_bonus_atributos_raciais(ficha)

    # 3. Reconstrução de Habilidades:
    garantir_habilidades_iniciais(ficha, memoria_escolhas)
    sincronizar_poderes_habilidades(ficha, memoria_escolhas)
    sincronizar_escolhas_de_caminho(ficha)

    # 3.5 Regras Opcionais (Heróis de Arton — estritamente opt-in)
    from .regras_opcionais_herois import (
        sincronizar_complicacoes,
        sincronizar_papel_grupo,
        sincronizar_idades_variadas,
    )
    sincronizar_complicacoes(ficha, memoria_escolhas)
    sincronizar_papel_grupo(ficha)
    sincronizar_idades_variadas(ficha)

    # 3.6 Distinções (Heróis de Arton, Cap. 2)
    from .distincoes import sincronizar_distincoes
    sincronizar_distincoes(ficha, memoria_escolhas)

    # 4. Processamentos Adicionais de Habilidades
    sincronizar_magias_habilidades(ficha)
    sincronizar_magias_raciais(ficha)
    validar_circulos_magias(ficha)
    validar_magias_conhecidas(ficha)
    processar_acumulo_habilidades(ficha)

    # 5. Atributos Finais
    calcular_atributos_finais(ficha)
    aplicar_escolhas_atributos_raciais(ficha)  # escolhas variáveis pós-rebuild

    # 6. Estatísticas Derivadas
    # Penalidade de armadura calculada ANTES de perícias (elas a consomem)
    ficha.status.penalidade_armadura = calcular_penalidade_armadura(ficha)
    calcular_pv_pm(ficha)
    calcular_defesa_e_deslocamento(ficha)
    # [LOTE 1] Poderes de Arcanista injetam efeitos de Familiar (bonus_pericia,
    # pericia_atributo_opcao) que precisam ser lidos por inicializar_pericias.
    aplicar_poderes_arcanista(ficha)
    # CD de magias (T20 JdA p.172) para todas as classes conjuradoras
    calcular_cd_magias_ficha(ficha)
    # Proficiências calculadas ANTES de perícias para checagem de armadura/escudo
    calcular_proficiencias_e_extras(ficha)
    inicializar_pericias(ficha)

    calcular_reducoes_dano(ficha)
    ficha.status.descanso_calc = calcular_descanso(ficha)
    ficha.combate.furia_calc = calcular_furia(ficha)
    ficha.combate.inspiracao_calc = calcular_inspiracao(ficha)
    ficha.combate.marca_presa_calc = calcular_marca_presa(ficha)
    ficha.combate.cavaleiro_calc = calcular_cavaleiro(ficha)
    ficha.combate.clerigo_calc = calcular_clerigo(ficha)
    ficha.combate.ataque_especial_calc = calcular_ataque_especial(ficha)
    ficha.combate.inventor_calc = calcular_inventor(ficha)
    ficha.combate.ataque_furtivo_calc = calcular_ataque_furtivo(ficha)
    ficha.combate.briga_calc = calcular_briga(ficha)
    ficha.combate.nobre_calc = calcular_nobre(ficha)
    ficha.combate.paladino_calc = calcular_paladino(ficha)
    from .treinador import calcular_treinador
    ficha.combate.treinador_calc = calcular_treinador(ficha)
    sincronizar_ataques(ficha)
    sincronizar_ataques_equipamento(ficha)
    from .situacionais import aplicar_situacionais_ataques, sincronizar_situacionais
    aplicar_situacionais_ataques(ficha)
    sincronizar_carga(ficha)
    sincronizar_ataques_magicos(ficha)
    atualizar_efeitos_ativos(ficha)
    sincronizar_situacionais(ficha)

    logger.info("✅ Ficha atualizada com sucesso.")
    return ficha
