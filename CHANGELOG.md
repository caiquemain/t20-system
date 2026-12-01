# Changelog — T20 System

Todas as mudanças notáveis do projeto são registradas neste arquivo.

## [2.4.0] — 2026-12-01
### Novidades
- **Guia de Deuses Menores:** os 60 Deuses Menores e seus poderes concedidos agora podem ser escolhidos diretamente no modal de Devoção (Ficha e Wizard) pelo checkbox *Incluir Deuses Menores*, com regras oficiais de Status Divino (limite de círculo para conjuradores divinos e `+min(nível, 1 + Status)` PM para classes divinas).
- **Auditoria completa dos 6 livros (0 lacunas, 1.364 testes):** validação exaustiva de *T20 JdA*, *Ameaças de Arton*, *Atlas de Arton* (66 Origens Regionais), *Heróis de Arton* (14 classes variantes, Treinador, 36 Distinções, 73 Complicações, 186 equipamentos), *Deuses de Arton* (Frade, 75 poderes concedidos, 23 Distinções Divinas) e *Guia de Deuses Menores*.
- **Regra de mesa para divindades:** opção no modal de Devoção para remover restrições de raça/classe por ficha.

### Correções
- **Tamanho do personagem no dano da arma (Issue #13):** personagens Minúsculos (ex.: Sílfide) agora reduzem o dano da arma em 1 passo (`1d8 → 1d6`) e Grandes/Maiores sobem passo automaticamente, com auditoria na tooltip.
- **Deslocamento com Armadura Pesada e Sobrecarga (Issue #13):** corrigida a penalidade de `−3m` (ex.: Brunea), respeitando imunidades como Anão.
- **Exportação PDF online (Issue #13):** corrigido o erro 500 no endpoint stateless (`POST /personagens/exportar/pdf`).
- **Aumento de Atributo por patamar (Issue #13):** limitado a 1× por patamar por atributo tanto no cálculo quanto na interface.
- **Magias de cura e custo em PM:** aplicados *Mago Branco* (`−1 PM`, `+1 PV/dado`), *Aura Restauradora* (`+1 PV/dado`), reduções de PM após aprimoramentos (mínimo 1 PM no final) e persistência dos aprimoramentos na ficha ao recarregar a página (F5).

### Melhorias de UI
- **Tipografia híbrida:** fonte *Tormenta* mantida em títulos/botões e *Inter* com números tabulares em descrições, tooltips e valores.
- **Novo favicon d20** e título *T20 System*.
- **Alinhamentos corrigidos:** cards de Defesa/Deslocamento, botões `− / +` no equipamento/grimório e checkbox no modal de Devoção.

---

## [2.3.0] — 2026-11-30
### Novidades
- **Crítico modificado em destaque:** célula **CRÍT.** ganha selo dourado + `▲` verde e tooltip de auditoria detalhando base, modificadores e total.
- **Motor de modificadores situacionais:** toggles ativáveis e automáticos por equipamento na aba *Efeitos & Condições* (*T20 JdA*).
- **Filtro de raças por atributo (Issue #10):** seleção múltipla (`+FOR`, `+DES`, `+CON`, `+INT`, `+SAB`, `+CAR`, `Livre`) no Wizard e na Ficha.

### Correções
- **Escolhas raciais livres (Issue #10):** *Galokk* e *Moreau* podem distribuir livremente seus bônus raciais.
- **Bônus de ataque com perícia (Issue #10):** ataques de equipamento e armas naturais agora somam o total de *Luta*/*Pontaria*/*Atuação* com breakdown auditável na tooltip.

---

## [2.2.0] — 2026-11-27
### Novidades
- **Magias de Cura e PV Temporário na barra de Ataques:** badges **CURA** e **PV TEMP**, tooltip auditável com bônus (ex.: *Cura Gentil*, *Colégio Real*) e botão para aplicar a rolagem direto no PV.
- **Melhorias no Bestiário e poderes repetíveis:** busca de poder pela classe atual e suporte a poderes repetíveis no Frade e demais classes.
