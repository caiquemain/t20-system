# Changelog — T20 System

Todas as mudanças notáveis do projeto são registradas neste arquivo.

## [2.24.2] — 2027-01-02
### Correções & Interface (Mestre em Arma, Campeão & Seletor de Arma Específica)
- **Seletor de arma em poderes (`PODERES_COM_ESCOLHA`):** adicionada a lista dinâmica `ARMAS_ESCOLHA` (filtrada pelos livros ativos) para **Foco em Arma**, **Especialização em Arma** e **Mestre em Arma**, integrada ao painel de escolhas com busca na Ficha e no Wizard.
- **Passo de dano real em *Mestre em Arma* e *Campeão*:** `mestre_arma_passo_dano` e `passo_dano_global` agora aumentam efetivamente o dado de dano (+1 passo, incluindo armas duplas/adaptáveis como `1d10/1d12 → 1d12/3d6` e ataques naturais para *Campeão*), acumulando com tamanho/Adamante/Esmagador e detalhando em `dano_fontes`.
- **Rerrolagem de 2 PM & acúmulo em ataque:** *Mestre em Arma* agora aparece em `efeitos_ativos` com o lembrete dos 2 PM para rolar novamente testes de ataque, e `_sincronizar_bonus_armas` normaliza nomes de armas em minúsculas para *Foco em Arma* acumular corretamente com *Tradição de Heredrimm*.
- **UI mais limpa (`AbilityConfigModal`):** removido o seletor inline duplicado abaixo dos slots de poder, mantendo todos os seletores de escolha secundária unificados e atualizados ao vivo em *Escolhas de Raça & Outras Habilidades*.

### Testes
- Expandida [`test_guerreiro_poderes.py`](app/tests/test_guerreiro_poderes.py) cobrindo *Mestre em Arma*, *Campeão* (armas e naturais), `ARMAS_ESCOLHA` e acúmulo de *Foco em Arma* (**1.609 testes** passando e build do frontend validado).

---

## [2.24.1] — 2027-01-02
### Correções & Motor de Regras (Atributo no Dano de Armas & Ataques Naturais)
- **Soma de Força e atributos substitutos no dano (T20 JdA v1.3 p. 142, 148, 230 + suplementos):**
  - Armas **corpo a corpo**, de **arremesso** e **ataques naturais** agora aplicam **Força** (inclusive negativa) nas rolagens de dano e exibem `Atributo (FOR)` em `dano_fontes`.
  - Armas de **disparo** continuam sem atributo padrão, exceto as com propriedade `for_no_dano` (*Arco longo*, *Funda*, *Arco de guerra* e *Balestra*).
  - Substituições no dano conectadas ao seletor de atributo da arma: **Acuidade com Arma** e regra opcional **Armas Leves e Ágeis** (**DES** em leves, ágeis e arremesso), **Armeiro** (**INT**), **Abençoar Arma** (**SAB** quando ativo) e **Clava-grão** (+**SAB**, ou `+2` se já aplica SAB); *Adaga* (sem Acuidade) e *Arma Mágica* seguem trocando apenas o ataque.
  - **Estilo de Disparo** soma **DES** em armas de disparo (ou **INT** com *Balística*, **SAB** com *Tradição de Ayrelynn* em armas de fogo / *Abençoar Arma*), acumulando com `for_no_dano`.
  - **Arremesso Potente** libera **FOR** no ataque com armas de arremesso.
- **Consolidação de dano situacional & UI:** bônus numéricos fixos de situacionais agora são consolidados na fórmula (`3d6+1d6+15`), `Total:` fica ao final de `dano_fontes`, e o tooltip em `AttackList.tsx` destaca modificadores negativos de dano em vermelho.
- **Catálogos de suplementos:** preenchidos `mecanica` (`Disparo`/`Arremesso`) e `for_no_dano` nas armas à distância de *Heróis de Arton* e *Ameaças de Arton*.

### Testes
- Adicionada suíte [`test_dano_atributo.py`](app/tests/test_dano_atributo.py) e atualizadas expectativas de dano na suíte existente (**1.607 testes** passando).

