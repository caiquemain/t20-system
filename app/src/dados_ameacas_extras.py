# -*- coding: utf-8 -*-
"""Conteúdo adicional de Ameaças de Arton v1.0 para jogadores:
- 4 Novos Poderes de Montarias (p. 223)
- 9 Parceiros / Mascotes & Dragão Jovem Montaria (pp. 66, 190–196)
- Regra de Treinando Montarias Selvagens (p. 223)
"""

FONTE_AMEACAS = "Ameaças de Arton"

DADOS_PODERES_MONTARIA_AMEACAS = {
    "Adestrar_Montaria": {
        "nome": "Adestrar Montaria",
        "tipo": "Poder Geral (Destino)",
        "fonte": FONTE_AMEACAS,
        "requisitos": ["Treinado em Adestramento", "7º nível de personagem"],
        "descricao": (
            "Você recebe +2 em Adestramento. Além disso, escolha um dos efeitos a seguir: "
            "sua montaria se torna veterana ou recebe a habilidade de um outro tipo de parceiro "
            "iniciante, entre ajudante, assassino, besta de carga, combatente, fortão, guardião "
            "ou vigilante (no caso do ajudante, o mestre deve aprovar as perícias escolhidas). "
            "Você só pode ter uma montaria treinada desta forma por vez e, se perdê-la, pode "
            "aplicar um treinamento a outra com uma semana de trabalho."
        ),
        "efeitos": {
            "bonus_pericia": {"Adestramento": 2},
            "nota": (
                "Sua montaria se torna veterana ou recebe habilidade de parceiro iniciante "
                "(ajudante, assassino, besta de carga, combatente, fortão, guardião ou vigilante)."
            ),
        },
    },
    "Combate_Montado": {
        "nome": "Combate Montado",
        "tipo": "Poder Geral (Combate)",
        "fonte": FONTE_AMEACAS,
        "requisitos": ["Ginete"],
        "descricao": (
            "Enquanto estiver montado, você recebe +2 em testes de ataque e rolagens de dano com armas."
        ),
        "efeitos": {
            "situacional": [
                {
                    "id": "montado",
                    "rotulo": "Montado (+2 em ataque e dano com armas)",
                    "mods": {"ataque": 2, "dano": 2},
                }
            ]
        },
    },
    "Dois_Como_Um": {
        "nome": "Dois Como Um",
        "tipo": "Poder Geral (Destino)",
        "fonte": FONTE_AMEACAS,
        "requisitos": ["Ginete"],
        "descricao": (
            "Quando faz um teste de Atletismo, Cavalgar, Iniciativa, Luta, Percepção, Pontaria "
            "ou Reflexos enquanto montado, você pode gastar 2 PM para rolar dois dados e usar "
            "o melhor resultado."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Livre",
                "alcance": "Pessoal",
                "descricao": (
                    "Enquanto montado, role 2d20 e use o melhor em Atletismo, Cavalgar, "
                    "Iniciativa, Luta, Percepção, Pontaria ou Reflexos."
                ),
            }
        },
    },
    "Resistencia_Montada": {
        "nome": "Resistência Montada",
        "tipo": "Poder Geral (Combate)",
        "fonte": FONTE_AMEACAS,
        "requisitos": ["Combate Montado"],
        "descricao": (
            "Enquanto estiver montado, sempre que precisar fazer um teste de resistência, "
            "você pode gastar 2 PM para usar Cavalgar no lugar da perícia exigida. Se o teste "
            "for contra um efeito que permite um teste para reduzir o dano à metade, você não "
            "sofre dano algum se passar. Você ainda sofre dano normal se falhar no teste."
        ),
        "efeitos": {
            "habilidade_ativavel": {
                "custo": 2,
                "acao": "Reação",
                "alcance": "Pessoal",
                "descricao": (
                    "Enquanto montado, usa Cavalgar no teste de resistência; se passar contra "
                    "efeito de metade do dano, não sofre dano."
                ),
            }
        },
    },
}

