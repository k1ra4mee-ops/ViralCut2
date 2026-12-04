/* KrlzCut 2.0 — 5-Section Pro Studio UI (Dashboard, New Project, Projects Library, Queue, Full Settings) */
(function () {
  "use strict";

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const esc = (s) =>
    String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  const plural = (n, one, few, many) => {
    const m10 = n % 10, m100 = n % 100;
    if (m10 === 0 || (m10 >= 5 && m10 <= 9) || (m100 >= 11 && m100 <= 14)) return many;
    if (m10 === 1) return one;
    return few;
  };

  const THEMES = [
    { key: "obsidian", name: "KrlzCut Obsidian", sub: "Монохромная студия", a: "#FAFAFA", b: "#0EA5E9", bg: "#111113" },
    { key: "amber", name: "Cinema Amber", sub: "Тёплый грейдинг", a: "#F59E0B", b: "#EA580C", bg: "#141210" },
    { key: "emerald", name: "Studio Emerald", sub: "Контрольный монитор", a: "#10B981", b: "#06B6D4", bg: "#0E1412" },
    { key: "cobalt", name: "Engineering Cobalt", sub: "Технический синий", a: "#3B82F6", b: "#0EA5E9", bg: "#0E1218" },
    { key: "crimson", name: "Director Red", sub: "Индикатор записи", a: "#EF4444", b: "#F97316", bg: "#161010" },
    { key: "custom", name: "Своя палитра", sub: "Любые два цвета", a: "#0EA5E9", b: "#F59E0B", bg: "#111113" },
  ];

  const PALETTE_SWATCHES = [
    ["#0ea5e9", "#f59e0b", "Студия"],
    ["#0ea5e9", "#22d3ee", "Арктика"],
    ["#ef4444", "#f97316", "Закат"],
    ["#10b981", "#84cc16", "Изумруд"],
    ["#3b82f6", "#06b6d4", "Кобальт"],
  ];

  const SVG = {
    folder: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
    palette: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18"/></svg>',
    mic: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8"/></svg>',
    plus: '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    close: '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>',
  };

  const AI_PRESETS = [
    { key: "best", label: "Лучшие", desc: "Самые сильные, цепляющие и досматриваемые моменты видео." },
    { key: "funny", label: "Смешное", desc: "Шутки, ирония, смешные реакции, неловкие паузы и панчлайны." },
    { key: "emotions", label: "Эмоции", desc: "Искренние переживания, удивление, радость, злость и живые всплески." },
    { key: "drama", label: "Драма", desc: "Конфликты, споры, напряжение, острые заявления и переломные моменты." },
    { key: "insights", label: "Инсайты", desc: "Конкретные советы, цифры, лайфхаки, пошаговые выводы и польза." },
    { key: "action", label: "Экшн", desc: "Быстрый темп, кульминации, динамичные переходы и яркие события." },
    { key: "quotes", label: "Цитаты", desc: "Короткие афористичные мысли и фразы, которые хочется переслать." },
    { key: "story", label: "История", desc: "Законченные мини-истории с завязкой, развитием и неожиданной развязкой." },
  ];

  const ACCENT_HEX = {
    yellow: "#ffd60a",
    amber: "#fbbf24",
    orange: "#fb923c",
    coral: "#ff6b6b",
    red: "#ef4444",
    rose: "#f43f5e",
    pink: "#ec4899",
    magenta: "#d946ef",
    purple: "#a855f7",
    violet: "#8b5cf6",
    indigo: "#6366f1",
    blue: "#3b82f6",
    sky: "#38bdf8",
    cyan: "#06b6d4",
    teal: "#14b8a6",
    mint: "#34d399",
    green: "#22c55e",
    lime: "#a3e635",
    peach: "#fdba74",
    lavender: "#c4b5fd",
    white: "#ffffff",
    gold: "#fbbf24",
  };

  const BUNDLED_FONT_OPTIONS = [
    { key: "montserrat", label: "Montserrat", group: "База" },
    { key: "inter", label: "Inter Black", group: "База" },
    { key: "manrope", label: "Manrope ExtraBold", group: "База" },
    { key: "robotocond", label: "Roboto Condensed", group: "База" },
    { key: "lato", label: "Lato Black", group: "База" },
    { key: "ptsans", label: "PT Sans Narrow", group: "Узкие" },
    { key: "oswald", label: "Oswald", group: "Узкие" },
    { key: "rubik", label: "Rubik ExtraBold", group: "Плотные" },
    { key: "exo2", label: "Exo 2", group: "Плотные" },
    { key: "unbounded", label: "Unbounded", group: "Плотные" },
    { key: "russo", label: "Russo One", group: "Акцентные" },
    { key: "play", label: "Play", group: "Акцентные" },
    { key: "philosopher", label: "Philosopher", group: "Акцентные" },
    { key: "yeseva", label: "Yeseva One", group: "Акцентные" },
    { key: "comfortaa", label: "Comfortaa", group: "Акцентные" },
    { key: "caveat", label: "Caveat", group: "Акцентные" },
    { key: "golos", label: "Golos Text", group: "CapCut" },
    { key: "onest", label: "Onest", group: "CapCut" },
    { key: "marmelad", label: "Marmelad", group: "CapCut" },
    { key: "badscript", label: "Bad Script", group: "Акцентные" },
    { key: "marckscript", label: "Marck Script", group: "Акцентные" },
    { key: "ruslan", label: "Ruslan Display", group: "Акцентные" },
    { key: "stalinist", label: "Stalinist One", group: "Акцентные" },
    { key: "underdog", label: "Underdog", group: "Акцентные" },
    { key: "geologica", label: "Geologica Bold", group: "База" },
    { key: "ibmplexcond", label: "IBM Plex Sans Condensed SemiBold", group: "Узкие" },
    { key: "rubikmono", label: "Rubik Mono One", group: "Акцентные" },
  ];

  const BUNDLED_GROUPS = Object.fromEntries(BUNDLED_FONT_OPTIONS.map((f) => [f.key, f.group]));
  let FONT_OPTIONS = BUNDLED_FONT_OPTIONS.slice();

  function fontOptionsHTML(selected) {
    const groups = [];
    FONT_OPTIONS.forEach((f) => { if (!groups.includes(f.group)) groups.push(f.group); });
    return groups.map((g) => `<optgroup label="${esc(g)}">` + FONT_OPTIONS
      .filter((f) => f.group === g)
      .map((f) => `<option value="${esc(f.key)}" ${selected === f.key ? "selected" : ""}>${esc(f.label)}</option>`)
      .join("") + "</optgroup>").join("");
  }

  const ACCENT_OPTIONS = [
    ["yellow", "#FFE24A", "Жёлтый"], ["gold", "#FFC53D", "Золото"],
    ["orange", "#FF8A3D", "Оранжевый"], ["coral", "#FF6B6B", "Коралл"],
    ["red", "#FF3D57", "Красный"], ["rose", "#FF5C8A", "Роза"],
    ["pink", "#FF6BD6", "Розовый"], ["magenta", "#E84BFF", "Маджента"],
    ["violet", "#B36BFF", "Фиолетовый"], ["purple", "#8B5CF6", "Пурпур"],
    ["indigo", "#6B7CFF", "Индиго"], ["blue", "#3D8BFF", "Синий"],
    ["sky", "#3DC8FF", "Небесный"], ["cyan", "#6BE8FF", "Циан"],
    ["teal", "#2DE0C8", "Бирюза"], ["mint", "#6BFFB0", "Мята"],
    ["green", "#6BFF8C", "Зелёный"], ["lime", "#C6FF4A", "Лайм"],
    ["peach", "#FFB38A", "Персик"], ["lavender", "#C9B6FF", "Лаванда"],
    ["white", "#FFFFFF", "Белый"]
  ];

  function swatchesHTML(selected) {
    return ACCENT_OPTIONS.map(([key, color, label]) =>
      `<button class="swatch ${selected === key ? "active" : ""}" data-val="${key}" style="background:${color}" title="${label}"></button>`
    ).join("");
  }

  function normalizeThemeKey(key) {
    if (key === "ocean") return "cobalt";
    if (THEMES.some((t) => t.key === key)) return key;
    return "obsidian";
  }

  const ui = {
    sourceTab: "link",
    newUrl: "",
    libFilter: "all",
    libQuery: "",
    libView: "grid",
    selectedPid: null,
    selectedDetail: null,
    theme: normalizeThemeKey(localStorage.getItem("krlzTheme") || "obsidian"),
    paletteA: localStorage.getItem("krlzPalA") || "#0ea5e9",
    paletteB: localStorage.getItem("krlzPalB") || "#f59e0b",
    whisperPoll: null,
    activePoll: null,
    activeSig: "",
    saveThemeTimer: null,
    storage: null,
    profiles: [],
    brandAssets: [],
    bgmTracks: [],
    gameClips: [],
    templates: [],
    tplCategory: "Все",
    tplSearch: "",
    botStatus: null,
    editingKitId: "",
    benchResult: null,
    benchRunning: false,
    gameLibTab: "balls",
    ballGen: {
      mode: "rings",
      palette: "neon_cyber",
      duration: 25,
      ring_count: 12,
      ball_count: 1,
      ball_size: 12,
      speed: 1.05,
      gravity: 1.0,
      gap_deg: 52,
      sound: true,
      name: "",
      busy: false,
    },
  };

  async function loadProAssetsData() {
    try {
      const [prof, assets, bgmRes, glRes, tplRes, bots] = await Promise.all([
        window.krlzApi("/api/profiles").catch(() => ({ profiles: [] })),
        window.krlzApi("/api/brand-assets").catch(() => ({ assets: [] })),
        window.krlzApi("/api/bgm").catch(() => ({ tracks: [] })),
        window.krlzApi("/api/game-clips").catch(() => ({ clips: [] })),
        window.krlzApi("/api/templates").catch(() => ({ templates: [] })),
        window.krlzApi("/api/bots/status").catch(() => null),
      ]);
      ui.profiles = Array.isArray(prof?.profiles) ? prof.profiles : [];
      ui.brandAssets = Array.isArray(assets?.assets) ? assets.assets : [];
      ui.bgmTracks = Array.isArray(bgmRes?.tracks) ? bgmRes.tracks : [];
      ui.gameClips = Array.isArray(glRes?.clips) ? glRes.clips : [];
      ui.templates = Array.isArray(tplRes?.templates) ? tplRes.templates : [];
      ui.botStatus = bots;
    } catch (_) {}
  }

  function applyConfigToOpts(c) {
    if (!c || typeof c !== "object") return;
    if (c.aspect) window.krlzState.opts.aspect = c.aspect;
    if (c.mode) window.krlzState.opts.mode = c.mode;
    if (c.cut_mode) window.krlzState.opts.cutMode = c.cut_mode;
    if (c.count != null) window.krlzState.opts.count = Number(c.count);
    if (c.min_dur != null || c.max_dur != null || c.target_dur != null) {
      const matchDur = Object.entries(DUR_PRESETS).find(([, v]) =>
        (c.min_dur == null || Number(v.min) === Number(c.min_dur)) &&
        (c.max_dur == null || Number(v.max) === Number(c.max_dur)) &&
        (c.target_dur == null || Number(v.target) === Number(c.target_dur))
      );
      if (matchDur) window.krlzState.opts.dur = matchDur[0];
    }
    if (c.language) window.krlzState.opts.language = c.language;
    if (c.cut_pauses != null) window.krlzState.opts.cutPauses = Boolean(c.cut_pauses);
    if (c.subtitles != null) window.krlzState.opts.subtitles = Boolean(c.subtitles);
    if (c.sub_font) window.krlzState.opts.subFont = c.sub_font;
    if (c.sub_size) window.krlzState.opts.subSize = Number(c.sub_size);
    if (c.sub_position) window.krlzState.opts.subPos = c.sub_position;
    if (c.sub_offset != null) window.krlzState.opts.subOffset = Number(c.sub_offset);
    if (c.sub_speed) window.krlzState.opts.subSpeed = c.sub_speed;
    if (c.sub_anim) window.krlzState.opts.subAnim = c.sub_anim;
    if (c.sub_style) window.krlzState.opts.subStyle = c.sub_style;
    if (c.accent) window.krlzState.opts.accent = c.accent;
    if (c.uppercase != null) window.krlzState.opts.uppercase = Boolean(c.uppercase);
    if (c.show_hook != null) window.krlzState.opts.showHook = Boolean(c.show_hook);
    if (c.sub_outline != null) window.krlzState.opts.subOutline = Boolean(c.sub_outline);
    if (c.sub_outline_width != null) window.krlzState.opts.subOutlineWidth = Number(c.sub_outline_width);
    if (c.sub_outline_color) window.krlzState.opts.subOutlineColor = c.sub_outline_color;
    if (c.ai_mode != null) { window.krlzState.opts.aiMode = Boolean(c.ai_mode); window.krlzState.opts.aiModeTouched = true; }
    if (c.ai_preset) window.krlzState.opts.aiPreset = c.ai_preset;
    if (c.ai_prompt != null) window.krlzState.opts.aiPrompt = String(c.ai_prompt);
    window.krlzState.opts.watermark = c.watermark || null;
    window.krlzState.opts.introAssetId = c.intro_asset_id || "";
    window.krlzState.opts.outroAssetId = c.outro_asset_id || "";
    window.krlzState.opts.gamePool = c.game_pool || null;
    window.krlzState.opts.bgm = c.bgm || null;
    window.krlzState.opts.punchInZoom = Boolean(c.punch_in_zoom);
    window.krlzState.opts.autoDualSplit = c.auto_dual_split !== false;
    window.krlzState.opts.autoStreamSplit = Boolean(c.auto_stream_split || (c.pip && c.pip.enabled && c.pip.layout === "split_top"));
    window.krlzState.opts.streamSplitRatio = Number(c.pip?.split_ratio || 0.38);
    window.krlzState.opts.streamContentFit = c.pip?.content_fit || "cover";
    window.krlzState.opts.streamCamCorner = c.pip?.cam_corner || "";
    window.krlzState.opts.pip = c.pip || null;
    window.krlzState.opts.botDeliver = Boolean(c.bot_deliver);
    if (c.speed != null) window.krlzState.opts.speed = Number(c.speed) || 1.0;
    if (c.loudnorm != null) window.krlzState.opts.loudnorm = Boolean(c.loudnorm);
  }

  function applyBrandKitToOpts(kit) {
    if (!kit || !kit.config) return;
    window.krlzState.opts.profileId = kit.id;
    applyConfigToOpts(kit.config);
  }

  function currentOptsAsKitConfig() {
    const o = window.krlzState.opts;
    const d = DUR_PRESETS[o.dur] || DUR_PRESETS["20-45"];
    return {
      aspect: o.aspect || "9:16",
      mode: o.mode || "auto",
      cut_mode: o.cutMode || "ai",
      count: Number(o.count ?? 10),
      min_dur: d.min,
      max_dur: d.max,
      target_dur: d.target,
      language: o.language || "auto",
      cut_pauses: Boolean(o.cutPauses),
      subtitles: o.subtitles !== false,
      sub_font: o.subFont || "montserrat",
      sub_size: Number(o.subSize || 118),
      sub_position: o.subPos || "bottom",
      sub_offset: Number(o.subOffset || 0),
      sub_speed: o.subSpeed || "calm",
      sub_anim: o.subAnim || "pop",
      sub_style: o.subStyle || "classic",
      accent: o.accent || "yellow",
      uppercase: o.uppercase !== false,
      show_hook: o.showHook !== false,
      sub_outline: o.subOutline !== false,
      sub_outline_width: Number(o.subOutlineWidth ?? 7),
      sub_outline_color: o.subOutlineColor || "#000000",
      ai_mode: Boolean(o.aiMode),
      ai_preset: o.aiPreset || "best",
      ai_prompt: o.aiPrompt || "",
      watermark: o.watermark || null,
      intro_asset_id: o.introAssetId || "",
      outro_asset_id: o.outroAssetId || "",
      game_pool: o.gamePool || null,
      bgm: o.bgm || null,
      punch_in_zoom: Boolean(o.punchInZoom),
      auto_dual_split: o.autoDualSplit !== false,
      auto_stream_split: Boolean(o.autoStreamSplit),
      pip: o.autoStreamSplit
        ? {
            enabled: true,
            layout: "split_top",
            split_ratio: Number(o.streamSplitRatio || 0.38),
            content_fit: o.streamContentFit || "cover",
            ...(o.streamCamCorner ? { cam_corner: o.streamCamCorner } : {}),
          }
        : null,
      bot_deliver: Boolean(o.botDeliver),
      speed: Number(o.speed || 1.0),
      loudnorm: o.loudnorm !== false,
    };
  }

  function fmtBytes(bytes) {
    const b = Number(bytes || 0);
    if (!b) return "—";
    if (b >= 1024 ** 3) return `${(b / 1024 ** 3).toFixed(2)} ГБ`;
    if (b >= 1024 ** 2) return `${(b / 1024 ** 2).toFixed(0)} МБ`;
    return `${Math.max(1, Math.round(b / 1024))} КБ`;
  }

  function statusInfo(status) {
    if (status === "done") return { cls: "done", text: "Готово" };
    if (status === "error") return { cls: "error", text: "Ошибка" };
    if (status === "cancelled") return { cls: "", text: "Отменено" };
    if (status === "review") return { cls: "running", text: "Ожидает старта" };
    if (["queued", "running", "preparing", "processing"].includes(status)) {
      return { cls: "running", text: "В работе" };
    }
    return { cls: "", text: status || "—" };
  }

  function contrastInk(hex) {
    const m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(String(hex || ""));
    if (!m) return "#09090B";
    const lin = (c) => {
      const s = parseInt(c, 16) / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    const lum = 0.2126 * lin(m[1]) + 0.7152 * lin(m[2]) + 0.0722 * lin(m[3]);
    return lum > 0.34 ? "#09090B" : "#FAFAFA";
  }

  function applyTheme(theme, palA, palB, persist) {
    const valid = normalizeThemeKey(theme);
    ui.theme = valid;
    if (palA && /^#[0-9a-fA-F]{6}$/.test(palA)) ui.paletteA = palA;
    if (palB && /^#[0-9a-fA-F]{6}$/.test(palB)) ui.paletteB = palB;
    const root = document.documentElement;
    root.dataset.theme = ui.theme;
    if (ui.theme === "custom") {
      root.style.setProperty("--theme-a", ui.paletteA);
      root.style.setProperty("--theme-b", ui.paletteB);
      root.style.setProperty("--action-ink", contrastInk(ui.paletteA));
    } else {
      root.style.removeProperty("--theme-a");
      root.style.removeProperty("--theme-b");
      root.style.removeProperty("--action-ink");
    }
    try {
      localStorage.setItem("krlzTheme", ui.theme);
      localStorage.setItem("krlzPalA", ui.paletteA);
      localStorage.setItem("krlzPalB", ui.paletteB);
    } catch (_) {}
    if (persist) {
      clearTimeout(ui.saveThemeTimer);
      ui.saveThemeTimer = setTimeout(() => {
        window.krlzApi("/api/settings", {
          method: "POST",
          body: JSON.stringify({ theme: ui.theme, palette_a: ui.paletteA, palette_b: ui.paletteB }),
        }).catch(() => {});
      }, 220);
    }
  }

  async function syncSettings() {
    try {
      const conf = await window.krlzApi("/api/settings");
      window.krlzState.settingsData = conf;
      document.body.classList.toggle("perf-mode", !!conf.perf_mode);
      applyTheme(conf.theme || "obsidian", conf.palette_a || "#0ea5e9", conf.palette_b || "#f59e0b", false);
    } catch (_) {}
  }

  function updateRing(ringId, valId, percent, color) {
    const ring = $(ringId);
    const val = $(valId);
    if (!ring || !val) return;
    const p = percent == null || Number.isNaN(Number(percent)) ? 0 : Math.max(0, Math.min(100, Math.round(Number(percent))));
    ring.value = p;
    ring.style.setProperty("--value", String(p));
    if (color) ring.style.setProperty("--ring-color", color);
    ring.textContent = `${p}%`;
    val.textContent = percent == null ? "н/д" : `${p}%`;
  }

  function onHealth(h) {
    const dot = $("#gpuDot");
    const nameEl = $("#gpuName");
    if (dot) {
      dot.classList.toggle("ok", Boolean(h && h.ok));
      dot.classList.toggle("err", Boolean(h && !h.ok));
    }
    if (nameEl && !window.krlzState.sysData?.gpu?.name) {
      nameEl.textContent = h && h.ok ? "Движок готов" : "ffmpeg не найден";
    }
  }

  function onSystem(data) {
    if (!data) return;
    const gpu = data.gpu || {};
    const app = data.app || {};
    const ram = data.ram || {};
    const cpu = data.cpu;
    const hwRaw = String(app.hw || "").replace("h264_", "").toUpperCase();
    const chip = hwRaw || (gpu.discrete ? "GPU" : "CPU");
    const name = gpu.name ? String(gpu.name) : (hwRaw ? `Аппаратный ${hwRaw}` : "Процессор (CPU)");
    const wModel = String(app.whisper_model || "small");
    const wLabel = wModel === "large-v3-turbo" ? "Large v3 Turbo" : wModel === "medium" ? "Medium" : "Small";
    const loadPct = Math.round(gpu.percent != null ? gpu.percent : (cpu || 0));

    const nameEl = $("#gpuName");
    const chipEl = $("#gpuChip");
    const metaEl = $("#gpuMeta");
    const loadEl = $("#gpuLoad");
    const barEl = $("#gpuMiniBar");
    const dotEl = $("#gpuDot");
    if (nameEl) nameEl.textContent = name;
    if (chipEl) chipEl.textContent = chip;
    if (metaEl) metaEl.textContent = `Whisper ${wLabel}${app.whisper_cuda ? " · CUDA" : ""}`;
    if (loadEl) loadEl.textContent = `${loadPct}%`;
    if (barEl) barEl.style.width = `${Math.max(4, Math.min(100, loadPct))}%`;
    if (dotEl && !dotEl.classList.contains("err")) dotEl.classList.add("ok");

    // Live-update Dashboard circular rings without re-rendering DOM!
    if (!window.krlzState.current && window.krlzState.nav === "dashboard") {
      updateRing("#ringCpu", "#ringCpuVal", cpu, "var(--signal)");
      updateRing("#ringGpu", "#ringGpuVal", gpu.percent, "var(--signal-2)");
      updateRing("#ringRam", "#ringRamVal", ram.percent, "var(--success)");
      const subGpu = $("#ringGpuSub");
      const subRam = $("#ringRamSub");
      const subCpu = $("#ringCpuSub");
      if (subGpu) subGpu.textContent = gpu.name ? String(gpu.name).replace(/NVIDIA GeForce |AMD Radeon |\(R\)|\(TM\)| Graphics/gi, "").trim() : chip;
      if (subRam && ram.total_mb) subRam.textContent = `${fmtGb(ram.used_mb)} / ${fmtGb(ram.total_mb)} ГБ`;
      if (subCpu) subCpu.textContent = data.job?.stage ? "В работе" : "Простой";
      const hwPill = $("#dashHwPill");
      if (hwPill) hwPill.textContent = `Кодировщик: ${chip}`;
      const wPill = $("#dashWhisperPill");
      if (wPill) wPill.textContent = `Whisper: ${wLabel}${app.whisper_cuda ? " (CUDA)" : " (CPU)"}`;
    }
  }

  /* ---------------- 1. Dashboard (Главная) ---------------- */

  function dashboardHTML() {
    const recent = (window.krlzState.projects || []).slice(0, 6);
    const clips = (ui.gameClips || []).slice(0, 6);
    const streamers = (window.krlzState.settingsData?.streamers || []).slice(0, 8);

    const recentTiles = recent.length ? recent.map((p) => {
      const st = statusInfo(p.status);
      return `<div class="tile tile-live" data-open-pid="${p.id}">
        <div class="tile-avatar">${esc((p.title || p.url || "?").charAt(0).toUpperCase())}</div>
        <div class="tile-body">
          <div class="tile-title">${esc(p.title || p.url)}</div>
          <div class="tile-sub">${Number(p.clips_count ?? 0)} ${plural(Number(p.clips_count ?? 0), "клип", "клипа", "клипов")} · ${esc(st.text)}</div>
        </div>
      </div>`;
    }).join("") : `<div class="hint">Проектов пока нет — создайте новый.</div>`;

    const clipTiles = clips.length ? clips.map((c) => `<div class="tile tile-off">
        <div class="tile-avatar">${esc((c.name || "?").charAt(0).toUpperCase())}</div>
        <div class="tile-body">
          <div class="tile-title">${esc(c.name)}</div>
          <div class="tile-sub">${c.duration ? `${c.duration} с` : "Слой игры"}</div>
        </div>
      </div>`).join("") : `<div class="hint">Залипашек пока нет.</div>`;

    const streamerRows = streamers.length ? streamers.map((s) => {
      const name = String(s.name || s.login || s.id || "стример");
      const initial = name.charAt(0).toUpperCase() || "?";
      return `<div class="tracker-row">
        <div class="tile-avatar">${esc(initial)}</div>
        <div class="tile-body">
          <div class="tile-title">${esc(name)}</div>
          <div class="tile-sub">${s.live ? "Эфир" : "Офлайн"}</div>
        </div>
      </div>`;
    }).join("") : `<div class="hint">Стримеры не настроены.</div>`;

    return `
      <section class="page-head">
        <div>
          <h1>Студия</h1>
          <p>Последние проекты, залипалки и стримеры — в одном месте.</p>
        </div>
        <button class="btn-primary" id="dashNewBtn" type="button" style="display:inline-flex;align-items:center;gap:7px">${SVG.plus}<span>Новый проект</span></button>
      </section>

      <div class="studio-grid">
        <div class="studio-card">
          <div class="card-title-row"><h2>Последние проекты</h2></div>
          <div class="tile-grid">${recentTiles}</div>
        </div>

        <div class="studio-card">
          <div class="card-title-row"><h2>Залипалки</h2></div>
          <div class="tile-grid">${clipTiles}</div>
        </div>

        <div class="studio-card">
          <div class="card-title-row"><h2>Стримеры</h2></div>
          <div class="tracker-list">${streamerRows}</div>
        </div>

        <div class="studio-card">
          <div class="card-title-row"><h2>Действия</h2></div>
          <div class="tile-grid">
            <button class="tile tile-live" id="dashNewTileBtn" type="button">
              <div class="tile-avatar">+</div>
              <div class="tile-body">
                <div class="tile-title">Новый проект</div>
                <div class="tile-sub">Выбрать источник и режим</div>
              </div>
            </button>
          </div>
        </div>
      </div>
    `;
  }

  /* ---------------- 1b. Legacy dashboard (kept for onSystem rings) ---------------- */

  function dashboardLegacyHTML() {
    const sys = window.krlzState.sysData || {};
    const cpu = Math.round(sys.cpu || 0);
    const gpuPct = Math.round(sys.gpu?.percent || 0);
    const ramPct = Math.round(sys.ram?.percent || 0);
    const gpuName = sys.gpu?.name ? String(sys.gpu.name).replace(/NVIDIA GeForce |AMD Radeon |\(R\)|\(TM\)| Graphics/gi, "").trim() : "Определяю…";
    const ramSub = sys.ram?.total_mb ? `${fmtGb(sys.ram.used_mb)} / ${fmtGb(sys.ram.total_mb)} ГБ` : "Память";
    const hwChip = String(sys.app?.hw || "").replace("h264_", "").toUpperCase() || "CPU";
    const wKey = String(sys.app?.whisper_model || "small");
    const wLabel = wKey === "large-v3-turbo" ? "Large v3 Turbo" : wKey === "medium" ? "Medium" : "Small";

    const recent = window.krlzState.projects.slice(0, 5);
    const activeJobs = window.krlzState.projects.filter((p) => ["queued", "running", "preparing", "processing"].includes(p.status));

    return `
      <section class="page-head">
        <div>
          <h1>Студия монтажа KrlzCut</h1>
          <p>Локальный рендер FFmpeg и распознавание речи Whisper на этом компьютере — видео остаётся на диске.</p>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          <button class="btn-primary" id="dashNewBtn" type="button" style="display:inline-flex;align-items:center;gap:7px">${SVG.plus}<span>Создать проект</span></button>
        </div>
      </section>

      <section class="dash-modes">
        <button class="mode-launch-card featured" data-launch-mode="ai" type="button">
          <span class="mode-num"><span>01 · WHISPER + ИИ</span><span class="mode-pill-tag">Основной</span></span>
          <h3>Нарезка по речи</h3>
          <p>Транскрипция Whisper, 8 сценариев отбора фрагментов, автокадрирование по лицу и субтитры.</p>
          <span class="mode-cta">Настроить проект ${SVG.arrow}</span>
        </button>

        <button class="mode-launch-card" data-launch-mode="stream" type="button">
          <span class="mode-num"><span>02 · ПРЯМОЙ ЭФИР</span><span class="mode-pill-tag">Поток</span></span>
          <h3>Запись и нарезка стримов</h3>
          <p>Захват прямых трансляций YouTube, Twitch и Kick с выделением фрагментов во время эфира.</p>
          <span class="mode-cta">Подключить эфир ${SVG.arrow}</span>
        </button>

        <button class="mode-launch-card" data-launch-mode="even" type="button">
          <span class="mode-num"><span>03 · FFMPEG</span><span class="mode-pill-tag">Без Whisper</span></span>
          <h3>Равномерная нарезка</h3>
          <p>Деление длинного видео на равные отрезки напрямую через FFmpeg без этапа транскрипции.</p>
          <span class="mode-cta">Разделить видео ${SVG.arrow}</span>
        </button>
      </section>

      <section class="dash-grid">
        <div style="display:flex;flex-direction:column;gap:16px">
          <div class="studio-card">
            <div class="card-title-row">
              <h2>Недавние проекты</h2>
              <button class="btn-ghost" id="dashAllProjBtn" type="button" style="height:32px;padding:0 12px;font-size:12.5px">Открыть все (${window.krlzState.projects.length})</button>
            </div>
            ${recent.length ? `<div class="recent-list">
              ${recent.map((p) => {
                const st = statusInfo(p.status);
                const clipsCnt = Number(p.clips_count ?? p.meta?.clips ?? 0);
                return `<div class="recent-row" data-open-pid="${p.id}">
                  <div class="recent-thumb">${p.thumb_url ? `<img src="${esc(p.thumb_url)}" alt="" loading="lazy" />` : "Нет кадра"}</div>
                  <div class="recent-info">
                    <div class="recent-title">${esc(p.title || p.url)}</div>
                    <div class="recent-meta">
                      <span>${clipsCnt} ${plural(clipsCnt, "клип", "клипа", "клипов")}</span>
                      ${p.duration ? `<span>${window.krlzFmtDur(p.duration)}</span>` : ""}
                      ${p.size_bytes ? `<span>${fmtBytes(p.size_bytes)}</span>` : ""}
                    </div>
                  </div>
                  <span class="status-pill ${st.cls}">${esc(st.text)}</span>
                </div>`;
              }).join("")}
            </div>` : `<div class="hint" style="padding:18px 4px">Проектов пока нет — выберите режим выше или откройте локальный видеофайл.</div>`}

            <div class="quick-tools">
              <button class="quick-tool-btn" id="dashLocalBtn" type="button">
                ${SVG.folder}<span>Открыть видеофайл</span>
              </button>
              <button class="quick-tool-btn" id="dashThemeBtn" type="button">
                ${SVG.palette}<span>Настроить тему</span>
              </button>
              <button class="quick-tool-btn" id="dashWhisperBtn" type="button">
                ${SVG.mic}<span>Выбрать модель Whisper</span>
              </button>
            </div>
          </div>
        </div>

        <div style="display:flex;flex-direction:column;gap:16px">
          <div class="studio-card">
            <div class="card-title-row">
              <h2>Ресурсы системы</h2>
              <span class="status-pill done">Локально</span>
            </div>
            <div class="rings-row">
              <div class="ring-tile">
                <div class="ring-wrap">
                  <progress id="ringCpu" class="progress-ring" value="${cpu}" max="100" style="--value:${cpu};--ring-color:var(--signal)" aria-label="Загрузка процессора CPU">${cpu}%</progress>
                  <span class="ring-center" aria-hidden="true"><b id="ringCpuVal">${cpu}%</b><small>CPU</small></span>
                </div>
                <span class="ring-sub" id="ringCpuSub">${sys.job?.stage ? "В работе" : "Простой"}</span>
              </div>

              <div class="ring-tile">
                <div class="ring-wrap">
                  <progress id="ringGpu" class="progress-ring" value="${gpuPct}" max="100" style="--value:${gpuPct};--ring-color:var(--signal-2)" aria-label="Загрузка видеокарты GPU">${gpuPct}%</progress>
                  <span class="ring-center" aria-hidden="true"><b id="ringGpuVal">${sys.gpu?.percent == null ? "н/д" : `${gpuPct}%`}</b><small>GPU</small></span>
                </div>
                <span class="ring-sub" id="ringGpuSub" title="${esc(gpuName)}">${esc(gpuName)}</span>
              </div>

              <div class="ring-tile">
                <div class="ring-wrap">
                  <progress id="ringRam" class="progress-ring" value="${ramPct}" max="100" style="--value:${ramPct};--ring-color:var(--success)" aria-label="Использование оперативной памяти RAM">${ramPct}%</progress>
                  <span class="ring-center" aria-hidden="true"><b id="ringRamVal">${ramPct}%</b><small>RAM</small></span>
                </div>
                <span class="ring-sub" id="ringRamSub">${esc(ramSub)}</span>
              </div>
            </div>
            <div class="sys-hw-strip">
              <span class="sys-hw-pill" id="dashHwPill">Кодировщик: ${esc(hwChip)}</span>
              <span class="sys-hw-pill" id="dashWhisperPill">Whisper: ${esc(wLabel)}${sys.app?.whisper_cuda ? " (CUDA)" : " (CPU)"}</span>
            </div>
          </div>

          <div class="studio-card">
            <div class="card-title-row">
              <h2>Очередь рендера</h2>
              <button class="btn-ghost" id="dashQueueBtn" type="button" style="height:30px;padding:0 10px;font-size:12px">Перейти в очередь</button>
            </div>
            ${activeJobs.length ? activeJobs.slice(0, 3).map((p) => `
              <div style="margin-bottom:10px">
                <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:5px">
                  <b style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:75%">${esc(p.title || p.url)}</b>
                  <span style="font-variant-numeric:tabular-nums">${Math.round(p.progress || 0)}%</span>
                </div>
                <div class="queue-bar"><i style="width:${Math.max(4, Math.round(p.progress || 0))}%"></i></div>
                <div style="font-size:12px;color:var(--muted);margin-top:4px">${esc(p.stage || "Обработка…")}</div>
              </div>
            `).join("") : `<div class="hint">Активных задач рендера нет.</div>`}
          </div>
        </div>
      </section>
    `;
  }

  function bindDashboard() {
    $("#dashNewBtn")?.addEventListener("click", () => navigate("new"));
    $("#dashNewTileBtn")?.addEventListener("click", () => navigate("new"));
    $("#dashAllProjBtn")?.addEventListener("click", () => navigate("projects"));
    $("#dashQueueBtn")?.addEventListener("click", () => navigate("queue"));
    $("#dashThemeBtn")?.addEventListener("click", () => navigate("settings"));
    $("#dashWhisperBtn")?.addEventListener("click", () => navigate("settings"));
    $("#dashLocalBtn")?.addEventListener("click", () => {
      ui.sourceTab = "file";
      navigate("new");
    });
    $$("[data-launch-mode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        window.krlzState.opts.cutMode = btn.dataset.launchMode || "ai";
        navigate("new");
      });
    });
    $$("[data-open-pid]").forEach((row) => {
      row.addEventListener("click", () => window.krlzOpenProject(row.dataset.openPid));
    });
  }

  /* ---------------- 2. New Project (Новый проект + 8 AI Presets + Sticky Summary) ---------------- */

  function newProjectHTML() {
    const o = window.krlzState.opts;
    if (o.cutMode === "stream" && ui.sourceTab !== "link") ui.sourceTab = "link";
    const presetObj = AI_PRESETS.find((p) => p.key === (o.aiPreset || "best")) || AI_PRESETS[0];
    const modeTitle = o.cutMode === "stream" ? "Нарезка стримов" : o.cutMode === "even" ? "Обычная нарезка (FFmpeg)" : "ИИ-нарезка";
    const aspectLabels = {
      "9:16": "9:16 Вертикальный",
      "4:5": "4:5 Пост",
      "1:1": "1:1 Квадрат",
      "16:9": "16:9 Горизонтальный",
      "3:4": "3:4 Портрет",
      "2:3": "2:3 Классика",
      "4:3": "4:3 Экран",
      "21:9": "21:9 Кино",
    };
    const extraAspects = ["3:4", "2:3", "4:3", "21:9"];
    const curSpeed = Number(o.speed || 1.0);
    const moreOpen = extraAspects.includes(o.aspect) || Math.abs(curSpeed - 1.0) >= 0.01 || o.loudnorm === false || Boolean(o.cutPauses);
    const framingLabels = { auto: "По лицу (AI)", crop: "По центру", blur: "Размытый фон" };
    const langLabels = { auto: "Автоопределение", ru: "Русский", en: "English" };

    return `
      <section class="page-head">
        <div>
          <h1>Новый проект</h1>
          <p>Настройте шаблон, режим, пресет и стиль — справа сразу виден итог перед запуском.</p>
        </div>
        <div class="page-head-actions">
          <button class="btn-ghost" id="newOpenTemplatesBtn" type="button">Выбрать шаблон (${ui.templates.length})</button>
        </div>
      </section>

      ${ui.profiles.length ? `
      <div class="studio-card" style="margin-bottom:14px;padding:12px 16px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
            <span class="hint" style="font-weight:600;color:var(--text)">Brand Kit:</span>
            <button class="mini-chip ${!o.profileId ? "active" : ""}" data-apply-kit="" type="button">Без профиля</button>
            ${ui.profiles.map((k) => `<button class="mini-chip ${o.profileId === k.id ? "active" : ""}" data-apply-kit="${esc(k.id)}" type="button">${esc(k.name)}</button>`).join("")}
          </div>
          <button class="mini-chip" id="newManageKitsBtn" type="button">Настроить профили</button>
        </div>
      </div>` : ""}

      <div class="new-layout">
        <div class="new-col">
          <div class="studio-card">
            <div class="card-title-row"><h3>1. Источник видео</h3></div>
            <div class="source-tabs">
              <button class="source-tab ${ui.sourceTab === "link" ? "active" : ""}" data-src-tab="link" type="button">Ссылка</button>
              <button class="source-tab ${ui.sourceTab === "file" ? "active" : ""}" data-src-tab="file" type="button" ${o.cutMode === "stream" ? 'disabled title="Для записи прямых эфиров используется ссылка на поток"' : ""}>Локальный файл</button>
            </div>

            ${ui.sourceTab === "link" ? `
              <div style="display:flex;gap:10px;align-items:center">
                <input id="urlInput" class="input" type="url" value="${esc(ui.newUrl)}" style="flex:1;height:44px;padding:0 14px;font-size:13.5px" placeholder="${o.cutMode === "stream" ? "https://youtube.com/live/... или https://twitch.tv/..." : "Вставьте ссылку на YouTube, Twitch, Rutube, VK или прямой MP4…"}" />
              </div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:10px;flex-wrap:wrap">
                <span class="hint">Поддерживается выбор дорожки озвучки и HD-качества перед стартом.</span>
                <select id="cookiesSel" style="height:32px;padding:0 10px;border-radius:9px;background:rgba(255,255,255,0.06);border:1px solid var(--separator);font-size:12px">
                  <option value="" ${!o.cookies ? "selected" : ""}>Cookies: без браузера</option>
                  <option value="chrome" ${o.cookies === "chrome" ? "selected" : ""}>Cookies: Chrome</option>
                  <option value="edge" ${o.cookies === "edge" ? "selected" : ""}>Cookies: Edge</option>
                  <option value="firefox" ${o.cookies === "firefox" ? "selected" : ""}>Cookies: Firefox</option>
                </select>
              </div>
            ` : `
              <div id="newDropzone" style="padding:30px 18px;border-radius:15px;border:1.5px dashed var(--accent-border);background:rgba(255,255,255,0.025);text-align:center;cursor:pointer">
                <div style="font-size:15px;font-weight:660;margin-bottom:6px">Перетащите видео или аудио сюда</div>
                <div class="hint" style="margin-bottom:14px">MP4, MOV, MKV, WebM, AVI, MP3, WAV — файлы до 64 ГБ открываются мгновенно без копирования</div>
                <button class="btn-primary" id="newPickFileBtn" type="button">Выбрать файл на компьютере</button>
              </div>
            `}
          </div>

          <div class="studio-card">
            <div class="card-title-row"><h3>2. Режим обработки</h3></div>
            <div class="mode-select-grid">
              <button class="mode-opt-card ${o.cutMode === "ai" ? "active" : ""}" data-cut-mode="ai" type="button">
                <b>ИИ-нарезка</b>
                <small>Whisper + поиск лучших моментов + живые субтитры</small>
              </button>
              <button class="mode-opt-card ${o.cutMode === "stream" ? "active" : ""}" data-cut-mode="stream" type="button">
                <b>Нарезка стримов</b>
                <small>Запись прямого эфира и автонарезка на лету</small>
              </button>
              <button class="mode-opt-card ${o.cutMode === "even" ? "active" : ""}" data-cut-mode="even" type="button">
                <b>Равномерная (FFmpeg)</b>
                <small>Деление на равные фрагменты напрямую через FFmpeg без Whisper</small>
              </button>
            </div>
          </div>

          ${o.cutMode !== "even" ? `
          <div class="studio-card">
            <div class="card-title-row">
              <h3>3. ИИ-пресет поиска моментов</h3>
              <label style="display:inline-flex;align-items:center;gap:8px;font-size:12.5px;color:var(--text);cursor:pointer">
                <input type="checkbox" id="newAiModeToggle" ${o.aiMode ? "checked" : ""} ${window.krlzState.ai?.configured ? "" : "disabled"} />
                <span>Подбор через LLM</span>
              </label>
            </div>
            <div class="preset-grid">
              ${AI_PRESETS.map((p) => `<button class="preset-pill ${(o.aiPreset || "best") === p.key ? "active" : ""}" data-ai-preset="${p.key}" type="button">${esc(p.label)}</button>`).join("")}
            </div>
            <div class="preset-desc-box" id="presetDescBox">${esc(presetObj.desc)}</div>
            <div style="margin-top:10px">
              <input id="newAiPrompt" type="text" value="${esc(o.aiPrompt || "")}" placeholder="Своё уточнение для ИИ (необязательно), например: ищи только про деньги и кейсы…" style="width:100%;height:38px;padding:0 12px;font-size:13px" />
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:8px;flex-wrap:wrap">
              <span class="hint" id="newAiModeHint">${window.krlzState.ai?.configured
                ? (o.aiMode
                    ? `LLM активен: ${esc(window.krlzState.ai.model || window.krlzState.ai.provider || "настроено")} — уточнение и пресет передаются модели.`
                    : "LLM выключен — отбор идёт локальной эвристикой по пресету.")
                : "API-ключ LLM не задан — используется локальный отбор по пресету. Уточнение выше работает после подключения ИИ."}</span>
              ${!window.krlzState.ai?.configured ? `<button class="mini-chip" id="newSetupAiBtn" type="button" style="height:28px;font-size:12px">Настроить ИИ</button>` : ""}
            </div>
          </div>` : ""}

          <div class="studio-card">
            <div class="card-title-row"><h3>${o.cutMode !== "even" ? "4." : "3."} Формат, длительность и субтитры</h3></div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px">
              <div>
                <div class="hint" style="margin-bottom:6px">Количество клипов</div>
                <div class="chip-row">
                  ${[5, 10, 20, 0].map((n) => `<button class="mini-chip ${o.count === n ? "active" : ""}" data-opt-count="${n}" type="button">${n === 0 ? "Все" : n}</button>`).join("")}
                </div>
              </div>
              <div>
                <div class="hint" style="margin-bottom:6px">Длительность клипа</div>
                <div class="chip-row">
                  ${Object.entries(DUR_PRESETS).map(([k, v]) => `<button class="mini-chip ${o.dur === k ? "active" : ""}" data-opt-dur="${k}" type="button">${v.label}</button>`).join("")}
                </div>
              </div>
              <div>
                <div class="hint" style="margin-bottom:6px">Формат кадра</div>
                <div class="chip-row">
                  ${["9:16", "4:5", "1:1", "16:9"].map((a) => `<button class="mini-chip ${o.aspect === a ? "active" : ""}" data-opt-aspect="${a}" type="button">${a}</button>`).join("")}
                </div>
              </div>
              <div>
                <div class="hint" style="margin-bottom:6px">Кадрирование</div>
                <div class="chip-row">
                  ${[["auto", "По лицу"], ["crop", "По центру"], ["blur", "Размытие"]].map(([k, lbl]) => `<button class="mini-chip ${o.mode === k ? "active" : ""}" data-opt-mode="${k}" type="button">${lbl}</button>`).join("")}
                </div>
              </div>
              <div>
                <div class="hint" style="margin-bottom:6px">Язык речи</div>
                <div class="chip-row">
                  ${[["auto", "Авто"], ["ru", "Русский"], ["en", "English"]].map(([k, lbl]) => `<button class="mini-chip ${(o.language || "auto") === k ? "active" : ""}" data-opt-lang="${k}" type="button">${lbl}</button>`).join("")}
                </div>
              </div>
              <div>
                <div class="hint" style="margin-bottom:6px">Субтитры и анимация</div>
                <div class="chip-row">
                  <button class="mini-chip ${o.subtitles ? "active" : ""}" id="newToggleSubs" type="button">${o.subtitles ? "Субтитры: Вкл" : "Субтитры: Выкл"}</button>
                  ${[["pop", "Pop"], ["wordpop", "Пословно"], ["bounce", "Bounce"], ["slide", "Slide"], ["fade", "Fade"], ["none", "Нет"]].map(([k, lbl]) => `<button class="mini-chip ${(o.subAnim || "pop") === k ? "active" : ""}" data-opt-anim="${k}" type="button">${lbl}</button>`).join("")}
                </div>
                ${o.subtitles ? `<div class="chip-row" style="margin-top:6px">
                  ${[["classic", "Классика"], ["plate", "Плашка"], ["neon", "Неон"], ["shadow", "Тень"], ["minimal", "Минимал"]].map(([k, lbl]) => `<button class="mini-chip ${(o.subStyle || "classic") === k ? "active" : ""}" data-opt-substyle="${k}" type="button">${lbl}</button>`).join("")}
                </div>` : ""}
              </div>
            </div>

            <details class="studio-more" ${moreOpen ? "open" : ""}>
              <summary>Дополнительно: редкие форматы, скорость и громкость</summary>
              <div class="studio-more-body">
                <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px">
                  <div>
                    <div class="hint" style="margin-bottom:6px">Дополнительные форматы кадра</div>
                    <div class="chip-row">
                      ${extraAspects.map((a) => `<button class="mini-chip ${o.aspect === a ? "active" : ""}" data-opt-aspect="${a}" type="button">${a}</button>`).join("")}
                    </div>
                  </div>
                  <div>
                    <div class="hint" style="margin-bottom:6px">Скорость воспроизведения</div>
                    <div class="chip-row">
                      ${[0.8, 0.9, 1.0, 1.1, 1.2, 1.35, 1.5].map((sp) => `<button class="mini-chip ${Math.abs(curSpeed - sp) < 0.01 ? "active" : ""}" data-opt-speed="${sp}" type="button">${sp === 1.0 ? "1×" : `${sp}×`}</button>`).join("")}
                    </div>
                  </div>
                </div>
                <div style="display:flex;gap:16px;flex-wrap:wrap;font-size:12.5px">
                  <label style="display:inline-flex;align-items:center;gap:7px;cursor:pointer">
                    <input type="checkbox" id="newLoudnorm" ${o.loudnorm !== false ? "checked" : ""} />
                    <span>Нормализация громкости (−14 LUFS)</span>
                  </label>
                  <label style="display:inline-flex;align-items:center;gap:7px;cursor:pointer">
                    <input type="checkbox" id="newCutPauses" ${o.cutPauses ? "checked" : ""} />
                    <span>Вырезать длинные паузы тишины</span>
                  </label>
                </div>
              </div>
            </details>
          </div>

          <div class="studio-card">
            <div class="card-title-row"><h3>${o.cutMode !== "even" ? "5." : "4."} Автоматизация, пул фонов и музыка</h3></div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px">
              <div>
                <label style="display:flex;align-items:center;gap:7px;font-size:13px;font-weight:600;margin-bottom:8px;cursor:pointer">
                  <input type="checkbox" id="newGamePoolOn" ${o.gamePool?.enabled ? "checked" : ""} />
                  <span>Пул Слоя игры (случайный фон)</span>
                </label>
                ${o.gamePool?.enabled ? `
                  <div style="display:flex;flex-direction:column;gap:8px">
                    <div class="chip-row">
                      ${[["all", "Все"], ["balls", "1. Шарики"], ["video", "2. Видео"], ["custom", "3. Мои"]].map(([g, lbl]) => `<button class="mini-chip ${(o.gamePool.group || "all") === g ? "active" : ""}" data-pool-group="${g}" type="button">${lbl}</button>`).join("")}
                    </div>
                    <select id="newGamePoolTag" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px">
                      <option value="all" ${(o.gamePool.tag || "all") === "all" ? "selected" : ""}>Все теги в группе</option>
                      ${Array.from(new Set(ui.gameClips.filter((c) => !o.gamePool.group || o.gamePool.group === "all" || (c.group || "custom") === o.gamePool.group).flatMap((c) => c.tags || []))).map((tag) => `<option value="${esc(tag)}" ${o.gamePool.tag === tag ? "selected" : ""}>Тег: ${esc(tag)}</option>`).join("")}
                    </select>
                    <div class="chip-row">
                      ${["60/40", "50/50", "65/35", "70/30"].map((sp) => `<button class="mini-chip ${(o.gamePool.split || "60/40") === sp ? "active" : ""}" data-pool-split="${sp}" type="button">${sp}</button>`).join("")}
                    </div>
                  </div>
                ` : `<div class="hint">Каждому клипу подбирается свой случайный фон (Шарики, Видео или Мои) без повторов.</div>`}
              </div>

              <div>
                <label style="display:flex;align-items:center;gap:7px;font-size:13px;font-weight:600;margin-bottom:8px;cursor:pointer">
                  <input type="checkbox" id="newBgmOn" ${o.bgm?.enabled ? "checked" : ""} ${ui.bgmTracks.length ? "" : "disabled"} />
                  <span>Фоновая музыка (BGM)</span>
                </label>
                ${ui.bgmTracks.length ? `
                  <div style="display:flex;flex-direction:column;gap:8px">
                    <select id="newBgmSel" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px">
                      ${ui.bgmTracks.map((t) => `<option value="${esc(t.id)}" ${(o.bgm?.track_id || ui.bgmTracks[0]?.id) === t.id ? "selected" : ""}>${esc(t.name)} (${t.duration} с)</option>`).join("")}
                    </select>
                    <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);cursor:pointer">
                      <input type="checkbox" id="newBgmDuck" ${o.bgm?.ducking !== false ? "checked" : ""} /> Авто-приглушение под речью (-22 дБ)
                    </label>
                  </div>
                ` : `<div class="hint">Загрузите MP3/WAV треки в Настройках или Редакторе клипа.</div>`}
              </div>

              <div style="display:flex;flex-direction:column;gap:9px;justify-content:center">
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600;cursor:pointer">
                  <input type="checkbox" id="newStreamSplitOn" ${o.autoStreamSplit ? "checked" : ""} />
                  <span>Стрим-раскладка: вебка сверху + контент снизу</span>
                </label>
                ${o.autoStreamSplit ? `
                  <div style="display:flex;flex-direction:column;gap:7px;padding-left:22px">
                    <div class="chip-row">
                      ${[[0.34, "34/66"], [0.38, "38/62"], [0.42, "42/58"], [0.48, "48/52"]].map(([r, lbl]) => `<button class="mini-chip ${Math.abs(Number(o.streamSplitRatio || 0.38) - r) < 0.02 ? "active" : ""}" data-stream-ratio="${r}" type="button">${lbl}</button>`).join("")}
                    </div>
                    <div class="chip-row">
                      <button class="mini-chip ${(o.streamContentFit || "cover") === "cover" ? "active" : ""}" data-stream-fit="cover" type="button">Заполнить низ</button>
                      <button class="mini-chip ${o.streamContentFit === "blur" ? "active" : ""}" data-stream-fit="blur" type="button">Весь экран + размытие</button>
                    </div>
                    <select id="newStreamCorner" style="height:32px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                      <option value="" ${!o.streamCamCorner ? "selected" : ""}>Угол вебки: Автопоиск рамки</option>
                      <option value="top-left" ${o.streamCamCorner === "top-left" ? "selected" : ""}>Верх-лево</option>
                      <option value="top-right" ${o.streamCamCorner === "top-right" ? "selected" : ""}>Верх-право</option>
                      <option value="bottom-left" ${o.streamCamCorner === "bottom-left" ? "selected" : ""}>Низ-лево</option>
                      <option value="bottom-right" ${o.streamCamCorner === "bottom-right" ? "selected" : ""}>Низ-право</option>
                    </select>
                  </div>
                ` : ""}
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:12.5px;cursor:pointer">
                  <input type="checkbox" id="newPunchZoom" ${o.punchInZoom ? "checked" : ""} />
                  <span>Hook Punch-In Zoom (первые 3 сек)</span>
                </label>
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:12.5px;cursor:pointer">
                  <input type="checkbox" id="newDualSplit" ${o.autoDualSplit !== false ? "checked" : ""} />
                  <span>Авто 2-спикерный сплит (интервью)</span>
                </label>
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:12.5px;cursor:pointer">
                  <input type="checkbox" id="newBotDeliver" ${o.botDeliver ? "checked" : ""} />
                  <span>Отправлять готовые клипы в бот</span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <aside class="studio-card summary-sticky">
          <div class="card-title-row" style="margin-bottom:4px">
            <h3>Итог проекта</h3>
            <span class="status-pill running">Готов к запуску</span>
          </div>
          <div class="summary-rows">
            <div class="summary-row"><span>Режим</span><b>${esc(modeTitle)}</b></div>
            ${o.cutMode !== "even" ? `<div class="summary-row"><span>ИИ-пресет</span><b>${esc(presetObj.label)}</b></div>` : ""}
            ${o.cutMode !== "even" ? `<div class="summary-row"><span>Отбор моментов</span><b>${o.aiMode && window.krlzState.ai?.configured ? esc(window.krlzState.ai.model || "LLM") : "Локальный"}</b></div>` : ""}
            <div class="summary-row"><span>Клипов</span><b>${o.count === 0 ? "Все подходящие" : `до ${o.count}`}</b></div>
            <div class="summary-row"><span>Длительность</span><b>${esc((DUR_PRESETS[o.dur] || DUR_PRESETS["20-45"]).label)}</b></div>
            <div class="summary-row"><span>Формат</span><b>${esc(aspectLabels[o.aspect] || o.aspect)}</b></div>
            <div class="summary-row"><span>Кадрирование</span><b>${esc(framingLabels[o.mode] || o.mode)}</b></div>
            <div class="summary-row"><span>Язык</span><b>${esc(langLabels[o.language || "auto"] || "Авто")}</b></div>
            <div class="summary-row"><span>Субтитры</span><b>${o.subtitles && o.cutMode !== "even" ? `Вкл · ${(o.subAnim || "pop").toUpperCase()}` : "Выкл"}</b></div>
            ${o.profileId ? `<div class="summary-row"><span>Brand Kit</span><b>${esc((ui.profiles.find((k) => k.id === o.profileId) || {}).name || "Выбран")}</b></div>` : ""}
            ${Math.abs(curSpeed - 1.0) >= 0.01 ? `<div class="summary-row"><span>Скорость</span><b>${curSpeed}×</b></div>` : ""}
            ${o.loudnorm === false ? `<div class="summary-row"><span>Громкость</span><b>Оригинал</b></div>` : ""}
            ${o.autoStreamSplit ? `<div class="summary-row"><span>Стрим-сплит</span><b>Вебка сверху (${Math.round(Number(o.streamSplitRatio || 0.38) * 100)}%)</b></div>` : ""}
            ${o.gamePool?.enabled ? `<div class="summary-row"><span>Пул фонов</span><b>${esc(o.gamePool.split || "60/40")} · ${esc(({ all: "Все", balls: "Шарики", video: "Видео", custom: "Мои" })[o.gamePool.group || "all"] || "Все")}</b></div>` : ""}
            ${o.bgm?.enabled ? `<div class="summary-row"><span>Музыка</span><b>${o.bgm.ducking !== false ? "BGM + Ducking" : "BGM"}</b></div>` : ""}
            ${o.botDeliver ? `<div class="summary-row"><span>Одобрение</span><b>Telegram / Discord</b></div>` : ""}
          </div>

          <button class="btn-launch-big" id="newLaunchBtn" type="button">
            ${ui.sourceTab === "file" ? "Выбрать файл и запустить" : o.cutMode === "stream" ? "Подключиться к стриму" : o.cutMode === "even" ? "Нарезать через FFmpeg" : "Создать клипы"}
          </button>
          <div class="hint" style="text-align:center">Рендер выполняется локально на этом компьютере. После нарезки любой клип открывается в редакторе.</div>
        </aside>
      </div>
    `;
  }

  function bindNewProject() {
    $$("[data-apply-kit]").forEach((b) => {
      b.addEventListener("click", () => {
        const kid = b.dataset.applyKit;
        if (!kid) {
          window.krlzState.opts.profileId = "";
          window.krlzState.opts.watermark = null;
          window.krlzState.opts.introAssetId = "";
          window.krlzState.opts.outroAssetId = "";
          window.krlzState.opts.gamePool = null;
          window.krlzState.opts.bgm = null;
          window.krlzState.opts.punchInZoom = false;
          window.krlzState.opts.botDeliver = false;
          window.krlzState.opts.speed = 1.0;
          window.krlzState.opts.loudnorm = true;
          renderNavView(true);
          return;
        }
        const kit = ui.profiles.find((k) => k.id === kid);
        if (kit) {
          applyBrandKitToOpts(kit);
          window.krlzToast(`Применён Brand Kit «${kit.name}»`);
          renderNavView(true);
        }
      });
    });
    $("#newOpenTemplatesBtn")?.addEventListener("click", () => navigate("templates"));
    $("#newManageKitsBtn")?.addEventListener("click", () => navigate("settings"));
    $("#newGamePoolOn")?.addEventListener("change", (e) => {
      if (e.target.checked) {
        window.krlzState.opts.gamePool = { enabled: true, group: window.krlzState.opts.gamePool?.group || "all", tag: window.krlzState.opts.gamePool?.tag || "all", split: window.krlzState.opts.gamePool?.split || "60/40", clip_ids: [] };
      } else {
        window.krlzState.opts.gamePool = null;
      }
      renderNavView(true);
    });
    $$("[data-pool-group]").forEach((b) => {
      b.addEventListener("click", () => {
        if (window.krlzState.opts.gamePool) {
          window.krlzState.opts.gamePool.group = b.dataset.poolGroup || "all";
          window.krlzState.opts.gamePool.tag = "all";
        }
        renderNavView(true);
      });
    });
    $("#newGamePoolTag")?.addEventListener("change", (e) => {
      if (window.krlzState.opts.gamePool) window.krlzState.opts.gamePool.tag = e.target.value;
      renderNavView(true);
    });
    $$("[data-pool-split]").forEach((b) => {
      b.addEventListener("click", () => {
        if (window.krlzState.opts.gamePool) window.krlzState.opts.gamePool.split = b.dataset.poolSplit;
        renderNavView(true);
      });
    });
    $("#newBgmOn")?.addEventListener("change", (e) => {
      if (e.target.checked && ui.bgmTracks.length) {
        const tid = $("#newBgmSel")?.value || ui.bgmTracks[0].id;
        window.krlzState.opts.bgm = { enabled: true, track_id: tid, volume_db: -14, ducking: $("#newBgmDuck")?.checked !== false, duck_db: -22 };
      } else {
        window.krlzState.opts.bgm = null;
      }
      renderNavView(true);
    });
    $("#newBgmSel")?.addEventListener("change", (e) => {
      if (window.krlzState.opts.bgm) window.krlzState.opts.bgm.track_id = e.target.value;
    });
    $("#newBgmDuck")?.addEventListener("change", (e) => {
      if (window.krlzState.opts.bgm) window.krlzState.opts.bgm.ducking = e.target.checked;
      renderNavView(true);
    });
    $("#newStreamSplitOn")?.addEventListener("change", (e) => {
      window.krlzState.opts.autoStreamSplit = e.target.checked;
      if (window.krlzState.opts.autoStreamSplit && !window.krlzState.opts.streamSplitRatio) window.krlzState.opts.streamSplitRatio = 0.38;
      renderNavView(true);
    });
    $$("[data-stream-ratio]").forEach((b) => {
      b.addEventListener("click", () => {
        window.krlzState.opts.streamSplitRatio = Number(b.dataset.streamRatio) || 0.38;
        renderNavView(true);
      });
    });
    $$("[data-stream-fit]").forEach((b) => {
      b.addEventListener("click", () => {
        window.krlzState.opts.streamContentFit = b.dataset.streamFit || "cover";
        renderNavView(true);
      });
    });
    $("#newStreamCorner")?.addEventListener("change", (e) => {
      window.krlzState.opts.streamCamCorner = e.target.value;
    });
    $("#newPunchZoom")?.addEventListener("change", (e) => { window.krlzState.opts.punchInZoom = e.target.checked; });
    $("#newDualSplit")?.addEventListener("change", (e) => { window.krlzState.opts.autoDualSplit = e.target.checked; });
    $("#newBotDeliver")?.addEventListener("change", (e) => { window.krlzState.opts.botDeliver = e.target.checked; renderNavView(true); });

    $$("[data-src-tab]").forEach((b) => {
      b.addEventListener("click", () => {
        if (b.disabled) return;
        ui.sourceTab = b.dataset.srcTab;
        renderNavView(true);
      });
    });
    $$("[data-cut-mode]").forEach((b) => {
      b.addEventListener("click", () => {
        window.krlzState.opts.cutMode = b.dataset.cutMode;
        if (window.krlzState.opts.cutMode === "stream") ui.sourceTab = "link";
        renderNavView(true);
      });
    });
    $$("[data-ai-preset]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.aiPreset = b.dataset.aiPreset; renderNavView(true); });
    });
    $$("[data-opt-count]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.count = Number(b.dataset.optCount); renderNavView(true); });
    });
    $$("[data-opt-dur]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.dur = b.dataset.optDur; renderNavView(true); });
    });
    $$("[data-opt-aspect]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.aspect = b.dataset.optAspect; renderNavView(true); });
    });
    $$("[data-opt-mode]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.mode = b.dataset.optMode; renderNavView(true); });
    });
    $$("[data-opt-lang]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.language = b.dataset.optLang; renderNavView(true); });
    });
    $$("[data-opt-anim]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.subAnim = b.dataset.optAnim; renderNavView(true); });
    });
    $$("[data-opt-substyle]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.subStyle = b.dataset.optSubstyle; renderNavView(true); });
    });
    $$("[data-opt-speed]").forEach((b) => {
      b.addEventListener("click", () => { window.krlzState.opts.speed = Number(b.dataset.optSpeed) || 1.0; renderNavView(true); });
    });
    $("#newLoudnorm")?.addEventListener("change", (e) => { window.krlzState.opts.loudnorm = e.target.checked; renderNavView(true); });
    $("#newCutPauses")?.addEventListener("change", (e) => { window.krlzState.opts.cutPauses = e.target.checked; });
    $("#newToggleSubs")?.addEventListener("click", () => {
      window.krlzState.opts.subtitles = !window.krlzState.opts.subtitles;
      renderNavView(true);
    });
    $("#cookiesSel")?.addEventListener("change", (e) => { window.krlzState.opts.cookies = e.target.value; });
    $("#newAiPrompt")?.addEventListener("input", (e) => {
      window.krlzState.opts.aiPrompt = e.target.value;
      if (e.target.value.trim() && window.krlzState.ai?.configured && !window.krlzState.opts.aiMode && !window.krlzState.opts.aiModeTouched) {
        window.krlzState.opts.aiMode = true;
        if ($("#newAiModeToggle")) $("#newAiModeToggle").checked = true;
      }
    });
    $("#newAiModeToggle")?.addEventListener("change", (e) => {
      window.krlzState.opts.aiModeTouched = true;
      window.krlzState.opts.aiMode = Boolean(e.target.checked);
      renderNavView(true);
    });
    $("#newSetupAiBtn")?.addEventListener("click", () => {
      if (typeof openSettings === "function") openSettings();
      else navigate("settings");
    });

    const pickLocal = async () => {
      const native = window.pywebview && window.pywebview.api;
      if (native && typeof native.choose_media_file === "function") {
        try {
          const res = await native.choose_media_file();
          if (res && res.ok && res.path) { openLocalFile(res.path); return; }
          if (res && res.cancelled) return;
        } catch (_) {}
      }
      $("#fileInput")?.click();
    };

    $("#newPickFileBtn")?.addEventListener("click", pickLocal);
    const dz = $("#newDropzone");
    if (dz) {
      dz.addEventListener("click", (e) => { if (!e.target.closest("button")) pickLocal(); });
      dz.addEventListener("dragover", (e) => { e.preventDefault(); dz.style.background = "var(--accent-soft)"; });
      dz.addEventListener("dragleave", () => { dz.style.background = "rgba(255,255,255,0.025)"; });
      dz.addEventListener("drop", (e) => {
        e.preventDefault();
        dz.style.background = "rgba(255,255,255,0.025)";
        const file = e.dataTransfer?.files?.[0];
        if (file) uploadFile(file);
      });
    }

    const launch = async () => {
      if (ui.sourceTab === "file") {
        pickLocal();
        return;
      }
      const input = $("#urlInput");
      const url = (input && input.value || "").trim();
      if (!url) {
        input?.focus();
        window.krlzToast("Вставьте ссылку на видео или эфир", "err");
        return;
      }
      if (window.krlzState.opts.cutMode === "stream") {
        try {
          const project = await window.krlzApi("/api/streams", {
            method: "POST",
            body: JSON.stringify({ url, options: heroOptions() }),
          });
          ui.newUrl = "";
          await window.krlzLoadProjects();
          window.krlzOpenProject(project.id);
        } catch (err) { window.krlzToast(err.message, "err"); }
        return;
      }
      askQuality(url);
    };

    $("#newLaunchBtn")?.addEventListener("click", launch);
    $("#urlInput")?.addEventListener("input", (e) => { ui.newUrl = e.target.value; });
    $("#urlInput")?.addEventListener("keydown", (e) => { if (e.key === "Enter") launch(); });
  }

  /* ---------------- 3. Projects Library (Проекты + Фильтры + Предпросмотр + Переименование) ---------------- */

  function filteredProjects() {
    const q = ui.libQuery.trim().toLowerCase();
    return window.krlzState.projects.filter((p) => {
      if (ui.libFilter === "done" && p.status !== "done") return false;
      if (ui.libFilter === "running" && !["queued", "running", "preparing", "processing", "review"].includes(p.status)) return false;
      if (ui.libFilter === "error" && p.status !== "error") return false;
      if (q && !(String(p.title || "") + " " + String(p.url || "")).toLowerCase().includes(q)) return false;
      return true;
    });
  }

  function projectsContentHTML() {
    const items = filteredProjects();
    const sel = items.find((p) => p.id === ui.selectedPid) || items[0] || null;
    if (sel) ui.selectedPid = sel.id;
    return `
      <div class="lib-layout ${sel ? "" : "no-preview"}">
        <div>
          ${items.length ? `<div class="lib-grid ${ui.libView === "list" ? "list-view" : ""}">
            ${items.map((p) => {
              const st = statusInfo(p.status);
              const clipsCnt = Number(p.clips_count ?? p.meta?.clips ?? 0);
              return `<article class="proj-card ${sel && sel.id === p.id ? "selected" : ""}" data-sel-pid="${p.id}">
                <div class="proj-thumb">
                  ${p.thumb_url ? `<img src="${esc(p.thumb_url)}" alt="" loading="lazy" />` : `<span>Нет превью</span>`}
                  <div class="proj-thumb-badges">
                    <span class="proj-badge">${clipsCnt} ${plural(clipsCnt, "клип", "клипа", "клипов")}</span>
                    ${p.duration ? `<span class="proj-badge">${window.krlzFmtDur(p.duration)}</span>` : ""}
                  </div>
                </div>
                <div class="proj-card-body">
                  <div class="proj-card-title" title="${esc(p.title || p.url)}">${esc(p.title || p.url)}</div>
                  <div class="proj-card-meta">
                    <span class="status-pill ${st.cls}">${esc(st.text)}</span>
                    <span>${fmtBytes(p.size_bytes)}</span>
                  </div>
                </div>
              </article>`;
            }).join("")}
          </div>` : `<div class="studio-card" style="text-align:center;padding:42px 20px">
            <div style="font-size:16px;font-weight:600;margin-bottom:6px">Ничего не найдено</div>
            <div class="hint">Попробуйте сбросить фильтр или создайте новый проект.</div>
          </div>`}
        </div>

        ${sel ? `<aside class="studio-card inspector-panel">
          <div class="inspector-media">
            ${sel.thumb_url ? `<img src="${esc(sel.thumb_url)}" alt="" />` : `<div style="height:100%;display:grid;place-items:center;color:var(--muted)">Превью появится после загрузки</div>`}
          </div>
          <div>
            <h3 style="margin:0 0 6px;font-size:16px;line-height:1.3">${esc(sel.title || sel.url)}</h3>
            <div class="hint">${Number(sel.clips_count ?? 0)} ${plural(Number(sel.clips_count ?? 0), "клип", "клипа", "клипов")} · ${sel.duration ? window.krlzFmtDur(sel.duration) : "—"} · ${fmtBytes(sel.size_bytes)}</div>
          </div>
          <div style="display:flex;flex-direction:column;gap:8px">
            <button class="btn-primary" id="inspOpenBtn" type="button" style="width:100%">Открыть проект</button>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
              <button class="btn-ghost" id="inspRenameBtn" type="button">Переименовать</button>
              <button class="btn-ghost danger" id="inspDeleteBtn" type="button">Удалить</button>
            </div>
          </div>
        </aside>` : ""}
      </div>
    `;
  }

  function projectsLibraryHTML() {
    const all = window.krlzState.projects;
    const cntDone = all.filter((p) => p.status === "done").length;
    const cntRun = all.filter((p) => ["queued", "running", "preparing", "processing", "review"].includes(p.status)).length;
    const cntErr = all.filter((p) => p.status === "error").length;

    return `
      <section class="page-head">
        <div>
          <h1>Проекты</h1>
          <p>Вся библиотека нарезок с быстрым предпросмотром, поиском и переименованием.</p>
        </div>
        <button class="btn-primary" id="libNewBtn" type="button" style="display:inline-flex;align-items:center;gap:7px">${SVG.plus}<span>Создать проект</span></button>
      </section>

      <div class="lib-toolbar">
        <div class="filter-pills">
          <button class="filter-pill ${ui.libFilter === "all" ? "active" : ""}" data-lib-filter="all" type="button">Все (${all.length})</button>
          <button class="filter-pill ${ui.libFilter === "done" ? "active" : ""}" data-lib-filter="done" type="button">Готовые (${cntDone})</button>
          <button class="filter-pill ${ui.libFilter === "running" ? "active" : ""}" data-lib-filter="running" type="button">В работе (${cntRun})</button>
          <button class="filter-pill ${ui.libFilter === "error" ? "active" : ""}" data-lib-filter="error" type="button">Ошибки (${cntErr})</button>
        </div>
        <div class="lib-search">
          <input id="libSearchInput" type="search" value="${esc(ui.libQuery)}" placeholder="Поиск проекта…" />
          <button class="mini-chip ${ui.libView === "grid" ? "active" : ""}" data-lib-view="grid" type="button">Сетка</button>
          <button class="mini-chip ${ui.libView === "list" ? "active" : ""}" data-lib-view="list" type="button">Список</button>
        </div>
      </div>

      <div id="libContent">${projectsContentHTML()}</div>
    `;
  }

  function bindProjectsContent() {
    $$("[data-sel-pid]").forEach((card) => {
      card.addEventListener("click", () => {
        ui.selectedPid = card.dataset.selPid;
        const box = $("#libContent");
        if (box) { box.innerHTML = projectsContentHTML(); bindProjectsContent(); }
      });
      card.addEventListener("dblclick", () => window.krlzOpenProject(card.dataset.selPid));
    });
    const sel = window.krlzState.projects.find((p) => p.id === ui.selectedPid);
    $("#inspOpenBtn")?.addEventListener("click", () => sel && window.krlzOpenProject(sel.id));
    $("#inspRenameBtn")?.addEventListener("click", () => sel && renameProject(sel));
    $("#inspDeleteBtn")?.addEventListener("click", async () => {
      if (!sel) return;
      if (!confirm(`Удалить проект «${sel.title || sel.url}» и все его клипы?`)) return;
      try {
        await window.krlzApi(`/api/projects/${sel.id}`, { method: "DELETE" });
        window.krlzToast("Проект удалён");
        ui.selectedPid = null;
        await window.krlzLoadProjects();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
  }

  function bindProjectsLibrary() {
    $("#libNewBtn")?.addEventListener("click", () => navigate("new"));
    $$("[data-lib-filter]").forEach((b) => {
      b.addEventListener("click", () => { ui.libFilter = b.dataset.libFilter; renderNavView(true); });
    });
    $$("[data-lib-view]").forEach((b) => {
      b.addEventListener("click", () => { ui.libView = b.dataset.libView; renderNavView(true); });
    });
    $("#libSearchInput")?.addEventListener("input", (e) => {
      ui.libQuery = e.target.value;
      const box = $("#libContent");
      if (box) { box.innerHTML = projectsContentHTML(); bindProjectsContent(); }
    });
    bindProjectsContent();
  }

  function renameProject(project) {
    if (!project) return;
    const modal = $("#modal");
    modal.classList.remove("hidden");
    modal.innerHTML = `
      <div class="modal-backdrop" data-close></div>
      <div class="modal-panel" style="max-width:460px">
        <div class="modal-head">
          <h3>Переименовать проект</h3>
          <button class="modal-close" id="renClose" type="button">×</button>
        </div>
        <div style="margin:14px 0">
          <input id="renInput" type="text" value="${esc(project.title || "")}" maxlength="160" style="width:100%;height:42px;padding:0 13px;border-radius:11px;background:rgba(255,255,255,0.06);border:1px solid var(--hairline)" />
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px">
          <button class="btn-ghost" id="renCancel" type="button">Отмена</button>
          <button class="btn-primary" id="renSave" type="button">Сохранить</button>
        </div>
      </div>
    `;
    const close = () => window.krlzCloseModal();
    $("#renClose")?.addEventListener("click", close);
    $("#renCancel")?.addEventListener("click", close);
    const save = async () => {
      const title = ($("#renInput")?.value || "").trim();
      if (!title) { window.krlzToast("Введите название проекта", "err"); return; }
      try {
        await window.krlzApi(`/api/projects/${project.id}`, { method: "PATCH", body: JSON.stringify({ title }) });
        window.krlzToast("Проект переименован");
        close();
        await window.krlzLoadProjects();
        if (window.krlzState.current === project.id) await window.krlzLoadDetail(true);
        else renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    };
    $("#renSave")?.addEventListener("click", save);
    $("#renInput")?.addEventListener("keydown", (e) => { if (e.key === "Enter") save(); });
    $("#renInput")?.focus();
  }

  /* ---------------- 4. Queue (Очередь) ---------------- */

  function queueHTML() {
    const active = window.krlzState.projects.filter((p) => ["queued", "running", "preparing", "processing"].includes(p.status));
    const finished = window.krlzState.projects.filter((p) => !["queued", "running", "preparing", "processing"].includes(p.status)).slice(0, 10);

    return `
      <section class="page-head">
        <div>
          <h1>Очередь обработки</h1>
          <p>Отслеживание активных задач рендера, загрузок и завершённых проектов.</p>
        </div>
        <button class="btn-ghost" id="queueRefreshBtn" type="button">Обновить</button>
      </section>

      <div class="studio-card" style="margin-bottom:18px">
        <div class="card-title-row">
          <h2>В работе (${active.length})</h2>
        </div>
        ${active.length ? `<div class="queue-list">
          ${active.map((p) => `
            <div class="queue-item">
              <div class="queue-top">
                <div style="min-width:0">
                  <b style="font-size:15px">${esc(p.title || p.url)}</b>
                  <div class="hint">${esc(p.stage || "Обработка…")}</div>
                </div>
                <div style="display:flex;gap:8px;align-items:center">
                  <b>${Math.round(p.progress || 0)}%</b>
                  <button class="btn-ghost" data-q-open="${p.id}" type="button" style="padding:6px 11px;font-size:12px">Открыть</button>
                  <button class="btn-ghost danger" data-q-cancel="${p.id}" type="button" style="padding:6px 11px;font-size:12px">Отменить</button>
                </div>
              </div>
              <div class="queue-bar"><i style="width:${Math.max(4, Math.round(p.progress || 0))}%"></i></div>
            </div>
          `).join("")}
        </div>` : `<div class="hint" style="padding:12px 0">Сейчас очередь пуста.</div>`}
      </div>

      <div class="studio-card">
        <div class="card-title-row"><h2>Недавно завершённые</h2></div>
        ${finished.length ? `<div class="recent-list">
          ${finished.map((p) => {
            const st = statusInfo(p.status);
            return `<div class="recent-row" data-q-open="${p.id}">
              <div class="recent-thumb">${p.thumb_url ? `<img src="${esc(p.thumb_url)}" alt="" loading="lazy" />` : "—"}</div>
              <div class="recent-info">
                <div class="recent-title">${esc(p.title || p.url)}</div>
                <div class="recent-meta">
                  <span>${Number(p.clips_count ?? 0)} ${plural(Number(p.clips_count ?? 0), "клип", "клипа", "клипов")}</span>
                  <span>${esc(p.error ? p.error.slice(0, 70) : (p.stage || "Завершено"))}</span>
                </div>
              </div>
              <span class="status-pill ${st.cls}">${esc(st.text)}</span>
            </div>`;
          }).join("")}
        </div>` : `<div class="hint">История пока пуста.</div>`}
      </div>
    `;
  }

  function bindQueue() {
    $("#queueRefreshBtn")?.addEventListener("click", async () => { await window.krlzLoadProjects(); renderNavView(true); });
    $$("[data-q-open]").forEach((el) => el.addEventListener("click", () => window.krlzOpenProject(el.dataset.qOpen)));
    $$("[data-q-cancel]").forEach((el) => {
      el.addEventListener("click", async (e) => {
        e.stopPropagation();
        try {
          await window.krlzApi(`/api/projects/${el.dataset.qCancel}/cancel`, { method: "POST" });
          window.krlzToast("Задача отменена");
          await window.krlzLoadProjects();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
  }

  /* ---------------- 5. Full-Page Settings (Темы, 2-цветная палитра, Whisper, Рендер, ИИ, Диск) ---------------- */

  async function loadSettingsViewData() {
    try {
      const [conf, whisper, storage] = await Promise.all([
        window.krlzApi("/api/settings"),
        window.krlzApi("/api/whisper/models"),
        window.krlzApi("/api/storage"),
        loadProAssetsData(),
      ]);
      window.krlzState.settingsData = conf;
      window.krlzState.whisperData = whisper;
      ui.storage = storage;
      applyTheme(conf.theme || "obsidian", conf.palette_a || ui.paletteA, conf.palette_b || ui.paletteB, false);
    } catch (e) { console.error(e); }
  }

  function settingsPageHTML() {
    const conf = window.krlzState.settingsData || {};
    const wData = window.krlzState.whisperData || { active: "small", cuda: false, models: [] };
    const st = ui.storage || {};
    const rq = conf.render_quality || "balanced";
    const enc = conf.encoder || "auto";

    return `
      <section class="page-head">
        <div>
          <h1>Настройки KrlzCut</h1>
          <p>Темы, 2-цветная палитра, локальные модели Whisper, кодировщик и хранилище.</p>
        </div>
        <button class="btn-ghost" id="setDiagBtn" type="button">Журнал диагностики</button>
      </section>

      <div class="settings-grid">
        <div class="studio-card settings-span-2">
          <div class="card-title-row">
            <h2>Оформление и цветовая палитра</h2>
            <span class="hint">Применяется мгновенно</span>
          </div>
          <div class="theme-grid">
            ${THEMES.map((t) => {
              const g = t.key === "custom"
                ? `linear-gradient(135deg, ${ui.paletteA}, ${ui.paletteB})`
                : `linear-gradient(135deg, ${t.a}, ${t.b})`;
              return `<button class="theme-card ${ui.theme === t.key ? "active" : ""}" data-set-theme="${t.key}" type="button">
                <div class="theme-swatch-bar" style="background:${g}"></div>
                <b>${esc(t.name)}</b>
                <small>${esc(t.sub)}</small>
              </button>`;
            }).join("")}
          </div>

          <div class="palette-box">
            <b style="font-size:13px">Своя 2-цветная палитра:</b>
            <label class="color-pick-field">
              <span>Цвет 1</span>
              <input type="color" id="palAPicker" value="${esc(ui.paletteA)}" />
              <input type="text" id="palAHex" value="${esc(ui.paletteA)}" maxlength="7" />
            </label>
            <label class="color-pick-field">
              <span>Цвет 2</span>
              <input type="color" id="palBPicker" value="${esc(ui.paletteB)}" />
              <input type="text" id="palBHex" value="${esc(ui.paletteB)}" maxlength="7" />
            </label>
            <div class="chip-row" style="margin-left:auto">
              ${PALETTE_SWATCHES.map(([a, b, lbl]) => `<button class="mini-chip" data-pal-pair="${a},${b}" type="button" style="border-left:4px solid ${a};border-right:4px solid ${b}">${lbl}</button>`).join("")}
            </div>
          </div>
        </div>

        <div class="studio-card settings-span-2">
          <div class="card-title-row">
            <h2>Модели распознавания речи (Whisper)</h2>
            <span class="status-pill ${wData.cuda ? "done" : ""}">${wData.cuda ? "Ускорение GPU (CUDA)" : "Режим CPU"}</span>
          </div>
          <div class="whisper-grid">
            ${(wData.models || []).map((m) => `
              <div class="whisper-card ${m.active ? "active" : ""}">
                <div class="whisper-card-head">
                  <b>${esc(m.name)}</b>
                  ${m.active ? `<span class="status-pill done">Активна</span>` : m.downloaded ? `<span class="status-pill">Скачана</span>` : `<span class="status-pill">Не скачана</span>`}
                </div>
                <div class="whisper-meta">
                  <span>${esc(m.size_label)}</span>
                  <span>${esc(m.speed)}</span>
                  <span>Точность: ${esc(m.accuracy)}</span>
                </div>
                <p>${esc(m.desc)}</p>
                ${m.error ? `<div style="font-size:11.5px;color:#fca5a5">${esc(m.error)}</div>` : ""}
                <div class="whisper-actions">
                  ${m.downloading
                    ? `<button class="btn-ghost" disabled type="button" style="flex:1">Скачивается…</button>`
                    : m.downloaded
                      ? (m.active
                          ? `<button class="btn-ghost" disabled type="button" style="flex:1">Используется сейчас</button>`
                          : `<button class="btn-primary" data-w-select="${m.key}" type="button" style="flex:1">Выбрать</button>`)
                      : `<button class="btn-primary" data-w-dl="${m.key}" type="button" style="flex:1">Скачать (${esc(m.size_label)})</button>`
                  }
                  ${m.can_delete && !m.active ? `<button class="btn-ghost danger" data-w-del="${m.key}" type="button" title="Удалить с диска">Удалить</button>` : ""}
                </div>
              </div>
            `).join("")}
          </div>
        </div>

        <div class="studio-card">
          <div class="card-title-row"><h3>Обработка и рендер</h3></div>
          <div style="display:flex;flex-direction:column;gap:14px">
            <div>
              <div class="hint" style="margin-bottom:6px">Качество рендера</div>
              <div class="chip-row">
                ${[["fast", "Быстро"], ["balanced", "Сбалансировано"], ["high", "Высокое"]].map(([k, lbl]) => `<button class="mini-chip ${rq === k ? "active" : ""}" data-set-rq="${k}" type="button">${lbl}</button>`).join("")}
              </div>
            </div>
            <div>
              <div class="hint" style="margin-bottom:6px">Быстрый режим (минимум UI — меньше RAM/CPU)</div>
              <button class="mini-chip ${conf.perf_mode ? "active" : ""}" id="setPerfModeBtn" type="button">${conf.perf_mode ? "Вкл" : "Выкл"}</button>
            </div>
            <div>
              <div class="hint" style="margin-bottom:6px">Кодировщик видео</div>
              <div class="chip-row">
                ${[["auto", "Авто"], ["gpu", "Видеокарта (GPU)"], ["cpu", "Процессор (CPU)"]].map(([k, lbl]) => `<button class="mini-chip ${enc === k ? "active" : ""}" data-set-enc="${k}" type="button">${lbl}</button>`).join("")}
              </div>
            </div>
            <div>
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>Мощность рендера</span><b id="setPowerVal">${conf.power ?? 65}%</b>
              </div>
              <input id="setPowerRange" type="range" min="0" max="100" step="5" value="${conf.power ?? 65}" style="width:100%" />
            </div>
            <div>
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
                <span>Лимит нагрузки CPU (Windows)</span><b id="setCpuVal">${conf.cpu_limit ?? 100}%</b>
              </div>
              <input id="setCpuRange" type="range" min="25" max="100" step="5" value="${conf.cpu_limit ?? 100}" style="width:100%" />
            </div>
            <details class="studio-more" ${ui.benchResult || ui.benchRunning ? "open" : ""}>
              <summary>Дополнительно: проверка скорости энкодеров (CPU vs GPU)</summary>
              <div class="studio-more-body">
                <div class="hint">Кодирует 5 секунд 1080×1920 на CPU и доступном GPU для реального замера ускорения на этом компьютере.</div>
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                  <button class="btn-ghost" id="setBenchBtn" type="button" ${ui.benchRunning ? "disabled" : ""}>${ui.benchRunning ? "Выполняю тест…" : "Прогнать тест (5 с)"}</button>
                </div>
                ${ui.benchResult ? `
                  <div class="bench-result-bar">
                    <span>CPU (${esc(ui.benchResult.cpu_encoder)}): <b>${(ui.benchResult.cpu_ms / 1000).toFixed(2)} с</b></span>
                    ${ui.benchResult.gpu_encoder && ui.benchResult.gpu_ms
                      ? `<span>GPU (${esc(ui.benchResult.gpu_encoder)}): <b>${(ui.benchResult.gpu_ms / 1000).toFixed(2)} с</b></span>
                         <span>Ускорение: <b>${ui.benchResult.ratio}×</b></span>`
                      : `<span>GPU: <b>недоступен (используется CPU)</b></span>`}
                  </div>
                ` : ""}
              </div>
            </details>
          </div>
        </div>

        <div class="studio-card">
          <div class="card-title-row"><h3>ИИ-модель (LLM), папки и диск</h3></div>
          <div style="display:flex;flex-direction:column;gap:12px">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 12px;border-radius:12px;background:rgba(255,255,255,0.035);border:1px solid var(--separator)">
              <div>
                <b style="font-size:13.5px">Настройка LLM / API-ключа и папок</b>
                <div class="hint">Провайдер: ${esc(conf.ai?.provider || "выкл")} · Модель: ${esc(conf.ai?.model || "не выбрана")}</div>
              </div>
              <button class="btn-ghost" id="setAdvancedBtn" type="button">Открыть</button>
            </div>

            <div style="padding:12px;border-radius:12px;background:rgba(255,255,255,0.035);border:1px solid var(--separator)">
              <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:8px">
                <span>Занято на диске</span><b>${fmtBytes(st.total_bytes)}</b>
              </div>
              <div class="hint" style="margin-bottom:10px">Исходники: ${fmtBytes(st.sources_bytes)} · Клипы: ${fmtBytes(st.clips_bytes)} · Кэш и временные: ${fmtBytes((st.temp_bytes || 0) + (st.cache_bytes || 0))}</div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="btn-ghost" id="setCleanCacheBtn" type="button">Очистить кэш</button>
                <button class="btn-ghost danger" id="setCleanAllBtn" type="button">Очистить кэш и исходники</button>
              </div>
            </div>
          </div>
        </div>

        <div class="studio-card settings-span-2">
          <div class="card-title-row">
            <h2>Brand Kits (Профили каналов) и брендовые ассеты</h2>
            <span class="hint">Водяной знак, интро/аутро (до 15 с) и библиотека BGM</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;padding-top:12px;border-top:1px solid var(--border)">
            <div style="display:flex;flex-direction:column;gap:10px">
              <b style="font-size:13px">Сохранённые Brand Kits (${ui.profiles.length})</b>
              ${(() => {
                const editKit = ui.editingKitId ? ui.profiles.find((p) => p.id === ui.editingKitId) : null;
                if (ui.editingKitId && !editKit) ui.editingKitId = "";
                const editWmId = editKit?.config?.watermark?.enabled ? (editKit.config.watermark.asset_id || "") : "";
                const editWmPos = editKit?.config?.watermark?.position || "top-right";
                const editIntroId = editKit?.config?.intro_asset_id || "";
                const editOutroId = editKit?.config?.outro_asset_id || "";
                const listHtml = ui.profiles.length ? `<div style="display:flex;flex-direction:column">` + ui.profiles.map((k) => {
                  const isDef = conf.default_profile_id === k.id;
                  const isEd = Boolean(editKit && editKit.id === k.id);
                  return `
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px solid var(--border)">
                    <div style="min-width:0">
                      <div style="font-size:13px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(k.name)} ${isDef ? `<span class="status-pill done" style="font-size:10px;padding:1px 6px">По умолчанию</span>` : ""}</div>
                      <div class="hint" style="font-size:11.5px">${esc(k.config?.aspect || "9:16")} · ${esc(k.config?.sub_font || "montserrat")}${k.config?.watermark?.enabled ? " · логотип" : ""}${k.config?.intro_asset_id ? " · интро" : ""}${k.config?.outro_asset_id ? " · аутро" : ""}${k.config?.bgm?.enabled ? " · BGM" : ""}</div>
                    </div>
                    <div style="display:flex;gap:6px;flex:none">
                      <button class="mini-chip ${isDef ? "active" : ""}" data-kit-default="${esc(k.id)}" data-kit-is-default="${isDef ? "1" : ""}" type="button" title="${isDef ? "Снять профиль по умолчанию" : "Использовать по умолчанию для бота"}">${isDef ? "Снять" : "По умолч."}</button>
                      <button class="mini-chip ${isEd ? "active" : ""}" data-kit-edit="${esc(k.id)}" type="button" title="Изменить название, логотип, интро/аутро или настройки">${isEd ? "Редактируется" : "Изменить"}</button>
                      <button class="mini-chip" data-kit-del="${esc(k.id)}" type="button" style="color:#fca5a5">Удалить</button>
                    </div>
                  </div>`;
                }).join("") + `</div>` : `<div class="hint">Профилей пока нет — создайте профиль ниже из текущих настроек нового проекта.</div>`;
                return `${listHtml}
              <div style="display:flex;flex-direction:column;gap:8px;padding-top:10px;border-top:1px solid var(--border)">
                ${editKit ? `<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
                  <span style="font-size:12px;font-weight:600;color:var(--text)">Редактирование: ${esc(editKit.name)}</span>
                  <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);cursor:pointer"><input type="checkbox" id="kitSyncOpts" /> Подтянуть настройки «Нового проекта»</label>
                </div>` : ""}
                <input id="kitNewName" type="text" value="${esc(editKit ? editKit.name : "")}" placeholder="Название Brand Kit (например: Подкаст-канал)" style="height:36px;padding:0 11px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:13px" />
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
                  <select id="kitWmSel" style="height:34px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                    <option value="" ${!editWmId ? "selected" : ""}>Водяной знак: нет</option>
                    ${ui.brandAssets.filter((a) => a.kind === "watermark").map((a) => `<option value="${esc(a.id)}" ${editWmId === a.id ? "selected" : ""}>${esc(a.name)}</option>`).join("")}
                  </select>
                  <select id="kitWmPos" style="height:34px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                    <option value="top-right" ${editWmPos === "top-right" ? "selected" : ""}>Угол: сверху справа</option>
                    <option value="top-left" ${editWmPos === "top-left" ? "selected" : ""}>Угол: сверху слева</option>
                    <option value="bottom-right" ${editWmPos === "bottom-right" ? "selected" : ""}>Угол: снизу справа</option>
                    <option value="bottom-left" ${editWmPos === "bottom-left" ? "selected" : ""}>Угол: снизу слева</option>
                  </select>
                  <select id="kitIntroSel" style="height:34px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                    <option value="" ${!editIntroId ? "selected" : ""}>Интро: нет</option>
                    ${ui.brandAssets.filter((a) => a.kind === "intro" || a.kind === "outro").map((a) => `<option value="${esc(a.id)}" ${editIntroId === a.id ? "selected" : ""}>${esc(a.name)} (${a.duration} с)</option>`).join("")}
                  </select>
                  <select id="kitOutroSel" style="height:34px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                    <option value="" ${!editOutroId ? "selected" : ""}>Аутро: нет</option>
                    ${ui.brandAssets.filter((a) => a.kind === "outro" || a.kind === "intro").map((a) => `<option value="${esc(a.id)}" ${editOutroId === a.id ? "selected" : ""}>${esc(a.name)} (${a.duration} с)</option>`).join("")}
                  </select>
                </div>
                <div style="display:flex;gap:8px">
                  <button class="btn-primary" id="kitCreateBtn" type="button" style="flex:1;height:36px">${editKit ? "Сохранить изменения" : "Сохранить Brand Kit"}</button>
                  ${editKit ? `<button class="btn-ghost" id="kitCancelEditBtn" type="button" style="height:36px">Отмена</button>` : ""}
                </div>
              </div>`;
              })()}
            </div>

            <div style="display:flex;flex-direction:column;gap:10px">
              <b style="font-size:13px">Ассеты и фоновая музыка (BGM)</b>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button class="mini-chip" id="upWmBtn" type="button">+ Логотип (PNG/WebP)</button>
                <button class="mini-chip" id="upIntroBtn" type="button">+ Интро (≤ 15 с)</button>
                <button class="mini-chip" id="upOutroBtn" type="button">+ Аутро (≤ 15 с)</button>
                <button class="mini-chip" id="upBgmBtn" type="button">+ Трек BGM</button>
                <input id="upWmFile" type="file" accept=".png,.webp,image/png,image/webp" class="hidden" />
                <input id="upIntroFile" type="file" accept=".mp4,.mov,.webm,video/*" class="hidden" />
                <input id="upOutroFile" type="file" accept=".mp4,.mov,.webm,video/*" class="hidden" />
                <input id="upBgmFile" type="file" accept=".mp3,.wav,.m4a,.ogg,.flac,audio/*" class="hidden" />
              </div>
              <div style="display:flex;flex-direction:column;max-height:210px;overflow:auto">
                ${ui.brandAssets.map((a) => `
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0;border-top:1px solid var(--border);font-size:12px">
                    <span><b>[${esc(a.kind)}]</b> ${esc(a.name)} ${a.duration ? `· ${a.duration} с` : `${a.width}×${a.height}`}</span>
                    <button class="mini-chip" data-del-asset="${esc(a.id)}" type="button" style="color:#fca5a5">Удалить</button>
                  </div>
                `).join("")}
                ${ui.bgmTracks.map((t) => `
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:7px 0;border-top:1px solid var(--border);font-size:12px">
                    <span><b>[BGM]</b> ${esc(t.name)} · ${t.duration} с</span>
                    ${t.builtin
                      ? `<span class="status-pill" style="height:22px;font-size:11px">Встроенный</span>`
                      : `<button class="mini-chip" data-del-bgm="${esc(t.id)}" type="button" style="color:#fca5a5">Удалить</button>`}
                  </div>
                `).join("")}
                ${!ui.brandAssets.length && !ui.bgmTracks.length ? `<div class="hint" style="padding-top:6px">Ассеты и треки BGM ещё не загружены.</div>` : ""}
              </div>
            </div>
          </div>
        </div>

        <div class="studio-card settings-span-2">
          <div class="card-title-row">
            <h2>Слой игры (Split-Screen) — Шарики, Видео и Мои</h2>
            <span class="status-pill">${ui.gameClips.length} ${plural(ui.gameClips.length, "ролик", "ролика", "роликов")}</span>
          </div>
          ${(() => {
            const grp = ui.gameLibTab || "balls";
            const byGrp = (g) => ui.gameClips.filter((c) => (c.group || (c.builtin ? "video" : "custom")) === g);
            const balls = byGrp("balls");
            const videos = byGrp("video");
            const customs = byGrp("custom");
            const activeList = grp === "balls" ? balls : grp === "video" ? videos : customs;
            const bg = ui.ballGen;
            return `
              <div class="game-group-tabs" style="max-width:440px;margin-bottom:14px" role="tablist" aria-label="Группы Слоя игры">
                <button class="game-group-tab ${grp === "balls" ? "active" : ""}" data-set-ggrp="balls" type="button" role="tab" aria-selected="${grp === "balls"}"><span>1. Шарики</span><span class="tab-cnt">${balls.length}</span></button>
                <button class="game-group-tab ${grp === "video" ? "active" : ""}" data-set-ggrp="video" type="button" role="tab" aria-selected="${grp === "video"}"><span>2. Видео</span><span class="tab-cnt">${videos.length}</span></button>
                <button class="game-group-tab ${grp === "custom" ? "active" : ""}" data-set-ggrp="custom" type="button" role="tab" aria-selected="${grp === "custom"}"><span>3. Мои</span><span class="tab-cnt">${customs.length}</span></button>
              </div>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;padding-top:12px;border-top:1px solid var(--border)">
                <div style="display:flex;flex-direction:column;gap:8px">
                  <div style="display:flex;align-items:center;justify-content:space-between;gap:8px">
                    <b style="font-size:13px">${grp === "balls" ? "Сгенерированные шарики" : grp === "video" ? "Готовые фоновые видео" : "Мои загруженные игры"}</b>
                    ${grp === "custom" ? `<button class="mini-chip active" id="setCustomGameUpBtn" type="button">+ Добавить видео</button><input id="setCustomGameFile" type="file" accept=".mp4,.mov,.mkv,.webm,.m4v,video/*" class="hidden" />` : ""}
                  </div>
                  <div style="display:flex;flex-direction:column;max-height:260px;overflow:auto">
                    ${activeList.length ? activeList.map((c) => `
                      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px solid var(--border);font-size:12.5px">
                        <div style="min-width:0">
                          <div style="font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(c.name)}</div>
                          <div class="hint" style="font-size:11.5px">${c.duration} с${c.size ? ` · ${fmtBytes(c.size)}` : ""}${(c.tags || []).length ? ` · ${esc(c.tags.join(", "))}` : ""}</div>
                        </div>
                        <div style="display:flex;gap:6px;flex-shrink:0">
                          <a class="mini-chip" href="${esc(c.url)}" target="_blank" rel="noopener">Открыть</a>
                          ${!c.builtin && grp !== "video" ? `<button class="mini-chip" data-set-del-game="${esc(c.id)}" type="button" style="color:#fca5a5">Удалить</button>` : ""}
                        </div>
                      </div>
                    `).join("") : `<div class="hint" style="padding:12px 0">${grp === "balls" ? "Сгенерируйте первый ролик с шариками в панели справа." : grp === "custom" ? "Выберите видеофайл вашей игры (MP4, MOV, MKV, WebM) — он появится здесь и в Редакторе." : "Нет доступных видео."}</div>`}
                  </div>
                </div>

                ${grp === "balls" ? `
                <div style="display:flex;flex-direction:column;gap:10px">
                  <b style="font-size:13px">Генератор «Шарики»</b>
                  <div>
                    <div class="hint" style="margin-bottom:5px">Режим физики</div>
                    <div class="chip-row">
                      ${[["rings","Кольца"],["spiral","Спираль"],["grow","Растущий"],["honeycomb","Соты"],["bubbles","Пузыри"],["runner","Раннер"],["sand","Песок"],["swarm","Рой"],["circuit","Схема"],["boids","Стая"],["ripple","Круги"],["firefly","Светлячки"]].map(([m, lbl]) => `<button class="mini-chip ${bg.mode === m ? "active" : ""}" data-set-bmode="${m}" type="button">${lbl}</button>`).join("")}
                    </div>
                  </div>
                  <div>
                    <div class="hint" style="margin-bottom:5px">Палитра</div>
                    <div class="chip-row">
                      ${[["neon_cyber", "Кибер"], ["emerald_ice", "Изумруд"], ["solar_gold", "Золото"], ["mono_white", "Белый"], ["rainbow", "Радуга"]].map(([p, lbl]) => `<button class="mini-chip ${bg.palette === p ? "active" : ""}" data-set-bpal="${p}" type="button">${lbl}</button>`).join("")}
                    </div>
                  </div>
                  <div class="balls-gen-grid">
                    <label><span>Длительность: <b id="setBallDurVal">${bg.duration} с</b></span><input id="setBallDur" type="range" min="10" max="60" step="5" value="${bg.duration}" style="width:100%" /></label>
                    <label><span>Кольца / витки: <b id="setBallRingsVal">${bg.ring_count}</b></span><input id="setBallRings" type="range" min="5" max="18" step="1" value="${bg.ring_count}" style="width:100%" /></label>
                    <label><span>Шарики: <b id="setBallCntVal">${bg.ball_count}</b></span><input id="setBallCnt" type="range" min="1" max="5" step="1" value="${bg.ball_count}" style="width:100%" /></label>
                    <label><span>Скорость: <b id="setBallSpdVal">${bg.speed.toFixed(2)}×</b></span><input id="setBallSpd" type="range" min="0.6" max="1.8" step="0.05" value="${bg.speed}" style="width:100%" /></label>
                  </div>
                  <details class="studio-more" style="margin-top:0;padding-top:8px">
                    <summary>Дополнительно: размер шара, гравитация, проём и название</summary>
                    <div class="studio-more-body" style="padding-top:8px">
                      <div class="balls-gen-grid">
                        <label><span>Размер шара: <b id="setBallSizeVal">${bg.ball_size} px</b></span><input id="setBallSize" type="range" min="8" max="22" step="1" value="${bg.ball_size}" style="width:100%" /></label>
                        <label><span>Гравитация: <b id="setBallGravVal">${bg.gravity.toFixed(1)}×</b></span><input id="setBallGrav" type="range" min="0.4" max="1.8" step="0.1" value="${bg.gravity}" style="width:100%" /></label>
                        <label><span>Проём колец: <b id="setBallGapVal">${bg.gap_deg}°</b></span><input id="setBallGap" type="range" min="30" max="80" step="2" value="${bg.gap_deg}" style="width:100%" /></label>
                        <label><span>Название</span><input id="setBallName" type="text" value="${esc(bg.name)}" placeholder="Авто по режиму" style="height:30px;padding:0 8px;border-radius:6px;background:var(--surface-2);border:1px solid var(--border);font-size:12px" /></label>
                      </div>
                    </div>
                  </details>
                  <div class="balls-gen-actions">
                    <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;cursor:pointer"><input type="checkbox" id="setBallSound" ${bg.sound ? "checked" : ""} /> Музыка отскоков</label>
                    <button class="btn-primary" id="setGenBallsBtn" type="button" ${bg.busy ? "disabled" : ""} style="height:34px;padding:0 14px;font-size:12.5px">${bg.busy ? "Генерирую…" : "Сгенерировать шарики"}</button>
                  </div>
                </div>` : `
                <div style="display:flex;flex-direction:column;gap:8px;justify-content:center">
                  <div class="hint">${grp === "video" ? "Готовые видео оптимизированы под нижнюю половину Split-Screen (960×720, 30 fps) и доступны сразу в Мега-редакторе и в Пуле фонов." : "Добавьте любую игру или залипательное видео с диска (MP4, MOV, MKV, WebM). Оно сразу появится в группе «3. Мои» в Редакторе и в Пуле фонов."}</div>
                </div>`}
              </div>
            `;
          })()}
        </div>

        <div class="studio-card settings-span-2">
          <div class="card-title-row">
            <h2>Telegram / Discord бот одобрения</h2>
            <span class="status-pill ${(ui.botStatus?.telegram?.running || ui.botStatus?.discord?.running) ? "done" : ""}">${(ui.botStatus?.telegram?.running || ui.botStatus?.discord?.running) ? "Активен" : "Остановлен"}</span>
          </div>
          <div class="hint" style="margin-bottom:12px">Локальный исходящий клиент без проброса портов. Доступ строго по белому списку (пустой список блокирует всех пользователей).</div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px;padding-top:12px;border-top:1px solid var(--border)">
            <div style="display:flex;flex-direction:column;gap:8px">
              <div style="display:flex;justify-content:space-between;align-items:center">
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:600;cursor:pointer">
                  <input type="checkbox" id="botTgOn" ${conf.tg_enabled ? "checked" : ""} /> Telegram Bot (Long Polling)
                </label>
                <span class="hint">${conf.tg_token_set ? "Токен сохранён" : "Токен не задан"}</span>
              </div>
              <div style="display:flex;gap:6px">
                <input id="botTgToken" type="password" placeholder="${conf.tg_token_set ? "•••••••• (оставьте пустым, чтобы не менять)" : "Bot Token от @BotFather"}" style="flex:1;height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
                ${conf.tg_token_set ? `<button class="mini-chip" id="botTgClear" type="button">Очистить</button>` : ""}
              </div>
              <input id="botTgAllowed" type="text" value="${esc(conf.tg_allowed_users || "")}" placeholder="Разрешённые User ID или @username (через запятую)" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
              <input id="botTgChatId" type="text" value="${esc(conf.tg_chat_id || "")}" placeholder="Chat ID (необязательно — определится после /start)" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
              <div style="display:flex;gap:8px;margin-top:2px">
                <button class="btn-ghost" id="botTgTest" type="button" style="height:32px;font-size:12px">Проверить Telegram</button>
              </div>
            </div>

            <div style="display:flex;flex-direction:column;gap:8px">
              <div style="display:flex;justify-content:space-between;align-items:center">
                <label style="display:inline-flex;align-items:center;gap:7px;font-size:13px;font-weight:600;cursor:pointer">
                  <input type="checkbox" id="botDcOn" ${conf.dc_enabled ? "checked" : ""} /> Discord Bot (Gateway v10)
                </label>
                <span class="hint">${conf.dc_token_set ? "Токен сохранён" : "Токен не задан"}</span>
              </div>
              <div style="display:flex;gap:6px">
                <input id="botDcToken" type="password" placeholder="${conf.dc_token_set ? "•••••••• (оставьте пустым, чтобы не менять)" : "Discord Bot Token"}" style="flex:1;height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
                ${conf.dc_token_set ? `<button class="mini-chip" id="botDcClear" type="button">Очистить</button>` : ""}
              </div>
              <input id="botDcChannel" type="text" value="${esc(conf.dc_channel_id || "")}" placeholder="Channel ID для отправки превью" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
              <input id="botDcAllowed" type="text" value="${esc(conf.dc_allowed_users || "")}" placeholder="Разрешённые Discord User ID или @username" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
              <div style="display:flex;gap:8px;margin-top:2px">
                <button class="btn-ghost" id="botDcTest" type="button" style="height:32px;font-size:12px">Проверить Discord</button>
              </div>
            </div>
          </div>
          <div style="display:flex;justify-content:flex-end;margin-top:12px;padding-top:12px;border-top:1px solid var(--border)">
            <button class="btn-primary" id="botSaveBtn" type="button">Сохранить настройки ботов</button>
          </div>
        </div>
      </div>
    `;
  }

  function bindSettingsPage() {
    $$("[data-set-theme]").forEach((btn) => {
      btn.addEventListener("click", () => {
        applyTheme(btn.dataset.setTheme, ui.paletteA, ui.paletteB, true);
        renderNavView(true);
      });
    });

    const onPalChange = (a, b) => {
      applyTheme("custom", a, b, true);
      if ($("#palAPicker")) $("#palAPicker").value = ui.paletteA;
      if ($("#palAHex")) $("#palAHex").value = ui.paletteA;
      if ($("#palBPicker")) $("#palBPicker").value = ui.paletteB;
      if ($("#palBHex")) $("#palBHex").value = ui.paletteB;
      $$("[data-set-theme]").forEach((el) => el.classList.toggle("active", el.dataset.setTheme === "custom"));
      const customSwatch = document.querySelector('[data-set-theme="custom"] .theme-swatch-bar');
      if (customSwatch) customSwatch.style.background = `linear-gradient(135deg, ${ui.paletteA}, ${ui.paletteB})`;
    };

    $("#palAPicker")?.addEventListener("input", (e) => onPalChange(e.target.value, ui.paletteB));
    $("#palBPicker")?.addEventListener("input", (e) => onPalChange(ui.paletteA, e.target.value));
    $("#palAHex")?.addEventListener("change", (e) => onPalChange(e.target.value.trim(), ui.paletteB));
    $("#palBHex")?.addEventListener("change", (e) => onPalChange(ui.paletteA, e.target.value.trim()));
    $$("[data-pal-pair]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const [a, b] = btn.dataset.palPair.split(",");
        onPalChange(a, b);
      });
    });

    $$("[data-w-dl]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await window.krlzApi(`/api/whisper/models/${btn.dataset.wDl}/download`, { method: "POST" });
          window.krlzToast("Скачивание модели Whisper запущено…");
          await loadSettingsViewData();
          renderNavView(true);
          startWhisperPoll();
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-w-select]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          window.krlzState.whisperData = await window.krlzApi(`/api/whisper/models/${btn.dataset.wSelect}/select`, { method: "POST" });
          window.krlzToast("Активная модель Whisper обновлена");
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-w-del]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Удалить скачанную модель Whisper с диска?")) return;
        try {
          window.krlzState.whisperData = await window.krlzApi(`/api/whisper/models/${btn.dataset.wDel}`, { method: "DELETE" });
          window.krlzToast("Модель удалена");
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });

    $$("[data-set-rq]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          window.krlzState.settingsData = await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ render_quality: btn.dataset.setRq }) });
          window.krlzToast("Качество рендера сохранено");
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-set-enc]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          window.krlzState.settingsData = await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ encoder: btn.dataset.setEnc }) });
          if (window.krlzState.settingsData.encoder_warning) window.krlzToast(window.krlzState.settingsData.encoder_warning, "err");
          else window.krlzToast("Кодировщик обновлён");
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $("#setPerfModeBtn")?.addEventListener("click", async () => {
      try {
        const on = !(window.krlzState.settingsData?.perf_mode);
        window.krlzState.settingsData = await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ perf_mode: on }) });
        window.krlzToast(on ? "Быстрый режим включён (UI упрощён)" : "Быстрый режим выключен");
        document.body.classList.toggle("perf-mode", !!on);
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#setPowerRange")?.addEventListener("input", (e) => {
      if ($("#setPowerVal")) $("#setPowerVal").textContent = `${Number(e.target.value)}%`;
    });
    $("#setPowerRange")?.addEventListener("change", async (e) => {
      const val = Number(e.target.value);
      if ($("#setPowerVal")) $("#setPowerVal").textContent = `${val}%`;
      try {
        window.krlzState.settingsData = await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ power: val }) });
        window.krlzToast(`Мощность: ${val}%`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#setCpuRange")?.addEventListener("input", (e) => {
      if ($("#setCpuVal")) $("#setCpuVal").textContent = `${Number(e.target.value)}%`;
    });
    $("#setCpuRange")?.addEventListener("change", async (e) => {
      const val = Number(e.target.value);
      if ($("#setCpuVal")) $("#setCpuVal").textContent = `${val}%`;
      try {
        window.krlzState.settingsData = await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ cpu_limit: val }) });
        window.krlzToast(`Лимит CPU: ${val}%`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#setBenchBtn")?.addEventListener("click", async () => {
      if (ui.benchRunning) return;
      ui.benchRunning = true;
      renderNavView(true);
      try {
        ui.benchResult = await window.krlzApi("/api/system/benchmark", { method: "POST" });
        window.krlzToast(ui.benchResult?.ratio ? `Тест завершён: ускорение GPU ${ui.benchResult.ratio}×` : "Тест энкодеров завершён");
      } catch (err) {
        window.krlzToast(err.message, "err");
      } finally {
        ui.benchRunning = false;
        renderNavView(true);
      }
    });

    $("#setAdvancedBtn")?.addEventListener("click", () => { if (typeof openSettings === "function") openSettings(); });
    $("#setDiagBtn")?.addEventListener("click", async () => {
      try {
        const d = await window.krlzApi("/api/diagnostics?tail=80");
        const modal = $("#modal");
        modal.classList.remove("hidden");
        modal.innerHTML = `
          <div class="modal-backdrop" data-close></div>
          <div class="modal-panel" style="max-width:760px">
            <div class="modal-head">
              <h3>Журнал диагностики KrlzCut</h3>
              <button class="modal-close" id="diagClose" type="button">×</button>
            </div>
            <div class="hint" style="margin:8px 0">${esc(d.summary || "Лог приложения")} · ${esc(d.log_path || "")}</div>
            <pre style="max-height:55vh;overflow:auto;padding:12px;border-radius:12px;background:#07080d;border:1px solid var(--separator);font-size:12px;white-space:pre-wrap">${esc((d.tail || []).join("\n") || "Журнал пуст")}</pre>
            <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:12px">
              <button class="btn-ghost" id="diagCopy" type="button">Скопировать лог</button>
              <button class="btn-primary" id="diagOk" type="button">Закрыть</button>
            </div>
          </div>
        `;
        $("#diagClose")?.addEventListener("click", window.krlzCloseModal);
        $("#diagOk")?.addEventListener("click", window.krlzCloseModal);
        $("#diagCopy")?.addEventListener("click", () => {
          navigator.clipboard?.writeText((d.tail || []).join("\n")).then(() => window.krlzToast("Лог скопирован"));
        });
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#setCleanCacheBtn")?.addEventListener("click", async () => {
      try {
        const res = await window.krlzApi("/api/storage/cleanup", { method: "POST", body: JSON.stringify({ include_sources: false }) });
        window.krlzToast(`Освобождено ${fmtBytes(res.freed_bytes)}`);
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#setCleanAllBtn")?.addEventListener("click", async () => {
      if (!confirm("Удалить временный кэш и исходники готовых проектов? Готовые клипы останутся.")) return;
      try {
        const res = await window.krlzApi("/api/storage/cleanup", { method: "POST", body: JSON.stringify({ include_sources: true }) });
        window.krlzToast(`Освобождено ${fmtBytes(res.freed_bytes)}`);
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });

    if ((window.krlzState.whisperData?.models || []).some((m) => m.downloading)) {
      startWhisperPoll();
    }
    startStreamerPoll();

    // Brand Kits & Assets bindings
    $("#kitCreateBtn")?.addEventListener("click", async () => {
      const name = ($("#kitNewName")?.value || "").trim();
      if (!name) { window.krlzToast("Введите название профиля", "err"); return; }
      const editKit = ui.editingKitId ? ui.profiles.find((p) => p.id === ui.editingKitId) : null;
      const wmId = $("#kitWmSel")?.value || "";
      const wmPos = $("#kitWmPos")?.value || "top-right";
      const introId = $("#kitIntroSel")?.value || "";
      const outroId = $("#kitOutroSel")?.value || "";
      if (editKit) {
        const cfg = $("#kitSyncOpts")?.checked ? currentOptsAsKitConfig() : { ...(editKit.config || {}) };
        const prevWm = editKit.config?.watermark || {};
        cfg.watermark = wmId
          ? { enabled: true, asset_id: wmId, position: wmPos, scale: prevWm.scale ?? 0.16, opacity: prevWm.opacity ?? 0.85, margin: prevWm.margin ?? 36 }
          : null;
        cfg.intro_asset_id = introId;
        cfg.outro_asset_id = outroId;
        try {
          const updated = await window.krlzApi(`/api/profiles/${encodeURIComponent(editKit.id)}`, {
            method: "PATCH",
            body: JSON.stringify({ name, config: cfg }),
          });
          ui.editingKitId = "";
          if (window.krlzState.opts.profileId === editKit.id && updated) applyBrandKitToOpts(updated);
          window.krlzToast(`Brand Kit «${name}» обновлён`);
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
        return;
      }
      const cfg = currentOptsAsKitConfig();
      cfg.watermark = wmId ? { enabled: true, asset_id: wmId, position: wmPos, scale: 0.16, opacity: 0.85, margin: 36 } : null;
      cfg.intro_asset_id = introId;
      cfg.outro_asset_id = outroId;
      try {
        await window.krlzApi("/api/profiles", { method: "POST", body: JSON.stringify({ name, config: cfg }) });
        window.krlzToast(`Brand Kit «${name}» сохранён`);
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#kitCancelEditBtn")?.addEventListener("click", () => {
      ui.editingKitId = "";
      renderNavView(true);
    });
    $$("[data-kit-default]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const nextId = btn.dataset.kitIsDefault === "1" ? "" : btn.dataset.kitDefault;
        try {
          await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ default_profile_id: nextId }) });
          window.krlzToast(nextId ? "Профиль по умолчанию обновлён" : "Профиль по умолчанию снят");
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-kit-edit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const kid = btn.dataset.kitEdit || "";
        ui.editingKitId = ui.editingKitId === kid ? "" : kid;
        renderNavView(true);
        if (ui.editingKitId) $("#kitNewName")?.focus();
      });
    });
    $$("[data-kit-del]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Удалить этот Brand Kit?")) return;
        const kid = btn.dataset.kitDel;
        try {
          await window.krlzApi(`/api/profiles/${encodeURIComponent(kid)}`, { method: "DELETE" });
          if (ui.editingKitId === kid) ui.editingKitId = "";
          window.krlzToast("Brand Kit удалён");
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });

    const bindAssetUpload = (btnId, inputId, kind) => {
      $(btnId)?.addEventListener("click", () => $(inputId)?.click());
      $(inputId)?.addEventListener("change", async (e) => {
        const file = e.target.files?.[0];
        e.target.value = "";
        if (!file) return;
        try {
          const fd = new FormData();
          fd.append("kind", kind);
          fd.append("file", file);
          const added = await window.krlzApi("/api/brand-assets", { method: "POST", body: fd });
          window.krlzToast(`Загружено: ${added.name}`);
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    };
    bindAssetUpload("#upWmBtn", "#upWmFile", "watermark");
    bindAssetUpload("#upIntroBtn", "#upIntroFile", "intro");
    bindAssetUpload("#upOutroBtn", "#upOutroFile", "outro");
    $("#upBgmBtn")?.addEventListener("click", () => $("#upBgmFile")?.click());
    $("#upBgmFile")?.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      e.target.value = "";
      if (!file) return;
      try {
        const fd = new FormData();
        fd.append("file", file);
        const added = await window.krlzApi("/api/bgm", { method: "POST", body: fd });
        window.krlzToast(`Трек BGM добавлен: ${added.name}`);
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $$("[data-del-asset]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await window.krlzApi(`/api/brand-assets/${btn.dataset.delAsset}`, { method: "DELETE" });
          window.krlzToast("Ассет удалён");
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-del-bgm]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await window.krlzApi(`/api/bgm/${btn.dataset.delBgm}`, { method: "DELETE" });
          window.krlzToast("Трек BGM удалён");
          await loadSettingsViewData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });

    // Game Layer 3-group library & Balls Generator bindings in Settings
    $$("[data-set-ggrp]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ui.gameLibTab = btn.dataset.setGgrp || "balls";
        renderNavView(true);
      });
    });
    $("#setCustomGameUpBtn")?.addEventListener("click", () => $("#setCustomGameFile")?.click());
    $("#setCustomGameFile")?.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      e.target.value = "";
      if (!file) return;
      window.krlzToast("Загружаю своё видео игры…");
      try {
        const fd = new FormData();
        fd.append("file", file);
        fd.append("group", "custom");
        const added = await window.krlzApi("/api/game-clips", { method: "POST", body: fd });
        window.krlzToast(`Добавлено в «Мои»: ${added.name}`);
        await loadProAssetsData();
        ui.gameLibTab = "custom";
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $$("[data-set-del-game]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        if (!confirm("Удалить этот ролик Слоя игры?")) return;
        try {
          await window.krlzApi(`/api/game-clips/${encodeURIComponent(btn.dataset.setDelGame)}`, { method: "DELETE" });
          window.krlzToast("Ролик удалён");
          await loadProAssetsData();
          renderNavView(true);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-set-bmode]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ui.ballGen.mode = btn.dataset.setBmode || "rings";
        renderNavView(true);
      });
    });
    $$("[data-set-bpal]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ui.ballGen.palette = btn.dataset.setBpal || "neon_cyber";
        renderNavView(true);
      });
    });
    $("#setBallDur")?.addEventListener("input", (e) => {
      ui.ballGen.duration = Number(e.target.value);
      if ($("#setBallDurVal")) $("#setBallDurVal").textContent = `${ui.ballGen.duration} с`;
    });
    $("#setBallRings")?.addEventListener("input", (e) => {
      ui.ballGen.ring_count = Number(e.target.value);
      if ($("#setBallRingsVal")) $("#setBallRingsVal").textContent = String(ui.ballGen.ring_count);
    });
    $("#setBallCnt")?.addEventListener("input", (e) => {
      ui.ballGen.ball_count = Number(e.target.value);
      if ($("#setBallCntVal")) $("#setBallCntVal").textContent = String(ui.ballGen.ball_count);
    });
    $("#setBallSpd")?.addEventListener("input", (e) => {
      ui.ballGen.speed = Number(e.target.value);
      if ($("#setBallSpdVal")) $("#setBallSpdVal").textContent = `${ui.ballGen.speed.toFixed(2)}×`;
    });
    $("#setBallSize")?.addEventListener("input", (e) => {
      ui.ballGen.ball_size = Number(e.target.value);
      if ($("#setBallSizeVal")) $("#setBallSizeVal").textContent = `${ui.ballGen.ball_size} px`;
    });
    $("#setBallGrav")?.addEventListener("input", (e) => {
      ui.ballGen.gravity = Number(e.target.value);
      if ($("#setBallGravVal")) $("#setBallGravVal").textContent = `${ui.ballGen.gravity.toFixed(1)}×`;
    });
    $("#setBallGap")?.addEventListener("input", (e) => {
      ui.ballGen.gap_deg = Number(e.target.value);
      if ($("#setBallGapVal")) $("#setBallGapVal").textContent = `${ui.ballGen.gap_deg}°`;
    });
    $("#setBallName")?.addEventListener("input", (e) => { ui.ballGen.name = e.target.value; });
    $("#setBallSound")?.addEventListener("change", (e) => { ui.ballGen.sound = e.target.checked; });
    $("#setGenBallsBtn")?.addEventListener("click", async () => {
      if (ui.ballGen.busy) return;
      ui.ballGen.busy = true;
      renderNavView(true);
      window.krlzToast("Генерирую видео «Шарики»…");
      try {
        const created = await window.krlzApi("/api/game-clips/generate-balls", {
          method: "POST",
          body: JSON.stringify({
            name: ui.ballGen.name.trim() || null,
            mode: ui.ballGen.mode,
            palette: ui.ballGen.palette,
            duration: ui.ballGen.duration,
            ring_count: ui.ballGen.ring_count,
            ball_count: ui.ballGen.ball_count,
            ball_size: ui.ballGen.ball_size,
            speed: ui.ballGen.speed,
            gravity: ui.ballGen.gravity,
            gap_deg: ui.ballGen.gap_deg,
            sound: ui.ballGen.sound,
          }),
        });
        await loadProAssetsData();
        ui.gameLibTab = "balls";
        window.krlzToast(`Сгенерировано: «${created.name}» (${created.duration} с)`);
      } catch (err) {
        window.krlzToast(err.message, "err");
      } finally {
        ui.ballGen.busy = false;
        renderNavView(true);
      }
    });

    // Telegram & Discord Bot settings bindings
    $("#botSaveBtn")?.addEventListener("click", async () => {
      const body = {
        tg_enabled: Boolean($("#botTgOn")?.checked),
        tg_allowed_users: ($("#botTgAllowed")?.value || "").trim(),
        tg_chat_id: ($("#botTgChatId")?.value || "").trim(),
        dc_enabled: Boolean($("#botDcOn")?.checked),
        dc_channel_id: ($("#botDcChannel")?.value || "").trim(),
        dc_allowed_users: ($("#botDcAllowed")?.value || "").trim(),
      };
      const tgTok = ($("#botTgToken")?.value || "").trim();
      const dcTok = ($("#botDcToken")?.value || "").trim();
      if (tgTok) body.tg_token = tgTok;
      if (dcTok) body.dc_token = dcTok;
      try {
        await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify(body) });
        window.krlzToast("Настройки ботов сохранены");
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#botTgClear")?.addEventListener("click", async () => {
      try {
        await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ clear_tg_token: true, tg_enabled: false }) });
        window.krlzToast("Токен Telegram очищен");
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#botDcClear")?.addEventListener("click", async () => {
      try {
        await window.krlzApi("/api/settings", { method: "POST", body: JSON.stringify({ clear_dc_token: true, dc_enabled: false }) });
        window.krlzToast("Токен Discord очищен");
        await loadSettingsViewData();
        renderNavView(true);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#botTgTest")?.addEventListener("click", async () => {
      try {
        const res = await window.krlzApi("/api/bots/test", { method: "POST", body: JSON.stringify({ platform: "telegram" }) });
        window.krlzToast(`Telegram подключён: @${res.username || "bot"}`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
    $("#botDcTest")?.addEventListener("click", async () => {
      try {
        const res = await window.krlzApi("/api/bots/test", { method: "POST", body: JSON.stringify({ platform: "discord" }) });
        window.krlzToast(`Discord подключён: ${res.username || "bot"}`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
  }

  function startStreamerPoll() {
    if (ui.streamerPoll) return;
    ui.streamerPoll = setInterval(() => {
      if (document.body.classList.contains("perf-mode")) return;
      const streamers = window.krlzState.settingsData?.streamers;
      if (!Array.isArray(streamers) || !streamers.length) return;
      window.krlzApi("/api/streamer/status").catch(() => {});
    }, 60000);
  }

  function startWhisperPoll() {
    clearInterval(ui.whisperPoll);
    ui.whisperPoll = setInterval(async () => {
      if (window.krlzState.nav !== "settings" || window.krlzState.current) {
        clearInterval(ui.whisperPoll);
        return;
      }
      try {
        window.krlzState.whisperData = await window.krlzApi("/api/whisper/models");
        renderNavView(true);
        if (!(window.krlzState.whisperData.models || []).some((m) => m.downloading)) {
          clearInterval(ui.whisperPoll);
        }
      } catch (_) {}
    }, 2200);
  }

  function projectsSignature() {
    return (window.krlzState.projects || [])
      .map((p) => `${p.id}:${p.status}:${Math.round(p.progress || 0)}:${p.stage || ""}:${p.clips_count ?? ""}`)
      .join("|");
  }

  function hasActiveProjects() {
    return (window.krlzState.projects || []).some((p) =>
      ["queued", "running", "preparing", "processing"].includes(p.status)
    );
  }

  function stopActivePoll() {
    if (ui.activePoll) {
      clearTimeout(ui.activePoll);
      ui.activePoll = null;
    }
  }

  function syncActivePoll() {
    const onLiveView = !window.krlzState.current && (window.krlzState.nav === "queue" || window.krlzState.nav === "dashboard");
    if (!onLiveView || !hasActiveProjects()) {
      stopActivePoll();
      return;
    }
    ui.activeSig = projectsSignature();
    if (ui.activePoll) return;
    const tick = async () => {
      ui.activePoll = null;
      if (window.krlzState.current || (window.krlzState.nav !== "queue" && window.krlzState.nav !== "dashboard")) {
        return;
      }
      try {
        await window.krlzLoadProjects();
        const sig = projectsSignature();
        if (sig !== ui.activeSig) {
          ui.activeSig = sig;
          if (!window.krlzState.current) renderNavView(true);
        }
      } catch (_) {}
      if (!window.krlzState.current && (window.krlzState.nav === "queue" || window.krlzState.nav === "dashboard") && hasActiveProjects()) {
        ui.activePoll = setTimeout(tick, 2500);
      }
    };
    ui.activePoll = setTimeout(tick, 2500);
  }

  /* ---------------- 2b. Templates Library (Готовые, Свои, Обмен KRLZ1 / JSON) ---------------- */

  function tplSpecTags(cfg) {
    const c = cfg || {};
    const tags = [c.aspect || "9:16"];
    if (c.auto_stream_split || (c.pip && c.pip.enabled && c.pip.layout === "split_top")) {
      const pct = Math.round(Number(c.pip?.split_ratio || 0.38) * 100);
      tags.push(`Вебка сверху ${pct}%`);
    } else if (c.game_pool?.enabled) {
      const gLbl = ({ balls: "Шарики", video: "Видео", custom: "Мои", all: "Пул игр" })[c.game_pool.group || "all"] || "Split-Screen";
      tags.push(`Split · ${gLbl}`);
    } else if (c.auto_dual_split && c.mode === "auto") {
      tags.push("Авто-кадр");
    }
    if (c.subtitles !== false) {
      tags.push(`Субт: ${(c.sub_anim || "pop").toUpperCase()}`);
    }
    if (c.speed && Math.abs(Number(c.speed) - 1.0) >= 0.01) {
      tags.push(`${Number(c.speed)}×`);
    }
    if (c.cut_pauses) tags.push("Без пауз");
    return tags;
  }

  function templatesPageHTML() {
    const cats = ["Все", "Стримы", "Shorts", "Split-Screen", "Подкасты", "YouTube", "Соцсети", "Свои"];
    const activeCat = ui.tplCategory || "Все";
    const q = (ui.tplSearch || "").trim().toLowerCase();
    const filtered = (ui.templates || []).filter((t) => {
      if (activeCat !== "Все" && t.category !== activeCat) return false;
      if (q) {
        const hay = `${t.name} ${t.description} ${t.author} ${(t.tags || []).join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    return `
      <section class="page-head">
        <div>
          <h1>Шаблоны</h1>
          <p>Готовые пресеты и шаблоны сообщества. Применяйте в 1 клик, создавайте свои и делитесь кодом <code>KRLZ1</code> или JSON-файлом.</p>
        </div>
        <div class="page-head-actions">
          <button class="btn-ghost" id="tplImportBtn" type="button">Импорт (код / JSON)</button>
          <button class="btn-primary" id="tplCreateBtn" type="button">+ Создать свой шаблон</button>
        </div>
      </section>

      <div class="studio-card" style="margin-bottom:16px;padding:12px 16px">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
          <div class="chip-row">
            ${cats.map((c) => `<button class="mini-chip ${activeCat === c ? "active" : ""}" data-tpl-cat="${esc(c)}" type="button">${esc(c)}</button>`).join("")}
          </div>
          <input id="tplSearchInput" type="search" value="${esc(ui.tplSearch || "")}" placeholder="Поиск шаблона…" style="width:220px;height:32px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
        </div>
      </div>

      ${filtered.length ? `
      <div class="tpl-grid">
        ${filtered.map((t) => `
          <article class="studio-card tpl-card">
            <div style="display:flex;flex-direction:column;gap:8px">
              <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px">
                <div>
                  <h3 style="margin:0 0 3px;font-size:15px">${esc(t.name)}</h3>
                  <div class="hint" style="font-size:11.5px">${esc(t.category)} · Автор: ${esc(t.author || "KrlzCut")}</div>
                </div>
                <span class="status-pill">${t.builtin ? "Готовый" : "Мой"}</span>
              </div>
              ${t.description ? `<p style="margin:0;font-size:12.5px;color:var(--text-2);line-height:1.45">${esc(t.description)}</p>` : ""}
              <div class="tpl-meta-row">
                ${tplSpecTags(t.config).map((tag) => `<span class="tpl-spec-tag">${esc(tag)}</span>`).join("")}
              </div>
            </div>
            <div class="tpl-card-foot">
              <div style="display:flex;gap:6px">
                <button class="mini-chip" data-tpl-share="${esc(t.id)}" type="button">Поделиться</button>
                ${!t.builtin ? `<button class="mini-chip" data-tpl-del="${esc(t.id)}" type="button" style="color:#fca5a5">Удалить</button>` : ""}
              </div>
              <button class="btn-primary" data-tpl-apply="${esc(t.id)}" type="button" style="height:32px;padding:0 14px;font-size:12.5px">Применить</button>
            </div>
          </article>
        `).join("")}
      </div>` : `
      <div class="studio-card" style="text-align:center;padding:34px 20px">
        <div class="hint" style="margin-bottom:12px">В этой категории шаблонов пока нет.</div>
        <button class="btn-primary" id="tplEmptyCreateBtn" type="button">+ Создать свой шаблон</button>
      </div>`}
    `;
  }

  function openShareTemplateModal(tpl, shareData) {
    const modal = $("#modal");
    modal.classList.remove("hidden");
    modal.innerHTML = `
      <div class="modal-backdrop" data-close></div>
      <div class="modal-panel" style="max-width:560px">
        <div class="modal-head">
          <h3>Поделиться шаблоном «${esc(tpl.name)}»</h3>
          <button class="modal-close" id="tplShareClose" type="button">×</button>
        </div>
        <div class="hint" style="margin:8px 0 10px">Отправьте этот код в Telegram, Discord или описание видео — любой пользователь сможет вставить его через «Импорт».</div>
        <textarea class="tpl-code-box" id="tplShareCodeBox" readonly>${esc(shareData.code || "")}</textarea>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:12px;flex-wrap:wrap">
          <button class="btn-ghost" id="tplDownloadJsonBtn" type="button">Скачать .json файл</button>
          <div style="display:flex;gap:8px">
            <button class="btn-ghost" id="tplShareOkBtn" type="button">Закрыть</button>
            <button class="btn-primary" id="tplCopyCodeBtn" type="button">Скопировать код</button>
          </div>
        </div>
      </div>
    `;
    $("#tplShareClose")?.addEventListener("click", window.krlzCloseModal);
    $("#tplShareOkBtn")?.addEventListener("click", window.krlzCloseModal);
    $("#tplCopyCodeBtn")?.addEventListener("click", () => {
      const code = $("#tplShareCodeBox")?.value || "";
      navigator.clipboard?.writeText(code).then(() => window.krlzToast("Код KRLZ1 скопирован"));
    });
    $("#tplDownloadJsonBtn")?.addEventListener("click", () => {
      const blob = new Blob([JSON.stringify(shareData.payload || tpl, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `${(tpl.name || "template").replace(/[^\w\-А-Яа-яЁё]+/g, "_")}.krlztemplate.json`;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1500);
      window.krlzToast("JSON-файл шаблона скачан");
    });
  }

  function openCreateTemplateModal() {
    const modal = $("#modal");
    modal.classList.remove("hidden");
    const cats = ["Свои", "Стримы", "Shorts", "Split-Screen", "Подкасты", "YouTube", "Соцсети"];
    modal.innerHTML = `
      <div class="modal-backdrop" data-close></div>
      <div class="modal-panel" style="max-width:520px">
        <div class="modal-head">
          <h3>Создать свой шаблон</h3>
          <button class="modal-close" id="tplNewClose" type="button">×</button>
        </div>
        <div class="hint" style="margin:6px 0 12px">Сохранит текущие настройки из раздела «Новый проект» (формат, субтитры, стрим-раскладку, пул игр, скорость) в общий шаблон.</div>
        <div style="display:flex;flex-direction:column;gap:10px">
          <input id="tplNewName" type="text" placeholder="Название шаблона (напр. Мои стрим-реакции)" style="height:36px;padding:0 11px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:13px" />
          <textarea id="tplNewDesc" rows="2" placeholder="Короткое описание для себя или друзей…" style="padding:8px 11px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px;resize:vertical"></textarea>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
            <select id="tplNewCat" style="height:34px;padding:0 9px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px">
              ${cats.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("")}
            </select>
            <input id="tplNewAuthor" type="text" placeholder="Автор / ник" value="" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
          </div>
          <input id="tplNewTags" type="text" placeholder="Теги через запятую (стрим, twitch, 9:16)" style="height:34px;padding:0 10px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12.5px" />
        </div>
        <div style="display:flex;justify-content:flex-end;gap:8px;margin-top:14px">
          <button class="btn-ghost" id="tplNewCancel" type="button">Отмена</button>
          <button class="btn-primary" id="tplNewSave" type="button">Создать и получить код</button>
        </div>
      </div>
    `;
    $("#tplNewClose")?.addEventListener("click", window.krlzCloseModal);
    $("#tplNewCancel")?.addEventListener("click", window.krlzCloseModal);
    $("#tplNewSave")?.addEventListener("click", async () => {
      const name = ($("#tplNewName")?.value || "").trim();
      if (!name) { window.krlzToast("Укажите название шаблона", "err"); return; }
      try {
        const created = await window.krlzApi("/api/templates", {
          method: "POST",
          body: JSON.stringify({
            name,
            description: ($("#tplNewDesc")?.value || "").trim(),
            category: $("#tplNewCat")?.value || "Свои",
            author: ($("#tplNewAuthor")?.value || "").trim() || "Пользователь",
            tags: ($("#tplNewTags")?.value || "").trim(),
            config: currentOptsAsKitConfig(),
          }),
        });
        await loadProAssetsData();
        renderNavView(true);
        openShareTemplateModal(created, { code: created.share_code || "", payload: created });
        window.krlzToast(`Шаблон «${created.name}» создан`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
  }

  function openImportTemplateModal() {
    const modal = $("#modal");
    modal.classList.remove("hidden");
    modal.innerHTML = `
      <div class="modal-backdrop" data-close></div>
      <div class="modal-panel" style="max-width:540px">
        <div class="modal-head">
          <h3>Импорт шаблона</h3>
          <button class="modal-close" id="tplImpClose" type="button">×</button>
        </div>
        <div class="hint" style="margin:6px 0 10px">Вставьте код <code>KRLZ1:...</code> или выберите <code>.json</code>-файл шаблона от другого пользователя.</div>
        <textarea class="tpl-code-box" id="tplImpInput" placeholder="KRLZ1:eJ... или JSON шаблона"></textarea>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:12px;flex-wrap:wrap">
          <button class="btn-ghost" id="tplImpFileBtn" type="button">Загрузить .json файл</button>
          <input id="tplImpFile" type="file" accept=".json,application/json" class="hidden" />
          <div style="display:flex;gap:8px">
            <button class="btn-ghost" id="tplImpCancel" type="button">Отмена</button>
            <button class="btn-primary" id="tplImpApplyBtn" type="button">Импортировать</button>
          </div>
        </div>
      </div>
    `;
    $("#tplImpClose")?.addEventListener("click", window.krlzCloseModal);
    $("#tplImpCancel")?.addEventListener("click", window.krlzCloseModal);
    $("#tplImpFileBtn")?.addEventListener("click", () => $("#tplImpFile")?.click());
    $("#tplImpFile")?.addEventListener("change", async (e) => {
      const f = e.target.files?.[0];
      e.target.value = "";
      if (!f) return;
      const txt = await f.text();
      if ($("#tplImpInput")) $("#tplImpInput").value = txt;
    });
    $("#tplImpApplyBtn")?.addEventListener("click", async () => {
      const raw = ($("#tplImpInput")?.value || "").trim();
      if (!raw) { window.krlzToast("Вставьте код KRLZ1 или JSON шаблона", "err"); return; }
      try {
        const imported = await window.krlzApi("/api/templates/import", {
          method: "POST",
          body: JSON.stringify({ code: raw }),
        });
        await loadProAssetsData();
        window.krlzCloseModal();
        ui.tplCategory = "Все";
        renderNavView(true);
        window.krlzToast(`Импортирован шаблон «${imported.name}»`);
      } catch (err) { window.krlzToast(err.message, "err"); }
    });
  }

  function bindTemplatesPage() {
    $$("[data-tpl-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        ui.tplCategory = btn.dataset.tplCat || "Все";
        renderNavView(true);
      });
    });
    $("#tplSearchInput")?.addEventListener("input", (e) => {
      ui.tplSearch = e.target.value;
      renderNavView(true);
      const inp = $("#tplSearchInput");
      if (inp) { inp.focus(); inp.setSelectionRange(inp.value.length, inp.value.length); }
    });
    $("#tplCreateBtn")?.addEventListener("click", openCreateTemplateModal);
    $("#tplEmptyCreateBtn")?.addEventListener("click", openCreateTemplateModal);
    $("#tplImportBtn")?.addEventListener("click", openImportTemplateModal);
    $$("[data-tpl-apply]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const tpl = (ui.templates || []).find((x) => x.id === btn.dataset.tplApply);
        if (!tpl) return;
        window.krlzState.opts.profileId = "";
        applyConfigToOpts(tpl.config);
        window.krlzToast(`Применён шаблон «${tpl.name}»`);
        navigate("new");
      });
    });
    $$("[data-tpl-share]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const tpl = (ui.templates || []).find((x) => x.id === btn.dataset.tplShare);
        if (!tpl) return;
        try {
          const shareData = await window.krlzApi(`/api/templates/${encodeURIComponent(tpl.id)}/share`);
          openShareTemplateModal(tpl, shareData);
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
    $$("[data-tpl-del]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const tpl = (ui.templates || []).find((x) => x.id === btn.dataset.tplDel);
        if (!tpl || tpl.builtin) return;
        if (!confirm(`Удалить шаблон «${tpl.name}»?`)) return;
        try {
          await window.krlzApi(`/api/templates/${encodeURIComponent(tpl.id)}`, { method: "DELETE" });
          await loadProAssetsData();
          renderNavView(true);
          window.krlzToast("Шаблон удалён");
        } catch (err) { window.krlzToast(err.message, "err"); }
      });
    });
  }

  /* ---------------- Post-Download Config Panel ---------------- */

  const POST_DOWNLOAD_SPLIT_RATIOS = [
    [0.34, "34/66"],
    [0.38, "38/62"],
    [0.42, "42/58"],
    [0.48, "48/52"],
  ];
  const POST_DOWNLOAD_CONTENT_FITS = [
    ["cover", "Заполнить"],
    ["blur", "Весь экран + размытие"],
  ];
  const POST_DOWNLOAD_CAM_CORNERS = [
    ["", "Автопоиск рамки"],
    ["top-left", "Верх-лево"],
    ["top-right", "Верх-право"],
    ["bottom-left", "Низ-лево"],
    ["bottom-right", "Низ-право"],
  ];
  const POST_DOWNLOAD_GAME_SPLITS = ["50/50", "55/45", "60/40", "65/35", "70/30"];
  const POST_DOWNLOAD_SUB_STYLES = [
    ["classic", "Классика"],
    ["plate", "Плашка"],
    ["neon", "Неон"],
    ["shadow", "Тень"],
    ["minimal", "Минимал"],
  ];
  const POST_DOWNLOAD_SUB_ANIMS = [
    ["pop", "Pop"],
    ["wordpop", "Пословно"],
    ["bounce", "Bounce"],
    ["slide", "Slide"],
    ["fade", "Fade"],
    ["none", "Нет"],
  ];
  const POST_DOWNLOAD_GAME_GROUPS = [
    ["balls", "1. Шарики", "ASMR фон"],
    ["video", "2. Видео", "Игровой фон"],
    ["custom", "3. Мои", "Своё видео"],
  ];
  const POST_DOWNLOAD_GAME_GROUP_LABELS = { balls: "Шарики", video: "Видео", custom: "Мои" };

  function postDownloadPanelHTML(project, detail) {
    const opts = project.options || {};
    const pip = opts.pip || {};
    const game = opts.game_layer || {};
    const streamSplit = {
      enabled: Boolean(pip.enabled && pip.layout === "split_top"),
      split_ratio: Number(pip.split_ratio || 0.38),
      content_fit: pip.content_fit || "cover",
      cam_corner: pip.cam_corner || "",
      cam: pip.cam || null,
    };
    const gameGroupDefault = (game.game_group || (game.enabled && ui.gameClips.some((c) => c.group === "balls")) ? "balls" : "");
    const gameGroup = gameGroupDefault || "balls";
    const gameEnabled = Boolean(game.enabled);
    const gameSplit = POST_DOWNLOAD_GAME_SPLITS.includes(game.split) ? game.split : "60/40";
    const subStyle = opts.sub_style || "classic";
    const subAnim = opts.sub_anim || "pop";
    const subFont = opts.sub_font || "montserrat";
    const accent = opts.accent || "yellow";
    const subSize = Number(opts.sub_size || 118);
    const subPos = opts.sub_position || "bottom";
    const subOffset = Number(opts.sub_offset || 0);
    const uppercase = opts.uppercase !== false;
    const showHook = opts.show_hook !== false;
    const cutPauses = Boolean(opts.cut_pauses);
    const subOutline = opts.sub_outline !== false;
    const subOutlineWidth = Number(opts.sub_outline_width ?? 7);
    const subOutlineColor = opts.sub_outline_color || "#000000";
    const speed = Number(opts.speed || 1.0);
    const loudnorm = opts.loudnorm !== false;
    const autoDualSplit = opts.auto_dual_split !== false;
    const punchInZoom = Boolean(opts.punch_in_zoom);

    const textOverlays = Array.isArray(opts.text_overlays) ? opts.text_overlays : [];
    const bannerPath = opts.banner_overlay || "";
    const bannerLoop = Boolean(opts.banner_loop);
    const toRows = textOverlays.map((o, i) => `
      <div class="to-row" data-idx="${i}">
        <input class="to-text" value="${esc(o.text || "")}" placeholder="Текст" />
        <input class="to-x" type="number" min="0" max="100" value="${Math.round((o.x || 0) * 100)}" />
        <input class="to-y" type="number" min="0" max="100" value="${Math.round((o.y || 0) * 100)}" />
        <input class="to-size" type="number" min="40" max="200" value="${o.size || 100}" />
        <input class="to-color" type="color" value="${esc(o.color || "#ffd60a")}" />
        <button class="to-del mini-chip" type="button">✕</button>
      </div>`).join("");
    const perf = document.body.classList.contains("perf-mode");
    const projectTitle = esc(project.title || project.url);
    const pid = project.id;
    const readyClip = detail.clips.find((c) => c.status === "ready");
    const clipsReady = Array.isArray(detail.clips) ? detail.clips.filter((c) => c.status === "ready").length : 0;
    const previewSrc = project.source_url || (readyClip ? `/media/${pid}/clips/clip_${String(readyClip.idx + 1).padStart(2, "0")}.mp4?v=${Math.round(readyClip.updated_at || 0)}` : "");

    return `
      <div class="modal-backdrop" data-close="postdl"></div>
      <div class="modal-panel postdl-panel" role="dialog" aria-modal="true" aria-label="Настройка после загрузки">
        <div class="modal-head">
          <h3>Настройка клипов</h3>
          <div class="dialog-subtitle">${projectTitle} · ${clipsReady} ${plural(clipsReady, "клип", "клипа", "клипов")} готово</div>
          <button class="icon-btn" data-close="postdl" aria-label="Закрыть">${SVG.close || "×"}</button>
        </div>
        <div class="postdl-body">
          <section class="studio-card">
            <div class="insp-card-head">
              <h4>Предпросмотр итогового клипа</h4>
              <span class="status-pill" id="pdPreviewAspect">${esc(normalizeAspect(opts.aspect || "9:16"))}</span>
            </div>
            <div class="pd-preview-wrap" id="pdPreviewWrap">
              <div class="pd-stage" id="pdStage" data-aspect="${esc(normalizeAspect(opts.aspect || "9:16"))}">
                <div class="pd-stage-media">
                  ${previewSrc ? `<video id="pdPreviewVideo" muted loop playsinline preload="metadata" src="${esc(previewSrc)}"></video>` : `<div class="pd-stage-empty">Нет кадра для предпросмотра</div>`}
                </div>
                <div class="pd-layout-grid" id="pdLayoutGrid" aria-hidden="true"></div>
                <div class="pd-cam-box" id="pdCamBox" style="display:none"></div>
                <div class="pd-sub-sample" id="pdSubSample">
                  <span class="w hl">ПРИМЕР</span> <span class="w">СУБТИТРОВ</span>
                </div>
                <div class="pd-draw-hint" id="pdDrawHint" style="display:none">Перетащите мышью, чтобы выделить рамку вебки</div>
              </div>
              <div class="pd-stage-foot">
                <button class="mini-chip" id="pdDrawCamBtn" type="button">Указать рамку вебки</button>
                <span class="pd-layout-text" id="pdLayoutText"></span>
              </div>
            </div>
            <div class="hint" id="pdBallsPrompt" style="display:none;margin-top:8px">ASMR шарики выбраны — нажмите «Применить и перерендерить», чтобы отрисовать клип с фоном шариков прямо сейчас.</div>
          </section>
          <section class="studio-card">
            <div class="insp-card-head">
              <h4>Субтитры и оформление</h4>
              <label class="switch" style="margin:0"><input type="checkbox" id="pdSubsOn" ${opts.subtitles !== false ? "checked" : ""} /><span></span></label>
            </div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;font-size:12.5px;margin-bottom:10px">
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" id="pdUpper" ${uppercase ? "checked" : ""} /> КАПСОМ</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" id="pdShowHook" ${showHook ? "checked" : ""} /> Хук сверху</label>
              <label style="display:inline-flex;align-items:center;gap:6px"><input type="checkbox" id="pdCutPauses" ${cutPauses ? "checked" : ""} /> Вырезать паузы</label>
            </div>
            <div style="display:flex;gap:6px;align-items:center;margin-bottom:10px">
              <select id="pdFontSel" style="flex:1;height:36px;padding:0 10px;border-radius:10px;background:rgba(255,255,255,0.06);border:1px solid var(--border);font-size:13px">${fontOptionsHTML(subFont)}</select>
              <button class="mini-chip" id="pdFontUpload" type="button" title="Загрузить свой TTF/OTF шрифт">+ Шрифт</button>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px">
              <label style="font-size:12px;color:var(--muted)">
                Размер: <b id="pdSubSizeVal">${subSize}</b>
                <input id="pdSubSize" type="range" min="70" max="180" step="2" value="${subSize}" style="width:100%" />
              </label>
              <label style="font-size:12px;color:var(--muted)">
                Сдвиг: <b id="pdSubOffVal">${subOffset}</b>
                <input id="pdSubOff" type="range" min="-120" max="180" step="5" value="${subOffset}" style="width:100%" />
              </label>
            </div>
            <div style="margin-bottom:10px">
              <div class="hint" style="margin-bottom:5px;display:flex;justify-content:space-between">
                <span>Положение</span>
                <button class="mini-chip" id="pdResetSubPos" type="button" style="padding:2px 8px;font-size:11px">Сбросить</button>
              </div>
              <div class="chip-row">
                ${[["bottom", "Снизу"], ["middle", "По центру"], ["top", "Сверху"]].map(([k, lbl]) => `<button class="mini-chip ${subPos === k ? "active" : ""}" data-pd-pos="${k}" type="button">${lbl}</button>`).join("")}
              </div>
            </div>
            <div style="margin-bottom:10px">
              <div class="hint" style="margin-bottom:5px">Быстрый стиль (1 клик)</div>
              <div class="chip-row">
                ${[
                  { key: "tiktok", label: "TikTok Pop", style: "classic", anim: "pop", font: "montserrat", accent: "yellow", size: 126, upper: true },
                  { key: "wordpop", label: "Пословный", style: "classic", anim: "wordpop", font: "montserrat", accent: "yellow", size: 124, upper: true },
                  { key: "plate", label: "Плашка CapCut", style: "plate", anim: "pop", font: "golos", accent: "lime", size: 118, upper: true },
                  { key: "neon", label: "Неон", style: "neon", anim: "wordpop", font: "onest", accent: "cyan", size: 122, upper: true },
                  { key: "cinema", label: "Кино-тень", style: "shadow", anim: "slide", font: "inter", accent: "gold", size: 114, upper: false },
                  { key: "meme", label: "Мем", style: "classic", anim: "bounce", font: "unbounded", accent: "red", size: 116, upper: true },
                ].map((p) => `<button class="mini-chip" data-pd-subpreset="${p.key}" type="button">${p.label}</button>`).join("")}
              </div>
            </div>
            <div style="margin-bottom:10px">
              <div class="hint" style="margin-bottom:5px">Оформление текста</div>
              <div class="chip-row">
                ${POST_DOWNLOAD_SUB_STYLES.map(([k, lbl]) => `<button class="mini-chip ${subStyle === k ? "active" : ""}" data-pd-substyle="${k}" type="button">${lbl}</button>`).join("")}
              </div>
            </div>
            <div style="margin-bottom:10px">
              <div class="hint" style="margin-bottom:5px">Анимация появления</div>
              <div class="chip-row">
                ${POST_DOWNLOAD_SUB_ANIMS.map(([k, lbl]) => `<button class="mini-chip ${subAnim === k ? "active" : ""}" data-pd-anim="${k}" type="button">${lbl}</button>`).join("")}
              </div>
            </div>
            <div style="margin-bottom:10px">
              <div class="hint" style="margin-bottom:5px">Цвет акцента</div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <div class="swatches" id="pdAccentSwatches" style="flex:1">${swatchesHTML(accent)}</div>
                <label class="color-pick-field" title="Свой цвет акцента">
                  <input type="color" id="pdAccentPicker" value="${esc(accent === "yellow" ? "#ffd60a" : (ACCENT_HEX[accent] || "#ffd60a"))}" />
                </label>
              </div>
            </div>
            <div style="padding-top:12px;border-top:1px solid var(--border);display:flex;flex-direction:column;gap:9px">
              <div style="display:flex;justify-content:space-between;align-items:center">
                <span style="font-size:12.5px;font-weight:600">Обводка текста</span>
                <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px"><input type="checkbox" id="pdOutlineOn" ${subOutline ? "checked" : ""} /> Вкл</label>
              </div>
              <label style="font-size:12px;color:var(--muted)">
                Толщина: <b id="pdOutlineWVal">${subOutlineWidth} px</b>
                <input id="pdOutlineW" type="range" min="0" max="14" step="1" value="${subOutlineWidth}" style="width:100%" />
              </label>
              <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">
                ${["#000000", "#ffffff", "#111827", "#3b0764", "#9f1239", "#0f766e"].map((hex) => `<button type="button" class="swatch ${subOutlineColor.toLowerCase() === hex ? "active" : ""}" data-pd-out-color="${hex}" style="background:${hex};width:22px;height:22px;border:1px solid rgba(255,255,255,0.28)" title="${hex}"></button>`).join("")}
                <label class="color-pick-field" style="margin-left:auto">
                  <span>Свой</span>
                  <input type="color" id="pdOutlinePicker" value="${esc(subOutlineColor)}" />
                </label>
              </div>
            </div>
          </section>

          <section class="studio-card">
            <div class="insp-card-head">
              <h4>Стрим-раскладка: вебка сверху + контент снизу</h4>
              <label class="switch" style="margin:0"><input type="checkbox" id="pdStreamSplitOn" ${streamSplit.enabled ? "checked" : ""} /><span></span></label>
            </div>
            <div id="pdStreamSplitBody" style="display:${streamSplit.enabled ? "flex" : "none"};flex-direction:column;gap:10px;padding-top:10px">
              <div>
                <div class="hint" style="margin-bottom:5px">Пропорция (вебка / контент)</div>
                <div class="chip-row">
                  ${POST_DOWNLOAD_SPLIT_RATIOS.map(([r, lbl]) => `<button class="mini-chip ${Math.abs(streamSplit.split_ratio - r) < 0.02 ? "active" : ""}" data-pd-sratio="${r}" type="button">${lbl}</button>`).join("")}
                </div>
              </div>
              <div style="display:flex;gap:6px;align-items:center">
                <select id="pdStreamCorner" style="flex:1;height:32px;padding:0 8px;border-radius:8px;background:var(--surface-2);border:1px solid var(--border);font-size:12px">
                  ${POST_DOWNLOAD_CAM_CORNERS.map(([v, lbl]) => `<option value="${v}" ${streamSplit.cam_corner === v ? "selected" : ""}>${lbl}</option>`).join("")}
                </select>
                <button class="mini-chip ${streamSplit.content_fit === "cover" ? "active" : ""}" data-pd-sfit="cover" type="button">Заполнить</button>
                <button class="mini-chip ${streamSplit.content_fit === "blur" ? "active" : ""}" data-pd-sfit="blur" type="button">Весь экран</button>
              </div>
              <button class="mini-chip" id="pdDetectCamBtn" type="button">Найти вебку автоматически</button>
            </div>
          </section>

          <section class="studio-card">
            <div class="insp-card-head">
              <h4>Слой игры (Split-Screen)</h4>
              <label class="switch" style="margin:0"><input type="checkbox" id="pdGameEnabled" ${gameEnabled ? "checked" : ""} /><span></span></label>
            </div>
            <div id="pdGameBody" style="display:${gameEnabled ? "flex" : "none"};flex-direction:column;gap:10px;padding-top:10px">
              <div style="display:flex;gap:6px;align-items:center;margin-bottom:6px">
                <span style="font-size:12px;color:var(--muted);flex:none">Группа фонов:</span>
                ${POST_DOWNLOAD_GAME_GROUPS.map(([g, lbl, sub]) => {
                  const cnt = ui.gameClips.filter((c) => c.group === g).length;
                  return `<button class="mini-chip ${gameGroup === g ? "active" : ""}" data-pd-ggroup="${g}" type="button" title="${esc(sub)}">${lbl} <span class="tab-cnt">${cnt}</span></button>`;
                }).join("")}
              </div>
              <div>
                <div class="hint" style="margin-bottom:5px">Пропорция разделения (контент / игра)</div>
                <div class="chip-row">
                  ${POST_DOWNLOAD_GAME_SPLITS.map((r) => `<button class="mini-chip ${gameSplit === r ? "active" : ""}" data-pd-gsplit="${r}" type="button">${r}</button>`).join("")}
                </div>
              </div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
                <label style="font-size:12px;color:var(--muted)">
                  Зум контента: <b id="pdTopZoomVal">${Number(game.top_zoom || 1.0).toFixed(2)}×</b>
                  <input id="pdTopZoom" type="range" min="1" max="2.5" step="0.05" value="${Number(game.top_zoom || 1.0)}" style="width:100%" />
                </label>
                <label style="font-size:12px;color:var(--muted)">
                  Зум игры: <b id="pdGameZoomVal">${Number(game.game_zoom || 1.0).toFixed(2)}×</b>
                  <input id="pdGameZoom" type="range" min="1" max="2.5" step="0.05" value="${Number(game.game_zoom || 1.0)}" style="width:100%" />
                </label>
              </div>
              <label style="font-size:12px;color:var(--muted)">
                Смещение старта игры: <b id="pdGameOffVal">${Number(game.start || 0).toFixed(0)} с</b>
                <input id="pdGameOff" type="range" min="0" max="120" step="1" value="${Number(game.start || 0)}" style="width:100%" />
              </label>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
                <label style="display:inline-flex;align-items:center;gap:8px;font-size:12.5px">
                  <input type="checkbox" id="pdGameAudio" ${game.audio ? "checked" : ""} /> Звук игры (тихий микс)
                </label>
                <button class="mini-chip" id="pdResetPanBtn" type="button">Сбросить кадр</button>
              </div>
            </div>
          </section>

      <section class="studio-card">
        <div class="insp-card-head"><h4>Текст-слой</h4></div>
        <div id="toRows">${toRows || '<div class="hint">Нет текстовых слоёв.</div>'}</div>
        <button class="mini-chip" id="toAdd" type="button">+ Добавить строку</button>
      </section>
      <section class="studio-card">
        <div class="insp-card-head"><h4>Баннер</h4></div>
        <div class="set-row">
          <input id="bannerPath" type="text" value="${esc(bannerPath)}" placeholder="Путь к баннеру (MP4/PNG/JPG)" readonly />
          <button class="mini-chip" id="bannerPick" type="button">Выбрать файл</button>
        </div>
        <label class="toggle"><input type="checkbox" id="bannerLoop" ${bannerLoop ? "checked" : ""} /><span class="track"></span><span>Зациклить баннер</span></label>
      </section>
      <section class="studio-card">
        <div class="insp-card-head"><h4>Экспорт и качество</h4></div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:12px;color:var(--muted)">
          <label>
            Скорость: <b id="pdSpeedVal">${speed === 1.0 ? "1×" : `${speed}×`}</b>
                <div class="chip-row" style="margin-top:4px">
                  ${[0.8, 0.9, 1.0, 1.1, 1.2, 1.35, 1.5].map((sp) => `<button class="mini-chip ${Math.abs(speed - sp) < 0.01 ? "active" : ""}" data-pd-speed="${sp}" type="button">${sp === 1.0 ? "1×" : `${sp}×`}</button>`).join("")}
                </div>
              </label>
              <label>
                <div style="display:flex;align-items:center;gap:6px;margin-top:4px">
                  <input type="checkbox" id="pdLoudnorm" ${loudnorm ? "checked" : ""} />
                  <span>Нормализация (−14 LUFS)</span>
                </div>
              </label>
            </div>
            <div style="display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--text);margin-top:10px">
              <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer"><input type="checkbox" id="pdDualSplit" ${autoDualSplit ? "checked" : ""} /> Авто 2-спикерный сплит</label>
              <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer"><input type="checkbox" id="pdPunchZoom" ${punchInZoom ? "checked" : ""} /> Hook Punch-In Zoom</label>
            </div>
          </section>
        </div>
        <div class="modal-foot">
          <button class="btn-ghost" id="pdCancel" type="button">Отмена</button>
          <button class="btn-primary" id="pdApply" type="button">Применить и перерендерить</button>
        </div>
      </div>
    `;
  }

  function bindPostDownloadPanel(modalEl, project, detail, onApply) {
    const opts = project.options || {};
    const pip = opts.pip || {};
    const game = opts.game_layer || {};

    const streamSplit = {
      enabled: Boolean(pip.enabled && pip.layout === "split_top"),
      split_ratio: Number(pip.split_ratio || 0.38),
      content_fit: pip.content_fit || "cover",
      cam_corner: pip.cam_corner || "",
      cam: pip.cam || null,
    };
    let pdGameGroup = game.game_group || "balls";

    const getState = () => ({
      subtitles: $("#pdSubsOn")?.checked !== false,
      uppercase: $("#pdUpper")?.checked !== false,
      showHook: $("#pdShowHook")?.checked !== false,
      cutPauses: $("#pdCutPauses")?.checked,
      subFont: $("#pdFontSel")?.value || "montserrat",
      subSize: Number($("#pdSubSize")?.value || 118),
      subOffset: Number($("#pdSubOff")?.value || 0),
      subPos: ($(".chip-row [data-pd-pos].active")?.[0]?.dataset?.pdPos) || "bottom",
      subStyle: ($(".chip-row [data-pd-substyle].active")?.[0]?.dataset?.pdSubstyle) || "classic",
      subAnim: ($(".chip-row [data-pd-anim].active")?.[0]?.dataset?.pdAnim) || "pop",
      accent: ($("#pdAccentSwatches .swatch.active")?.[0]?.dataset?.val) || "yellow",
      subOutline: $("#pdOutlineOn")?.checked !== false,
      subOutlineWidth: Number($("#pdOutlineW")?.value || 7),
      subOutlineColor: ($("[data-pd-out-color].active")?.[0]?.dataset?.pdOutColor) || "#000000",
      streamSplitEnabled: $("#pdStreamSplitOn")?.checked,
      streamSplitRatio: Number($(".chip-row [data-pd-sratio].active")?.[0]?.dataset?.pdSratio) || 0.38,
      streamContentFit: ($(".chip-row [data-pd-sfit].active")?.[0]?.dataset?.pdSfit) || "cover",
      streamCamCorner: $("#pdStreamCorner")?.value || "",
      streamCam: streamSplit.cam,
      text_overlays: (Array.isArray(opts.text_overlays) ? opts.text_overlays : []).map((o) => ({
        text: String(o.text || ""),
        x: Number(o.x) || 0,
        y: Number(o.y) || 0,
        size: Number(o.size) || 100,
        color: String(o.color || "yellow"),
      })),
      banner_overlay: opts.banner_overlay || "",
      banner_loop: Boolean(opts.banner_loop),
      gameEnabled: $("#pdGameEnabled")?.checked,
      gameGroup: pdGameGroup,
      gameSplit: ($(".chip-row [data-pd-gsplit].active")?.[0]?.dataset?.pdGsplit) || "60/40",
      gameTopZoom: Number($("#pdTopZoom")?.value || 1.0),
      gameGameZoom: Number($("#pdGameZoom")?.value || 1.0),
      gameStart: Number($("#pdGameOff")?.value || 0),
      gameAudio: $("#pdGameAudio")?.checked,
      speed: Number($(".chip-row [data-pd-speed].active")?.[0]?.dataset?.pdSpeed) || 1.0,
      loudnorm: $("#pdLoudnorm")?.checked !== false,
      autoDualSplit: $("#pdDualSplit")?.checked !== false,
      punchInZoom: $("#pdPunchZoom")?.checked,
    });

    /* ---------- Preview of final clip layout ---------- */
    const PREVIEW_ASPECTS = {
      "9:16": [1080, 1920], "4:5": [1080, 1350], "1:1": [1080, 1080], "16:9": [1920, 1080],
      "3:4": [1080, 1440], "2:3": [1080, 1620], "4:3": [1440, 1080], "21:9": [2560, 1080],
    };
    const normAspect = (a) => (PREVIEW_ASPECTS[a] ? a : "9:16");
    const pdStage = $("#pdStage", modalEl);
    const pdLayoutGrid = $("#pdLayoutGrid", modalEl);
    const pdCamBox = $("#pdCamBox", modalEl);
    const pdSubSample = $("#pdSubSample", modalEl);
    const pdLayoutText = $("#pdLayoutText", modalEl);
    const pdDrawHint = $("#pdDrawHint", modalEl);
    const pdPreviewVideo = $("#pdPreviewVideo", modalEl);
    const pdBallsPrompt = $("#pdBallsPrompt", modalEl);
    const pdPreviewAspect = $("#pdPreviewAspect", modalEl);

    const applyPreviewLayout = () => {
      if (!pdStage) return;
      const aspect = normAspect(pdStage.dataset.aspect || "9:16");
      const [refW, refH] = PREVIEW_ASPECTS[aspect];
      pdStage.style.setProperty("--pd-aspect-w", String(refW));
      pdStage.style.setProperty("--pd-aspect-h", String(refH));
      if (pdPreviewAspect) pdPreviewAspect.textContent = aspect;

      // Layout grid: stream split (top webcam / bottom content) + game layer (side split)
      const html = [];
      const s = getState();
      if (s.streamSplitEnabled) {
        const topPct = Math.round((1 - s.streamSplitRatio) * 100);
        html.push(`<div class="pd-layout-band pd-band-top" style="height:${topPct}%"><span>Вебка</span></div>`);
        html.push(`<div class="pd-layout-band pd-band-bottom" style="height:${100 - topPct}%"><span>Контент</span></div>`);
      } else if (s.gameEnabled) {
        const parts = s.gameSplit.split("/").map(Number);
        const leftPct = Math.round((parts[0] / (parts[0] + parts[1])) * 100);
        html.push(`<div class="pd-layout-band pd-band-game" style="width:${leftPct}%"><span>Игра</span></div>`);
        html.push(`<div class="pd-layout-band pd-band-content" style="width:${100 - leftPct}%"><span>Контент</span></div>`);
      } else {
        html.push(`<div class="pd-layout-band pd-band-full"><span>Полный кадр</span></div>`);
      }
      if (pdLayoutGrid) pdLayoutGrid.innerHTML = html.join("");
      if (pdLayoutText) {
        const bits = [];
        if (s.streamSplitEnabled) bits.push(`стрим-сплит ${Math.round(s.streamSplitRatio * 100)}% вебки`);
        if (s.gameEnabled) bits.push(`слой игры ${s.gameSplit}`);
        pdLayoutText.textContent = bits.length ? bits.join(" · ") : "Обычный кадр";
      }

      // Subtitle sample position
      const pos = s.subPos || "bottom";
      const offsetPct = Math.max(-40, Math.min(40, (s.subOffset || 0) / 2));
      if (pdSubSample) {
        pdSubSample.style.top = "";
        pdSubSample.style.bottom = "";
        pdSubSample.style.left = "";
        pdSubSample.style.right = "";
        pdSubSample.style.transform = "";
        if (pos === "top") pdSubSample.style.top = `calc(12% + ${offsetPct}px)`;
        else if (pos === "middle") { pdSubSample.style.top = "50%"; pdSubSample.style.transform = "translateY(-50%)"; }
        else pdSubSample.style.bottom = `calc(16% + ${offsetPct}px)`;
        const accent = $("#pdAccentSwatches .swatch.active", modalEl)?.dataset?.val || "yellow";
        pdSubSample.style.setProperty("--hl", ACCENT_HEX[accent] || ACCENT_HEX.yellow);
      }

      // Cam box from manual draw
      if (pdCamBox) {
        if (streamSplit.cam) {
          const sw = pdPreviewVideo?.videoWidth || pdStage.clientWidth || refW;
          const sh = pdPreviewVideo?.videoHeight || pdStage.clientHeight || refH;
          pdCamBox.style.display = "block";
          pdCamBox.style.left = `${(streamSplit.cam.x / sw) * 100}%`;
          pdCamBox.style.top = `${(streamSplit.cam.y / sh) * 100}%`;
          pdCamBox.style.width = `${(streamSplit.cam.w / sw) * 100}%`;
          pdCamBox.style.height = `${(streamSplit.cam.h / sh) * 100}%`;
        } else {
          pdCamBox.style.display = "none";
        }
      }
    };

    const redrawPreview = () => { applyPreviewLayout(); };
    const updateBallsPrompt = () => {
      if (!pdBallsPrompt) return;
      const show = $("#pdGameEnabled", modalEl)?.checked === true && pdGameGroup === "balls";
      pdBallsPrompt.style.display = show ? "block" : "none";
    };

    const updateActive = (selector, valueAttr, currentValue) => {
      $$(selector, modalEl).forEach((el) => {
        el.classList.toggle("active", el.dataset[valueAttr] == currentValue);
      });
    };

    // Subtitle toggles
    $("#pdSubsOn", modalEl)?.addEventListener("change", () => {});
    $("#pdUpper", modalEl)?.addEventListener("change", () => {});
    $("#pdShowHook", modalEl)?.addEventListener("change", () => {});
    $("#pdCutPauses", modalEl)?.addEventListener("change", () => {});
    $("#pdFontSel", modalEl)?.addEventListener("change", () => {});
    $("#pdFontUpload", modalEl)?.addEventListener("click", () => { if (window.krlzState) window.krlzState.fontTarget = "#pdFontSel"; $("#fontInput")?.click(); });

    $("#pdSubSize", modalEl)?.addEventListener("input", (e) => { $("#pdSubSizeVal", modalEl).textContent = e.target.value; });
    $("#pdSubOff", modalEl)?.addEventListener("input", (e) => { $("#pdSubOffVal", modalEl).textContent = e.target.value; redrawPreview(); });

    $$("[data-pd-pos]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-pos]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      redrawPreview();
    }));
    $("#pdResetSubPos", modalEl)?.addEventListener("click", () => {
      $$("[data-pd-pos]", modalEl).forEach((x) => x.classList.toggle("active", x.dataset.pdPos === "bottom"));
      $("#pdSubOff", modalEl).value = "0";
      $("#pdSubOffVal", modalEl).textContent = "0";
      redrawPreview();
    });

    $$("[data-pd-subpreset]", modalEl).forEach((b) => b.addEventListener("click", () => {
      const presets = {
        tiktok: { style: "classic", anim: "pop", font: "montserrat", accent: "yellow", size: 126, upper: true },
        wordpop: { style: "classic", anim: "wordpop", font: "montserrat", accent: "yellow", size: 124, upper: true },
        plate: { style: "plate", anim: "pop", font: "golos", accent: "lime", size: 118, upper: true },
        neon: { style: "neon", anim: "wordpop", font: "onest", accent: "cyan", size: 122, upper: true },
        cinema: { style: "shadow", anim: "slide", font: "inter", accent: "gold", size: 114, upper: false },
        meme: { style: "classic", anim: "bounce", font: "unbounded", accent: "red", size: 116, upper: true },
      };
      const p = presets[b.dataset.pdSubpreset];
      if (!p) return;
      $("#pdFontSel", modalEl).value = p.font;
      $("#pdSubSize", modalEl).value = String(p.size);
      $("#pdSubSizeVal", modalEl).textContent = String(p.size);
      $("#pdUpper", modalEl).checked = p.upper;
      $$("[data-pd-substyle]", modalEl).forEach((x) => x.classList.toggle("active", x.dataset.pdSubstyle === p.style));
      $$("[data-pd-anim]", modalEl).forEach((x) => x.classList.toggle("active", x.dataset.pdAnim === p.anim));
      $$("#pdAccentSwatches .swatch", modalEl).forEach((x) => x.classList.toggle("active", x.dataset.val === p.accent));
      if ($("#pdAccentPicker", modalEl)) $("#pdAccentPicker", modalEl).value = ACCENT_HEX[p.accent] || "#ffd60a";
    }));

    $$("[data-pd-substyle]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-substyle]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
    }));
    $$("[data-pd-anim]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-anim]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
    }));

    $("#pdAccentSwatches", modalEl)?.addEventListener("click", (e) => {
      const sw = e.target.closest(".swatch");
      if (!sw || !sw.dataset.val) return;
      $$("#pdAccentSwatches .swatch", modalEl).forEach((x) => x.classList.remove("active"));
      sw.classList.add("active");
      if ($("#pdAccentPicker", modalEl)) $("#pdAccentPicker", modalEl).value = ACCENT_HEX[sw.dataset.val] || "#ffd60a";
      redrawPreview();
    });
    $("#pdAccentPicker", modalEl)?.addEventListener("input", (e) => {
      $$("#pdAccentSwatches .swatch", modalEl).forEach((x) => x.classList.remove("active"));
      redrawPreview();
    });

    $("#pdOutlineOn", modalEl)?.addEventListener("change", () => {});
    $("#pdOutlineW", modalEl)?.addEventListener("input", (e) => { $("#pdOutlineWVal", modalEl).textContent = `${e.target.value} px`; });
    $$("[data-pd-out-color]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-out-color]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      if ($("#pdOutlinePicker", modalEl)) $("#pdOutlinePicker", modalEl).value = b.dataset.pdOutColor;
    }));
    $("#pdOutlinePicker", modalEl)?.addEventListener("input", (e) => {
      $$("[data-pd-out-color]", modalEl).forEach((x) => x.classList.remove("active"));
    });

    // Stream split
    $("#pdStreamSplitOn", modalEl)?.addEventListener("change", (e) => {
      const body = $("#pdStreamSplitBody", modalEl);
      if (body) body.style.display = e.target.checked ? "flex" : "none";
      redrawPreview();
    });
    $$("[data-pd-sratio]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-sratio]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      redrawPreview();
    }));
    $$("[data-pd-sfit]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-sfit]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      redrawPreview();
    }));
    $("#pdStreamCorner", modalEl)?.addEventListener("change", () => {
      if ($("#pdStreamCorner", modalEl).value) streamSplit.cam = null;
      redrawPreview();
    });
    $("#pdDetectCamBtn", modalEl)?.addEventListener("click", async () => {
      const btn = $("#pdDetectCamBtn", modalEl);
      btn.disabled = true;
      btn.textContent = "Ищу…";
      try {
        const res = await window.krlzApi(`/api/projects/${project.id}/pip/detect`, { method: "POST" });
        if (res.found && res.cam) {
          streamSplit.cam = res.cam;
          streamSplit.cam_corner = res.cam.corner || "";
          if ($("#pdStreamSplitOn", modalEl)) $("#pdStreamSplitOn", modalEl).checked = true;
          if ($("#pdStreamSplitBody", modalEl)) $("#pdStreamSplitBody", modalEl).style.display = "flex";
          if ($("#pdStreamCorner", modalEl)) $("#pdStreamCorner", modalEl).value = streamSplit.cam_corner;
          window.krlzToast(`Вебка найдена (${res.cam.corner || "авто"})`);
        } else {
          window.krlzToast("Стационарная вебка не найдена — выберите угол вручную", "err");
        }
      } catch (err) { window.krlzToast(err.message, "err"); }
      finally {
        btn.disabled = false;
        btn.textContent = "Найти вебку автоматически";
        redrawPreview();
      }
    });

    // Game layer
    $("#pdGameEnabled", modalEl)?.addEventListener("change", (e) => {
      const body = $("#pdGameBody", modalEl);
      if (body) body.style.display = e.target.checked ? "flex" : "none";
      redrawPreview();
      updateBallsPrompt();
    });
    $$("[data-pd-ggroup]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-ggroup]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      pdGameGroup = b.dataset.pdGgroup || "balls";
      redrawPreview();
      updateBallsPrompt();
    }));
    $$("[data-pd-gsplit]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-gsplit]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      redrawPreview();
    }));
    $("#pdTopZoom", modalEl)?.addEventListener("input", (e) => { $("#pdTopZoomVal", modalEl).textContent = `${Number(e.target.value).toFixed(2)}×`; });
    $("#pdGameZoom", modalEl)?.addEventListener("input", (e) => { $("#pdGameZoomVal", modalEl).textContent = `${Number(e.target.value).toFixed(2)}×`; });
    $("#pdGameOff", modalEl)?.addEventListener("input", (e) => { $("#pdGameOffVal", modalEl).textContent = `${Number(e.target.value).toFixed(0)} с`; });
    $("#pdGameAudio", modalEl)?.addEventListener("change", () => {});
    $("#pdResetPanBtn", modalEl)?.addEventListener("click", () => {
      $("#pdTopZoom", modalEl).value = "1";
      $("#pdGameZoom", modalEl).value = "1";
      $("#pdTopZoomVal", modalEl).textContent = "1.00×";
      $("#pdGameZoomVal", modalEl).textContent = "1.00×";
    });

    // Manual draw fallback for webcam frame (reuses drag-select overlay)
    let pdDrawMode = false;
    const pdDrawBtn = $("#pdDrawCamBtn", modalEl);
    pdDrawBtn?.addEventListener("click", () => {
      pdDrawMode = !pdDrawMode;
      pdDrawBtn.classList.toggle("active", pdDrawMode);
      if (pdDrawHint) pdDrawHint.style.display = pdDrawMode ? "block" : "none";
      if (pdCamBox) pdCamBox.style.display = "none";
      if (pdDrawMode) streamSplit.cam = null;
      redrawPreview();
    });
    let pdDragStart = null;
    const pdDrawMove = (ev) => {
      if (!pdDragStart || !pdStage) return;
      const rect = pdStage.getBoundingClientRect();
      const x0 = pdDragStart.x, y0 = pdDragStart.y;
      const x1 = Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width));
      const y1 = Math.max(0, Math.min(1, (ev.clientY - rect.top) / rect.height));
      const l = Math.min(x0, x1), t = Math.min(y0, y1);
      if (pdCamBox) {
        pdCamBox.style.display = "block";
        pdCamBox.style.left = `${l * 100}%`;
        pdCamBox.style.top = `${t * 100}%`;
        pdCamBox.style.width = `${Math.abs(x1 - x0) * 100}%`;
        pdCamBox.style.height = `${Math.abs(y1 - y0) * 100}%`;
      }
    };
    const pdDrawEnd = () => {
      if (!pdDragStart || !pdStage) return;
      pdStage.removeEventListener("pointermove", pdDrawMove);
      pdStage.removeEventListener("pointerup", pdDrawEnd);
      pdStage.removeEventListener("pointercancel", pdDrawEnd);
      try { pdStage.releasePointerCapture(pdDragStart.pointerId); } catch (_) {}
      const rect = pdStage.getBoundingClientRect();
      const x0 = pdDragStart.x, y0 = pdDragStart.y;
      const x1 = Math.max(0, Math.min(1, (pdDragStart.lastX - rect.left) / rect.width));
      const y1 = Math.max(0, Math.min(1, (pdDragStart.lastY - rect.top) / rect.height));
      pdDragStart = null;
      pdDrawMode = false;
      if (pdDrawBtn) pdDrawBtn.classList.remove("active");
      if (pdDrawHint) pdDrawHint.style.display = "none";
      if (pdCamBox) pdCamBox.style.display = "none";
      if (Math.abs(x1 - x0) < 0.05 || Math.abs(y1 - y0) < 0.05) { streamSplit.cam = null; redrawPreview(); return; }
      const sw = pdPreviewVideo?.videoWidth || pdStage.clientWidth || 1080;
      const sh = pdPreviewVideo?.videoHeight || pdStage.clientHeight || 1920;
      streamSplit.cam = {
        x: Math.round(Math.min(x0, x1) * sw), y: Math.round(Math.min(y0, y1) * sh),
        w: Math.round(Math.abs(x1 - x0) * sw), h: Math.round(Math.abs(y1 - y0) * sh),
        source: [sw, sh],
      };
      streamSplit.cam_corner = "";
      if ($("#pdStreamCorner", modalEl)) $("#pdStreamCorner", modalEl).value = "";
      if ($("#pdStreamSplitOn", modalEl)) $("#pdStreamSplitOn", modalEl).checked = true;
      const body = $("#pdStreamSplitBody", modalEl);
      if (body) body.style.display = "flex";
      window.krlzToast("Рамка вебки сохранена");
      redrawPreview();
    };
    pdStage?.addEventListener("pointerdown", (ev) => {
      if (!pdDrawMode || ev.button !== 0) return;
      ev.preventDefault();
      ev.stopPropagation();
      pdStage.setPointerCapture(ev.pointerId);
      const rect = pdStage.getBoundingClientRect();
      pdDragStart = {
        pointerId: ev.pointerId,
        x: Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width)),
        y: Math.max(0, Math.min(1, (ev.clientY - rect.top) / rect.height)),
      };
      pdStage.addEventListener("pointermove", pdDrawMove);
      pdStage.addEventListener("pointerup", (ev) => { pdDragStart.lastX = ev.clientX; pdDragStart.lastY = ev.clientY; pdDrawEnd(); });
      pdStage.addEventListener("pointercancel", pdDrawEnd);
    });

    // Initial preview + auto-detect webcam on download when enabled but no frame yet
    redrawPreview();
    updateBallsPrompt();
    if (streamSplit.enabled && !streamSplit.cam) {
      setTimeout(() => { $("#pdDetectCamBtn", modalEl)?.click(); }, 250);
    }

    // Export
    $$("[data-pd-speed]", modalEl).forEach((b) => b.addEventListener("click", () => {
      $$("[data-pd-speed]", modalEl).forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      const sp = Number(b.dataset.pdSpeed);
      $("#pdSpeedVal", modalEl).textContent = sp === 1.0 ? "1×" : `${sp}×`;
    }));
    $("#pdLoudnorm", modalEl)?.addEventListener("change", () => {});
    $("#pdDualSplit", modalEl)?.addEventListener("change", () => {});
    $("#pdPunchZoom", modalEl)?.addEventListener("change", () => {});

    // Actions
    $("#pdCancel", modalEl)?.addEventListener("click", () => {
      window.krlzCloseModal();
    });
    $("#pdApply", modalEl)?.addEventListener("click", async () => {
      const btn = $("#pdApply", modalEl);
      btn.disabled = true;
      btn.textContent = "Запускаю рендер…";
      try {
        const s = getState();
        const toRows = Array.from($$("#toRows .to-row", modalEl));
        const textOverlays = toRows.map((row) => ({
          text: row.querySelector(".to-text")?.value || "",
          x: (Number(row.querySelector(".to-x")?.value) || 0) / 100,
          y: (Number(row.querySelector(".to-y")?.value) || 0) / 100,
          size: Number(row.querySelector(".to-size")?.value) || 100,
          color: row.querySelector(".to-color")?.value || "yellow",
        })).filter((o) => o.text.trim());
        const bannerPath = ($("#bannerPath", modalEl)?.value || "").trim();
        const bannerLoop = $("#bannerLoop", modalEl)?.checked === true;
        const payload = {
          subtitles: s.subtitles,
          show_hook: s.showHook,
          hook: "", // keep existing
          sub_font: s.subFont,
          sub_size: s.subSize,
          sub_position: s.subPos,
          sub_offset: s.subOffset,
          sub_speed: "calm", // not in panel
          sub_anim: s.subAnim,
          sub_style: s.subStyle,
          accent: s.accent,
          uppercase: s.uppercase,
          sub_outline: s.subOutline,
          sub_outline_width: s.subOutlineWidth,
          sub_outline_color: s.subOutlineColor,
          cut_pauses: s.cutPauses,
          speed: s.speed,
          loudnorm: s.loudnorm,
          game_layer: s.gameEnabled ? {
            enabled: true,
            clip_id: game.clip_id || "builtin_neon_waves",
            game_group: s.gameGroup,
            split: s.gameSplit,
            start: s.gameStart,
            top_zoom: s.gameTopZoom,
            game_zoom: s.gameGameZoom,
            audio: s.gameAudio,
            top_pan: game.top_pan || [0, 0],
            game_pan: game.game_pan || [0, 0],
          } : { enabled: false },
          bgm: opts.bgm || null,
          punch_in_zoom: s.punchInZoom,
          auto_dual_split: s.autoDualSplit,
          auto_stream_split: s.streamSplitEnabled,
          text_overlays: textOverlays.length ? textOverlays : [],
          banner_overlay: bannerPath || null,
          banner_loop: bannerLoop,
          pip: s.streamSplitEnabled ? {
            enabled: true,
            layout: "split_top",
            split_ratio: s.streamSplitRatio,
            content_fit: s.streamContentFit,
            ...(s.streamCamCorner ? { cam_corner: s.streamCamCorner } : {}),
            ...(s.streamCam ? { cam: s.streamCam } : {}),
          } : false,
        };
        await onApply(payload);
        window.krlzCloseModal();
      } catch (err) {
        window.krlzToast(err.message, "err");
        btn.disabled = false;
        btn.textContent = "Применить и перерендерить";
      }
    });

    // Close handlers
    const modalRoot = modalEl.closest("#modal");
    modalRoot?.querySelector(".modal-backdrop")?.addEventListener("click", () => window.krlzCloseModal());
    modalEl.querySelector("[data-close=\"postdl\"]")?.addEventListener("click", () => window.krlzCloseModal());
  }

  /* ---------------- Navigation & Boot ---------------- */

  async function navigate(navKey) {
    window.krlzState.nav = navKey || "dashboard";
    window.krlzState.current = null;
    window.krlzState.detail = null;
    window.krlzState.mainKey = "";
    clearTimeout(window.krlzState.pollTimer);
    stopActivePoll();
    history.replaceState(null, "", location.pathname);
    renderSidebar();
    if (window.krlzState.nav === "settings") {
      await loadSettingsViewData();
    } else if (window.krlzState.nav === "new" || window.krlzState.nav === "templates") {
      await loadProAssetsData();
    } else if (window.krlzState.nav === "projects" || window.krlzState.nav === "queue" || window.krlzState.nav === "dashboard") {
      window.krlzLoadProjects().then(() => {
        if (!window.krlzState.current) {
          renderNavView(true);
          syncActivePoll();
        }
      });
    }
    renderNavView(true);
  }

  function renderNavView(force) {
    const main = $("#main");
    if (!main || window.krlzState?.current) {
      stopActivePoll();
      return;
    }
    const key = `nav:${window.krlzState.nav}`;
    if (!force && window.krlzState.mainKey === key) return;
    window.krlzState.mainKey = key;
    if (window.krlzState.nav === "new") {
      main.innerHTML = newProjectHTML();
      bindNewProject();
    } else if (window.krlzState.nav === "templates") {
      main.innerHTML = templatesPageHTML();
      bindTemplatesPage();
    } else if (window.krlzState.nav === "projects") {
      main.innerHTML = projectsLibraryHTML();
      bindProjectsLibrary();
    } else if (window.krlzState.nav === "queue") {
      main.innerHTML = queueHTML();
      bindQueue();
    } else if (window.krlzState.nav === "settings") {
      main.innerHTML = settingsPageHTML();
      bindSettingsPage();
    } else if (window.krlzState.nav === "dashboard") {
      main.innerHTML = window.KRLZ2.dashboardHTML();
      bindDashboard();
    } else {
      main.innerHTML = dashboardHTML();
      bindDashboard();
    }
    syncActivePoll();
  }

  function init() {
    applyTheme(ui.theme, ui.paletteA, ui.paletteB, false);
    syncSettings();
    $$(".nav-item[data-nav]").forEach((btn) => {
      if (btn.dataset.boundKrlz) return;
      btn.dataset.boundKrlz = "1";
      btn.addEventListener("click", () => navigate(btn.dataset.nav));
    });
    const brand = $("#brandHome");
    if (brand && !brand.dataset.boundKrlz) {
      brand.dataset.boundKrlz = "1";
      brand.addEventListener("click", () => navigate("dashboard"));
    }
    const allBtn = $("#sideAllProjects");
    if (allBtn && !allBtn.dataset.boundKrlz) {
      allBtn.dataset.boundKrlz = "1";
      allBtn.addEventListener("click", () => navigate("projects"));
    }
    if (!window.krlzState.current) renderNavView(true);
  }

    window.KRLZ2 = {
    init,
    navigate,
    renderNavView,
    dashboardHTML,
    renameProject,
    applyTheme,
    clearNewUrl: () => { ui.newUrl = ""; },
    onSystem,
    onHealth,
    AI_PRESETS,
    THEMES,
    postDownloadPanelHTML,
    bindPostDownloadPanel,
  };

  // Run immediately on script parse so sidebar & theme are live before boot() resolves
  init();
})();
