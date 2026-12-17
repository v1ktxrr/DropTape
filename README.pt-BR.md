<div align="center">

<img src="assets/docs/droptape-banner.png" alt="DropTape — Baixar Vídeos, Áudios e Fotos Grátis no iPhone, Mac, Windows e Linux" width="100%" />

<p>
  <strong>🇧🇷 Português (Brasil)</strong> &nbsp;|&nbsp; <a href="./README.md">🇺🇸 Read in English</a>
</p>

<p>
  <a href="https://github.com/v1ktxrr/DropTape/releases/latest">
    <img src="https://img.shields.io/badge/Versão-v1.2.0-FF2480?style=for-the-badge" alt="Versão v1.2.0" />
  </a>
  <img src="https://img.shields.io/badge/Plataformas-iPhone%20%C2%B7%20Mac%20%C2%B7%20Windows%20%C2%B7%20Linux-00F0FF?style=for-the-badge" alt="Plataformas: iPhone, Mac, Windows e Linux" />
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/Licença-MIT-00E5A0?style=for-the-badge" alt="Licença MIT" />
  </a>
  <img src="https://img.shields.io/badge/Motor-yt--dlp%20%2B%20FFmpeg-FF6600?style=for-the-badge" alt="Motor yt-dlp e FFmpeg" />
</p>

<h1>DropTape — Baixar Vídeos, Áudios e Fotos Grátis no iPhone, Mac, Windows e Linux (Sem Anúncios)</h1>

<p>
  Baixe vídeos, Reels, fotos, carrosséis e áudios em MP3/M4A do <strong>YouTube, Instagram, TikTok, X (Twitter), Facebook, Reddit e mais de 1.000 sites</strong>.<br />
  <strong>Sem anúncios. Sem marca d'água. Sem sites suspeitos. Tudo 100% local no seu aparelho.</strong>
</p>

<p>
  <a href="https://www.icloud.com/shortcuts/c0281353cdfe4487aee1ec6056aac60a"><strong>📱 Instalar no iPhone (PT-BR · 1 toque)</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="https://www.icloud.com/shortcuts/9d58f7b75fea4d3390bd137b1a0ca8eb"><strong>🇺🇸 English Shortcut</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#-tutorial-para-computador-mac-windows-e-linux"><strong>💻 Instalar no Mac / Windows / Linux</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="https://github.com/v1ktxrr/DropTape/releases/latest"><strong>⬇️ Release v1.2.0</strong></a>
</p>

</div>

---

## Por que usar o DropTape?

A maioria dos sites para baixar vídeo da internet é cheia de pop-ups, botões falsos, limite de qualidade ou marca d'água — além de mandar os seus links para servidores desconhecidos.

