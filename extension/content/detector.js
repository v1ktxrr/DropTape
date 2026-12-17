(() => {
  const EMBED_HOSTS = [
    { match: /(?:youtube\.com|youtube-nocookie\.com|youtu\.be)/i, label: "YouTube Embed", kind: "embed" },
    { match: /player\.vimeo\.com|vimeo\.com/i, label: "Vimeo Embed", kind: "embed" },
    { match: /fast\.wistia\.(?:com|net)|wistia\.com/i, label: "Wistia Embed", kind: "embed" },
    { match: /loom\.com\/embed/i, label: "Loom Embed", kind: "embed" },
    { match: /iframe\.mediadelivery\.net|bunnycdn/i, label: "Bunny Stream", kind: "embed" },
    { match: /cloudflarestream\.com|videodelivery\.net/i, label: "Cloudflare Stream", kind: "embed" },
    { match: /dailymotion\.com\/embed/i, label: "Dailymotion Embed", kind: "embed" },
    { match: /player\.twitch\.tv|clips\.twitch\.tv/i, label: "Twitch Embed", kind: "embed" },
    { match: /facebook\.com\/plugins\/video/i, label: "Facebook Video", kind: "embed" },
    { match: /instagram\.com\/.*\/embed/i, label: "Instagram Embed", kind: "embed" }
  ];

  function isUsableUrl(raw) {
    if (!raw || typeof raw !== "string") return false;
    const trimmed = raw.trim();
    if (!trimmed || trimmed.startsWith("blob:") || trimmed.startsWith("data:")) return false;
    return /^https?:\/\//i.test(trimmed);
  }

  function resolveUrl(raw) {
    try {
      const url = new URL(raw, window.location.href).toString();
      return isUsableUrl(url) ? url : null;
    } catch {
      return null;
    }
  }

  function inferKind(url) {
    const clean = url.split("?")[0].toLowerCase();
    if (clean.endsWith(".m3u8")) return { kind: "hls", label: "Stream HLS (.m3u8)" };
    if (clean.endsWith(".mpd")) return { kind: "dash", label: "Stream DASH (.mpd)" };
    if (clean.endsWith(".webm")) return { kind: "video", label: "Vídeo WebM" };
    if (clean.endsWith(".mov")) return { kind: "video", label: "Vídeo MOV" };
    return { kind: "video", label: "Vídeo HTML5" };
  }

  function scanPage() {
    const seen = new Set();
    const items = [];

    const addItem = (rawUrl, kind, label, source) => {
      const url = resolveUrl(rawUrl);
      if (!url || seen.has(url)) return;
      seen.add(url);
      items.push({ url, kind, label, source });
    };

    document.querySelectorAll("video").forEach((video) => {
      if (video.currentSrc) {
        const info = inferKind(video.currentSrc);
        addItem(video.currentSrc, info.kind, info.label, "dom-video");
      }
      if (video.src) {
        const info = inferKind(video.src);
        addItem(video.src, info.kind, info.label, "dom-video");
      }
      video.querySelectorAll("source").forEach((srcEl) => {
        if (srcEl.src) {
          const info = inferKind(srcEl.src);
          addItem(srcEl.src, info.kind, info.label, "dom-source");
        }
      });
    });

    document.querySelectorAll("iframe").forEach((frame) => {
      const src = frame.src || frame.getAttribute("data-src");
      if (!src) return;
      const resolved = resolveUrl(src);
      if (!resolved) return;
      for (const host of EMBED_HOSTS) {
        if (host.match.test(resolved)) {
          addItem(resolved, host.kind, host.label, "dom-iframe");
          break;
        }
      }
    });

    const metaSelectors = [
      'meta[property="og:video:secure_url"]',
      'meta[property="og:video:url"]',
      'meta[property="og:video"]',
      'meta[name="twitter:player:stream"]'
    ];
    metaSelectors.forEach((sel) => {
      document.querySelectorAll(sel).forEach((meta) => {
        const content = meta.getAttribute("content");
        if (content) {
          const info = inferKind(content);
          addItem(content, info.kind, "Meta tag de vídeo", "dom-meta");
        }
      });
    });

    const ogTitle = document.querySelector('meta[property="og:title"]')?.getAttribute("content");
    const ogImage = document.querySelector('meta[property="og:image"]')?.getAttribute("content");

    return {
      title: (ogTitle || document.title || "").trim(),
      thumbnail: ogImage ? resolveUrl(ogImage) : null,
      items
    };
  }

  chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
    if (msg?.type === "SCAN_PAGE") {
      try {
        sendResponse({ ok: true, ...scanPage() });
      } catch (err) {
        sendResponse({ ok: false, error: err?.message || "Erro ao inspecionar página", items: [] });
      }
      return true;
    }
    return false;
  });
})();
