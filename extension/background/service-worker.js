const HOST_NAME = "com.droptape.host";
const MAX_HISTORY = 50;

const DEFAULT_SETTINGS = {
  outputDir: "~/Downloads",
  defaultPreset: "max",
  audioFormat: "mp3",
  autoCookiesSocial: true,
  maxConcurrent: 2
};

const KNOWN_PLATFORMS = [
  { name: "YouTube", hosts: ["youtube.com", "youtu.be", "youtube-nocookie.com"], needsCookies: false },
  { name: "Instagram", hosts: ["instagram.com", "cdninstagram.com"], needsCookies: true },
  { name: "Facebook", hosts: ["facebook.com", "fb.watch", "fb.com"], needsCookies: true },
  { name: "X / Twitter", hosts: ["x.com", "twitter.com"], needsCookies: true },
  { name: "TikTok", hosts: ["tiktok.com"], needsCookies: true },
  { name: "Reddit", hosts: ["reddit.com", "v.redd.it"], needsCookies: false },
  { name: "Vimeo", hosts: ["vimeo.com"], needsCookies: false },
  { name: "Twitch", hosts: ["twitch.tv"], needsCookies: false },
  { name: "LinkedIn", hosts: ["linkedin.com"], needsCookies: true },
  { name: "Pinterest", hosts: ["pinterest.com", "pin.it"], needsCookies: false },
  { name: "Threads", hosts: ["threads.net", "threads.com"], needsCookies: true },
  { name: "Bluesky", hosts: ["bsky.app"], needsCookies: false },
  { name: "Dailymotion", hosts: ["dailymotion.com", "dai.ly"], needsCookies: false },
  { name: "Rumble", hosts: ["rumble.com"], needsCookies: false },
  { name: "Loom", hosts: ["loom.com"], needsCookies: false },
  { name: "Kick", hosts: ["kick.com"], needsCookies: false },
  { name: "Kwai", hosts: ["kwai.com"], needsCookies: false },
  { name: "Globoplay", hosts: ["globoplay.globo.com", "globo.com"], needsCookies: true }
];

const SEGMENT_NOISE_PATTERNS = [
  /\.ts(\?|$)/i,
  /\.m4s(\?|$)/i,
  /\.cmfv(\?|$)/i,
  /\.cmfa(\?|$)/i,
  /googlevideo\.com\/videoplayback/i,
  /bytestart=|range=/i,
  /segment[-_]?\d+/i,
  /chunk[-_]?\d+/i
];

// In-memory network sniffer streams per tabId: Map<number, Map<string, DetectedMedia>>
const tabMedia = new Map();

let nativePort = null;
let hostState = {
  connected: false,
  lastError: null,
  info: null
};

const pendingProbes = new Map();
let lastBadgeUpdate = 0;

function recognizePlatform(rawUrl) {
  try {
    const hostname = new URL(rawUrl).hostname.toLowerCase();
    for (const p of KNOWN_PLATFORMS) {
      if (p.hosts.some((h) => hostname === h || hostname.endsWith("." + h))) {
        return { name: p.name, supported: true, needsCookies: p.needsCookies };
      }
    }
  } catch {
    // ignore invalid URL
  }
  return { name: "Web", supported: false, needsCookies: false };
}

function getStreamKind(url, contentType = "") {
  const lowerUrl = url.split("?")[0].toLowerCase();
  const ct = contentType.toLowerCase();

  if (lowerUrl.endsWith(".m3u8") || ct.includes("mpegurl")) {
    return { kind: "hls", label: "HLS (.m3u8)" };
  }
  if (lowerUrl.endsWith(".mpd") || ct.includes("dash+xml")) {
    return { kind: "dash", label: "DASH (.mpd)" };
  }
  if (lowerUrl.endsWith(".mp4") || ct.includes("video/mp4")) {
    return { kind: "mp4", label: "MP4" };
  }
  if (lowerUrl.endsWith(".webm") || ct.includes("video/webm")) {
    return { kind: "webm", label: "WebM" };
  }
  if (lowerUrl.endsWith(".mov") || ct.includes("video/quicktime")) {
    return { kind: "mov", label: "MOV" };
  }
  if (lowerUrl.endsWith(".m4v") || ct.startsWith("video/")) {
    return { kind: "video", label: "Vídeo" };
  }
  return null;
}

