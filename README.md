# Colhedora de cana por dentro

Página educativa e interativa para estudantes de 10 a 16 anos. Mostra por dentro uma colhedora de cana genérica, sem marca, em 3D. A máquina corta, pica, limpa e entrega a cana ao transbordo.

**Jogue no navegador:** https://kkyqr.itch.io/colhedora-cana

## O que tem na página

- **Modelo 3D** em quatro modos:
  - Trabalhando;
  - Explodir, com cada peça afastada;
  - Raio-X;
  - Dirigir.
- **Versões de 1 e 2 linhas** da colhedora, mais o transbordo com o trator.
- **Modo Dirigir:**
  - talhão de cana pronto para colher;
  - máquina de esteiras com suspensão em cada ponta;
  - poeira e palha saindo de trás das esteiras;
  - painel com cana colhida, ritmo (t/h), perdas, diesel por tonelada e carga do transbordo.

  Andar devagar demais rende pouco e gasta mais diesel por tonelada. Andar rápido demais aumenta as perdas.
- **Ficha de cada peça**, com 17 componentes, e o caminho da cana em 10 etapas, com esquema lateral.
- **Passeio guiado narrado**, com legendas.
- **Seção "A colhedora num time maior"**, sobre o que acontece antes, dentro e depois da porteira. Tem:
  - 13 elos, cada um com imagem, números com fonte e as profissões envolvidas;
  - o que volta para o campo;
  - os cartões "Cana não espera", "Uma tonelada de cana vira…", "Safra e entressafra" e "Máquina ou facão?".
- **Quiz** com 15 perguntas e medalhas, glossário com 24 termos, fatos e fontes.

## Controles do modo Dirigir

| Tecla | Ação |
|---|---|
| W ou ↑ | sobe a alavanca de velocidade |
| S ou ↓ | baixa a alavanca, até a ré |
| A/D ou ←/→ | vira, freando uma das esteiras |
| Espaço | zera a alavanca |
| Arrastar o mouse | olhar em volta; a câmera volta para trás da máquina sozinha |

Em telas de toque há botões na tela.

## Rodar localmente

A página carrega arquivos JSON, por isso precisa de um servidor local:

```bash
bash _teste.sh                          # gera test.html (index.html com o cabeçalho do documento)
py -3 -m http.server 8791 --bind 127.0.0.1
# abrir http://127.0.0.1:8791/test.html
```

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `index.html` | página, estilos e código (corpo sem `<html>`/`<head>`; `_teste.sh` monta o documento completo) |
| `data/` | textos: componentes, caminho, cadeia, quiz, glossário, fatos, fontes e falas do passeio |
| `models/` | modelos 3D (glTF em JSON) das colhedoras e do transbordo |
| `blender/` | scripts que constroem e exportam os modelos |
| `img/` | ilustrações; os prompts estão em `img/_prompts.json` |
| `sons/` | efeitos, laços de motor e de processamento, narração |
| `ferramentas/` | gerador de sons e narração |
| `docs/auditoria.md` | auditorias de texto, UI/UX e agronegócio |

## Números e fontes

Os números da página vêm de fontes públicas, como Conab, UNICA, Agência FAPESP, Embrapa, Novacana e Consecana. A lista completa aparece no fim da página. O modelo de perdas e de diesel do modo Dirigir é simplificado e serve para ensinar, não para planejar uma colheita.

## Uso de IA

As ilustrações, os efeitos sonoros e a narração foram gerados com IA e revisados um a um. Os modelos 3D foram construídos por script.
