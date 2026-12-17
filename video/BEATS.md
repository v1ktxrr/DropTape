# BEATS — DropTape Horizontal (1920×1080 · 30 fps · 1065 frames / 35.5s)

## Story (5 linhas)

1. **Quem:** Um criador/editor tentando salvar um clipe 4K (`Synthwave Studio Session`) para editar e postar.
2. **Desejo e custo:** Ele quer apenas o vídeo limpo em 4K, mas o site genérico de download (`baixar-video-gratis-hd.xyz`) empilha pop-ups falsos (`BAIXAR AGORA (AD)`, `480p · Marca d'água`, `Permitir notificações`) e entrega um `.mp4` em `VP9` que abre em tela preta no QuickTime.
3. **Virada (frame 237 / 22.3%, no drop de Memory Reboot):** `PixelStair` varre o caos da tela; a fita K7 oficial do **DropTape** cai com a Capture Strip neon e apresenta a alternativa 100% local e sem anúncios.
4. **Passos (as 2 frentes sobre o mesmo vídeo):**
   - **Frente 1 (Desktop):** O ícone do DropTape abre o popup real *Arcade Tape Deck* (`WindowOpen`) → cursor escolhe `Máxima`, mantém sessão do navegador ativa e clica em `Baixar vídeo` → Capture Strip avança a `48.2 MB/s`, converte `VP9 → H.264 + AAC` e entrega pronto para QuickTime/editores no Mac, Windows e Linux.
   - **Frente 2 (iPhone):** O card concluído estoura em pixels (`BlockBurst`) para o iPhone → toque no menu **Compartilhar** → **DropTape** → `Baixar Vídeo (Melhor)` → download silencioso salva o vídeo + carrossel direto no app **Fotos**.
5. **Payoff:** `DiveInto` na miniatura salva no Fotos revela as 6 plataformas reais (`YouTube`, `Instagram`, `TikTok`, `X`, `Facebook`, `Reddit` + `+1.000 sites`) e devolve o mesmo vídeo da abertura agora rodando em `4K · H.264 · Sem marca d'água · 100% local`, fechando no lockup oficial do DropTape.

## Concept

`Concept: Before and after` (atravessando um único clipe pelas 2 frentes), porque o pedido abre explicitamente no problema dos sites suspeitos/codec incompatível e contrasta com a solução limpa do DropTape no computador e no iPhone; **rejeitados:** `Montage on the beat` (perderia a comparação direta com o problema inicial), `One sentence` (não daria espaço real para mostrar as duas interfaces funcionais).

## Devices

- **Assinatura recorrente:** A **Capture Strip** tricolor (`#FF2480 → #FF6600 → #00F0FF`) e os pixels da fita K7 — abrem a virada, medem o progresso no Desktop, conectam o iPhone e fecham o lockup.
- **Abertura:** Janela escura de site suspeito já em movimento no frame 0 (URL sendo confirmada, primeiro banner falso chegando aos 1.5s) sobre `DotLattice` quadrado.
- **Tratamento tipográfico:** `RiseLine` (frases editoriais limpas em `Onest`), `CornerLine` (destaque enquadrado da virada `100% local. Sem anúncios.`) e `ScaleJump` (payoff final `4K H.264 · Pronto`). Sem kickers em caixa alta acima de títulos; labels HUD `Silkscreen` apenas dentro da UI real da extensão.
- **Joins (5 joins variados, cada um carregando o sujeito):**
  1. `PixelStair` (`front="skyline"`, `f237`, `len: 24`): Problema (site/erro VP9) → Virada DropTape (tons de `#FF3B6B`, `#FF2480`, `#FF6600`).
  2. `WindowOpen` (`f332`, `len: 14`): Ícone/badge do DropTape → Popup real *Arcade Tape Deck* em `ActDesktop`.
  3. `BlockBurst` (`color="#00F0FF"`, `f568`, `len: 19`): Card concluído no Desktop → `<Phone>` entrando na Frente iPhone.
  4. `DiveInto` (`f805`, `len: 20`): Miniatura salva no app Fotos → Clímax Multiplataforma com `<Brand>` reais.
  5. `PixelIris` (`colors={['#2C185C', '#FF2480', '#00F0FF', '#180E32']}`, `f995`, `len: 8`): Payoff → Lockup final oficial.
- **Espetáculo (Beat 14–15, ~2.0s):** Grade multiplataforma com 6 marcas oficiais full-color (`YouTube`, `Instagram`, `TikTok`, `X`, `Facebook`, `Reddit`) + `+1.000 sites` + preview ativo do vídeo 4K H.264 rodando limpo.
- **Poster Frame:** `f430` (Popup real *Arcade Tape Deck* do DropTape em close limpo sobre `IsoFloor` synthwave, preset `Máxima` selecionado em `#00F0FF` e botão `#FF6600 Baixar vídeo` ativo).
- **Ending:** Lockup oficial (`f995–1065`, `2.33s`) nascendo do `PixelIris`: fita K7 pixel-art (`logo-512.png`), wordmark `DropTape`, Capture Strip, plataformas `iPhone · Mac · Windows · Linux` e `github.com/v1ktxrr/DropTape` — **zero SFX no ending**, apenas música fechando em fade-out limpo antes do último frame.