O **DropTape roda 100% localmente no seu iPhone, Mac, Windows ou Linux** usando [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) e [`FFmpeg`](https://ffmpeg.org/):

- **Pronto para Apple Fotos, QuickTime e editores:** Converte automaticamente vídeos incompatíveis (`VP9`, `AV1`, `Opus` ou HEVC `hev1`) para **`.mp4` em H.264 / HEVC (`hvc1`) + AAC**, abrindo sem tela preta ou falta de áudio no **Fotos do iPhone**, **QuickTime Player**, Premiere, Final Cut e CapCut.
- **Sem marca d'água e na máxima qualidade:** Baixe vídeos em **4K / 1080p**, carrosséis inteiros de fotos ou extraia o áudio em **MP3 / M4A**.
- **Rápido e silencioso no iPhone:** Links do X (Twitter), TikTok e Reddit baixam direto em segundo plano pelo menu **Compartilhar**, sem precisar trocar de aplicativo.
- **Suporte a conteúdo logado/privado:** Use a sessão do seu navegador no computador (ou `cookies.txt` opcional no iPhone) quando o post exigir login.

---

## Plataformas Suportadas

| Plataforma | Vídeos e Reels | Fotos e Carrosséis | Áudio (MP3 / M4A) | Observações |
|---|:---:|:---:|:---:|---|
| **YouTube** | ✅ | — | ✅ | Até 4K / 1080p com resolução automática de proteção JS |
| **Instagram** | ✅ | ✅ | ✅ | Reels, posts e carrosséis mistos *(Stories previsto para v2)* |
| **TikTok** | ✅ | ✅ | ✅ | Vídeos sem marca d'água e carrosséis; download silencioso no iPhone |
| **X (Twitter)** | ✅ | ✅ | ✅ | Vídeos e imagens; download silencioso no iPhone |
| **Facebook** | ✅ | ✅ | ✅ | Reels, vídeos e fotos públicas |
| **Reddit** | ✅ | — | ✅ | Vídeos já combinados com áudio; download silencioso no iPhone |
| **1.000+ Sites** | ✅ | — | ✅ | Via `yt-dlp` + detector universal de streams HLS/DASH/MP4 no computador |

---

## Visual do DropTape

<div align="center">
  <img src="assets/docs/extension-popup-preview.png" alt="Preview da extensão DropTape para Chrome no Mac" width="420" />
</div>

O DropTape segue a identidade visual **Arcade Tape Deck** (Pixel Art Synthwave). Você pode conferir os tokens em [DESIGN.md](./DESIGN.md) ou abrir o brandbook offline em [brand/brandbook.html](./brand/brandbook.html).

---

## 📱 Tutorial para iPhone (Sem Precisar de PC)

Baixe vídeos e fotos direto pelo botão **Compartilhar** dentro do YouTube, Instagram, TikTok, X, Facebook, Reddit ou Safari — com instalação em 1 toque pelo iCloud.

### O que você precisa (tudo gratuito)

1. O aplicativo nativo **Atalhos** (já vem instalado no iPhone).
2. O aplicativo **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** na App Store (terminal gratuito e open-source que roda o `yt-dlp` e o `FFmpeg` localmente dentro do iPhone).

### Passo a passo para instalar

1. **Instale e abra o `a-Shell mini` uma vez:**
   - Baixe o **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** na App Store.
   - Abra o app **uma única vez** após instalar (espere alguns segundos para ele inicializar as pastas internas) e pode fechar.
2. **Adicione o atalho DropTape (1 toque via iCloud):**
   - **Português (Brasil):** Toque em **[Instalar DropTape via iCloud](https://www.icloud.com/shortcuts/c0281353cdfe4487aee1ec6056aac60a)** → **Obter Atalho** → **Adicionar Atalho**.
   - **English:** Toque em **[Install DropTape-EN via iCloud](https://www.icloud.com/shortcuts/9d58f7b75fea4d3390bd137b1a0ca8eb)** → **Add Shortcut**.
   - Ao adicionar, o iPhone pergunta como você prefere usar: deixe o padrão para escolher a qualidade sempre, ou digite **`1`** para ativar o **Modo 1-Toque** (baixa vídeo direto na melhor qualidade sem menu).
   - *(Prefere instalar pelo arquivo offline? Baixe `DropTape.shortcut` ou `DropTape-EN.shortcut` em [GitHub Releases](https://github.com/v1ktxrr/DropTape/releases/latest).)*
3. **Configuração inicial (apenas na 1ª vez):**
   - Abra o app **Atalhos** e toque em **DropTape** → escolha **`🛠️ Preparar / Atualizar motor`** (ou compartilhe qualquer link direto; ele instala o `yt-dlp` e os módulos dentro do `a-Shell mini` sozinho).
   - Sempre que o iPhone pedir permissão para salvar no **Fotos**, acessar **Arquivos** ou voltar para o app **Atalhos**, toque em **Sempre Permitir**.

### Como usar no dia a dia no iPhone

- **Pelo botão Compartilhar (mais prático):** Toque em **Compartilhar** em qualquer vídeo ou post → selecione **DropTape** → escolha no menu enxuto:
  - `🎬 Baixar Vídeo (Melhor)` — Máxima qualidade ou todas as fotos do carrossel
  - `📱 Vídeo Leve (720p)` — Arquivo compacto
  - `🎵 Só Áudio (MP3)` — Áudio MP3 universal
  - `⚙️ Mais opções...` — Full HD (`1080p`), Áudio `M4A` Apple, `Atualizar motor (yt-dlp)`, `Verificar atualização` (checa novas versões no GitHub) e `Instalar a-Shell mini`
- **Pelo app Atalhos (sem link copiado):** Toque em **DropTape** para abrir o menu inicial com **`📋 Colar link`**, **`🛠️ Preparar / Atualizar motor`**, **`🔄 Verificar atualização`**, **`📲 Instalar a-Shell mini`** e **`❓ Como usar`**. (Se você já tiver copiado um link, ele lê da Área de Transferência sozinho.)

### Onde os arquivos ficam salvos?

- **Vídeos, Reels, Fotos e Carrosséis:** Salvos direto na sua galeria do app **Fotos**.
- **Áudios (`M4A` / `MP3`):** Abre o app **Arquivos** para você escolher a pasta onde quer guardar.

<details>
<summary><strong>Opcional: Baixar posts privados no Instagram/Facebook (+ aviso sobre Status do WhatsApp)</strong></summary>

- **Links restritos ou que exigem login no Instagram/Facebook:** Exporte seus cookies no formato Netscape (`cookies.txt`) e salve em **`Arquivos → No Meu iPhone → a-Shell mini → cookies.txt`**. O DropTape passa a usar sua sessão automaticamente.
- **Status do WhatsApp:** Não é suportado no iOS porque o WhatsApp não gera links compartilháveis para Status e o sistema do iPhone bloqueia acesso externo aos arquivos internos do WhatsApp.

</details>

---

## 💻 Tutorial para Computador (Mac, Windows e Linux)

Funciona em **Google Chrome, Brave, Edge, Arc, Chromium, Vivaldi e Opera** no **macOS** (Apple Silicon e Intel), **Windows 10/11** e **Linux**.

### Passo 1: Baixar o DropTape

1. Baixe **`DropTape-Desktop-v1.2.0.zip`** em **[GitHub Releases (Última versão)](https://github.com/v1ktxrr/DropTape/releases/latest)** e extraia (ou clone este repositório).
2. Mova a pasta **`DropTape`** para um lugar fixo (por exemplo, `Documentos/DropTape`). **Não apague essa pasta**, pois o navegador carrega a extensão direto dela.

### Passo 2: Instalar as dependências (`Python 3`, `yt-dlp` e `FFmpeg`) — só na 1ª vez

#### macOS (Homebrew)
Abra o app **Terminal** (`Cmd + Espaço` → digite `Terminal` → `Enter`) e rode:

```bash
brew install yt-dlp ffmpeg
```

<details>
<summary>Não tem Homebrew instalado? Clique aqui para ver o comando único</summary>

Cole o comando abaixo no Terminal, aperte `Enter` e siga as instruções na tela (ao digitar a senha do Mac, os caracteres não aparecem mesmo):

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Depois, instale as dependências:

```bash
brew install yt-dlp ffmpeg
```

</details>

#### Windows 10 / 11 (`winget`)
Abra o **PowerShell** ou **Windows Terminal** e rode:

```powershell
winget install Python.Python.3.12 yt-dlp.yt-dlp Gyan.FFmpeg
```

*(Feche e abra o terminal depois da instalação para o `python`, `yt-dlp` e `ffmpeg` entrarem no `PATH`.)*

#### Linux (Debian/Ubuntu, Fedora, Arch)
Garanta que `python3`, `yt-dlp` e `ffmpeg` estejam instalados:

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y python3 yt-dlp ffmpeg

# Fedora
sudo dnf install -y python3 yt-dlp ffmpeg

# Arch Linux
sudo pacman -S python yt-dlp ffmpeg
```

*(Se sua distro tiver um `yt-dlp` antigo, instale a versão mais nova com `pipx install yt-dlp` ou `python3 -m pip install --user -U yt-dlp`.)*

### Passo 3: Carregar a extensão no navegador

1. Abra **`chrome://extensions`** no Google Chrome (ou `brave://extensions`, `edge://extensions`, `vivaldi://extensions` ou extensões do Arc).
2. Ative o **Modo do desenvolvedor** no canto superior direito.
3. Clique em **Carregar sem compactação** e selecione a pasta **`extension/`** que está dentro da sua pasta `DropTape`.
4. Fixe o ícone do **DropTape** na barra do navegador para facilitar o acesso.

### Passo 4: Conectar o motor local

- **macOS e Linux:** No Terminal, entre na pasta `DropTape` e rode:

  ```bash
  ./install.sh
  ```

- **Windows:** Dê dois cliques em **`install.bat`** dentro da pasta `DropTape` (ou execute `.\install.bat` no PowerShell / Prompt de Comando).

Pronto! O instalador encontra o ID da extensão automaticamente nos navegadores Chromium instalados, configura o conector em `~/.droptape/` e não deixa nenhum servidor pesado rodando em segundo plano.

### Como usar no dia a dia no computador

- **Em sites comuns (YouTube, Instagram, TikTok, etc.):** Abra o vídeo, clique no ícone do **DropTape**, escolha o preset (**Máxima**, **1080p Edit**, **720p Leve** ou **Só áudio**) e clique em **Baixar vídeo**.
- **Vídeos privados ou logados:** Deixe **Usar sessão do navegador** ativado (já vem ligado automaticamente para Instagram, Facebook, X, TikTok e LinkedIn).
- **Players escondidos em qualquer site:** O sniffer integrado lista streams `.m3u8`, `.mpd` e `.mp4` em **Mídias detectadas na aba** — basta clicar no item e baixar.
- **Botão direito:** Clique com o botão direito em qualquer página, link ou vídeo e escolha **Baixar com DropTape (Máxima)** ou **Baixar áudio MP3 com DropTape**.

Para desinstalar o conector a qualquer momento, rode `./uninstall.sh` (macOS/Linux) ou `uninstall.bat` (Windows) dentro da pasta `DropTape`.

---

## Perguntas Frequentes (FAQ)

<details>
<summary><strong>O DropTape é seguro? Meus links vão para algum servidor?</strong></summary>

Sim, é 100% privado. O DropTape não tem anúncios, rastreamento nem servidor externo. Tudo roda direto no seu aparelho (`a-Shell mini` no iPhone ou `yt-dlp` + `FFmpeg` no computador). No navegador, cookies só são usados sob demanda em arquivo temporário (com permissão restrita `0600` em sistemas POSIX) e apagados logo após o download.

</details>

<details>
<summary><strong>Por que os vídeos do Instagram e YouTube sempre funcionam no QuickTime e no Fotos?</strong></summary>

Várias redes entregam vídeo em `VP9`, `AV1`, `Opus` ou HEVC `hev1`, formatos que costumam dar erro ou ficar sem imagem/áudio em apps da Apple. O DropTape verifica o arquivo baixado com `ffprobe` e converte automaticamente apenas as trilhas incompatíveis para H.264/HEVC (`hvc1`) + AAC com `faststart`, sem mexer em vídeos que já são compatíveis.

</details>

<details>
<summary><strong>Um site parou de baixar depois de mudar o player. O que fazer?</strong></summary>

As redes sociais mudam seus players com frequência. Atualizar o `yt-dlp` resolve na maioria dos casos:
- **No iPhone:** Execute o atalho e escolha **`⚙️ Mais opções...` → `🛠️ Atualizar motor (yt-dlp)`** (ou **`🔄 Verificar atualização`**).
- **No Mac:** Rode `brew upgrade yt-dlp` no Terminal.
- **No Windows:** Rode `winget upgrade yt-dlp.yt-dlp` no PowerShell.
- **No Linux:** Rode `yt-dlp -U` (ou atualize via `apt` / `pipx`).

</details>

<details>
<summary><strong>Funciona no Windows, Linux ou baixa Stories do Instagram?</strong></summary>

- **Windows e Linux:** Sim! Tanto o Windows (via `install.bat` / `install.ps1`) quanto o Linux (via `./install.sh`) são suportados para Chrome, Brave, Edge, Chromium, Vivaldi, Arc e Opera.
- **Stories do Instagram:** Planejado para uma futura versão `v2`.

</details>

---

## Para Desenvolvedores

<details>
<summary>Estrutura do repositório, build personalizado do atalho e testes</summary>

```text
DropTape/
├── extension/       # Extensão Chrome MV3 (popup, service worker, detector de mídia)
├── native-host/     # Host Python Native Messaging (com.droptape.host) + testes
├── ios-shortcut/    # Gerador do atalho (build_shortcut.py), motor Python iOS e testes
├── assets/brand/    # Logos e ícones pixel-art oficiais
├── brand/           # Brandbook interativo offline (brand/brandbook.html)
├── DESIGN.md        # Tokens e especificação visual Arcade Tape Deck
├── install.sh       # Instalador automático do Native Messaging (macOS e Linux)
├── uninstall.sh     # Desinstalador do Native Messaging (macOS e Linux)
├── install.bat      # Launcher do instalador Windows (chama install.ps1)
├── install.ps1      # Instalador automático do Native Messaging para Windows
├── uninstall.bat    # Launcher do desinstalador Windows
└── uninstall.ps1    # Desinstalador do Native Messaging e Registro no Windows
```

Gerar o atalho iOS com outro nome no macOS:

```bash
python3 ios-shortcut/scripts/build_shortcut.py --name MeuNome
```

Rodar todos os testes e checagens de sintaxe:

```bash
python3 -m unittest discover -s ios-shortcut/tests -v
python3 -m unittest discover -s native-host -p "test_*.py" -v
node --check extension/background/service-worker.js extension/content/detector.js extension/popup/popup.js
```

</details>

---

## Aviso Legal e Licença

O DropTape foi criado exclusivamente para uso pessoal, backup de conteúdos próprios ou download de mídias que você tem permissão para salvar. O usuário é responsável por respeitar os termos de uso e direitos autorais de cada plataforma.

Distribuído sob a [Licença MIT](./LICENSE) &bull; Criado por [@v1ktxrr](https://github.com/v1ktxrr).
