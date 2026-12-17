# Atalho para iPhone (a-Shell mini + yt-dlp)

> **Usuário comum?** Instale com 1 toque pelo **[Link do iCloud Shortcuts](https://www.icloud.com/shortcuts/90d688a096644a98b539c665b00bcead)** ou veja o guia passo a passo em **[README.md](../README.md)** (English) / **[README.pt-BR.md](../README.pt-BR.md)** (Português) e o arquivo `DropTape.shortcut` em **[Releases](https://github.com/v1ktxrr/DropTape/releases/latest)**.

Frente mobile do projeto para baixar vídeos e áudios diretamente pelo menu **Compartilhar** (Share Sheet) do iPhone com arquitetura híbrida sem servidor:

- **X/Twitter, TikTok e Reddit (vídeos, fotos e slideshows):** baixam **100% em segundo plano** pelo próprio app Atalhos (carregando na Ilha Dinâmica/topo da tela, sem abrir o `a-Shell mini`) e salvam direto no app **Fotos**.
- **YouTube, Instagram (Reels, fotos e carrosséis), Facebook (Reels, vídeos e fotos) e 1000+ outros sites:** acionam o `yt-dlp` + `ffmpeg` localmente no **a-Shell mini**, com fallback automático e conversão para H.264 (`h264_videotoolbox`) + AAC compatível com o app **Fotos**.

## Pré-requisitos no iPhone

1. Instale o aplicativo gratuito **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** na App Store.
2. Abra o **a-Shell mini** uma vez após instalar para inicializar o sandbox.

## Como gerar e instalar no iPhone

No Mac, gere o arquivo `.shortcut` assinado:

```bash
python3 ios-shortcut/scripts/build_shortcut.py --name DropTape
```

> Para gerar com outro nome (que também será exibido no Share Sheet do iPhone), basta trocar o parâmetro `--name`, por exemplo:
> ```bash
> python3 ios-shortcut/scripts/build_shortcut.py --name MeuNome
> ```

O arquivo pronto ficará em `ios-shortcut/dist/<Nome>.shortcut`.

1. Envie o arquivo `.shortcut` para o iPhone via **AirDrop** ou **iCloud Drive**.
2. Toque no arquivo no iPhone e clique em **Adicionar Atalho**.
3. Na primeira execução, escolha **Atualizar / Instalar motor (yt-dlp)** (ou compartilhe qualquer link direto) para que o script instale automaticamente `yt-dlp`, `yt-dlp-ejs`, `yt-dlp-apple-webkit-jsi` e `mutagen` dentro do `a-Shell mini`.
4. Quando o iOS pedir permissão para salvar no **Fotos**, **Arquivos** e retornar ao app **Atalhos**, toque em **Sempre Permitir**.

## Como usar no iPhone

- **Pelo botão Compartilhar (YouTube, Instagram, TikTok, X, Reddit, Safari, etc.):** toque em **Compartilhar** → selecione **DropTape** (ou o nome escolhido no `--name`) → escolha o preset:
  - `Melhor qualidade (Vídeo / Foto)`
  - `Vídeo — 1080p`
  - `Vídeo — 720p`
  - `Só Áudio — M4A`
  - `Só Áudio — MP3`
  - `Atualizar motor (yt-dlp)`
- **Sem abrir o menu de compartilhamento:** copie o link e execute o atalho direto pelo app **Atalhos** (ele lê a Área de Transferência automaticamente).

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
