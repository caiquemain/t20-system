"""Testes abrangentes e randomizados de proficiências de todas as classes, raças, armas e armaduras.

Valida o fluxo REAL via `atualizar_ficha` (sem injetar proficiências manualmente),
cobrindo todas as 30 classes (T20 JdA + Deuses + Heróis de Arton), as 63 raças,
multiclasse (T20 JdA p.32), armas (p.142), armaduras/escudos (p.152) e poder geral Proficiência.
"""
import random
from src.models import Personagem, Cabecalho, ClasseInfo, Habilidade, Item
from src.dados_classes import DADOS_CLASSES
from src.dados_racas import DADOS_RACAS
from src.dados_equipamentos import DADOS_ARMAS, DADOS_ARMADURAS
from src.regras import atualizar_ficha


def _armas_por_categoria(cat: str):
    return [
        nome for nome, info in DADOS_ARMAS.items()
        if info.get("categoria") == cat and not info.get("municao") and not info.get("marcial_duas_maos")
    ]


def _ficha_real(classe: str, raca: str = "Humano", nivel: int = 1, classes_extra=None, habilidades=None, itens=None):
    classes = [ClasseInfo(nome=classe, nivel=nivel, primaria=True)]
    for ce in (classes_extra or []):
        classes.append(ClasseInfo(nome=ce, nivel=1, primaria=False))
    f = Personagem(
        cabecalho=Cabecalho(nome="Teste", raca=raca, nivel_total=sum(c.nivel for c in classes)),
        classes=classes,
        habilidades=list(habilidades or []),
    )
    for it in (itens or []):
        f.inventario.equipamentos.append(it)
    return atualizar_ficha(f)


def test_todas_classes_sem_duplicatas_e_armas_simples_sempre_proficientes():
    """T20 JdA p.142: TODAS as 30 classes são proficientes em qualquer Arma Simples (sem -5)."""
    rng = random.Random(2026)
    armas_simples = _armas_por_categoria("Simples")
    assert len(armas_simples) >= 15

    for classe_nome in DADOS_CLASSES.keys():
        arma = rng.choice(armas_simples)
        f = _ficha_real(classe_nome, raca="Humano", itens=[Item(nome=arma, tipo="Arma", equipado=True)])
        atq = [a for a in f.combate.ataques if a.fonte == "Equipamento" and a.nome == arma]
        assert atq, f"{classe_nome} sem ataque gerado para {arma}"
        assert "-5 ataque (não proficiente)" not in (atq[0].especial or ""), (
            f"{classe_nome} tomou -5 com arma simples {arma}: {atq[0].especial}"
        )
        # Sem duplicatas case-insensitive em proficiências
        lows = [p.lower() for p in f.status.proficiencias]
        assert len(lows) == len(set(lows)), f"Duplicatas em {classe_nome}: {f.status.proficiencias}"


def test_todas_classes_armaduras_leves_sempre_proficientes():
    """T20 JdA p.152: TODAS as 30 classes são proficientes em Armaduras Leves (Luta/Reflexos intactas)."""
    rng = random.Random(2027)
    leves_com_pen = [
        nome for nome, info in DADOS_ARMADURAS.items()
        if info.get("tipo_armadura") == "Leve" and abs(info.get("penalidade_armadura", 0)) > 0
    ]
    assert leves_com_pen

    for classe_nome in DADOS_CLASSES.keys():
        armadura = rng.choice(leves_com_pen)
        f = _ficha_real(classe_nome, raca="Humano", itens=[Item(nome=armadura, tipo="Armadura", equipado=True)])
        pen = abs(DADOS_ARMADURAS[armadura]["penalidade_armadura"])
        # Furtividade sofre penalidade normal de agilidade; Luta/Reflexos NÃO sofrem por não-proficiência
        assert f.status.penalidade_armadura >= pen
        fontes_luta = [x.categoria for x in f.pericias["Luta"].calculo.fontes]
        assert "Penalidade" not in fontes_luta, (
            f"{classe_nome} tratado como não proficiente em armadura leve {armadura}: {f.pericias['Luta'].calculo.fontes}"
        )


