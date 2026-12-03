# Auditoria da página "Colhedora de cana por dentro" (01/12/2026)

Revisão por inspeção (código + navegação no Chrome em `test.html`), sem teste com usuários. Público: 10 a 16 anos. Objetivo: aprendizado.

## Tarefas centrais

1. Ver a colhedora trabalhando e entender por onde a cana passa.
2. Descobrir o que uma peça faz.
3. Ver o miolo da máquina.
4. Seguir o caminho da cana etapa por etapa.
5. Testar o que aprendeu.

## Texto (skill avoid-ai-writing)

Achados e correções em `data/conteudo.json` e `index.html`:

- "um verdadeiro trabalho em equipe" (intensificador oco) → "ninguém leva a cana sozinho do campo até a usina".
- "Estudos mostram que as perdas…" (atribuição vaga) → "Um trabalho da Fatec mediu em campo…".
- "prontinha" e "gigante" repetidos → "na posição certa para o corte", "um ventilador grande".
- Campo `icone` com emoji removido (não era exibido).
- Subtítulo com tríade "Gire, aproxime e desmonte" reescrito.

Sem travessões, "mergulhe", "jornada", "vale destacar" nem fórmulas do tipo "não é só X, é Y". As comparações "12 carros" e "15 a 25 carros" são contas aproximadas, sem fonte.

## UI/UX (skill projeto-ui-ux, blocos US, UI e AI)

### Corrigido nesta rodada

| ID de referência | Achado | Correção |
|---|---|---|
| US D5 (WCAG 2.4.7) | Foco sem estilo próprio; o contorno padrão some no fundo escuro | `:focus-visible` laranja de 3 px |
| US D5 (WCAG 4.1.3) | Resposta do quiz não anunciada | `aria-live="polite"` na caixa do quiz |
| US D5 (WCAG 1.1.1) | Canvas sem papel e sem caminho alternativo explícito | `role="img"` e rótulo que aponta a lista de peças |
| US D5 (WCAG 3.1.1) | Idioma da página não declarado | `lang="pt-BR"` |
| US D4 | Passeio não levava o foco ao cartão nem o devolvia | Foco em "Próximo" ao abrir e no botão ao sair; setas e Esc |
| US D5 (WCAG 2.3.3) | Voos de câmera ignoravam "reduzir movimento" | Câmera vai direto ao ponto |
| US D1 | Passeio guiado pouco visível na primeira visita | Botão pulsa 4 vezes até o primeiro passeio |
| UI | Explosão cortava peças e enquadrava mal | Explosão desenhada, sem chão, enquadramento pelos cantos de cada peça |
| UI | Seleção pouco visível | Contorno laranja pulsante, casca translúcida, resto em cinza |

### O que já atende

- Toda ação do 3D tem caminho pelo teclado: lista de peças, botões de modo, etapas do caminho.
- Botões de ícone têm `aria-label`; botões de modo e de versão usam `aria-pressed`.
- O carregamento do modelo tem estado de espera e mensagem de erro; uma imagem ausente some sem quebrar o layout.
- Desempenho medido no Chrome: ~48 quadros/s trabalhando e ~37 quadros/s na explosão.

### Pendente ou a testar com alunos

- Teste com 3 a 5 alunos: achar o picador sem ajuda; explicar com as próprias palavras o que o extrator primário faz; terminar o quiz.
- Celular de verdade: a janela do Chrome automatizado não estreitou, então o layout de 400 px foi conferido só pelo CSS.
- Leitor de tela numa amostra (NVDA): a ficha usa `aria-live` e pode falar demais a cada troca de peça.
- Contraste das legendas sobre o 3D em telas muito claras.

## Agronegócio (skill Fundamentos de Agronegócios, Araújo, 2018)

Leitura da página pela visão de sistema do livro: antes, dentro e depois da porteira, os três fluxos (produto para a frente, dinheiro e informação para trás), as especificidades da produção agrícola e a gestão de tecnologia.

### Achados

| Achado | Conceito do livro | O que foi feito |
|---|---|---|
| A página terminava em "rumo à usina": a colhedora aparecia isolada, sem fornecedores, indústria nem consumidor | Visão sistêmica, três segmentos (Cap. 1) | Seção "A colhedora num time maior" com 13 elos clicáveis em antes, dentro e depois da porteira, marcando a colheita como "você está aqui" |
| Só o fluxo físico era mostrado | Três fluxos da cadeia (Cap. 2) | Faixas "cana e produtos vão para a frente" e "dinheiro e informação voltam" |
| Nada explicava por que colhedora, transbordo e caminhão trabalham sem parar | Perecibilidade (Cap. 1) | Cartão "Cana não espera" com os marcos de 8 h e 24 h (Fatec Jaboticabal, Agência FAPESP, 2025) |
| Safra e entressafra ausentes; o leitor não via por que a receita se concentra | Sazonalidade da produção (Cap. 1) | Calendário Centro-Sul (abr-nov) e Nordeste (set-mar, varia por estado) e o efeito no caixa |
| Sem o destino da cana: açúcar, etanol, energia | Agroindústria transforma (Cap. 7) | Elos da usina e cartão interativo "Uma tonelada de cana vira…", com o ATR dividido entre açúcar e etanol |
| Palha aparecia, mas vinhaça, torta e bagaço não | Integração horizontal, aproveitar resíduos (Caps. 5 e 8) | Bloco "O que volta para o campo" |
| 1 e 2 linhas apareciam como troca de modelo, sem critério de escolha | Gestão de tecnologia em nove variáveis; "tecnologia de ponta não é necessariamente a melhor" (Cap. 5) | Cartão "Máquina ou facão?" com mecanização (92,4% Brasil, 98,6% Centro-Sul), relevo do Nordeste e escala; botão que abre a versão de 2 linhas |
| Competência "Trabalhar em equipe" ficava na frota da colheita | Coordenação da cadeia (Cap. 9) | Virou "Pensar em cadeia" |