---

## [2.24.0] — 2026-12-22
### Novidades & Motor de Regras (Troca de Atributo-Chave de Perícias — 7 Livros)
- **Auditoria completa dos 7 livros oficiais (36 ocorrências):** todas as habilidades, poderes, origens, marcas de distinção e equipamentos que alteram o atributo-chave de perícias agora funcionam de ponta a ponta no motor e na interface.
- **5 passivas implementadas:**
  - *Canção Divina* (*Guia de Deuses Menores* — Canora): `Atuação` → **SAB**, magia *Despedaçar* adicionada e toggle `cancao_divina_sab` para Bardo usar **SAB** em CD e PM.
  - *Retórica Impecável* (Senador): `Nobreza` → **CAR** (além do `+2`).
  - *Disfarce Mental* (Infiltrador de Wynlla): `Enganação` → **INT**.
  - *Ciências Médicas* (Médico de Salistick): `Cura` → **INT** (ou `+2` se outra habilidade já conceder a mesma troca).
  - *Tradição da Cura* (Drogadora): `Ofício (alquimista)` → **SAB** (ou `+2` se outra habilidade já conceder a mesma troca, sem `+2` espúrio pelo padrão livre de Ofício).
- **2 escolhas permanentes:** *Falatório Criativo* (Goblin — 1 perícia de CAR → **INT**) e *Gênio Inovador* (Inventor nv 17 — até 2 perícias → **INT**), com novos catálogos `PERICIAS_CARISMA` e `PERICIAS_TODAS`.
- **5 toggles situacionais (incluindo suporte a equipamentos equipados):**
  - *Língua dos Becos* (1 PM: perícias de CAR → **FOR**).
  - *Sarado* (`Diplomacia` → **FOR**).
  - *Lógica Gnômica* (3 PM: perícias exceto ataque → **INT**).
  - *Disfarce Mental* sob *Disfarce Ilusório* (**INT** em perícia do disfarce).
  - *Leque* equipado (`Vontade` → **CAR**).
- **Transparência na UI:** novo campo `fontes_atributos` em `PericiaInfo` exibido no tooltip da sigla do atributo em `SkillList.tsx` (mantendo o atributo padrão selecionado até o jogador alternar).

### Correções
- ***Acrobático* (T20 JdA):** corrigida a flag morta `atletismo_des` adicionando `pericia_atributo_opcao: {"Atletismo": "des"}`.
- ***Vitalidade das Fadas* (Heróis de Arton):** corrigido de troca para **soma** de Carisma em Fortitude (`pericia_soma_atributo`).
- ***Familiar: Rato* (Arcanista):** agora resolve o atributo-chave via `obter_atributo_chave_magia`, suportando Eiradaan com *Magia Instintiva* (**SAB**).

### Testes
- Adicionada suíte [`test_troca_atributo_pericias.py`](app/tests/test_troca_atributo_pericias.py) cobrindo regressão das existentes, 3 bugs, 5 passivas, 2 escolhas e 5 toggles ON/OFF (**1.600 testes** passando e build do frontend validado).

---