## Timeline & Beats (`152 BPM · 1 beat = 11.84f · 1 bar = 47.37f`)

| Beat | Frames | Dur (s) | Composição | O que o espectador vê | Movimento & Ação | Join → Próximo | Som |
|---|---|---|---|---|---|---|---|
| 1 | 0–47 | 1.57 | `browser-full` | Site genérico `baixar-video-gratis-hd.xyz` com link `watch?v=tape4k` | Câmera entra em movimento no f0; cursor tenta clicar em baixar | Pop-up 1 corta por cima | `mixkit-2384` (f47) |
| 2 | 47–95 | 1.60 | `stack-left` | Pop-up falso `BAIXAR AGORA (AD)` + banner `480p · Marca d'água` | Pop-ups entram com `approach`, empilhando sobre o botão real | Pop-up 3 sobe | `mixkit-2384` (f95) |
| 3 | 95–142 | 1.57 | `error-split` | Player tenta abrir `.mp4` e trava: `VP9 · Tela preta no QuickTime` | Janela do player surge em erro carmim `#FF3B6B`, contador de anúncios sobe | Câmera dá push-in na frase | `kenney-interface-click_001` (f126) |
| 4 | 142–237 | 3.17 | `editorial-center` | Frase `Baixar um vídeo não devia ser assim` sobre o caos recuado | `RiseLine` entra palavra por palavra; pausa dramática na música (`breath`) antes do drop | `PixelStair` (f237, 24f) | `breaths={[237]}` (8f) |
| 5 | 237–332 | 3.17 | `hero-emblem` | Fita K7 `DropTape` + Capture Strip + `100% local. Sem anúncios.` | `ChromaHit` 2f na chegada da logo; Capture Strip risca; `CornerLine` enquadra | `WindowOpen` (f332, 14f) | Drop da música (f237) + `kenney-interface-bong_001` (f237) |
| 6 | 332–426 | 3.13 | `ui-center-poster` | **POSTER FRAME (f430):** Popup real *Arcade Tape Deck* sobre `IsoFloor` | `WindowOpen` expande o popup; `<Pointer>` arqueia até `Máxima` e ativa sessão | Push-in no CTA (f426) | `mixkit-3124` (f384) |
| 7 | 426–495 | 2.30 | `macro-cta` | Close no botão laranja `Baixar vídeo` → clique e resposta tátil | `<Pointer>` pressiona botão (dip 3px); Capture Strip anima `48.2 MB/s` | Câmera recua pro card completo | `kenney-interface-click_001` (f432) |
| 8 | 495–568 | 2.43 | `ui-success-wide` | Conversão `VP9 → H.264 + AAC` concluída em menta `#00E5A0` + `Mac · Windows · Linux` | Barra fecha em 100%; badge `QuickTime Ready` acende; label lateral entra | `BlockBurst` (f568, 19f) | `kenney-interface-bong_001` (f518) |
| 9 | 568–663 | 3.17 | `phone-right` | `<Phone>` entra na direita + texto `No iPhone, direto pro Fotos` à esquerda | Phone cai com peso (`approach`); app mostra vídeo e folha **Compartilhar** | Toque no ícone DropTape | `kenney-interface-click_001` (f635) |
| 10 | 663–735 | 2.40 | `phone-macro` | Menu enxuto iOS (`Baixar Vídeo (Melhor)`) e download silencioso | `<Pointer touch />` toca em `Baixar Vídeo (Melhor)`; barra rápida no topo | Volta ao Fotos | `mixkit-3124` (f680) |
| 11 | 735–805 | 2.33 | `phone-gallery` | App **Fotos** exibindo o vídeo 4K + carrossel salvos sem marca d'água | Cards da galeria assentam na grade do iPhone com tag `Salvo em Fotos` | `DiveInto` na miniatura (f805, 20f) | `kenney-interface-bong_001` (f758) |
| 12 | 805–900 | 3.17 | `wall-brands` | Clímax: 6 `<Brand>` reais (`YouTube`, `Instagram`, `TikTok`, `X`, `Facebook`, `Reddit`) + `+1.000 sites` | Grade entra em onda rápida; câmera abre levemente revelando amplitude | Cut/reveal no player payoff | — (música conduz) |
| 13 | 900–995 | 3.17 | `output-big` | Player limpo rodando `4K · H.264 · Sem marca d'água` + `100% local` | `ScaleJump` abre o resultado; preview do vídeo pulsa suavemente com `live` | `PixelIris` (f995, 8f) | — |
| 14 | 995–1065 | 2.33 | `lockup-end` | Lockup oficial: Logo K7 + `DropTape` + Capture Strip + `iPhone · Mac · Windows · Linux` + `github.com/v1ktxrr/DropTape` | `PixelIris` assenta o lockup no centro; faixa final em fade-out limpo até silêncio | Fim | **Zero SFX** (só música, `endAt=1052`) |