def test_combinacoes_aleatorias_classes_racas_e_armas():
    """Testa 40 combinações aleatórias de (raça neutra, classe, arma marcial/fogo/exótica, armadura pesada)."""
    rng = random.Random(4242)
    racas_com_prof = {"Anão", "Kliren", "Sereia/Tritão", "Elfo-do-Mar", "Hobgoblin"}
    racas_neutras = [r for r in DADOS_RACAS.keys() if r not in racas_com_prof]
    armas_marciais = _armas_por_categoria("Marcial")
    armas_fogo = _armas_por_categoria("Fogo")
    armas_exoticas = _armas_por_categoria("Exótica")
    pesadas = [
        nome for nome, info in DADOS_ARMADURAS.items()
        if info.get("tipo_armadura") == "Pesada" and abs(info.get("penalidade_armadura", 0)) > 0
    ]
    classes_lista = list(DADOS_CLASSES.keys())

    for _ in range(40):
        classe = rng.choice(classes_lista)
        raca = rng.choice(racas_neutras)
        arma_m = rng.choice(armas_marciais)
        arma_f = rng.choice(armas_fogo)
        arma_e = rng.choice(armas_exoticas)
        armadura_p = rng.choice(pesadas)

        f = _ficha_real(
            classe,
            raca=raca,
            itens=[
                Item(nome=arma_m, tipo="Arma", equipado=True),
                Item(nome=arma_f, tipo="Arma", equipado=True),
                Item(nome=arma_e, tipo="Arma", equipado=True),
                Item(nome=armadura_p, tipo="Armadura", equipado=True),
            ],
        )
        profs_classe = [p.lower() for p in DADOS_CLASSES[classe].get("proficiencias", [])]
        tem_marcial = any("marcia" in p for p in profs_classe)
        tem_pesada = any("pesada" in p for p in profs_classe)

        atq_m = [a for a in f.combate.ataques if a.fonte == "Equipamento" and a.nome == arma_m][0]
        atq_f = [a for a in f.combate.ataques if a.fonte == "Equipamento" and a.nome == arma_f][0]
        atq_e = [a for a in f.combate.ataques if a.fonte == "Equipamento" and a.nome == arma_e][0]

        if tem_marcial:
            assert "-5 ataque (não proficiente)" not in (atq_m.especial or ""), f"{raca} {classe} + {arma_m}"
        else:
            assert "-5 ataque (não proficiente)" in (atq_m.especial or ""), f"{raca} {classe} + {arma_m}"

        # Nenhuma classe base/variante começa com Armas de Fogo ou Exóticas
        assert "-5 ataque (não proficiente)" in (atq_f.especial or ""), f"{raca} {classe} + {arma_f}"
        assert "-5 ataque (não proficiente)" in (atq_e.especial or ""), f"{raca} {classe} + {arma_e}"

        # Armadura pesada: quem não tem proficiência sofre penalidade em Luta (FOR)
        fontes_luta = [x.categoria for x in f.pericias["Luta"].calculo.fontes]
        if tem_pesada:
            assert "Penalidade" not in fontes_luta, f"{raca} {classe} + {armadura_p}"
        else:
            assert "Penalidade" in fontes_luta, f"{raca} {classe} + {armadura_p}"


def test_multiclasse_aleatoria_nao_herda_proficiencias():
    """T20 JdA p.32: multiclasse NÃO concede proficiências da classe secundária (nem em ficha.proficiencias)."""
    rng = random.Random(9999)
    classes_sem_prof = [c for c, d in DADOS_CLASSES.items() if not d.get("proficiencias")]
    classes_com_tudo = [
        c for c, d in DADOS_CLASSES.items()
        if "Armas Marciais" in d.get("proficiencias", []) and "Armaduras Pesadas" in d.get("proficiencias", [])
    ]
    armas_marciais = _armas_por_categoria("Marcial")

    for _ in range(15):
        c1 = rng.choice(classes_sem_prof)
        c2 = rng.choice(classes_com_tudo)
        arma = rng.choice(armas_marciais)
        f = _ficha_real(
            c1,
            raca="Humano",
            classes_extra=[c2],
            itens=[
                Item(nome=arma, tipo="Arma", equipado=True),
                Item(nome="Cota de malha", tipo="Armadura", equipado=True),
            ],
        )
        assert f.status.proficiencias == [], f"{c1}/{c2} herdou status.proficiencias: {f.status.proficiencias}"
        assert "Armas Marciais" not in f.proficiencias, f"{c1}/{c2} herdou ficha.proficiencias: {f.proficiencias}"
        assert "Armaduras Pesadas" not in f.proficiencias
        atq = [a for a in f.combate.ataques if a.fonte == "Equipamento" and a.nome == arma][0]
        assert "-5 ataque (não proficiente)" in (atq.especial or "")