function isNoiseStream(url, contentLengthHeader) {
  if (!url || !/^https?:\/\//i.test(url)) return true;
  if (SEGMENT_NOISE_PATTERNS.some((re) => re.test(url))) return true;
  if (contentLengthHeader) {
    const bytes = parseInt(contentLengthHeader, 10);
    if (!Number.isNaN(bytes) && bytes > 0 && bytes < 100 * 1024) {
      return true;
    }
  }
  return false;
}

function recordNetworkMedia(tabId, url, contentType, contentLength) {
  if (tabId < 0) return;
  if (isNoiseStream(url, contentLength)) return;
  const info = getStreamKind(url, contentType);
  if (!info) return;

  let map = tabMedia.get(tabId);
  if (!map) {
    map = new Map();
    tabMedia.set(tabId, map);
  }
  if (!map.has(url)) {
    map.set(url, {
      url,
      kind: info.kind,
      label: info.label,
      source: "network",
      sizeBytes: contentLength ? parseInt(contentLength, 10) || null : null,
      detectedAt: Date.now()
    });
    if (map.size > 25) {
      const oldestKey = map.keys().next().value;
      map.delete(oldestKey);
    }
    updateTabBadge(tabId);
  }
}

function updateTabBadge(tabId) {
  const now = Date.now();
  if (now - lastBadgeUpdate < 150) return;
  lastBadgeUpdate = now;

  const count = tabMedia.get(tabId)?.size || 0;
  chrome.action.setBadgeBackgroundColor({ tabId, color: "#D9481E" }).catch(() => {});
  chrome.action
    .setBadgeText({ tabId, text: count > 0 ? String(Math.min(count, 99)) : "" })
    .catch(() => {});
}

chrome.webRequest.onHeadersReceived.addListener(
  (details) => {
    if (details.tabId < 0) return;
    let contentType = "";
    let contentLength = "";
    for (const h of details.responseHeaders || []) {
      const name = h.name.toLowerCase();
      if (name === "content-type") contentType = h.value || "";
      else if (name === "content-length") contentLength = h.value || "";
    }
    recordNetworkMedia(details.tabId, details.url, contentType, contentLength);
  },
  { urls: ["<all_urls>"] },
  ["responseHeaders"]
);

chrome.webRequest.onBeforeRequest.addListener(
  (details) => {
    if (details.tabId < 0) return;
    if (/\.(m3u8|mpd|mp4|webm|mov|m4v)(\?|$)/i.test(details.url)) {
      recordNetworkMedia(details.tabId, details.url, "", "");
    }
  },
  { urls: ["<all_urls>"] }
);

chrome.tabs.onRemoved.addListener((tabId) => {
  tabMedia.delete(tabId);
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo) => {
  if (changeInfo.status === "loading" && changeInfo.url) {
    tabMedia.delete(tabId);
    updateTabBadge(tabId);
  }
});

async function getState() {
  const data = await chrome.storage.local.get(["settings", "queue", "history"]);
  return {
    settings: { ...DEFAULT_SETTINGS, ...(data.settings || {}) },
    queue: Array.isArray(data.queue) ? data.queue : [],
    history: Array.isArray(data.history) ? data.history : []
  };
}

async function saveState(partial) {
  await chrome.storage.local.set(partial);
  broadcastState();
}

async function broadcastState() {
  const state = await getState();
  chrome.runtime
    .sendMessage({
      type: "STATE_UPDATED",
      ...state,
      host: hostState
    })
    .catch(() => {});
}

function ensureNativePort() {
  if (nativePort) return nativePort;
  try {
    nativePort = chrome.runtime.connectNative(HOST_NAME);
    hostState = { ...hostState, connected: true, lastError: null };

    nativePort.onMessage.addListener((msg) => {
      handleHostMessage(msg);
    });

    nativePort.onDisconnect.addListener(() => {
      const err = chrome.runtime.lastError?.message || "Host nativo desconectado.";
      nativePort = null;
      hostState = { connected: false, lastError: err, info: null };
      for (const [, resolver] of pendingProbes) {
        resolver({ ok: false, error: err });
      }
      pendingProbes.clear();
      failActiveQueueOnDisconnect(err);
    });

    return nativePort;
  } catch (err) {
    hostState = {
      connected: false,
      lastError: err?.message || "Falha ao conectar ao host nativo.",
      info: null
    };
    return null;
  }
}

async function failActiveQueueOnDisconnect(errMessage) {
  const { queue, history } = await getState();
  const stuck = queue.filter((q) => q.status === "downloading");
  if (stuck.length === 0) {
    broadcastState();
    return;
  }
  const remaining = queue.filter((q) => q.status !== "downloading");
  const failedEntries = stuck.map((item) => ({
    ...item,
    status: "error",
    error: errMessage || "Host nativo desconectado.",
    finishedAt: Date.now()
  }));
  await saveState({
    queue: remaining,
    history: [...failedEntries, ...history].slice(0, MAX_HISTORY)
  });
}

function postToHost(payload) {
  const port = ensureNativePort();
  if (!port) return false;
  try {
    port.postMessage(payload);
    return true;
  } catch (err) {
    hostState = {
      connected: false,
      lastError: err?.message || "Erro ao enviar comando ao host.",
      info: null
    };
    nativePort = null;
    return false;
  }
}

async function pingHost() {
  return new Promise((resolve) => {
    const id = `ping-${Date.now()}`;
    const timer = setTimeout(() => {
      pendingProbes.delete(id);
      resolve({ ok: false, host: hostState });
    }, 5000);

    pendingProbes.set(id, (resp) => {
      clearTimeout(timer);
      resolve({ ok: true, host: hostState, resp });
    });

    if (!postToHost({ action: "ping", id })) {
      clearTimeout(timer);
      pendingProbes.delete(id);
      resolve({ ok: false, host: hostState });
    }
  });
}

async function handleHostMessage(msg) {
  if (!msg || typeof msg !== "object") return;

  if (msg.type === "pong") {
    hostState = {
      connected: true,
      lastError: null,
      info: {
        yt_dlp_available: msg.yt_dlp_available,
        yt_dlp_version: msg.yt_dlp_version,
        ffmpeg_available: msg.ffmpeg_available,
        default_dir: msg.default_dir,
        platform: msg.platform || null
      }
    };
    const resolver = pendingProbes.get(msg.id);
    if (resolver) {
      pendingProbes.delete(msg.id);
      resolver(msg);
    }
    broadcastState();
    return;
  }

  if (msg.type === "probe_result") {
    const resolver = pendingProbes.get(msg.id);
    if (resolver) {
      pendingProbes.delete(msg.id);
      resolver(msg);
    }
    return;
  }

  if (["progress", "done", "error", "cancelled"].includes(msg.type)) {
    const { queue, history } = await getState();
    const idx = queue.findIndex((item) => item.id === msg.id);
    if (idx === -1) return;

    const item = { ...queue[idx] };
    if (msg.type === "progress") {
      item.status = "downloading";
      item.percent = typeof msg.percent === "number" ? msg.percent : item.percent || 0;
      item.speed = msg.speed || "";
      item.eta = msg.eta || "";
      item.size = msg.size || item.size || "";
      item.stage = msg.stage || "downloading";
      queue[idx] = item;
      await saveState({ queue });
      return;
    }

    // Terminal state: move from queue to history
    queue.splice(idx, 1);
    const finished = {
      ...item,
      finishedAt: Date.now()
    };

    if (msg.type === "done") {
      finished.status = "done";
      finished.percent = 100;
      finished.filepath = msg.filepath || "";
      finished.filesize = msg.filesize || null;
      finished.error = "";
    } else if (msg.type === "cancelled") {
      finished.status = "cancelled";
      finished.error = "Cancelado pelo usuário";
    } else {
      finished.status = "error";
      finished.error = msg.error || "Erro desconhecido no yt-dlp";
    }

    const nextHistory = [finished, ...history].slice(0, MAX_HISTORY);
    await saveState({ queue, history: nextHistory });
    await processQueue();
  }
}

async function exportCookiesForUrl(rawUrl) {
  try {
    const parsed = new URL(rawUrl);
    const allMap = new Map();

    const byUrl = await chrome.cookies.getAll({ url: rawUrl });
    byUrl.forEach((c) => allMap.set(`${c.domain}|${c.path}|${c.name}`, c));

    const parts = parsed.hostname.split(".");
    if (parts.length >= 2) {
      const rootDomain = parts.slice(-2).join(".");
      const byDomain = await chrome.cookies.getAll({ domain: rootDomain });
      byDomain.forEach((c) => allMap.set(`${c.domain}|${c.path}|${c.name}`, c));
    }

    if (allMap.size === 0) return "";

    const lines = ["# Netscape HTTP Cookie File"];
    for (const c of allMap.values()) {
      const domain = c.domain;
      const includeSub = domain.startsWith(".") ? "TRUE" : "FALSE";
      const path = c.path || "/";
      const secure = c.secure ? "TRUE" : "FALSE";
      const expiry = c.expirationDate ? Math.floor(c.expirationDate) : 0;
      lines.push(`${domain}\t${includeSub}\t${path}\t${secure}\t${expiry}\t${c.name}\t${c.value}`);
    }
    return lines.join("\n") + "\n";
  } catch {
    return "";
  }
}

async function processQueue() {
  const { settings, queue } = await getState();
  const maxConcurrent = Math.max(1, Math.min(4, settings.maxConcurrent || 2));
  const activeCount = queue.filter((q) => q.status === "downloading").length;
  if (activeCount >= maxConcurrent) return;

  const pendingItems = queue.filter((q) => q.status === "queued");
  const slots = maxConcurrent - activeCount;

  for (let i = 0; i < Math.min(slots, pendingItems.length); i++) {
    const item = pendingItems[i];
    item.status = "downloading";
    item.stage = "starting";
    await saveState({ queue });

    let cookies = "";
    if (item.useCookies) {
      cookies = await exportCookiesForUrl(item.referer || item.url);
    }

    const ok = postToHost({
      action: "download",
      id: item.id,
      url: item.url,
      preset: item.preset,
      outputDir: settings.outputDir || "~/Downloads",
      referer: item.referer || "",
      userAgent: navigator.userAgent,
      cookies
    });

    if (!ok) {
      const latest = await getState();
      const idx = latest.queue.findIndex((q) => q.id === item.id);
      if (idx !== -1) {
        const failed = {
          ...latest.queue[idx],
          status: "error",
          error:
            hostState.lastError ||
            "Host nativo não conectado. Execute o instalador do DropTape (./install.sh no Mac/Linux ou install.bat no Windows).",
          finishedAt: Date.now()
        };
        latest.queue.splice(idx, 1);
        await saveState({
          queue: latest.queue,
          history: [failed, ...latest.history].slice(0, MAX_HISTORY)
        });
      }
    }
  }
}

async function enqueueDownload({ url, title, preset, useCookies, referer }) {
  const { settings, queue } = await getState();
  let effectivePreset = preset || settings.defaultPreset || "max";
  if (effectivePreset === "audio") {
    effectivePreset = settings.audioFormat === "m4a" ? "audio_m4a" : "audio_mp3";
  }

  const id = `dl-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;
  const item = {
    id,
    url,
    title: title || url,
    preset: effectivePreset,
    useCookies: Boolean(useCookies),
    referer: referer || "",
    status: "queued",
    stage: "queued",
    percent: 0,
    speed: "",
    eta: "",
    size: "",
    createdAt: Date.now()
  };

  queue.unshift(item);
  await saveState({ queue });
  await processQueue();
  return item;
}

async function scanActiveTab(tab) {
  if (!tab?.id || !tab.url || !/^https?:\/\//i.test(tab.url)) {
    return {
      url: "",
      title: "",
      platform: recognizePlatform(""),
      items: []
    };
  }

  const platform = recognizePlatform(tab.url);
  const netItems = Array.from(tabMedia.get(tab.id)?.values() || []);

  let domResult = { title: tab.title || "", thumbnail: null, items: [] };
  try {
    const resp = await chrome.tabs.sendMessage(tab.id, { type: "SCAN_PAGE" });
    if (resp?.ok) {
      domResult = resp;
    }
  } catch {
    // Content script may not be injected on restricted or freshly loaded tabs
  }

  const merged = [];
  const seen = new Set();
  for (const item of [...netItems, ...(domResult.items || [])]) {
    if (!seen.has(item.url)) {
      seen.add(item.url);
      merged.push(item);
    }
  }

  return {
    url: tab.url,
    title: domResult.title || tab.title || "",
    thumbnail: domResult.thumbnail || null,
    platform,
    items: merged
  };
}

chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: "droptape-dl-max",
      title: "Baixar com DropTape (Máxima)",
      contexts: ["page", "link", "video"]
    });
    chrome.contextMenus.create({
      id: "droptape-dl-audio",
      title: "Baixar áudio MP3 com DropTape",
      contexts: ["page", "link", "video"]
    });
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  const targetUrl = info.srcUrl || info.linkUrl || info.pageUrl || tab?.url;
  if (!targetUrl || !/^https?:\/\//i.test(targetUrl)) return;
  const { settings } = await getState();
  const platform = recognizePlatform(targetUrl);
  const preset = info.menuItemId === "droptape-dl-audio" ? "audio_mp3" : "max";
  await enqueueDownload({
    url: targetUrl,
    title: tab?.title || targetUrl,
    preset,
    useCookies: settings.autoCookiesSocial && platform.needsCookies,
    referer: tab?.url || ""
  });
});

async function getPlatformOs() {
  if (!chrome.runtime?.getPlatformInfo) return "";
  try {
    const info = await chrome.runtime.getPlatformInfo();
    return info?.os || "";
  } catch {
    return "";
  }
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  (async () => {
    try {
      if (msg?.type === "GET_INIT") {
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        const [state, tabInfo, ping, platformOs] = await Promise.all([
          getState(),
          scanActiveTab(tab),
          pingHost(),
          getPlatformOs()
        ]);
        sendResponse({
          ok: true,
          extensionId: chrome.runtime.id,
          platformOs,
          ...state,
          host: ping.host || hostState,
          tab: tabInfo
        });
        return;
      }

      if (msg?.type === "PROBE_URL") {
        const id = `probe-${Date.now()}`;
        const cookies = msg.useCookies ? await exportCookiesForUrl(msg.referer || msg.url) : "";
        const result = await new Promise((resolve) => {
          const timer = setTimeout(() => {
            pendingProbes.delete(id);
            resolve({ ok: false, error: "Tempo limite ao analisar a URL." });
          }, 48000);
          pendingProbes.set(id, (res) => {
            clearTimeout(timer);
            resolve(res);
          });
          if (
            !postToHost({
              action: "probe",
              id,
              url: msg.url,
              referer: msg.referer || "",
              userAgent: navigator.userAgent,
              cookies
            })
          ) {
            clearTimeout(timer);
            pendingProbes.delete(id);
            resolve({ ok: false, error: hostState.lastError || "Host nativo desconectado." });
          }
        });
        sendResponse(result);
        return;
      }

      if (msg?.type === "START_DOWNLOAD") {
        const item = await enqueueDownload(msg);
        sendResponse({ ok: true, item });
        return;
      }

      if (msg?.type === "CANCEL_DOWNLOAD") {
        const { queue, history } = await getState();
        const idx = queue.findIndex((q) => q.id === msg.id);
        if (idx !== -1) {
          const [removed] = queue.splice(idx, 1);
          removed.status = "cancelled";
          removed.error = "Cancelado pelo usuário";
          removed.finishedAt = Date.now();
          await saveState({ queue, history: [removed, ...history].slice(0, MAX_HISTORY) });
        }
        if (nativePort) {
          postToHost({ action: "cancel", id: msg.id });
        }
        sendResponse({ ok: true });
        return;
      }

      if (msg?.type === "RETRY_DOWNLOAD") {
        const { history } = await getState();
        const found = history.find((h) => h.id === msg.id);
        if (found) {
          await enqueueDownload({
            url: found.url,
            title: found.title,
            preset: found.preset,
            useCookies: found.useCookies,
            referer: found.referer
          });
        }
        sendResponse({ ok: true });
        return;
      }

      if (msg?.type === "CLEAR_HISTORY") {
        await saveState({ history: [] });
        sendResponse({ ok: true });
        return;
      }

      if (msg?.type === "REVEAL_FILE") {
        postToHost({ action: "reveal", filepath: msg.filepath, id: `rev-${Date.now()}` });
        sendResponse({ ok: true });
        return;
      }

      if (msg?.type === "OPEN_FOLDER") {
        const { settings } = await getState();
        postToHost({
          action: "open_folder",
          path: msg.path || settings.outputDir || "~/Downloads",
          id: `open-${Date.now()}`
        });
        sendResponse({ ok: true });
        return;
      }

      if (msg?.type === "SAVE_SETTINGS") {
        const { settings } = await getState();
        const next = { ...settings, ...(msg.settings || {}) };
        await saveState({ settings: next });
        sendResponse({ ok: true, settings: next });
        return;
      }

      if (msg?.type === "PING_HOST") {
        const res = await pingHost();
        sendResponse({ ok: true, host: res.host || hostState });
        return;
      }

      sendResponse({ ok: false, error: "Mensagem desconhecida" });
    } catch (err) {
      sendResponse({ ok: false, error: err?.message || "Erro interno" });
    }
  })();
  return true;
});
