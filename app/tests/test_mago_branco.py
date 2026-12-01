# -*- coding: utf-8 -*-
"""Mago Branco (Frade): cura de luz custa −1 PM e cura +1 PV por dado."""
from src.models import Atributos, Cabecalho, ClasseInfo, Habilidade, Magia, Personagem
from src.regras import atualizar_ficha
from src.regras.custo_magia import calcular_custo_magia


def _frade(com_poder: bool, magia: str = "Curar Ferimentos", circulo: int = 1) -> Personagem:
    habs = []
    if com_poder:
        habs.append(Habilidade(
            nome="Mago Branco", tipo="Poder de Frade",
            descricao="Suas magias de cura de luz custam –1 PM e curam +1 PV por dado de cura.",
            efeitos={"reducao_pm_cura_luz": 1, "cura_luz_bonus_por_dado": 1},
        ))
    return Personagem(
        cabecalho=Cabecalho(nome="Irmão", raca="Humano", origem="Acólito", deus="Lena"),
        classes=[ClasseInfo(nome="Frade", nivel=3, primaria=True)],
        atributos_base=Atributos(sabedoria=4, carisma=1),
        habilidades=habs,
        combate={"magias": [Magia(nome=magia, circulo=circulo, tipo="Divina", escola="Evocação", custo_pm=1)]},
    )


def test_mago_branco_nao_afeta_sem_poder():
    f = atualizar_ficha(_frade(False))
    cura = next(a for a in f.combate.ataques if a.nome == "Curar Ferimentos")
    assert cura.dano == "2d8+2"
    assert cura.cura_bonus_por_dado == 0


def test_mago_branco_cura_luz_bonus_por_dado_e_custo():
    f = atualizar_ficha(_frade(True))
    cura = next(a for a in f.combate.ataques if a.nome == "Curar Ferimentos")
    assert cura.dano == "2d8+2+2"            # +1 por dado × 2 dados
    assert cura.cura_bonus_por_dado == 1
    assert any("Mago Branco" in s for s in cura.dano_fontes)
    magia = f.combate.magias[0]
    # 1º círculo = 1 PM, −1 = 0 → mínimo 1 PM; com +2 PM de aprimoramento (3 PM) → 2 PM
    assert calcular_custo_magia(f, magia).total == 1
    assert calcular_custo_magia(f, magia, aprimoramentos_pm=2).total == 2
    m2 = Magia(nome="Curar Ferimentos", circulo=2, tipo="Divina", escola="Evocação", custo_pm=3)
    assert calcular_custo_magia(f, m2).total == 2
    assert calcular_custo_magia(atualizar_ficha(_frade(False)), m2).total == 3


def test_aura_restauradora_acumula_com_mago_branco_e_cura_gentil():
    f = _frade(True)
    f.atributos_base.carisma = 3
    f.habilidades.extend([
        Habilidade(nome="Cura Gentil", tipo="Poder Concedido", descricao="Soma Carisma em magias de cura."),
        Habilidade(
            nome="Aura Restauradora", tipo="Poder Concedido",
            descricao="Efeitos de cura usados por você e seus aliados em um raio de 9m recuperam +1 PV por dado.",
            efeitos={"cura_bonus_por_dado_aura": 1, "raio_m": 9},
        ),
    ])
    f = atualizar_ficha(f)
    cura = next(a for a in f.combate.ataques if a.nome == "Curar Ferimentos")
    # 2d8+2 base + 3 (Cura Gentil) + 2 (Mago Branco ×2) + 2 (Aura Restauradora ×2) = 2d8+2+7
    assert cura.dano == "2d8+2+7"
    assert cura.cura_bonus_fixo == 3
    assert cura.cura_bonus_por_dado == 2
    assert any("Aura Restauradora" in s for s in cura.dano_fontes)
    assert any("Mago Branco" in s for s in cura.dano_fontes)


def test_mago_branco_ignora_magia_que_nao_e_cura_de_luz():
    f = atualizar_ficha(_frade(True))
    f_sem = atualizar_ficha(_frade(False))
    bola = Magia(nome="Bola de Fogo", circulo=2, tipo="Arcana", escola="Evocação", custo_pm=3)
    assert calcular_custo_magia(f, bola).total == calcular_custo_magia(f_sem, bola).total