def test_cinco_racas_com_proficiencias_especiais():
    """Valida Anão, Kliren, Sereia/Tritão, Elfo-do-Mar e Hobgoblin no fluxo completo."""
    # 1. Anão Arcanista com Machado de batalha (marcial -> simples por Heredrimm)
    f_anao = _ficha_real("Arcanista", raca="Anão", itens=[Item(nome="Machado de batalha", tipo="Arma", equipado=True)])
    atq_anao = [a for a in f_anao.combate.ataques if a.nome == "Machado de batalha"][0]
    assert "-5 ataque (não proficiente)" not in (atq_anao.especial or "")

    # 2. Kliren Arcanista com Pistola + Pistoleiro (sem duplicata em proficiencias)
    f_kliren = _ficha_real(
        "Arcanista",
        raca="Kliren",
        habilidades=[Habilidade(nome="Pistoleiro", tipo="Poder de Bucaneiro", efeitos={"proficiencia_adicional": ["Armas de Fogo"]})],
        itens=[Item(nome="Pistola", tipo="Arma", equipado=True)],
    )
    assert f_kliren.status.proficiencias.count("Armas de Fogo") == 1
    assert sum(1 for p in f_kliren.status.proficiencias if p.lower() == "armas de fogo") == 1
    atq_kliren = [a for a in f_kliren.combate.ataques if a.nome == "Pistola"][0]
    assert "-5 ataque (não proficiente)" not in (atq_kliren.especial or "")

    # 3. Sereia/Tritão Arcanista com Tridente
    f_sereia = _ficha_real("Arcanista", raca="Sereia/Tritão", itens=[Item(nome="Tridente", tipo="Arma", equipado=True)])
    atq_sereia = [a for a in f_sereia.combate.ataques if a.nome == "Tridente"][0]
    assert "-5 ataque (não proficiente)" not in (atq_sereia.especial or "")
    assert "+2" in atq_sereia.dano

    # 4. Elfo-do-Mar Arcanista com Arpão
    f_elfo = _ficha_real("Arcanista", raca="Elfo-do-Mar", itens=[Item(nome="Arpão", tipo="Arma", equipado=True)])
    atq_elfo = [a for a in f_elfo.combate.ataques if a.nome == "Arpão"][0]
    assert "-5 ataque (não proficiente)" not in (atq_elfo.especial or "")

    # 5. Hobgoblin: Arcanista (só proficiência) vs Guerreiro (proficiência duplicada -> +2 dano)
    f_hob_arc = _ficha_real("Arcanista", raca="Hobgoblin", itens=[Item(nome="Espada longa", tipo="Arma", equipado=True)])
    atq_ha = [a for a in f_hob_arc.combate.ataques if a.nome == "Espada longa"][0]
    assert "-5 ataque (não proficiente)" not in (atq_ha.especial or "")
    assert "Arte da Guerra (+2 dano)" not in (atq_ha.especial or "")

    f_hob_gue = _ficha_real("Guerreiro", raca="Hobgoblin", itens=[Item(nome="Espada longa", tipo="Arma", equipado=True)])
    atq_hg = [a for a in f_hob_gue.combate.ataques if a.nome == "Espada longa"][0]
    assert "-5 ataque (não proficiente)" not in (atq_hg.especial or "")
    assert "Arte da Guerra (+2 dano)" in (atq_hg.especial or "")
    assert "+2" in atq_hg.dano
    assert sum(1 for p in f_hob_gue.status.proficiencias if p.lower() == "armas marciais") == 1


def test_poder_geral_proficiencia_escolha():
    """Poder Geral Proficiência aplica a escolha em status.proficiencias e remove -5 / penalidade."""
    hab_prof_fogo = Habilidade(
        nome="Proficiência",
        tipo="Poder Geral (Combate)",
        efeitos={"proficiencia_escolha": 1},
        escolhas_aplicadas={"proficiencia": "Armas de Fogo"},
    )
    f = _ficha_real("Arcanista", raca="Humano", habilidades=[hab_prof_fogo], itens=[Item(nome="Mosquete", tipo="Arma", equipado=True)])
    assert "Armas de Fogo" in f.status.proficiencias
    atq = [a for a in f.combate.ataques if a.nome == "Mosquete"][0]
    assert "-5 ataque (não proficiente)" not in (atq.especial or "")

    hab_prof_pesada = Habilidade(
        nome="Proficiência",
        tipo="Poder Geral (Combate)",
        efeitos={"proficiencia_escolha": 1},
        escolhas_aplicadas={"proficiencia": "Armaduras Pesadas"},
    )
    f2 = _ficha_real("Arcanista", raca="Humano", habilidades=[hab_prof_pesada], itens=[Item(nome="Cota de malha", tipo="Armadura", equipado=True)])
    assert "Armaduras Pesadas" in f2.status.proficiencias
    fontes_luta = [x.categoria for x in f2.pericias["Luta"].calculo.fontes]
    assert "Penalidade" not in fontes_luta