## [2.13.1] — 2026-12-20
### Correções
- **Mashin (Raça Isolada & Chassi do Golem Desperto — *Ameaças de Arton* p. 134 e p. 159–160):**
  - Corrigida a raça `"Mashin"` para aplicar os atributos base de Golem (`FOR +1, CAR –1` + `+1` em 2 atributos à escolha) e herdar *Criatura Artificial* (imunidades a cansaço, metabólicos e veneno + Visão no Escuro), *Fonte Elemental* e *Propósito de Criação* (bloqueando Origem e concedendo +1 Poder Geral), além de longevidade `×5`, devoções (*Tanna-Toh*/*Wynna*) e poderes raciais de Golem (*Heróis de Arton*).
  - **Golem Desperto (chassi Mashin):** agora injeta automaticamente a habilidade **Maravilha Mecânica**.
  - **10 Maravilhas Mecânicas oficiais:** catálogo completo (`MARAVILHAS_MECANICAS_DADOS`) com descrições oficiais, custos em PM e efeitos/ativáveis (*Adaptação Elemental, Arma Acoplada, Arma Elemental, Auxílio de Mira, Caminho da Perfeição, Canalizar Reparos, Canhão Energético, Dínamo de Mana, Pernas Aprimoradas* e *Reservatório Alquímico*).
  - **Regra de 2 perícias vs. Maravilha:** ao escolher uma *Maravilha Mecânica*, o motor reduz automaticamente `pericia_escolha` de `2` para `1` (evitando conceder 3 benefícios).

---

## [2.13.0] — 2026-12-20
### Novidades
- **Dois Golens Oficiais (*Golem Clássico* T20 JdA & *Golem Desperto* Ameaças de Arton):** ao selecionar **Golem** no Wizard ou na Ficha com os dois livros ativos, um modal comparativo (`GolemConfigModal`) pergunta automaticamente qual versão usar para montar a ficha.
- **Configurador Modular do Golem Desperto (com preview ao vivo):**
  - **9 Chassis** (*Barro, Bronze, Carne, Espelhos, Ferro, Gelo Eterno, Pedra, Sucata* e *Mashin* — travando tamanho em *Médio* conforme p. 160).
  - **4 Fontes de Energia** (*Alquímica, Elemental [Água/Ar/Fogo/Terra], Sagrada* e *Vapor*), desabilitando automaticamente combinações proibidas por *Carne* e *Gelo Eterno*.
  - **3 Tamanhos** (*Pequeno `DES +1`*, *Médio* e *Grande `DES –1`*), com botão **Configurar Golem** no Wizard e na Ficha para editar a qualquer momento.
- **Motor de Regras & API (`GET /dados/golem-desperto`):** atributos cumulativos (`base + chassi + tamanho`), 2 escolhas livres (`+1` cada) para *Bronze* e *Mashin*, RD/imunidades, bloqueio de Origem (*Propósito de Criação*), compatibilidade com poderes raciais de *Heróis de Arton* e devoções (*Tanna-Toh* e *Wynna*).
- **Testes:** adicionada suíte [`test_golem_desperto.py`](app/tests/test_golem_desperto.py) (**1.412 testes** passando e `0` lacunas na auditoria de *Ameaças de Arton*).

---

## [2.12.0] — 2026-12-20
### Novidades
- **Sistema de Backup & Restauração (`.json`):** exportação completa (*Personagens + Histórico de Level-Up + Ameaças Customizadas*) direto na **Home** e exportação individual (`.t20.json`) na barra de exportação da **Ficha**, funcionando nos modos `localStorage` (produção) e `MongoDB`.
- **Restauração Segura com Prévia, Recálculo e Desfazer:** modal com arrastar/soltar arquivo `.json`, validação Pydantic + recálculo automático de cada ficha pelo motor (`POST /backup/validar`), checkboxes por categoria, 3 estratégias de conflito (*Mesclar criando cópia* com remapeamento de IDs de histórico, *Atualizar existentes* por ID e *Substituir tudo* preservando as ameaças oficiais do seed) e snapshot automático de segurança com botão **Desfazer restauração**.
- **Lembrete Discreto de Backup (> 7 dias):** aviso não invasivo na Home quando houver alterações sem backup há mais de 7 dias (com opção *Lembrar depois*).
- **Google Drive (em breve):** aba dedicada preparada no modal de Backup, sinalizada como ainda não disponível por hora.

---

## [2.11.0] — 2026-12-10
### Novidades
- **Suplemento *Bestiário de Arton* (6º Livro Oficial):** registrado em `suplementos_ativos` com filtro completo na Ficha, Wizard, Grimório, Loja e Bestiário.
- **5 Novas Raças Jogáveis:** **Elfo-do-Gelo** (`Sab +2, Des +1, Con –1`), **Lâmia** (`Car +2, Sab +1, Con –1`, *Corpo Felino*, *Magia das Lâmias*, *Toque Psíquico*), **Manotauro** (`For +2, Con +1, Int –1, Sab –2`, *Cascos*, *Chifres*, *Corpulento*), **Salamandra** (`Con +2, Des +1, Car –1`, *Calor Natural*, *Cauda*, *Cria das Chamas*, *Fraqueza Glacial*) e **Vampiro** (`Car +1, Con –1`, `+1` em 2 atributos exceto Constituição, *Bênçãos Vampíricas*, *Natureza Não Viva*, *Perda da Humanidade* e *Dieta de Sangue*).
- **Licantropia (Lobisomem) & Dieta de Sangue (Vampiro):** novos seletores na aba *Efeitos & Condições* para alternar formas de Licantropia (`Humana`, `Híbrida` e `Lupina`) em qualquer raça e escolher a **Dieta de Sangue** do Vampiro (`Humanoide`, `Espírito`, `Monstro`, `Animal`) com aplicação automática no motor.
- **Novos Poderes, Magias, Equipamentos, Parceiros & Familiares:** **Controlar Licantropia** (*Destino*), **Alma da Fornalha** (*Salamandra*), magias **Megalon** (3º círculo Universal) e **Conjurar Noggs** (2º círculo Arcana), **Machado de Lenha** (Arma Simples, `1d6`, `x3`, ignora 5 RD de objetos/construtos), **Veneno Ósseo**, **6 novos Familiares Arcanos** e catálogo completo dos **26 itens da Tabela A-2** em `GET /dados/parceiros` + aba dedicada no Bestiário.
- **181 Novas Ameaças no Bestiário (466 no total):** todas as criaturas do *Bestiário de Arton* integradas ao `bestiario_seed.json` (higienizadas de OCR e validadas por Pydantic), com **sincronização idempotente** por `(nome, fonte.livro)` no MongoDB, filtro por livro (`Todos`, *Ameaças de Arton*, *Bestiário de Arton*, *Customizadas*), badges de origem nos cards e seção destacada de **Parceiro** nos detalhes da criatura.
- **Construtor de Chefes Finais:** suporte oficial aos modelos **Mestre da Fonte** (`6` *Fontes de Poder* + `4` *Emanações*) e **Vilão Modular** (`13` *Partes Modulares*) no `ConstrutorAmeacaModal`, calculando automaticamente PV, PM, RD, *Maior que a Morte* e habilidades especiais.

### Correções & Qualidade
- **Exportação Excel (`.xlsx`):** corrigida a formatação de `status.rd` em `xlsx_export.py` para aceitar listas de strings (padrão do modelo) além de dicionários.
- **Atributos Raciais do Vampiro:** `Ficha.tsx` e `RacialAttributeModal.tsx` atualizados para respeitar `escolhas_exceto` (bloqueando Constituição e permitindo selecionar Carisma).
- **Suíte Expandida de 4 Camadas (`test_bestiario_arton.py`):** fuzzing determinístico (5 raças × 30 classes + Licantropia), auditoria das 466 criaturas, regras específicas, Chefes Finais e exportações ODT/XLSX (**1.402 testes** passando e `0` lacunas na auditoria numérica).

---

## [2.10.0] — 2026-12-04
### Novidades
- **ODT Compacto em 2 Páginas (`ODT | 2 Pág.`):** nova opção no botão de exportação da Ficha que balanceia **Página 1** (Atributos, Status, Ataques, Perícias e Equipamentos) e **Página 2** (Habilidades em 2–3 colunas, Grimório em 2 colunas e Anotações) sem marcações de cálculo redundantes.
- **Troca de Atributo de Ataque por Arma (`FOR | DES | INT | SAB`):** seletor compacto na coluna **Teste** da tabela de Ataques para alternar o atributo usado no teste de ataque apenas daquela arma (mantendo *Luta*/*Pontaria* intactas nas demais) — suporta **Adaga** (`DES` no ataque sem Acuidade), **Acuidade com Arma** (armas leves/ágeis), **Arma Mágica** (atributo-chave de magias), **Armeiro/Balística** (`INT`) e **Tradição de Ayrelynn** (`SAB`).
- **Troca Interativa em *Alma de Mudança* (Valkaria):** painel direto no card da habilidade com contador `X / Sabedoria` por aventura, seletor de poderes da ficha, modal com validação de pré-requisitos/livros, botão **Desfazer** e **Nova aventura (resetar contador)**.
- **Tooltips de Auditoria Completa nos Atributos e Ataques:** `AttributeCard` agora usa `PortalTooltip` exibindo todas as fontes de `atributos_calc` (Base, Racial, Poderes, Itens, Envelhecimento), e o tooltip de bônus de ataque em `AttackList` detalha linha a linha Atributo, ½ Nível, Treinamento, Melhorias e Encantos.

