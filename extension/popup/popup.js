(() => {
  const PRESET_LABELS = {
    max: "Máxima",
    edit_1080: "1080p Edit",
    "720": "720p Leve",
    audio: "Só áudio",
    audio_mp3: "Áudio MP3",
    audio_m4a: "Áudio M4A"
  };

  const STAGE_LABELS = {
    queued: "Na fila",
    starting: "Iniciando yt-dlp...",
    retrying_auth: "Autenticando com sessão...",
    downloading: "Baixando",
    merging: "Mesclando áudio e vídeo..."
  };

  const state = {
    extensionId: "",
    platformOs: "",
    settings: {
      outputDir: "~/Downloads",
      defaultPreset: "max",
      audioFormat: "mp3",
      autoCookiesSocial: true,
      maxConcurrent: 2
    },
    queue: [],
    history: [],
    host: { connected: false, lastError: null, info: null },
    tab: { url: "", title: "", platform: { name: "Web", supported: false, needsCookies: false }, items: [] },
    selectedPreset: "max",
    pageTitle: ""
  };

  const els = {
    streamCountPill: document.getElementById("streamCountPill"),
    engineStatusPill: document.getElementById("engineStatusPill"),
    engineDot: document.getElementById("engineDot"),
    engineStatusText: document.getElementById("engineStatusText"),
    stripProgressFill: document.getElementById("stripProgressFill"),
    tabButtons: Array.from(document.querySelectorAll(".tab-btn")),
    panels: {
      capture: document.getElementById("panelCapture"),
      queue: document.getElementById("panelQueue"),
      settings: document.getElementById("panelSettings")
    },
    queueBadge: document.getElementById("queueBadge"),
    setupBanner: document.getElementById("setupBanner"),
    setupBannerDesc: document.getElementById("setupBannerDesc"),
    installCmdPreview: document.getElementById("installCmdPreview"),
    copyInstallCmdBtn: document.getElementById("copyInstallCmdBtn"),
    platformTag: document.getElementById("platformTag"),
    urlInput: document.getElementById("urlInput"),
    probeBtn: document.getElementById("probeBtn"),
    probeCard: document.getElementById("probeCard"),
    probeSkeleton: document.getElementById("probeSkeleton"),
    probeContent: document.getElementById("probeContent"),
    probeThumb: document.getElementById("probeThumb"),
    probeTitle: document.getElementById("probeTitle"),
    probeUploader: document.getElementById("probeUploader"),
    probeDuration: document.getElementById("probeDuration"),
    probeResolutions: document.getElementById("probeResolutions"),
    probeError: document.getElementById("probeError"),
    detectedSection: document.getElementById("detectedSection"),
    detectedList: document.getElementById("detectedList"),
    usePageUrlBtn: document.getElementById("usePageUrlBtn"),
    presetButtons: Array.from(document.querySelectorAll(".preset-btn")),
    audioPresetDesc: document.getElementById("audioPresetDesc"),
    cookiesToggle: document.getElementById("cookiesToggle"),
    downloadBtn: document.getElementById("downloadBtn"),
    downloadBtnLabel: document.getElementById("downloadBtnLabel"),
    captureFeedback: document.getElementById("captureFeedback"),
    activeQueueList: document.getElementById("activeQueueList"),
    emptyActiveQueue: document.getElementById("emptyActiveQueue"),
    historyList: document.getElementById("historyList"),
    emptyHistory: document.getElementById("emptyHistory"),
    clearHistoryBtn: document.getElementById("clearHistoryBtn"),
    outputDirInput: document.getElementById("outputDirInput"),
    openFolderBtn: document.getElementById("openFolderBtn"),
    defaultPresetSelect: document.getElementById("defaultPresetSelect"),
    audioFormatSelect: document.getElementById("audioFormatSelect"),
    autoCookiesToggle: document.getElementById("autoCookiesToggle"),
    exportIosCookiesBtn: document.getElementById("exportIosCookiesBtn"),
    exportCookiesFeedback: document.getElementById("exportCookiesFeedback"),
    recheckHostBtn: document.getElementById("recheckHostBtn"),
    diagYtDlp: document.getElementById("diagYtDlp"),
    diagFfmpeg: document.getElementById("diagFfmpeg"),
    diagExtId: document.getElementById("diagExtId"),
    settingsInstallCmd: document.getElementById("settingsInstallCmd"),
    copySettingsCmdBtn: document.getElementById("copySettingsCmdBtn")
  };

  function sendRuntime(message) {
    return new Promise((resolve) => {
      if (typeof chrome === "undefined" || !chrome.runtime?.sendMessage) {
        resolve({ ok: false, error: "Fora do contexto da extensão" });
        return;
      }
      chrome.runtime.sendMessage(message, (response) => {
        if (chrome.runtime.lastError) {
          resolve({ ok: false, error: chrome.runtime.lastError.message });
          return;
        }
        resolve(response || { ok: false });
      });
    });
  }

  function formatDuration(sec) {
    if (!Number.isFinite(sec) || sec <= 0) return "";
    const total = Math.floor(sec);
    const h = Math.floor(total / 3600);
    const m = Math.floor((total % 3600) / 60);
    const s = total % 60;
    if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return "";
    const units = ["B", "KB", "MB", "GB"];
    let val = bytes;
    let idx = 0;
    while (val >= 1024 && idx < units.length - 1) {
      val /= 1024;
      idx++;
    }
    return `${val.toFixed(idx === 0 ? 0 : 1)} ${units[idx]}`;
  }

  function detectFallbackPlatformOs() {
    const ua = (navigator.userAgent || "").toLowerCase();
    if (ua.includes("windows")) return "win";
    if (ua.includes("linux")) return "linux";
    if (ua.includes("mac")) return "mac";
    return "";
  }

  function installCommand() {
    return state.platformOs === "win" ? ".\\install.bat" : "./install.sh";
  }

  function ytDlpInstallHint() {
    if (state.platformOs === "win") return "winget install yt-dlp.yt-dlp";
    if (state.platformOs === "mac") return "brew install yt-dlp";
    return "sudo apt install yt-dlp (ou pipx install yt-dlp)";
  }

  function revealButtonLabel() {
    if (state.platformOs === "mac") return "Abrir no Finder";
    if (state.platformOs === "win") return "Abrir no Explorer";
    return "Abrir na pasta";
  }

  function copyWithFeedback(button, text) {
    navigator.clipboard.writeText(text).then(() => {
      const prev = button.textContent;
      button.textContent = "Copiado";
      setTimeout(() => {
        button.textContent = prev;
      }, 1400);
    }).catch(() => {});
  }

  function switchTab(tabName) {
    els.tabButtons.forEach((btn) => {
      const isTarget = btn.dataset.tab === tabName;
      btn.classList.toggle("active", isTarget);
      btn.setAttribute("aria-selected", String(isTarget));
    });
    Object.entries(els.panels).forEach(([key, panel]) => {
      panel.hidden = key !== tabName;
    });
  }

  function selectPreset(preset) {
    state.selectedPreset = preset;
    els.presetButtons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.preset === preset);
    });
    els.downloadBtnLabel.textContent = preset === "audio" ? "Baixar áudio" : "Baixar vídeo";
  }

  function renderHostStatus() {
    const { connected, info, lastError } = state.host || {};
    const cmd = installCommand();
    els.installCmdPreview.textContent = cmd;
    els.settingsInstallCmd.textContent = cmd;
    els.diagExtId.textContent = state.extensionId || "—";

    if (connected && info?.yt_dlp_available) {
      els.engineDot.className = "engine-dot ok";
      els.engineStatusText.textContent = `yt-dlp ${info.yt_dlp_version || "ativo"}`;
      els.setupBanner.hidden = true;
      els.diagYtDlp.textContent = info.yt_dlp_version || "Instalado";
      els.diagFfmpeg.textContent = info.ffmpeg_available ? "Disponível" : "Ausente";
    } else if (connected && info && !info.yt_dlp_available) {
      els.engineDot.className = "engine-dot warn";
      els.engineStatusText.textContent = "yt-dlp ausente";
      els.setupBanner.hidden = false;
      els.setupBannerDesc.textContent = `yt-dlp não encontrado no PATH. Instale com: ${ytDlpInstallHint()}`;
      els.diagYtDlp.textContent = "Não encontrado";
      els.diagFfmpeg.textContent = info.ffmpeg_available ? "Disponível" : "Ausente";
    } else {
      els.engineDot.className = "engine-dot err";
      els.engineStatusText.textContent = "Configurar host";
      els.setupBanner.hidden = false;
      els.setupBannerDesc.textContent = lastError
        ? `Erro: ${lastError}`
        : "Execute o instalador automático na pasta do projeto:";
      els.diagYtDlp.textContent = lastError ? `Erro: ${lastError}` : "Host desconectado";
      els.diagFfmpeg.textContent = "—";
    }
  }

  function renderDetectedStreams() {
    const items = state.tab?.items || [];
    const currentUrl = els.urlInput.value.trim();

    if (items.length > 0) {
      els.streamCountPill.hidden = false;
      els.streamCountPill.textContent = items.length === 1 ? "1 mídia" : `${items.length} mídias`;
      els.detectedSection.hidden = false;
      els.usePageUrlBtn.hidden = currentUrl === state.tab.url || !state.tab.url;

      els.detectedList.innerHTML = "";
      items.forEach((item) => {
        const li = document.createElement("li");
        li.className = `detected-item${currentUrl === item.url ? " selected" : ""}`;

        const left = document.createElement("div");
        left.className = "detected-left";

        const badge = document.createElement("span");
        badge.className = "kind-tag";
        badge.textContent = item.kind || "vid";

        const urlText = document.createElement("span");
        urlText.className = "detected-url";
        urlText.textContent = item.url;
        urlText.title = item.url;

        left.append(badge, urlText);

        const label = document.createElement("span");
        label.className = "mono";
        label.style.fontSize = "10.5px";
        label.style.color = "var(--text-muted)";
        label.textContent = item.label || "";

        li.append(left, label);
        li.addEventListener("click", () => {
          els.urlInput.value = item.url;
          els.platformTag.textContent = item.label || "Stream";
          renderDetectedStreams();
        });
        els.detectedList.appendChild(li);
      });
    } else {
      els.streamCountPill.hidden = true;
      els.detectedSection.hidden = true;
    }
  }

  function renderQueueAndHistory() {
    const activeCount = state.queue.length;
    if (activeCount > 0) {
      els.queueBadge.hidden = false;
      els.queueBadge.textContent = String(activeCount);
      const totalPct = state.queue.reduce((sum, item) => sum + (item.percent || 0), 0);
      const avgPct = Math.max(4, Math.min(100, totalPct / activeCount));
      els.stripProgressFill.style.width = `${avgPct}%`;
    } else {
      els.queueBadge.hidden = true;
      els.stripProgressFill.style.width = "0%";
    }

    // Active Queue
    els.activeQueueList.innerHTML = "";
    els.emptyActiveQueue.hidden = activeCount > 0;
    state.queue.forEach((item) => {
      const li = document.createElement("li");
      li.className = "queue-card";

      const top = document.createElement("div");
      top.className = "queue-top";

      const title = document.createElement("div");
      title.className = "queue-title";
      title.textContent = item.title || item.url;

      const cancelBtn = document.createElement("button");
      cancelBtn.type = "button";
      cancelBtn.className = "link-btn";
      cancelBtn.textContent = "Cancelar";
      cancelBtn.addEventListener("click", () => {
        sendRuntime({ type: "CANCEL_DOWNLOAD", id: item.id });
      });

      top.append(title, cancelBtn);

      const track = document.createElement("div");
      track.className = "progress-track";
      const fill = document.createElement("div");
      fill.className = "progress-fill";
      fill.style.width = `${Math.max(2, item.percent || 0)}%`;
      track.appendChild(fill);

      const meta = document.createElement("div");
      meta.className = "queue-meta";
      const stageSpan = document.createElement("span");
      stageSpan.textContent = `${STAGE_LABELS[item.stage] || "Baixando"} (${PRESET_LABELS[item.preset] || item.preset})`;

      const statsSpan = document.createElement("span");
      statsSpan.className = "mono";
      const statsParts = [`${(item.percent || 0).toFixed(0)}%`];
      if (item.speed) statsParts.push(item.speed);
      if (item.eta) statsParts.push(`ETA ${item.eta}`);
      statsSpan.textContent = statsParts.join("  ");

      meta.append(stageSpan, statsSpan);
      li.append(top, track, meta);
      els.activeQueueList.appendChild(li);
    });

    // History
    els.historyList.innerHTML = "";
    els.emptyHistory.hidden = state.history.length > 0;
    els.clearHistoryBtn.hidden = state.history.length === 0;

    state.history.forEach((item) => {
      const li = document.createElement("li");
      li.className = "queue-card";

      const top = document.createElement("div");
      top.className = "queue-top";

      const title = document.createElement("div");
      title.className = "queue-title";
      title.textContent = item.title || item.url;

      const status = document.createElement("span");
      status.className = `status-pill ${item.status}`;
      status.textContent =
        item.status === "done" ? "Concluído" : item.status === "cancelled" ? "Cancelado" : "Erro";

      top.append(title, status);
      li.appendChild(top);

      if (item.status === "error" && item.error) {
        const errEl = document.createElement("div");
        errEl.className = "error-detail";
        errEl.textContent = item.error;
        li.appendChild(errEl);
      }

      const meta = document.createElement("div");
      meta.className = "queue-meta";

      const infoLeft = document.createElement("span");
      infoLeft.className = "mono";
      const sizeText = item.filesize ? formatBytes(item.filesize) : "";
      infoLeft.textContent = [PRESET_LABELS[item.preset] || item.preset, sizeText].filter(Boolean).join("  ");

      const actions = document.createElement("div");
      actions.className = "queue-actions";

      if (item.status === "done" && item.filepath) {
        const revealBtn = document.createElement("button");
        revealBtn.type = "button";
        revealBtn.className = "link-btn";
        revealBtn.textContent = revealButtonLabel();
        revealBtn.addEventListener("click", () => {
          sendRuntime({ type: "REVEAL_FILE", filepath: item.filepath });
        });
        actions.appendChild(revealBtn);
      }

      if (item.status === "error" || item.status === "cancelled") {
        const retryBtn = document.createElement("button");
        retryBtn.type = "button";
        retryBtn.className = "link-btn";
        retryBtn.textContent = "Tentar de novo";
        retryBtn.addEventListener("click", () => {
          sendRuntime({ type: "RETRY_DOWNLOAD", id: item.id });
        });
        actions.appendChild(retryBtn);
      }

      meta.append(infoLeft, actions);
      li.appendChild(meta);
      els.historyList.appendChild(li);
    });
  }

  function renderSettings() {
    els.outputDirInput.value = state.settings.outputDir || "~/Downloads";
    els.defaultPresetSelect.value = state.settings.defaultPreset || "max";
    els.audioFormatSelect.value = state.settings.audioFormat || "mp3";
    els.autoCookiesToggle.checked = Boolean(state.settings.autoCookiesSocial);
    els.audioPresetDesc.textContent =
      state.settings.audioFormat === "m4a" ? "M4A (AAC) qualidade máxima" : "MP3 alta qualidade";
  }

  async function runProbe() {
    const url = els.urlInput.value.trim();
    if (!/^https?:\/\//i.test(url)) {
      els.captureFeedback.className = "feedback-line error";
      els.captureFeedback.textContent = "Cole um endereço HTTP/HTTPS válido para analisar.";
      return;
    }

    els.captureFeedback.textContent = "";
    els.probeBtn.disabled = true;
    els.probeBtn.textContent = "Analisando...";
    els.probeCard.hidden = false;
    els.probeSkeleton.hidden = false;
    els.probeContent.hidden = true;
    els.probeError.hidden = true;

    const resp = await sendRuntime({
      type: "PROBE_URL",
      url,
      useCookies: els.cookiesToggle.checked,
      referer: state.tab?.url || ""
    });

    els.probeBtn.disabled = false;
    els.probeBtn.textContent = "Analisar";
    els.probeSkeleton.hidden = true;

    if (!resp?.ok) {
      els.probeError.hidden = false;
      els.probeError.textContent = resp?.error || "Não foi possível analisar este endereço.";
      return;
    }

    state.pageTitle = resp.title || state.pageTitle;
    els.probeContent.hidden = false;
    els.probeThumb.src = resp.thumbnail || "";
    els.probeTitle.textContent = resp.title || "Vídeo encontrado";
    els.probeUploader.textContent = resp.uploader || resp.extractor || "";
    els.probeDuration.textContent = formatDuration(resp.duration);

    els.probeResolutions.innerHTML = "";
    (resp.resolutions || []).slice(0, 6).forEach((height) => {
      const chip = document.createElement("span");
      chip.className = "res-chip";
      chip.textContent = `${height}p`;
      els.probeResolutions.appendChild(chip);
    });
  }

  async function startDownload() {
    const url = els.urlInput.value.trim();
    if (!/^https?:\/\//i.test(url)) {
      els.captureFeedback.className = "feedback-line error";
      els.captureFeedback.textContent = "Informe uma URL válida antes de baixar.";
      return;
    }

    els.downloadBtn.disabled = true;
    els.captureFeedback.className = "feedback-line";
    els.captureFeedback.textContent = "Adicionando à fila...";

    const resp = await sendRuntime({
      type: "START_DOWNLOAD",
      url,
      title: els.probeTitle.textContent || state.pageTitle || url,
      preset: state.selectedPreset,
      useCookies: els.cookiesToggle.checked,
      referer: state.tab?.url || ""
    });

    els.downloadBtn.disabled = false;
    if (resp?.ok) {
      els.captureFeedback.className = "feedback-line ok";
      els.captureFeedback.textContent = "Enviado para a fila de download.";
      setTimeout(() => switchTab("queue"), 350);
    } else {
      els.captureFeedback.className = "feedback-line error";
      els.captureFeedback.textContent = resp?.error || "Falha ao iniciar download.";
    }
  }

  function saveSettingsPatch(patch) {
    state.settings = { ...state.settings, ...patch };
    renderSettings();
    sendRuntime({ type: "SAVE_SETTINGS", settings: patch });
  }

  // Event bindings
  els.tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  els.presetButtons.forEach((btn) => {
    btn.addEventListener("click", () => selectPreset(btn.dataset.preset));
  });

  els.probeBtn.addEventListener("click", runProbe);
  els.downloadBtn.addEventListener("click", startDownload);

  els.usePageUrlBtn.addEventListener("click", () => {
    if (state.tab?.url) {
      els.urlInput.value = state.tab.url;
      els.platformTag.textContent = state.tab.platform?.name || "Web";
      renderDetectedStreams();
    }
  });

  els.urlInput.addEventListener("input", renderDetectedStreams);

  els.copyInstallCmdBtn.addEventListener("click", () =>
    copyWithFeedback(els.copyInstallCmdBtn, installCommand())
  );
  els.copySettingsCmdBtn.addEventListener("click", () =>
    copyWithFeedback(els.copySettingsCmdBtn, installCommand())
  );

  els.clearHistoryBtn.addEventListener("click", () => sendRuntime({ type: "CLEAR_HISTORY" }));
  els.openFolderBtn.addEventListener("click", () =>
    sendRuntime({ type: "OPEN_FOLDER", path: els.outputDirInput.value.trim() || "~/Downloads" })
  );

  els.outputDirInput.addEventListener("change", () => {
    saveSettingsPatch({ outputDir: els.outputDirInput.value.trim() || "~/Downloads" });
  });
  els.defaultPresetSelect.addEventListener("change", () => {
    saveSettingsPatch({ defaultPreset: els.defaultPresetSelect.value });
  });
  els.audioFormatSelect.addEventListener("change", () => {
    saveSettingsPatch({ audioFormat: els.audioFormatSelect.value });
  });
  els.autoCookiesToggle.addEventListener("change", () => {
    saveSettingsPatch({ autoCookiesSocial: els.autoCookiesToggle.checked });
  });

  if (els.exportIosCookiesBtn) {
    els.exportIosCookiesBtn.addEventListener("click", async () => {
      els.exportIosCookiesBtn.disabled = true;
      els.exportCookiesFeedback.className = "feedback-line cookies-export-feedback";
      els.exportCookiesFeedback.textContent = "Exportando sessão...";

      const resp = await sendRuntime({ type: "EXPORT_IOS_COOKIES" });
      els.exportIosCookiesBtn.disabled = false;

      if (!resp?.ok || !resp.text || (!resp.hasInstagramSession && !resp.hasFacebookSession)) {
        els.exportCookiesFeedback.className = "feedback-line cookies-export-feedback error";
        els.exportCookiesFeedback.textContent =
          "Nenhuma sessão logada do Instagram/Facebook encontrada. Faça login no instagram.com neste navegador e tente de novo.";
        return;
      }

      const blob = new Blob([resp.text], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "cookies.txt";
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);

      const sites = [];
      if (resp.hasInstagramSession) sites.push("Instagram");
      if (resp.hasFacebookSession) sites.push("Facebook");
      els.exportCookiesFeedback.className = "feedback-line cookies-export-feedback ok";
      els.exportCookiesFeedback.textContent =
        `cookies.txt salvo (${sites.join(" + ")} conectado). Envie p/ iPhone (AirDrop) e use 🍪 Importar cookies.txt no DropTape.`;
    });
  }

  const pingAndRefresh = async () => {
    els.engineStatusText.textContent = "Verificando...";
    const res = await sendRuntime({ type: "PING_HOST" });
    if (res?.host) {
      state.host = res.host;
      renderHostStatus();
    }
  };
  els.engineStatusPill.addEventListener("click", pingAndRefresh);
  els.recheckHostBtn.addEventListener("click", pingAndRefresh);

  if (typeof chrome !== "undefined" && chrome.runtime?.onMessage) {
    chrome.runtime.onMessage.addListener((msg) => {
      if (msg?.type === "STATE_UPDATED") {
        if (msg.settings) state.settings = msg.settings;
        if (msg.queue) state.queue = msg.queue;
        if (msg.history) state.history = msg.history;
        if (msg.host) state.host = msg.host;
        renderHostStatus();
        renderQueueAndHistory();
        renderSettings();
      }
    });
  }

  // Initial hydration
  (async () => {
    const init = await sendRuntime({ type: "GET_INIT" });
    if (init?.ok) {
      state.extensionId = init.extensionId || "";
      state.platformOs = init.platformOs || detectFallbackPlatformOs();
      state.settings = init.settings || state.settings;
      state.queue = init.queue || [];
      state.history = init.history || [];
      state.host = init.host || state.host;
      state.tab = init.tab || state.tab;
      state.pageTitle = state.tab.title || "";

      if (state.tab.url) {
        els.urlInput.value = state.tab.url;
      }
      els.platformTag.textContent = state.tab.platform?.name || "Web";
      els.cookiesToggle.checked = Boolean(
        state.settings.autoCookiesSocial && state.tab.platform?.needsCookies
      );
      selectPreset(state.settings.defaultPreset || "max");
    } else {
      state.platformOs = detectFallbackPlatformOs();
    }

    renderHostStatus();
    renderDetectedStreams();
    renderQueueAndHistory();
    renderSettings();
  })();
})();
