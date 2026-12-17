<div align="center">

<img src="assets/docs/droptape-banner.png" alt="DropTape — Free Video, Audio and Photo Downloader for iPhone, Mac, Windows and Linux" width="100%" />

<p>
  <strong>🇺🇸 English</strong> &nbsp;|&nbsp; <a href="./README.pt-BR.md">🇧🇷 Leia em Português (Brasil)</a>
</p>

<p>
  <a href="https://github.com/v1ktxrr/DropTape/releases/latest">
    <img src="https://img.shields.io/badge/Release-v1.2.0-FF2480?style=for-the-badge" alt="Release v1.2.0" />
  </a>
  <img src="https://img.shields.io/badge/Platforms-iPhone%20%C2%B7%20Mac%20%C2%B7%20Windows%20%C2%B7%20Linux-00F0FF?style=for-the-badge" alt="Platforms: iPhone, Mac, Windows and Linux" />
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-00E5A0?style=for-the-badge" alt="MIT License" />
  </a>
  <img src="https://img.shields.io/badge/Engine-yt--dlp%20%2B%20FFmpeg-FF6600?style=for-the-badge" alt="Powered by yt-dlp and FFmpeg" />
</p>

<h1>DropTape — Free Video, Audio &amp; Photo Downloader for iPhone, Mac, Windows &amp; Linux</h1>

<p>
  Save videos, Reels, photo carousels, and MP3/M4A audio from <strong>YouTube, Instagram, TikTok, X (Twitter), Facebook, Reddit, and 1,000+ websites</strong>.<br />
  <strong>Zero ads. Zero watermarks. Zero shady websites. 100% local on your device.</strong>
</p>

<p>
  <a href="https://www.icloud.com/shortcuts/9d58f7b75fea4d3390bd137b1a0ca8eb"><strong>📱 Install on iPhone (EN · 1-Tap iCloud)</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="https://www.icloud.com/shortcuts/c0281353cdfe4487aee1ec6056aac60a"><strong>🇧🇷 Atalho iPhone (PT-BR)</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#-desktop-tutorial-mac-windows-linux"><strong>💻 Install on Mac / Windows / Linux</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="https://github.com/v1ktxrr/DropTape/releases/latest"><strong>⬇️ v1.2.0 Release</strong></a>
</p>

</div>

---

## Why DropTape?

Most online video downloaders are full of pop-up ads, fake download buttons, quality caps, or watermarks — and many send your links to unknown third-party servers.