def test_atributo_ataque_por_arma_adaga_e_acuidade():
    """Adaga permite trocar FOR <-> DES no teste de ataque (Luta) só para a Adaga, sem alterar Luta ou outras armas."""
    from src.models import Atributos
    # Personagem com FOR 0 e DES +4, equipando Adaga (com DES) e Clava (sempre FOR)
    f = Personagem(
        cabecalho=Cabecalho(nome="LadinoTeste", raca="Humano", nivel_total=1),
        classes=[ClasseInfo(nome="Ladino", nivel=1, primaria=True)],
        atributos_base=Atributos(forca=0, destreza=4),
    )
    f.inventario.equipamentos = [
        Item(nome="Adaga", tipo="Arma", equipado=True, atributo_ataque="des"),
        Item(nome="Clava", tipo="Arma", equipado=True),
    ]
    f = atualizar_ficha(f)
    adaga = [a for a in f.combate.ataques if a.nome == "Adaga"][0]
    clava = [a for a in f.combate.ataques if a.nome == "Clava"][0]
    assert adaga.teste == "Luta"
    assert adaga.atributos_ataque_opcoes == ["for", "des"]
    assert adaga.atributo_ataque_usado == "des"
    assert adaga.bonus_ataque == "+4"
    # Clava não foi afetada e continua usando FOR (+0)
    assert clava.teste == "Luta"
    assert clava.atributos_ataque_opcoes == []
    assert clava.bonus_ataque == "+0"

    # Acuidade com Arma libera FOR <-> DES para armas ágeis (ex.: Florete) e leves (ex.: Espada curta)
    f2 = Personagem(
        cabecalho=Cabecalho(nome="DuelistaTeste", raca="Humano", nivel_total=1),
        classes=[ClasseInfo(nome="Bucaneiro", nivel=1, primaria=True)],
        atributos_base=Atributos(forca=0, destreza=3),
        habilidades=[Habilidade(nome="Acuidade com Arma", tipo="Poder Geral (Combate)")],
    )
    f2.inventario.equipamentos = [Item(nome="Florete", tipo="Arma", equipado=True, atributo_ataque="des")]
    f2 = atualizar_ficha(f2)
    florete = [a for a in f2.combate.ataques if a.nome == "Florete"][0]
    assert florete.teste == "Luta"
    assert florete.atributos_ataque_opcoes == ["for", "des"]
    assert florete.atributo_ataque_usado == "des"
    assert florete.bonus_ataque == "+3"

    # Arma Mágica (T20 JdA p.176): libera atributo-chave de magias (ex.: CAR p/ Feiticeiro) na arma empunhada
    from src.models import Magia
    f3 = Personagem(
        cabecalho=Cabecalho(nome="FeiticeiroTeste", raca="Humano", nivel_total=1),
        classes=[ClasseInfo(nome="Arcanista", nivel=1, primaria=True, subclasse="Feiticeiro")],
        atributos_base=Atributos(forca=0, carisma=5),
    )
    f3.combate.magias = [Magia(nome="Arma Mágica", circulo=1, escola="Transmutação", custo_pm=1, atributo_chave="carisma")]
    f3.inventario.equipamentos = [Item(nome="Bordão", tipo="Arma", equipado=True, atributo_ataque="car")]
    f3 = atualizar_ficha(f3)
    bordao = [a for a in f3.combate.ataques if a.nome == "Bordão"][0]
    assert bordao.teste == "Luta"
    assert bordao.atributos_ataque_opcoes == ["for", "car"]
    assert bordao.atributo_ataque_usado == "car"
    assert bordao.bonus_ataque == "+5"
    assert "Arma Mágica (CAR no ataque)" in (bordao.especial or "")