## Join Test

| Join | Frame + Len | O que carrega | Cobertura 100% | Observação / Status |
|---|---|---|---|---|
| 1 `PixelStair` | `f237 + 24` | Varre problema em blocos synthwave para o DropTape | [x] | Fechado no master em `out/joins/main-final-join-237.png` |
| 2 `WindowOpen` | `f332 + 14` | Abre popup real a partir do card DropTape | [x] | `box` ajustado para `{x:960,y:460,w:620,h:390}`, fechado no master em `out/joins/main-final-join-332.png` |
| 3 `BlockBurst` | `f568 + 19` | Estoura card concluído em pixels ciano para a frente iPhone | [x] | `<Phone>` movido p/ esquerda (`left:340`), zero overprint em `out/joins/main-final-join-568.png` |
| 4 `DiveInto` | `f805 + 20` | Mergulha na miniatura do app Fotos para as 6 plataformas | [x] | Ponte cromática + `box={x:636,y:480}`, fechado no master em `out/joins/main-final-join-805.png` |
| 5 `PixelIris` | `f995 + 8` | Anel de pixels abre o lockup oficial | [x] | Fechado no master em `out/joins/main-final-join-995.png` |

## Motion Passes

| Frame | Movimento | O que não estava suave | Mudança aplicada | Re-verificado em |
|---|---|---|---|---|
| `f434–500` | `ActDesktop` câmera | Eixos `x`/`y` da `<Camera>` invertidos cortavam o progresso em `f456` e sobrepunham texto em `f547`; `ease.out` em `f500` gerava hard start | Corrigido `y: +175`, `x: +280`, `<Pointer>` movido para dentro da `<Camera>` e curva trocada para `ease.inOut` | `out/main-sheet.png`, `frames.mjs motion` (hard starts 5→1) |
| `f742–825` | `ActIphone` -> `DiveInto` | Troca seca da camada Fotos (`f742`) gerava pop 12.5% + hard start; `DiveInto` tinha salto cromático em `f805` e `carry: 0.03` parava rápido em `f825` | Fotos deslizando de baixo (`approach` em `translateY`), ponte gradiente de 12f no `ActPayoffLockup` e `carry: 0.07` / `settle: 22` | `out/joins/main-join-805.png`, `frames.mjs motion` |

## Polish Bug Passes

| Frame | Problema encontrado | Correção aplicada | Re-verificado em |
|---|---|---|---|
| `f150–237` | Navegador esmaecido (`opacity: 0.34`) ficava atrás da frase `"Baixar um vídeo não devia ser assim"` | Saída acelerada para baixo (`accel` em `f136..148`) + `RiseLine` antecipada para `f142` | `out/main-sheet.png`, `out/joins/main-join-237.png` |
| `f334–338` | `WindowOpen` partia só da fita `240×240` e cortava as letras de `DropTape` durante o zoom | `box` ampliado para enquadrar fita + wordmark (`620×390`) e margem do `CornerLine` ajustada | `out/joins/main-join-332.png` |
| `f574–579` | Texto `"Pronto para editar"` sobrepunha a tela do `<Phone>` durante o `BlockBurst` | Composição espelhada (`<Phone>` à esquerda `left:340`, texto iOS entrando em `f587` à direita) | `out/joins/main-join-568.png` |
| `f540, f775` | Botões `Mac`/`Windows & Linux` em fallback serifado e títulos desalinhados do eixo da coluna | `fontFamily: brandFonts.ui` explícito e eixo central unificado (`alignItems: 'center'`) | `out/main-f540.png`, `out/main-f775.png` |

## Effort Checklist (marcar ≥ 8/10)

- [x] 1. Idle life (`live()` em todos os holds)
- [x] 2. Local reactions (press dip no botão `Baixar vídeo`, toque no iPhone, highlight no preset `Máxima`)
- [x] 3. Specific content (`youtube.com/watch?v=tape4k`, `Synthwave Studio Session`, `48.2 MB/s`, `VP9 → H.264 + AAC`, marcas reais)
- [x] 4. Texture family (`DotLattice` quadrado + bordas pixel 2px + sombras `#080414`)
- [x] 5. Designed world (`BG #100922`, `IsoFloor`, Capture Strip tricolor)
- [x] 6. Variation (nenhuma transição repetida; `RiseLine` 2x + `InkLine` + `WeightLine` + `CornerLine` + `ScaleJump`)
- [x] 7. Sound on picture (5/5 cortes no beat grid de 152 BPM, breath gap antes do drop, zero SFX no lockup)
- [x] 8. One surprise (o mesmo vídeo VP9 quebrado no QuickTime vira `4K H.264 · QuickTime Ready` e `Salvo em Fotos`)
- [x] 9. Optics (`Camera` 3D com `zoom`/`rx`, profundidade do `IsoFloor` e `DiveInto` com blur de velocidade)
- [x] 10. Bespoke joins (`WindowOpen` do tile DropTape, `DiveInto` da miniatura do app Fotos)