**DropTape runs 100% locally on your iPhone, Mac, Windows, or Linux PC** using [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) and [`FFmpeg`](https://ffmpeg.org/):

- **Apple Photos & QuickTime Ready:** Automatically converts incompatible codecs (`VP9`, `AV1`, `Opus`, or `hev1` HEVC) into clean **H.264 / HEVC (`hvc1`) + AAC `.mp4`** files so every video opens and plays smoothly in **Apple Photos**, **QuickTime Player**, and video editors like Premiere, Final Cut, and CapCut.
- **No Watermarks & High Quality:** Downloads up to **4K / 1080p** video, photo carousels, or clean **MP3 / M4A** audio.
- **Silent Fast-Paths on iPhone:** X (Twitter), TikTok, and Reddit download quietly in the background directly from the Share Sheet without switching apps.
- **Private & Logged-In Content Support:** Use your browser session on Desktop (or an optional `cookies.txt` on iPhone) when a post requires an account.

---

## Supported Platforms

| Platform | Videos & Reels | Photos & Carousels | Audio (MP3 / M4A) | Notes |
|---|:---:|:---:|:---:|---|
| **YouTube** | ✅ | — | ✅ | Up to 4K / 1080p + JavaScript challenge support |
| **Instagram** | ✅ | ✅ | ✅ | Reels, posts & mixed carousels *(Stories planned for v2)* |
| **TikTok** | ✅ | ✅ | ✅ | Videos & slideshows; silent background download on iPhone |
| **X (Twitter)** | ✅ | ✅ | ✅ | Videos & photos; silent background download on iPhone |
| **Facebook** | ✅ | ✅ | ✅ | Reels, videos & public photos |
| **Reddit** | ✅ | — | ✅ | Videos with audio merged; silent background download on iPhone |
| **1,000+ Websites** | ✅ | — | ✅ | Powered by `yt-dlp` + universal browser stream sniffer on Desktop (HLS/DASH/MP4) |

---

## Preview

<div align="center">
  <img src="assets/docs/extension-popup-preview.png" alt="DropTape Chrome Extension Popup Preview" width="420" />
</div>

DropTape uses the **Arcade Tape Deck** pixel-art synthwave design system. You can inspect the design tokens in [DESIGN.md](./DESIGN.md) or open [brand/brandbook.html](./brand/brandbook.html) locally in your browser.

---

## 📱 iPhone Tutorial (No Computer Needed)

Use DropTape directly from the iOS **Share** button inside YouTube, Instagram, TikTok, X, Facebook, Reddit, or Safari — install in 1 tap via iCloud Shortcuts.

### What You Need (Both Free)

1. The built-in Apple **Shortcuts** app (already installed on iPhone).
2. **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** from the App Store (free, open-source local terminal that runs `yt-dlp` and `FFmpeg` offline inside your iPhone).

### Step-by-Step Setup

1. **Install and initialize `a-Shell mini`:**
   - Download **[a-Shell mini](https://apps.apple.com/app/a-shell-mini/id1543537943)** from the App Store.
   - Open it **once** and wait a few seconds so iOS creates its local workspace folder, then close it.
2. **Add the DropTape Shortcut (1-Tap iCloud Install):**
   - **English:** Tap **[Install DropTape-EN via iCloud](https://www.icloud.com/shortcuts/9d58f7b75fea4d3390bd137b1a0ca8eb)** → **Get Shortcut** → **Add Shortcut**.
   - **Português (Brasil):** Tap **[Instalar DropTape via iCloud](https://www.icloud.com/shortcuts/c0281353cdfe4487aee1ec6056aac60a)** → **Add Shortcut**.
   - During setup, iOS asks how you want DropTape to behave: leave the default to pick quality every time, or type **`1`** for **1-Tap Mode** (saves best-quality video immediately with no menu).
   - *(Prefer offline file install? Download `DropTape-EN.shortcut` or `DropTape.shortcut` directly from [GitHub Releases](https://github.com/v1ktxrr/DropTape/releases/latest).)*
3. **First-time engine setup (one-time only):**
   - Open the **Shortcuts** app and tap **DropTape** → choose **`🛠️ Setup / Update engine`** (or share any video link directly; it installs `yt-dlp` and helper modules inside `a-Shell mini` automatically).
   - Whenever iOS asks for permission (saving to **Photos**, accessing **Files**, or returning to **Shortcuts**), tap **Always Allow**.

### How to Use DropTape on iPhone

- **From any app (Recommended):** Tap the **Share** button → scroll down and tap **DropTape** → pick from the clean menu:
  - `🎬 Download Video (Best)` — Best available quality + photos/carousels
  - `📱 Compact Video (720p)` — Smaller file size
  - `🎵 Audio Only (MP3)` — Universal MP3 audio
  - `⚙️ More options...` — Full HD (`1080p`), Apple `M4A` audio, `Update engine (yt-dlp)`, `Check for updates` (checks GitHub Releases), and `Install a-Shell mini`
- **From the Shortcuts app (no link copied yet):** Tap **DropTape** to open the Home Menu with **`📋 Paste link`**, **`🛠️ Setup / Update engine`**, **`🔄 Check for updates`**, **`📲 Install a-Shell mini`**, and **`❓ How to use`**. (If you already copied a link, it detects your clipboard automatically.)

### Where Are Files Saved on iPhone?

- **Videos, Reels, Photos & Carousels:** Saved straight to your **Apple Photos** library.
- **Audio (`M4A` / `MP3`):** Opens the **Files** picker so you can save to iCloud Drive or **On My iPhone**.

<details>
<summary><strong>Optional: Downloading private Instagram or Facebook posts on iPhone (+ WhatsApp note)</strong></summary>

- **Restricted / logged-in Instagram or Facebook links:** Export your browser cookies in Netscape format (`cookies.txt`) and save the file at **`Files → On My iPhone → a-Shell mini → cookies.txt`**. DropTape detects it automatically.
- **WhatsApp Status:** Not supported on iOS because WhatsApp does not generate shareable URLs for Status updates and iOS blocks external apps from reading WhatsApp's private container.

</details>

---

## 💻 Desktop Tutorial (Mac, Windows, Linux)

Works on **Google Chrome, Brave, Edge, Arc, Chromium, Vivaldi, and Opera** across **macOS** (Apple Silicon & Intel), **Windows 10/11**, and **Linux**.

### Step 1: Download DropTape

1. Download **`DropTape-Desktop-v1.2.0.zip`** from **[GitHub Releases (Latest)](https://github.com/v1ktxrr/DropTape/releases/latest)** and extract it (or clone this repository).
2. Move the **`DropTape`** folder to a permanent location (for example, `Documents/DropTape`). **Do not delete this folder** — your browser loads the extension directly from it.

### Step 2: Install Dependencies (`Python 3`, `yt-dlp`, and `FFmpeg`) — One-Time Setup

#### macOS (Homebrew)
Open **Terminal** (`Cmd + Space` → `Terminal`) and run:

```bash
brew install yt-dlp ffmpeg
```

<details>
<summary>Don't have Homebrew yet? Click here for the 1-line install command</summary>

Paste this in Terminal, press `Enter`, and follow the on-screen prompts (macOS password won't show characters as you type):

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Then run:

```bash
brew install yt-dlp ffmpeg
```

</details>

#### Windows 10 / 11 (`winget`)
Open **PowerShell** or **Windows Terminal** and run:

```powershell
winget install Python.Python.3.12 yt-dlp.yt-dlp Gyan.FFmpeg
```

*(Restart your terminal after installing so `python`, `yt-dlp`, and `ffmpeg` are picked up on `PATH`.)*

#### Linux (Debian/Ubuntu, Fedora, Arch)
Make sure `python3`, `yt-dlp`, and `ffmpeg` are installed:

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y python3 yt-dlp ffmpeg

# Fedora
sudo dnf install -y python3 yt-dlp ffmpeg

# Arch Linux
sudo pacman -S python yt-dlp ffmpeg
```

*(If your distro packages an older `yt-dlp`, you can install the latest version with `pipx install yt-dlp` or `python3 -m pip install --user -U yt-dlp`.)*

### Step 3: Load the Extension in Your Browser

1. Open **`chrome://extensions`** in Google Chrome (or `brave://extensions`, `edge://extensions`, `vivaldi://extensions`, or Arc's extensions page).
2. Turn on **Developer mode** (toggle in the top-right corner).
3. Click **Load unpacked** and select the **`extension/`** folder inside your `DropTape` folder.
4. Pin **DropTape** to your browser toolbar so it's always one click away.

### Step 4: Connect the Local Engine

- **macOS & Linux:** In Terminal, `cd` into your `DropTape` folder and run:

  ```bash
  ./install.sh
  ```

- **Windows:** Double-click **`install.bat`** inside the `DropTape` folder (or run `.\install.bat` in PowerShell / Command Prompt).

That's it! The installer automatically detects your DropTape extension ID across supported Chromium browsers, registers the native messaging host (`~/.droptape/`), and never leaves any background server running.

### How to Use DropTape on Desktop

- **Download from any supported page:** Open the video, click the **DropTape** icon in your toolbar, pick a preset (**Máxima**, **1080p Edit**, **720p Leve**, or **Só áudio**), and click **Baixar vídeo**.
- **Logged-in or private videos:** Keep **Usar sessão do navegador** turned on (automatically enabled for Instagram, Facebook, X, TikTok, and LinkedIn).
- **Embedded players & streams:** If a website hides its video inside a custom player, DropTape detects `.m3u8` (HLS), `.mpd` (DASH), and `.mp4` streams under **Mídias detectadas na aba** — click any stream to download it.
- **Right-click shortcut:** Right-click any page, link, or video and pick **Baixar com DropTape (Máxima)** or **Baixar áudio MP3 com DropTape**.

To uninstall the native host cleanly at any time, run `./uninstall.sh` (macOS/Linux) or `uninstall.bat` (Windows) inside the `DropTape` folder.

---

## FAQ & Troubleshooting

<details>
<summary><strong>Is DropTape safe and private?</strong></summary>

Yes. DropTape has no analytics, no telemetry, no remote backend, and no ads. All downloads and video conversions run directly on your own iPhone (`a-Shell mini` + `yt-dlp`) or computer (`yt-dlp` + `FFmpeg`). Browser cookies are only exported temporarily with `0600` permissions (on POSIX) when you enable session cookies and are deleted right after the download finishes.

</details>

<details>
<summary><strong>Why do downloaded Instagram or YouTube videos always play in QuickTime and Apple Photos?</strong></summary>

Many sites serve `VP9`, `AV1`, `Opus`, or `hev1`-tagged HEVC streams inside `.mp4` containers that Apple Photos and QuickTime cannot play natively. DropTape inspects the downloaded file with `ffprobe` and automatically converts only incompatible tracks into standard H.264/HEVC (`hvc1`) + AAC with `faststart`, leaving already-compatible files untouched.

</details>

<details>
<summary><strong>A website stopped working after an update. What should I do?</strong></summary>

Platforms regularly change their video players. Updating `yt-dlp` usually fixes it immediately:
- **On iPhone:** Run DropTape and select **`⚙️ More options...` → `🛠️ Update engine (yt-dlp)`** (or **`🔄 Check for updates`**).
- **On Mac:** Run `brew upgrade yt-dlp` in Terminal.
- **On Windows:** Run `winget upgrade yt-dlp.yt-dlp` in PowerShell.
- **On Linux:** Run `yt-dlp -U` (or upgrade via `apt` / `pipx`).

</details>

<details>
<summary><strong>Does it work on Windows, Linux, or support Instagram Stories?</strong></summary>

- **Windows & Linux:** Yes! Both Windows (via `install.bat` / `install.ps1`) and Linux (via `./install.sh`) are supported for Chrome, Brave, Edge, Chromium, Vivaldi, Arc, and Opera.
- **Instagram Stories:** Planned for a future `v2` release.

</details>

---

## For Developers

<details>
<summary>Repository structure, custom shortcut builds &amp; running tests</summary>

```text
DropTape/
├── extension/       # Chrome MV3 extension (popup, background worker, media sniffer)
├── native-host/     # Python Native Messaging host (com.droptape.host) + unit tests
├── ios-shortcut/    # Apple Shortcuts builder (build_shortcut.py), iOS Python engine & tests
├── assets/brand/    # Official pixel-art icons and logos
├── brand/           # Offline interactive brandbook (brand/brandbook.html)
├── DESIGN.md        # Arcade Tape Deck design tokens & specs
├── install.sh       # Auto-detecting Native Messaging installer (macOS & Linux)
├── uninstall.sh     # Native Messaging uninstaller (macOS & Linux)
├── install.bat      # Windows installer launcher (calls install.ps1)
├── install.ps1      # Auto-detecting Windows Native Messaging installer
├── uninstall.bat    # Windows uninstaller launcher
└── uninstall.ps1    # Windows Native Messaging & Registry uninstaller
```

Build a custom-named iOS shortcut on macOS:

```bash
python3 ios-shortcut/scripts/build_shortcut.py --name MyDownloader
```

Run all test suites and syntax checks:

```bash
python3 -m unittest discover -s ios-shortcut/tests -v
python3 -m unittest discover -s native-host -p "test_*.py" -v
node --check extension/background/service-worker.js extension/content/detector.js extension/popup/popup.js
```

</details>

---

## Disclaimer & License

DropTape is intended solely for personal use, archiving your own media, or downloading content you have permission to save. You are responsible for complying with the terms of service and copyright laws applicable to the platforms and content you access.

Released under the [MIT License](./LICENSE) &bull; Built by [@v1ktxrr](https://github.com/v1ktxrr).
