# Atalho para iPhone (a-Shell mini + yt-dlp)

> **Usuário comum?** Instale com 1 toque via iCloud (**[Português (BR)](https://www.icloud.com/shortcuts/c0281353cdfe4487aee1ec6056aac60a)** | **[English](https://www.icloud.com/shortcuts/9d58f7b75fea4d3390bd137b1a0ca8eb)**), leia o guia em **[README.md](../README.md)** / **[README.pt-BR.md](../README.pt-BR.md)** ou baixe os arquivos `.shortcut` em **[Releases](https://github.com/v1ktxrr/DropTape/releases/latest)**.

Frente mobile do projeto para baixar vídeos e áudios diretamente pelo menu **Compartilhar** (Share Sheet) do iPhone com arquitetura híbrida sem servidor:

- **X/Twitter, TikTok e Reddit (vídeos, fotos e slideshows):** baixam **100% em segundo plano** pelo próprio app Atalhos (carregando na Ilha Dinâmica/topo da tela, sem abrir o `a-Shell mini`) e salvam direto no app **Fotos**.
- **YouTube, Instagram (Reels, fotos e carrosséis), Facebook (Reels, vídeos e fotos) e 1000+ outros sites:** acionam o `yt-dlp` + `ffmpeg` localmente no **a-Shell mini**, com fallback automático e conversão para H.264 (`h264_videotoolbox`) + AAC compatível com o app **Fotos**.

## Pré-requisitos no iPhone

1. Instale o aplicativo gratuito **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** na App Store.
2. Abra o **a-Shell mini** uma vez após instalar para inicializar o sandbox.

## Como gerar e instalar no iPhone

No Mac, gere os arquivos `.shortcut` assinados (PT-BR e EN):

```bash
python3 ios-shortcut/scripts/build_shortcut.py --name DropTape --all-langs
```

Ou gere apenas um idioma (`--lang pt` ou `--lang en`) e, se quiser, um nome personalizado (`--name`):

```bash
python3 ios-shortcut/scripts/build_shortcut.py --name MeuNome --lang pt
```

Os arquivos prontos ficarão em `ios-shortcut/dist/DropTape.shortcut` (PT-BR) e `ios-shortcut/dist/DropTape-EN.shortcut` (Inglês).

1. Envie o arquivo `.shortcut` para o iPhone via **AirDrop** ou **iCloud Drive**.
2. Toque no arquivo no iPhone e clique em **Adicionar Atalho** — na tela de boas-vindas, escolha se prefere **perguntar qualidade sempre** ou ativar o **Modo 1-Toque** (digite `1` para baixar vídeo direto na melhor qualidade sem menu).
3. Na primeira execução para YouTube/Instagram, o script prepara automaticamente `yt-dlp`, `yt-dlp-ejs`, `yt-dlp-apple-webkit-jsi` e `mutagen` dentro do `a-Shell mini` (ou exibe um botão direto para a App Store caso o `a-Shell mini` ainda não esteja instalado).
4. Quando o iOS pedir permissão para salvar no **Fotos**, **Arquivos** e retornar ao app **Atalhos**, toque em **Sempre Permitir**.

## Como usar no iPhone

- **Pelo botão Compartilhar (YouTube, Instagram, TikTok, X, Reddit, Safari, etc.):** toque em **Compartilhar** → selecione **DropTape** → escolha no menu enxuto:
  - `🎬 Baixar Vídeo (Melhor)`
  - `📱 Vídeo Leve (720p)`
  - `🎵 Só Áudio (MP3)`
  - `⚙️ Mais opções...` (`1080p`, `M4A Apple`, `Atualizar motor (yt-dlp)`, `Verificar atualização`, `Instalar a-Shell mini`)
- **Direto pelo app Atalhos (sem link copiado):** abre um menu amigável com **Colar link**, **Preparar / Atualizar motor**, **Verificar atualização** (checa novas releases no GitHub) e **Como usar**.

### Onde os arquivos são salvos

- **Vídeos, fotos e carrosséis:** salvos diretamente no app **Fotos** (vídeos já convertidos para MP4 H.264/HEVC `hvc1` + AAC e imagens `.webp` convertidas para `.jpg` quando necessário).
- **Áudios (`M4A` / `MP3`):** abre o seletor do app **Arquivos** para você escolher a pasta de destino.

### Reels privados, Facebook privado e limitações no iOS

- **Reels/posts restritos do Instagram e posts/vídeos privados do Facebook:** caso algum link exija sessão logada, exporte seus cookies no formato Netscape (`cookies.txt`) e salve em **Arquivos → No Meu iPhone → a-Shell mini → cookies.txt**; o `DropTape` passa a usar a sessão automaticamente.
- **Status do WhatsApp:** não é suportado pelo Atalhos no iOS porque o WhatsApp não gera links compartilháveis para Status e o sistema bloqueia acesso de outros apps ao armazenamento interno do WhatsApp.

## Estrutura

- `src/downloader.py` — motor Python embutido dentro do atalho e gravado automaticamente no `a-Shell mini` como `droptape_ios.py`.
- `scripts/build_shortcut.py` — constrói o `.plist` binário do Apple Shortcuts e assina com `shortcuts sign --mode anyone`.
- `tests/` — testes unitários e de integração (`python3 -m unittest discover -s ios-shortcut/tests -v`).
