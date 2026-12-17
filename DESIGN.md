# DropTape — Identidade Visual & Design System ("Arcade Tape Deck")

## Direção Estética
- **Estilo:** Pixel Art Synthwave Balanceado — inspirado na logo oficial do DropTape (fita K7 16-bit roxa com carretéis neon magenta/ciano e seta laranja→magenta).
- **Conceito:** *Arcade Tape Deck* — um deck retrô-futurista de captura e gravação. O uso diário continua limpo e legível em 420px (popup Chrome) e no Share Sheet do iPhone, com 90% de superfícies escuras em roxo-noite/índigo e 10% de acentos neon cirúrgicos.
- **Regra 60 / 30 / 10:**
  - **60% Fundo & Deck:** `#100922` (Void Midnight) e `#180E32` (Cassette Outline).
  - **30% Superfícies & Contornos:** `#221349` / `#2C185C` (Tape Indigo) + bordas pixeladas `#442A82` e sombra dura `#080414`.
  - **10% Acentos Neon:** Laranja `#FF6600` (CTA principal), Ciano `#00F0FF` (foco, seleção e conexão ativa) e Magenta `#FF2480` (marca, badges e alerta).
- **Elemento memorável:** **Capture Strip** no topo — deck de fita com a logo em `image-rendering: pixelated`, wordmark `DropTape` bicolor (`#F7F2FF` + `#FF2480`), indicador de motor em ciano neon e barra de progresso em gradiente synthwave (`#FF2480 → #FF6600 → #00F0FF`).

---

## Paleta Oficial (Tokens CSS)

Extraída diretamente da logo `assets/brand/logo-1024.png`:

| Token | Hex | Origem na Logo | Papel Semântico |
|---|---|---|---|
| `--bg` | `#100922` | Sombra profunda | Fundo principal da janela / canvas |
| `--bg-deck` | `#180E32` | Contorno da fita K7 | Header, barra de abas e áreas recuadas |
| `--surface` | `#221349` | Índigo intermediário | Cartões, inputs, switches e blocos |
| `--surface-hi` | `#2C185C` | Corpo da fita K7 | Hover elevado e cards em destaque |
| `--border` | `#442A82` | Borda índigo | Contornos pixelados de `2px` |
| `--border-hi` | `#5F3EB0` | Borda iluminada | Hover em bordas e divisores |
| `--pixel-shadow` | `#080414` | Preto-roxo profundo | Sombra dura deslocada (`2px 2px 0`) |
| `--text` | `#F7F2FF` | Creme Arcade | Texto principal e títulos |
| `--text-muted` | `#A99AD0` | Lavanda suave | Rótulos secundários e descrições |
| `--orange` | `#FF6600` | Corpo da seta | CTA principal (`Baixar vídeo`) e ação ativa |
| `--amber` | `#FF842E` | Brilho superior da seta | Bevel superior e hover do CTA |
| `--pink` | `#FF2480` | Carretel esquerdo + ponta da seta | Destaque `Tape`, badges de contagem e bevel inferior |
| `--cyan` | `#00F0FF` | Carretel direito | Motor conectado, foco, aba ativa e preset selecionado |
| `--success` | `#00E5A0` | Menta Arcade | Download concluído |
| `--warning` | `#FFB830` | Âmbar Retrô | Avisos e instalação pendente |
| `--error` | `#FF3B6B` | Carmim Neon | Erros e falhas |

---

## Sistema Tipográfico (100% offline em `extension/assets/fonts/`)

| Família | Pesos | Papel |
|---|---|---|
| `Pixelify Sans` | 500, 600, 700 | Wordmark, títulos de seção, títulos de presets e CTA (`Baixar vídeo`). Suporte completo a acentuação PT-BR (`latin` + `latin-ext`). |
| `Silkscreen` | 400, 700 | Micro-etiquetas HUD (`stream-pill`, `platform-tag`, `kind-tag`, `tab-badge`, `status-pill`) em caixa alta. |
| `Onest` | 400, 500, 600, 700 | Textos corridos, formulários, descrições e mensagens de erro com leitura confortável no uso diário. |
| `JetBrains Mono` | 400, 500 | Dados técnicos (`tabular-nums`): URLs, resoluções, percentuais, velocidade e ETA. |

---

## Geometria Pixel & Comportamento

- **Raios curtos:** `--radius-sm: 2px`, `--radius-md: 4px` (sem cantos arredondados genéricos).
- **Bordas e sombras 16-bit:** `border: 2px solid var(--border)` e `box-shadow: 2px 2px 0 var(--pixel-shadow)`.
- **Sprites crocantes:** toda exibição da logo usa `image-rendering: pixelated; image-rendering: crisp-edges;`.
- **Botão primário tátil:** destaque de bevel superior `#FF842E`, sombra inferior sólida `#9E124D` e deslocamento `translateY(2px)` no `:active`.
- **Acessibilidade:** `:focus-visible` com anel sólido `#00F0FF`, `::selection` em ciano translúcido, `prefers-reduced-motion: reduce` desativando transições e brilhos animados.

---

## Consistência Multiplataforma

1. **Extensão Chrome MV3 (`extension/`):** usa o tema completo **Arcade Tape Deck** em `popup/popup.html` + `popup/popup.css` e ícones pixel-art (`16px`, `32px`, `48px`, `128px`) em `extension/assets/icons/`.
2. **Atalho iPhone (`ios-shortcut/`):** usa ícone roxo synthwave (`WFWorkflowIconStartColor = 3679049983`) alinhado ao corpo `#2C185C` da fita K7.
3. **Brandbook Interativo (`brand/brandbook.html`):** vitrine interativa offline da identidade visual com paleta copiável, espécimes tipográficos, componentes vivos e preview em `420px` da extensão.