### Correções & Melhorias
- **Revisão Completa de Proficiências (30 classes e 63 raças):**
  - Todos os personagens agora são proficientes por padrão em **Armas Simples** (T20 JdA p. 142, corrigindo `-5` indevido) e **Armaduras Leves** (p. 152, corrigindo penalidade indevida em FOR/DES).
  - **Multiclasse** não herda mais proficiências da classe secundária em `combate.py` (T20 JdA p. 32).
  - Padronização de capitalização e deduplicação *case-insensitive* entre classes básicas, variantes de *Heróis de Arton*, *Kliren* e poderes.
  - Aplicado bônus **`+2` de dano** de **Hobgoblin (*Arte da Guerra*)** com armas marciais quando já recebe a proficiência por outra fonte.
  - Poder geral **Proficiência** (`proficiencia_escolha`) agora possui seletor de escolha e aplica a proficiência na ficha.
  - Adicionada suíte de testes randomizados e exaustivos (`test_proficiencias_revisao.py`).
- **Ordem de Cálculo em *Aumento de Atributo* de Arcanista:** aplicado antes do cálculo de status para refletir o atributo-chave nos **PM máximos** (e corrigido plural `"níveis"` em PV/PM).
- **Layout da Ficha:** removida a rolagem horizontal da tabela de **Ataques** (`AttackList`) mantendo os cards de **Atributos** perfeitamente alinhados, e ocultado o botão redundante *Atributos Raciais (Humano)* quando todas as escolhas já foram marcadas.
- **Exportação ODT:** corrigido vazamento de representação Python em Defesa (`defesa.total`) e Limite de PM (`limite`).