DADOS_PARCEIROS_AMEACAS = [
    {
        "nome": "Dragão Jovem",
        "categoria": "Montaria",
        "tipo": "Montaria (Grande)",
        "pagina": 66,
        "fonte": FONTE_AMEACAS,
        "iniciante": (
            "Seu deslocamento muda para 12m (normal e de voo) e, uma vez por rodada, "
            "você pode gastar 1 PM para causar 2d6 pontos de dano da energia do dragão "
            "em uma criatura em alcance médio."
        ),
        "veterano": (
            "Você recebe também uma ação de movimento extra por turno (apenas para se deslocar) "
            "e pode gastar 2 PM para causar 4d6 pontos de dano."
        ),
        "mestre": (
            "Seu deslocamento muda para 18m e você pode gastar 5 PM e uma ação de movimento "
            "para usar a habilidade Sopro (de acordo com o dragão jovem)."
        ),
        "familiar": None,
        "restricoes": (
            "Exige conquistar a amizade e o respeito do dragão em história; não pode ser "
            "escolhido apenas por uma habilidade (como o poder Parceiro)."
        ),
    },
    {
        "nome": "Bogum",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Companheiro Animal)",
        "pagina": 190,
        "fonte": FONTE_AMEACAS,
        "iniciante": (
            "Você forma um elo mental com o bogum (semelhante ao de um arcanista com seu familiar) "
            "e recebe +2 em Percepção e Sobrevivência."
        ),
        "veterano": "Uma vez por rodada, você recebe +1d6 de ácido em uma rolagem de dano.",
        "mestre": "O bogum fornece também o benefício de um dedo de ente (T20, p. 160).",
        "familiar": None,
        "restricoes": "Exclusivo de druidas.",
    },
    {
        "nome": "Escudeiro",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Fortão)",
        "pagina": 191,
        "fonte": FONTE_AMEACAS,
        "iniciante": (
            "Você pode empunhar o escudeiro como uma lança e um escudo pesado na mesma mão; "
            "pode atacar com a lança sem perder o bônus na Defesa com o escudo, mas não pode "
            "atacar com ela e o escudo na mesma rodada."
        ),
        "veterano": "O escudeiro recebe uma melhoria de arma ou de escudo (exceto material especial).",
        "mestre": (
            "O escudeiro recebe uma segunda melhoria de arma ou de escudo (exceto material especial); "
            "a critério do mestre, pode receber o benefício de um encanto mágico."
        ),
        "familiar": None,
        "restricoes": "Afastado da água por muitos dias, entra em hibernação até mergulhar.",
    },
    {
        "nome": "Fofo",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Guardião)",
        "pagina": 192,
        "fonte": FONTE_AMEACAS,
        "iniciante": "Você recebe redução de dano 1.",
        "veterano": (
            "A RD aumenta para 2 e você pode vestir um item que ocupe 1 espaço ou menos "
            "sem contar em seu limite de itens vestidos."
        ),
        "mestre": "A RD aumenta para 3.",
        "familiar": None,
        "restricoes": None,
    },
    {
        "nome": "Gambá",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Vigilante)",
        "pagina": 192,
        "fonte": FONTE_AMEACAS,
        "iniciante": "Você recebe +2 em Iniciativa e Percepção.",
        "veterano": (
            "Você pode gastar uma ação de movimento e 1 PM para deixar uma criatura em "
            "alcance curto enjoada por 1d4 rodadas (Fort CD Sab evita)."
        ),
        "mestre": "Os bônus em perícias aumentam para +5.",
        "familiar": None,
        "restricoes": None,
    },
    {
        "nome": "Homúnculo",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Ajudante)",
        "pagina": 193,
        "fonte": FONTE_AMEACAS,
        "iniciante": "Seus venenos causam a perda de +1 PV por dado.",
        "veterano": (
            "Uma vez por rodada, quando faz um ataque, você pode gastar 1 PM. "
            "Se acertar o ataque, causa a perda de 1d12 PV por veneno."
        ),
        "mestre": "A perda de PV aumenta para +2 por dado.",
        "familiar": (
            "Fornece +1 PM para gastar em aprimoramentos sempre que você lança uma magia "
            "de transmutação ou veneno."
        ),
        "restricoes": None,
    },
    {
        "nome": "Kill'bone",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Perseguidor)",
        "pagina": 194,
        "fonte": FONTE_AMEACAS,
        "iniciante": (
            "Você recebe faro e, uma vez por rodada, +1d6 em uma rolagem de dano corpo a corpo "
            "(o dano extra é dobrado contra finntroll e trolls)."
        ),
        "veterano": (
            "O bônus em rolagens de dano muda para +1d8 e você recebe +2 em testes de perícia "
            "contra finntroll e trolls."
        ),
        "mestre": "O bônus em rolagens de dano muda para +1d10 e você não pode ser flanqueado.",
        "familiar": None,
        "restricoes": None,
    },
    {
        "nome": "Tentacute",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Vigilante)",
        "pagina": 195,
        "fonte": FONTE_AMEACAS,
        "iniciante": (
            "Você recebe +2 em Percepção e, quando faz um teste de Ladinagem para punga, "
            "pode rolar dois dados e usar o melhor resultado."
        ),
        "veterano": (
            "Uma vez por rodada, você pode gastar uma ação de movimento e 1 PM para fazer "
            "um teste de Ladinagem para punga contra um alvo em alcance curto que possa "
            "ser alcançado pelo tentacute."
        ),
        "mestre": "O bônus em Percepção se torna +4 e o alcance da punga muda para médio.",
        "familiar": (
            "Uma vez por rodada, pode ser usado para sacar ou guardar um item, ou para pegar "
            "um item solto Pequeno ou menor (1 espaço ou menos) em alcance curto que consiga alcançar."
        ),
        "restricoes": None,
    },
    {
        "nome": "Asa-Assassina",
        "categoria": "Parceiro Especial",
        "tipo": "Parceiro Especial (Assassino)",
        "pagina": 196,
        "fonte": FONTE_AMEACAS,
        "iniciante": "Uma vez por rodada, quando causa dano com um ataque, você pode deixar a vítima sangrando.",
        "veterano": "A perda de PV pelo sangramento aumenta para 1d8.",
        "mestre": "A perda de PV pelo sangramento aumenta para 2d8.",
        "familiar": (
            "Permite que você gaste 1 PM quando causa dano de corte ou perfuração a uma "
            "criatura para deixá-la sangrando."
        ),
        "restricoes": None,
    },
]

REGRA_TREINANDO_MONTARIAS_SELVAGENS = {
    "titulo": "Treinando Montarias Selvagens",
    "fonte": FONTE_AMEACAS,
    "pagina": 223,
    "domar": (
        "Capture a criatura (armadilha, magia etc.) ou derrote-a em combate e faça um teste "
        "de Adestramento (CD 15 + ND da criatura). Se falhar, ela é selvagem demais para ser treinada."
    ),
    "treinamento": (
        "Teste estendido de Adestramento (CD 15 + ND da criatura), exigindo 3 + ND sucessos antes "
        "de 3 falhas (1 teste por dia; +1 cumulativo por sucesso consecutivo). Sucesso transforma a "
        "criatura em parceiro montaria iniciante; falha exige recomeçar."
    ),
    "penalidade": (
        "Durante o treinamento, sofre –2 em testes de perícia e sua recuperação de PM por descanso "
        "diminui em um nível."
    ),
}
