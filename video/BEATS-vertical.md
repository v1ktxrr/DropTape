# BEATS — DropTape Vertical (1080×1920 · 30 fps · 1065 frames / 35.5s)

## Recomposição 9:16

Reconstrução nativa em `1080×1920` (Reels, TikTok, YouTube Shorts) a partir do mesmo roteiro e da mesma trilha sonora do vídeo horizontal (`Memory Reboot — Synthwave Cover by Leslie Mag`, `startFrom: 3.15s`, `152.00 BPM`, 5/5 cortes no beat grid), respeitando margens laterais `≥ 90 px` e área livre superior/inferior para controles dos players verticais.

## Devices

- **Assinatura recorrente:** Capture Strip tricolor (`#FF2480 → #FF6600 → #00F0FF`) + `DotLattice` quadrado + `IsoFloor` (`cell: 1/10`).
- **Joins (fechados no master `out/vertical.mp4`):**
  1. `PixelStair` (`f237`, `len: 24`): `ActProblemV` → `ActTurnHeroV` (`vertical-final-join-237.png`)
  2. `WindowOpen` (`f332`, `len: 14`): `box={{ x: 540, y: 894, w: 600, h: 400, r: 8 }}` → `ActDesktopV` (`vertical-final-join-332.png`)
  3. `BlockBurst` (`f568`, `len: 19`): `origin={{ x: 540, y: 1170 }}` → `ActIphoneV` (`vertical-final-join-568.png`)
  4. `DiveInto` (`f805`, `len: 20`): `box={{ x: 540, y: 874, w: 419, h: 389, r: 14 }}` → `ActPayoffLockupV` (`vertical-final-join-805.png`)
  5. `PixelIris` (`f995`, `len: 8`): Payoff → Lockup oficial (`vertical-final-join-995.png`)

## Timeline & Beats (1080×1920 · 152 BPM)

| Beat | Frames | Composição | O que o espectador vê |
|---|---|---|---|
| 1–3 | 0–138 | `browser-vertical` | Navegador genérico `w=820` empilhando pop-ups falsos e erro QuickTime `VP9 / OPUS` |
| 4 | 138–237 | `editorial-center` | `"Baixar um vídeo não devia ser assim"` enquadrado por `CornerMarks` com push contínuo de câmera |
| 5 | 237–332 | `hero-emblem` | `PixelStair` revela logo pixel-art DropTape + Capture Strip + `CornerLine` `"100% local · Sem anúncios"` |
| 6–8 | 332–568 | `ui-center` → `ui-top-proof` | **Poster (f430):** popup `ArcadeDeckPopup` (`w=740`), clique em `Baixar vídeo`, progresso `48.2 MB/s` e faixa superior `"Pronto para editar"` (`Mac`, `Windows & Linux`) |
| 9–11 | 568–805 | `phone-stacked` | Título `"Direto pro Fotos"` no topo + `<Phone w={450}>` com fluxo real Compartilhar → DropTape → `Baixar Vídeo (Melhor)` → app **Fotos** |
| 12 | 805–900 | `grid-2x3` | `DiveInto` abre grade `2×3` com as 6 marcas reais (`YouTube`, `Instagram`, `TikTok`, `X`, `Facebook`, `Reddit`) + `+1.000 SITES` |
| 13 | 900–995 | `output-big` | `ScaleJump` `"4K limpo e 100% local"` + player Arcade tocando `Synthwave_Studio_4K.mp4` (`QUICKTIME READY`) |
| 14 | 995–1065 | `lockup-end` | `PixelIris` assenta o lockup oficial (`DropTape`, Capture Strip, plataformas, `github.com/v1ktxrr/DropTape`) — zero SFX no ending |

## Join Test

| Join | Frame + Len | Cobertura 100% | Verificado no master final |
|---|---|---|---|
| 1 `PixelStair` | `f237 + 24` | [x] | `out/joins/vertical-final-join-237.png` |
| 2 `WindowOpen` | `f332 + 14` | [x] | `out/joins/vertical-final-join-332.png` |
| 3 `BlockBurst` | `f568 + 19` | [x] | `out/joins/vertical-final-join-568.png` |
| 4 `DiveInto` | `f805 + 20` | [x] | `out/joins/vertical-final-join-805.png` |
| 5 `PixelIris` | `f995 + 8` | [x] | `out/joins/vertical-final-join-995.png` |

## Motion & Polish Passes

- **Pass 1 (Margens & Zoom):** `ArcadeDeckPopup` reduzido de `w=820` para `w=740` (`zoom: 1.12`) e navegador inicial de `w=880` para `w=820` mantendo folga lateral >11% mesmo durante zoom (`out/vertical-sheet.png`); `<Pointer>` deslocado para `x: 680` para não cobrir o texto de `"Baixar vídeo"` (`out/vertical-f430.png`).
- **Pass 2 (Toques iOS & `5.0s–8.0s`):** Corrigidos os 3 toques do `<Pointer touch>` em `ActIphoneV.tsx` inspecionando stills 1080×1920 (`f614` Share `448, 1168`; `f660` DropTape `540, 1322`; `f682` Baixar Vídeo `540, 1265`); adicionado push contínuo de câmera + `CornerMarks` em `ActProblemV.tsx` (`at={138}`) eliminando o trecho de baixa variação `5.0s–8.0s` e zerando `empty: 0` no `frames.mjs check out/vertical.mp4`.

## Effort Checklist

- [x] 1. Idle life (`live()` em todos os holds)
- [x] 2. Local reactions (press dip no botão, 3 toques precisos no iPhone, preset ciano)
- [x] 3. Specific content (`youtube.com/watch?v=tape4k`, `48.2 MB/s`, `VP9 → H.264 + AAC`, 6 marcas reais)
- [x] 4. Texture family (`DotLattice` quadrado + bordas pixel 2px + sombras `#080414`)
- [x] 5. Designed world (`BG #100922`, `IsoFloor`, Capture Strip tricolor)
- [x] 6. Variation (`RiseLine` 2x, `InkLine`, `WeightLine`, `CornerLine`, `ScaleJump`)
- [x] 7. Sound on picture (5/5 cortes no beat grid 152 BPM, breath gap no drop, zero SFX no lockup)
- [x] 8. One surprise (`VP9 / OPUS` quebrado → `QuickTime Ready` e `Salvo em Fotos`)
- [x] 9. Optics (`Camera` 3D com `zoom`/`rx`, `IsoFloor`, `DiveInto`)
- [x] 10. Bespoke joins (`WindowOpen` do tile, `DiveInto` da miniatura do Fotos)