---

## [2.9.0] — 2026-12-04
### Novidades
- **Retrato do Personagem com Enquadramento Interativo (Zoom & Posição):** clique no retrato no cabeçalho da Ficha para enviar uma imagem do computador ou colar uma URL externa, arrastar para posicionar, ajustar zoom (`1.0×` a `3.0×`), lados/altura e salvar o recorte `420×420` — exibido na **Ficha**, nos cards da **Home** e embutido automaticamente no **`.odt`**.
- **Card de Anotações de Sessão na Ficha:** bloco expansível/retrátil direto na aba principal da Ficha (sincronizado com `descricao.anotacoes`, salvo automaticamente ao sair do campo e exportado no ODT/PDF).
- **Redesign Dinâmico do ODT (Tema Tormenta20):** novo layout carmesim, dourado e creme suave em `odt_export.py` com banner hero + retrato embutido, 4 cards de combate em destaque (PV, PM, Defesa, Magia/Iniciativa), barra de atributos em 6 colunas, **Perícias em 2 colunas compactas**, Material Especial/Melhorias/Encantos nos equipamentos, ocultação dinâmica de seções vazias (ex.: sem Grimório para não-conjuradores) e quadro pautado de **Anotações de Sessão** no final.

---

## [2.8.1] — 2026-12-04
### Novidades
- **Controle de Livros Permitidos na Ficha (`Livros (X/5)`):** novo botão e modal no cabeçalho da Ficha (além do Passo 1 do Wizard) com atalhos rápidos **Só JdA** e **Todos** para restringir ou liberar suplementos a qualquer momento (#25).

### Correções
- **Filtro de Livros em Poderes e Magias (#25):** ao marcar apenas *T20 JdA* (ou um subconjunto de livros), poderes gerais, poderes de classe, poderes concedidos e magias de suplementos desmarcados agora ficam ocultos em todos os seletores (`PowerSelectorModal`, `StepPoderes`, `AbilityConfigModal` e `GrimorioModal`).
- **Magias Bônus de Habilidades/Raças não consomem cota de classe (#23):** magias concedidas por habilidades (como *Tatuagem Mística* do Qareen) deixaram de contar como magias de classe no `LevelUpModal` e no Passo 6 do Wizard, exibindo `+N bônus` separadamente e alertando corretamente novas magias ao subir de nível.
- **Poderes de Classe no Wizard:** corrigido o seletor *Poder de Nível* em `StepPoderes` para exibir a categoria **Classe** e todos os poderes da classe/variante.
- **Tooltips flutuantes presos na tela (#28):** corrigido o travamento de tooltips de itens (`EquipamentoCard`), `PortalTooltip` e `PowerSelectorModal` ao clicar, fechar modais, rolar a tela, pressionar `Esc` ou alternar de janela.
- **Validação Mozilla AMO (Firefox):** adicionados `data_collection_permissions` (`required: ["none"]`) e `gecko_android` (`142.0`) em `manifest.firefox.json` (0 erros e 0 alertas na loja da Mozilla).

---

## [2.8.0] — 2026-12-03
### Novidades
- **Roll20 Bridge v1.1.0 Nativo + Instalador Guiado (Chrome / Edge / Brave & Mozilla Firefox):** botão nativo **Roll20** integrado na Ficha, no Bestiário (`AmeacaDetail` e `MonsterCard`) e na Home, com detecção automática de navegador/versão, ícones dedicados, suporte à produção (`*.vercel.app`) e modal passo a passo com download direto de `t20-roll20-bridge.zip` (Chromium) e `t20-roll20-bridge-firefox.zip` (Firefox 128+) e atalhos copiáveis (`chrome://extensions`, `edge://extensions` e `about:debugging#/runtime/this-firefox`).
- **Menu T20 Único (`T20-Menu`) + Submenu de Perícias (`T20-Pericias`):** substituída a criação de dezenas de macros globais por **1 único macro universal** (`T20-Menu` → `%{selected|T20-Menu}`) e 1 única Token Action por ficha, abrindo um Chat Menu sussurrado (PJ: jogador + Mestre; Ameaça: só Mestre) com **Testes**, **Ataques**, **Magias**, **Especiais** e submenu **Perícias Treinadas**, além de limpeza automática de macros antigos do bridge.
- **Auto-Desconto de PM no Roll20 (sem precisar de Roll20 Pro):** observador de chat (`roll20-mana-watcher.js`) desconta automaticamente o campo `Custo` em PM de magias e habilidades (PJ e Ameaças), gastando `manatemp` primeiro e depois `mana` (funciona com ou sem barra vinculada no token), bloqueia com aviso quando falta PM e exibe toast discreto com botão **Desfazer** por 8 segundos.

### Correções
- **Sintaxe de Crítico no Roll20 (`cs>`):** corrigido `1d20cs>=` para `1d20cs>` em ataques de PJs e Ameaças (evitando retorno `1` no acerto).
- **Resistências e Ataques de Ameaças no Roll20:** sincronizados `Iniciativa`, `Fortitude`, `Reflexos`, `Vontade` e `Percepção` de topo em Ameaças, corrigido o delta de `bonusataque` na ficha para não dobrar Luta/Pontaria, e incluídas magias e habilidades com custo em PM no `T20-Menu`.
- **Estabilidade da Extensão:** corrigido `ReferenceError: cab` em `fillRoll20`, adicionado `try/catch` global para exibir erros reais em vez de `"sem resultado"` e protegido `chrome.runtime.sendMessage` contra `Extension context invalidated` ao recarregar a extensão em abas abertas.

---

## [2.7.0] — 2026-12-03
### Novidades
- **Sistema Completo de Encantos Mágicos (130 encantos — T20 JdA + Heróis de Arton):** suporte ponta a ponta para **Armas (51)**, **Armaduras/Escudos (45)**, **Esotéricos (26)** e **Acessórios (8)** com limite oficial (3 pontos, 4 com *Obra-Prima*), encantos duplos (*Magnífica*, *Energética*, *Lancinante*, *Guardião*) absorvendo o pré-requisito, busca rápida, filtro por livro, loot gratuito no `EquipamentoCard` e cobrança oficial da **Tabela 8-7** (`T$ 18.000 / 36.000 / 72.000`, pagando apenas a diferença) na **Forja** da Loja e venda a 50%/60%.
- **Regras de Encantos no Motor & Roll20:** *Formidável/Magnífica/Energética/Esmagador*, dados elementais (*Flamejante*, *Congelante*, *Elétrica*, *Corrosiva*, *Cristalina*, *Tumular*, *Piedosa* sem multiplicar no crítico), *Ameaçadora* dobrando margem antes de *Precisa/Mitral*, *Dilacerante* (`+10` no crítico), *Lancinante* (multiplica bônus no crítico), Defesa (*Defensora/Defensor/Guardião*), RD (*Invulnerável/Opaco/Abençoado/etc.*), Perícias/Resistências (*Protetor/Acrobático/Sombrio/Astuto/Ajudante*), Esotéricos (*Majestoso/Inquisidor*) e *Compacto* (0 espaço) — **1.383 testes** passando.
- **Sub-escolhas Inline em 11 Melhorias e Encantos:** seletores dedicados dentro dos cards para *Injeção alquímica*, *Injetora*, *Harmonizada*, *Harmonizado* (`−1 PM` automático na magia escolhida), *Devotado*, *Inscrito*, *Canônico*, *Inquisidor*, *Anticriatura*, *Conjuradora* e *Ajudante* (`+2` automático na perícia escolhida).

### Melhorias de UI & Correções
- **Tooltips nos chips de Equipamento:** passar o mouse em qualquer chip de Material Especial, Melhoria ou Encanto (na lista compacta e no modal *Gerenciar Equipamento*) mostra um tooltip flutuante com a descrição completa, fonte e sub-escolha configurada.
- **19 melhorias de suplementos destravadas:** normalizadas as categorias e pré-requisitos das melhorias de *Heróis de Arton*, *Deuses de Arton* e *Ameaças de Arton* (como *Penetrante*, *Guarda* `+1 Def`, *Farpada*, *Pressurizada*, *Inscrito* `+1 res.`, *Conduíte*, *Injetora* e *Potencializador*).

---

## [2.6.1] — 2026-12-02
### Novidades
- **Foco em Magia (`−1 PM` cumulativo):** seletor clicável inline no `AbilityCard` (com suporte a múltiplas instâncias independentes), badge no `SpellDetailsModal`, reconhecimento da chave `foco_magia_reducao_pm` no backend/frontend e redução automática nas macros interativas do Roll20 Bridge.
- **Especialização em Magia (`+2 CD` — Heróis de Arton):** seletor inline no `AbilityCard` (priorizando magias com *Foco em Magia*), badge + soma de `+2` na CD exibida no `SpellDetailsModal` e na macro de Resistência do Roll20 Bridge.
- **Força da Natureza (`−2 PM` — Druida Nv 20):** redução integrada no cálculo dinâmico das macros do Roll20 Bridge (**1.377 testes** passando).

---

## [2.6.0] — 2026-12-02
### Novidades
- **Roll20 Bridge v0.3.x com Macros Interativas de Magia:** macros de magia agora perguntam cada aprimoramento na hora da conjuração (quantidade para escaláveis, `Sim/Não` para efeitos fixos e `Truque`), calculando automaticamente o custo final em PM (com reduções de *Cura*, *Escola*, *Aspecto da Primavera* e *Versiculário*) e escalando dados, bônus fixo e bônus por dado (*Mago Branco*, *Aura Restauradora*).
- **GIFs em Magias e Ataques no Roll20:** campo opcional de URL de GIF com prévia no `SpellDetailsModal` e no `AttackList`, incluindo seletor de posição **Acima / Abaixo** nas magias e renderização automática no chat do Roll20.
- **Habilidades Interativas no Card (Versiculário & Aspecto da Primavera):** seletores clicáveis inline no `AbilityCard` com contador `X / Y` para preparar magias do dia, badge discreto no `SpellDetailsModal` e redução de PM sincronizada no backend, frontend e Roll20 Bridge.
- **Mecânicas da Auditoria Conectadas:** *Líder Enérgico* (soma Carisma em Iniciativa), *Ostentação* (aumenta limite de itens vestidos de 4 para 5), *Abençoar Arma* (proficiência com a arma preferida da divindade), *Invenção Potente* (`+2` na CD de itens e engenhocas) e *Educação Privilegiada* (2 perícias de Nobre no catálogo de escolhas) — **1.376 testes** passando.

### Melhorias de UI
- **Layout da Ficha ampliado e alinhado:** container expandido para `1760px` (`340px / 1fr / 390px`), `EquipamentoCard` posicionado em grade 50/50 ao lado do `Grimório` com modal **Gerenciar Equipamento** e botão rápido `Equipar/Guardar`, e tabela de **Ataques** compactada sem barra de rolagem horizontal.
- **Exportação organizada no Roll20:** `Fontes` e `Aprimoramentos ativos` formatados em listas com marcadores (`•`), destaque inline de bônus nas rolagens, resistências separadas (`Fortitude`, `Reflexos`, `Vontade`) e sincronização de `spell_configs`.

### Correções
- **Metadados técnicos nos cards de habilidades:** removida a exibição de chaves internas de `efeitos` como chips no `AbilityCard`, preservando apenas as escolhas reais do jogador e o badge discreto `Nv X`.
- **Itens de 0,5 espaço (erro 422):** `Item.espaco` atualizado para `float`, permitindo salvar poções e itens leves sem falha de validação.

---

## [2.5.0] — 2026-12-02
### Novidades
- **Equipamento Inicial & Dinheiro (T20 JdA p. 140):** novo modal *Kit Inicial* (na Ficha e no Passo 7 do Wizard) com kit base (`Mochila` 0 esp., `Saco de dormir`, `Traje de viajante` 0 esp.), itens automáticos da Origem, armas e proteções conforme proficiências (incluindo exceção de Arcanista sem armadura), rolagem interativa **T$ 4d6** no 1º nível e valores oficiais da **Tabela 3-1** para níveis 2–20.
- **Mercado de Arton (Loja) separado de Loot/Recompensas:** novo modal de **Loja** com compra de itens, **Forja** (compra de melhorias e materiais especiais pagando a diferença das Tabelas 3-7 e 3-9), venda pela metade do preço (T20 p. 140), modificadores de Barganha/Mercado e conversão automática entre `TO`, `T$` e `TC` — mantendo **+ Adicionar** e a edição de melhorias sem custo para tesouros encontrados em aventura.
- **Itens Superiores & Materiais Especiais (Tabelas 3-7, 3-8 e 3-9):** até 4 melhorias e material especial por item com cálculo automático de ataque, dano, passo de dano, margem/multiplicador de crítico, Defesa, penalidade de armadura, deslocamento, RD, CD/limite de PM de magias e perícias.
- **Regras de Carga e Moedas (T20 JdA p. 141):** painel editável de moedas `TC / T$ / TO` com cálculo automático de 1 espaço a cada 1.000 moedas, além dos contadores de itens empunhados (`X/2`) e vestidos (`Y/4`).

### Correções
- **Wizard (Nível 2+ e Classes Variantes):** sincronizado `cabecalho.nivel_total` ao alterar o nível no Passo 3, exibidas as habilidades automáticas da classe desbloqueadas até o nível escolhido, liberados poderes de classes variantes (`variante_de`), poderes repetíveis, preservação de `escolhas_aplicadas`, remoção de slots e limite correto de 2+ Poderes Concedidos para Clérigo/Frade/Paladino/Druida e Fundamentalistas.
- **Alinhamento de checkboxes e ícones:** corrigido o CSS global de `<input type="checkbox">` que distorcia modais de lista e padronizados todos os botões do inventário com ícones `T20Icon`.

---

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