Também entraram 5 perguntas no quiz (agora 15, medalha por proporção: 90% ouro, 60% prata), 10 termos no glossário, 3 fatos novos (um repetido saiu), 10 fontes e um passo novo no passeio narrado (`onb_08` refeito, `onb_09` novo, conferidos por transcrição).

### Números e de onde vêm

- ATR de 134 kg/t: estimativa para **São Paulo** em 2026/27 (Faesp com dados da Conab, via Agrolink). Açúcar e etanol por tonelada são conta aproximada com os fatores do Consecana (1 L de etanol hidratado = 1,6913 kg de ATR; açúcar ~1,05 kg de ATR por kg). A página diz que é conta aproximada.
- Bagaço 240 a 280 kg/t: Novacana.
- "Uma colhedora faz o trabalho de cerca de 80 cortadores": Araújo (2018). Os números de t/dia do cortador e da colhedora das aulas da Esalq não foram usados porque o material pede login.
- Bioeletricidade 72,4%: boletim UNICA de 2026, sobre a energia de biomassa entregue à rede em 2025.

### Fica para depois

- Imagens para os elos da cadeia (hoje são só texto).
- Conferir no 3º ou 4º levantamento da Conab se os números de 2026/27 mudaram.
- Testar com alunos se a divisão "antes, dentro e depois da porteira" é entendida sem o professor.

## Rodada de 02/12/2026: pendências, modo Dirigir e cadeia ampliada

### Pendências da rodada anterior

- **Conab:** o 3º levantamento de 2026/27 ainda não saiu (página da Conab conferida em 02/12/2026). O 2º, de agosto, continua sendo o mais recente e é o que a página usa.
- **Imagens das etapas 6, 9 e 10 refeitas:**
  - etapa 6: o túnel agora é laranja e a cana sobe para trás;
  - etapa 9: a colhedora anda de esteira e o elevador sai da traseira;
  - etapa 10: a frente fica à esquerda e o elevador sai pela traseira, sobre o transbordo.
- **Imagens da cadeia:** uma por segmento (antes, dentro e depois da porteira), no topo de cada coluna, e uma por elo, no painel de detalhe.

### Modo Dirigir

- **O pedido e a adaptação:** o pedido falava em rodas dianteiras e neve. A colhedora da página anda sobre esteiras, então ela vira freando um dos lados. Há uma mola em cada ponta de esteira, e cada esteira sobe e desce por conta própria. O que voa atrás é terra e palha.
- **A alavanca:** a velocidade funciona como o comando hidrostático da máquina real. W e S mudam a alavanca, e a máquina acelera devagar, a no máximo 0,5 m/s², até a velocidade marcada.
- **O talhão:**
  - no computador, 40 fileiras a 1,5 m, com 200 m de comprimento;
  - no celular, 24 fileiras, com 140 m;
  - cada touceira desenhada vale cerca de 2,3 kg, o que dá 77,9 t/ha (Conab, 2º levantamento 2026/27).
- **O terreno:** tem ondulações, sulcos entre as fileiras e torrões. Atravessar as fileiras sacode a máquina; andar ao longo delas é mais suave.
- **Como as perdas e o diesel são calculados (modelo simplificado, para ensinar):**
  - na faixa boa, de 4,5 a 6,5 km/h, a perda é de 2,5%;
  - acima dessa faixa, a perda sobe 2 pontos por km/h, até 20%;
  - abaixo dela, sobe pouco, mas o ritmo (t/h) cai;
  - o diesel é de 14 L/h parado, mais 26 L/h cortando, mais 3,2 L/h por km/h. Por isso, andar devagar gasta mais litros por tonelada;
  - cana derrubada pelos divisores fora da linha ou amassada pelas esteiras conta como perda total.
- **O transbordo:** leva 10 t. Quando enche, outro encosta, e o painel conta quantos já saíram cheios.
- **Os sons:** o laço do motor muda de rotação com a velocidade. Um laço novo de cana picada e processada (`sons/processamento_loop.mp3`) sobe de volume e de rotação junto com as t/h.

### Cadeia ampliada

Cada um dos 13 elos ganhou:
- um parágrafo a mais;
- um número com fonte (9 elos);
- as profissões envolvidas;
- uma imagem.

Fontes novas:
- Ridesa, 54% da cana colhida em 2024/25 (Revista Cultivar);
- cerca de 90% dos adubos importados e 98% do potássio (Insper Agro);
- 345 usinas e 750 mil empregos diretos (UNICA, 2026);
- 33,8 milhões de t de açúcar exportadas em 2025 (Secex, via Band);
- E30 desde agosto de 2025 (Agência Gov), substituído pelo E32 em 1º/8/2026 (corrigido em 03/12/2026);
- 10 a 15 L de vinhaça por litro de etanol (Boletim Energético FGV).

Ficaram sem número os elos de fábricas, crédito e treinamento, tratos e rebrota, por falta de dado aberto e confiável.
