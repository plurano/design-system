/*
 * Live preview module for decided brand colours and typography.
 *
 * Reads docs/reference/brands.json from the same origin, computes WCAG 2.2
 * contrast ratios in the browser, supports keyboard navigation and hex copy,
 * degrades cleanly when JavaScript is disabled, and re-mounts safely on
 * Material for MkDocs instant navigation (`document$`).
 */

const DATA_URL = new URL("../reference/brands.json", import.meta.url);
let cachedDataPromise = null;
let subscribedToInstantNav = false;

/** Fetch brands.json once and share the result; a failed load is forgotten so the next page visit retries. */
function loadBrandData() {
  if (!cachedDataPromise) {
    cachedDataPromise = fetch(DATA_URL.href).then((response) => {
      if (!response.ok) {
        throw new Error(`brands.json HTTP ${response.status}`);
      }
      return response.json();
    });
    cachedDataPromise.catch(() => {
      cachedDataPromise = null;
    });
  }
  return cachedDataPromise;
}

/** Convert one sRGB channel (0-255) to its linear value, as WCAG 2.2 defines it. */
function channelToLinear(byteValue) {
  const srgb = byteValue / 255;
  return srgb <= 0.04045 ? srgb / 12.92 : ((srgb + 0.055) / 1.055) ** 2.4;
}

/** Return the WCAG 2.2 relative luminance of a six-digit hex colour. */
function relativeLuminance(hex) {
  const clean = hex.replace("#", "");
  const r = Number.parseInt(clean.slice(0, 2), 16);
  const g = Number.parseInt(clean.slice(2, 4), 16);
  const b = Number.parseInt(clean.slice(4, 6), 16);
  return 0.2126 * channelToLinear(r) + 0.7152 * channelToLinear(g) + 0.0722 * channelToLinear(b);
}

/** Return the WCAG 2.2 contrast ratio of two hex colours; the order does not matter. */
function contrastRatio(hexA, hexB) {
  const lumA = relativeLuminance(hexA);
  const lumB = relativeLuminance(hexB);
  const lighter = Math.max(lumA, lumB);
  const darker = Math.min(lumA, lumB);
  return (lighter + 0.05) / (darker + 0.05);
}

/** Format a contrast ratio with its text tier: AAA from 7, AA from 4.5, otherwise low. */
function formatContrast(hexA, hexB) {
  const ratio = contrastRatio(hexA, hexB);
  const tier = ratio >= 7 ? "AAA" : ratio >= 4.5 ? "AA" : "low";
  return `${ratio.toFixed(2)}:1 (${tier})`;
}

/** Create an element; `className` and `text` set properties, every other key an attribute. */
function createEl(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  const entries = Object.entries(attrs);
  for (let i = 0; i < entries.length; i += 1) {
    const [key, value] = entries[i];
    if (key === "className") {
      node.className = value;
    } else if (key === "text") {
      node.textContent = value;
    } else {
      node.setAttribute(key, value);
    }
  }
  for (let i = 0; i < children.length; i += 1) {
    node.appendChild(children[i]);
  }
  return node;
}

/** The running label reset of each copy button. */
const labelResets = new WeakMap();

/** Copy a hex value, show it on the button for 1.6 s and announce success or failure. */
async function copyHexToClipboard(hex, button, announce) {
  const original = `Copy ${hex}`;
  try {
    if (!navigator.clipboard || !navigator.clipboard.writeText) {
      throw new Error("clipboard unavailable");
    }
    await navigator.clipboard.writeText(hex);
    button.textContent = `Copied ${hex}`;
    announce(`Copied ${hex} to clipboard.`);
  } catch {
    button.textContent = `Copy failed: select ${hex}`;
    announce(`Copy failed. Select ${hex} on the page and copy it by hand.`);
  }
  window.clearTimeout(labelResets.get(button));
  const reset = window.setTimeout(() => {
    if (button.isConnected) {
      button.textContent = original;
    }
  }, 1600);
  labelResets.set(button, reset);
}

/** Build the card of one brand accent in one mode, with its contrast values and copy button. */
function buildSwatchCard(brand, mode, surfacePalette, announce) {
  const hex = brand.accent[mode];
  const modeLabel = mode === "light" ? "Light mode" : "Dark mode";
  const chip = createEl("div", { className: "ds-swatch__chip" }, [
    createEl("span", { text: hex }),
    createEl("span", { text: formatContrast(surfacePalette.on_accent, hex) }),
  ]);
  chip.style.backgroundColor = hex;
  chip.style.color = surfacePalette.on_accent;

  const metrics = createEl("div", { className: "ds-swatch__metrics" }, [
    createEl("span", { text: `vs page ${surfacePalette.page}: ${formatContrast(hex, surfacePalette.page)}` }),
    createEl("span", { text: `vs card ${surfacePalette.card}: ${formatContrast(hex, surfacePalette.card)}` }),
    createEl("span", { text: `fill text ${surfacePalette.on_accent}: ${formatContrast(surfacePalette.on_accent, hex)}` }),
  ]);

  const copyBtn = createEl("button", {
    type: "button",
    className: "ds-copy-btn",
    "aria-label": `Copy ${hex}, ${brand.name} ${mode} accent`,
    text: `Copy ${hex}`,
  });
  copyBtn.addEventListener("click", () => {
    copyHexToClipboard(hex, copyBtn, announce);
  });

  return createEl("article", { className: "ds-swatch" }, [
    createEl("div", { className: "ds-swatch__meta" }, [
      createEl("span", { className: "ds-swatch__title", text: brand.name }),
      createEl("span", { className: "ds-swatch__mode", text: modeLabel }),
    ]),
    chip,
    metrics,
    copyBtn,
  ]);
}

/** Build the grid with a light and a dark swatch card for every brand. */
function buildSwatchesSection(data, announce) {
  const grid = createEl("div", { className: "ds-swatch-grid" });
  const brands = data.brands;
  for (let i = 0; i < brands.length; i += 1) {
    const brand = brands[i];
    grid.appendChild(buildSwatchCard(brand, "light", data.preview_surfaces.light, announce));
    grid.appendChild(buildSwatchCard(brand, "dark", data.preview_surfaces.dark, announce));
  }
  const wrap = createEl("section", { "aria-label": "Brand colour swatches" }, [
    createEl("h3", { className: "ds-section-title", text: "Decided accent swatches and WCAG 2.2 contrast" }),
    grid,
  ]);
  return wrap;
}

/** Build the sample buttons and card of one brand on the light or dark surface. */
function buildStageForMode(brand, mode, surfacePalette, announce) {
  const accent = brand.accent[mode];
  const stage = createEl("div", { className: "ds-stage" });
  stage.style.setProperty("--stage-page", surfacePalette.page);
  stage.style.setProperty("--stage-card", surfacePalette.card);
  stage.style.setProperty("--stage-ink", surfacePalette.ink);
  stage.style.setProperty("--stage-muted", surfacePalette.muted);
  stage.style.setProperty("--stage-border", surfacePalette.border);
  stage.style.setProperty("--stage-accent", accent);
  stage.style.setProperty("--stage-on-accent", surfacePalette.on_accent);

  const solidBtn = createEl("button", {
    type: "button",
    className: "ds-sample-btn ds-sample-btn--solid",
    text: `${brand.name} primary`,
  });
  const outlineBtn = createEl("button", {
    type: "button",
    className: "ds-sample-btn ds-sample-btn--outline",
    text: "Secondary outline",
  });
  const noteMsg = `Preview only: ${brand.name} ${mode} accent ${accent} (not a released component).`;
  solidBtn.addEventListener("click", () => announce(noteMsg));
  outlineBtn.addEventListener("click", () => announce(noteMsg));

  const card = createEl("div", { className: "ds-sample-card" }, [
    createEl("p", { className: "ds-sample-card__eyebrow", text: `${brand.role} · ${accent}` }),
    createEl("p", { className: "ds-sample-card__title", text: brand.tagline }),
    createEl("p", { className: "ds-sample-card__body", text: `${brand.focus} Mark concept ${brand.mark.name}: wordmark used today.` }),
    createEl("div", { className: "ds-sample-actions" }, [solidBtn, outlineBtn]),
    createEl("p", {
      className: "ds-sample-card__contrast",
      text: `Button label contrast ${formatContrast(surfacePalette.on_accent, accent)} · Outline contrast ${formatContrast(accent, surfacePalette.card)}`,
    }),
  ]);

  stage.appendChild(createEl("p", {
    className: "ds-stage__label",
    text: `${mode} surface (${surfacePalette.page}) · ${brand.type.primary}`,
  }));
  stage.appendChild(card);
  return stage;
}

/** Move between tabs with the arrow keys, Home and End. */
function wireTabKeyboard(buttons, selectIndex) {
  for (let i = 0; i < buttons.length; i += 1) {
    buttons[i].addEventListener("keydown", (event) => {
      let next = -1;
      if (event.key === "ArrowRight") {
        next = (i + 1) % buttons.length;
      } else if (event.key === "ArrowLeft") {
        next = (i - 1 + buttons.length) % buttons.length;
      } else if (event.key === "Home") {
        next = 0;
      } else if (event.key === "End") {
        next = buttons.length - 1;
      }
      if (next >= 0) {
        event.preventDefault();
        selectIndex(next, true);
      }
    });
  }
}

/** Build the brand tabs and the button and card preview they control. */
function buildComponentPreviewSection(data, announce) {
  const tablist = createEl("div", {
    className: "ds-tablist",
    role: "tablist",
    "aria-label": "Choose brand for button and card preview",
  });
  const stageHost = createEl("div", { className: "ds-stage-grid", role: "tabpanel" });
  const buttons = [];

  /** Mark one tab as selected and redraw both stages for its brand. */
  const selectIndex = (index, focusTab) => {
    const selected = data.brands[index];
    for (let i = 0; i < buttons.length; i += 1) {
      const active = i === index;
      buttons[i].setAttribute("aria-selected", active ? "true" : "false");
      buttons[i].setAttribute("tabindex", active ? "0" : "-1");
    }
    if (focusTab) {
      buttons[index].focus();
    }
    stageHost.replaceChildren(
      buildStageForMode(selected, "light", data.preview_surfaces.light, announce),
      buildStageForMode(selected, "dark", data.preview_surfaces.dark, announce),
    );
  };

  for (let i = 0; i < data.brands.length; i += 1) {
    const brand = data.brands[i];
    const btn = createEl("button", {
      type: "button",
      role: "tab",
      className: "ds-tab-btn",
      "aria-selected": i === 0 ? "true" : "false",
      tabindex: i === 0 ? "0" : "-1",
      text: `${brand.name} (${brand.accent.light} / ${brand.accent.dark})`,
    });
    btn.addEventListener("click", () => selectIndex(i, false));
    buttons.push(btn);
    tablist.appendChild(btn);
  }
  wireTabKeyboard(buttons, selectIndex);
  selectIndex(0, false);

  return createEl("section", { "aria-label": "Button and card value preview" }, [
    createEl("h3", { className: "ds-section-title", text: "Button and card preview (drawn from decided values)" }),
    tablist,
    stageHost,
  ]);
}

/** Build the type samples in the two self-hosted fonts. */
function buildTypeSpecimenSection(data) {
  const plurano = data.brands[0];
  const sansBox = createEl("div", { className: "ds-specimen-box" }, [
    createEl("p", {
      className: "ds-specimen-meta",
      text: "Plus Jakarta Sans · variable 200–800 · vendored woff2 (SIL OFL 1.1)",
    }),
    createEl("p", { className: "ds-specimen-display", text: plurano.tagline }),
    createEl("p", { text: plurano.focus }),
    createEl("div", { className: "ds-specimen-weights" }, [
      createEl("span", { style: "font-weight: 400", text: "400 Regular — columen · Amussis · pertica" }),
      createEl("span", { style: "font-weight: 500", text: "500 Medium — Brabeus · Epitrop · Diallak · prytanis · grapheus" }),
      createEl("span", { style: "font-weight: 600", text: "600 SemiBold — vmafx · Pelorus · torcul" }),
      createEl("span", { style: "font-weight: 700", text: "700 Bold — Evidence before compute. · See quality before encoding." }),
    ]),
  ]);

  const monoLines = [
    ":root {",
    `  --plurano-accent-light: ${data.brands[0].accent.light};`,
    `  --plurano-accent-dark:  ${data.brands[0].accent.dark};`,
    `  --tekmora-accent-light: ${data.brands[1].accent.light};`,
    `  --vidiko-accent-light:  ${data.brands[2].accent.light};`,
    "}",
  ].join("\n");

  const monoBox = createEl("div", { className: "ds-specimen-box" }, [
    createEl("p", {
      className: "ds-specimen-meta",
      text: "JetBrains Mono · variable 100–800 · vendored woff2 (SIL OFL 1.1)",
    }),
    createEl("pre", { className: "ds-specimen-mono", text: monoLines }),
    createEl("p", {
      className: "ds-specimen-meta",
      text: "Other decided typefaces (not loaded externally on this site): Tekmora -> Space Grotesk; Vidiko -> DM Sans + DM Mono.",
    }),
  ]);

  return createEl("section", { "aria-label": "Typography specimen" }, [
    createEl("h3", { className: "ds-section-title", text: "Type specimen (self-hosted fonts)" }),
    createEl("div", { className: "ds-specimen-grid" }, [sansBox, monoBox]),
  ]);
}

/** Fill one `data-ds-live` container with the sections its mode asks for. */
function renderLiveContainer(container, data) {
  const mode = container.getAttribute("data-ds-live") || "all";
  const mount = container.querySelector("[data-ds-mount]") || createEl("div", { "data-ds-mount": "" });
  if (!mount.parentNode) {
    container.appendChild(mount);
  }
  const statusEl = createEl("p", { className: "ds-status", role: "status", "aria-live": "polite", text: "" });
  /** Show a message in the live status line, which screen readers read out. */
  const announce = (msg) => {
    statusEl.textContent = msg;
  };

  const panelChildren = [
    createEl("div", { className: "ds-live__header" }, [
      createEl("p", { className: "ds-notice", text: data.notice }),
      statusEl,
    ]),
  ];
  if (mode === "all" || mode === "colours") {
    panelChildren.push(buildSwatchesSection(data, announce));
    panelChildren.push(buildComponentPreviewSection(data, announce));
  }
  if (mode === "all" || mode === "type") {
    panelChildren.push(buildTypeSpecimenSection(data));
  }
  mount.replaceChildren(createEl("div", { className: "ds-live__panel" }, panelChildren));
  container.setAttribute("data-ds-ready", "true");
}

/** Render every container under `root` that is not mounted yet; a failed load leaves the static text. */
function mountAllPreviews(root) {
  const scope = root && root.querySelectorAll ? root : document;
  const targets = scope.querySelectorAll("[data-ds-live]:not([data-ds-mounted='true'])");
  if (targets.length === 0) {
    return;
  }
  for (let i = 0; i < targets.length; i += 1) {
    targets[i].setAttribute("data-ds-mounted", "true");
  }
  loadBrandData()
    .then((data) => {
      for (let i = 0; i < targets.length; i += 1) {
        if (targets[i].isConnected) {
          renderLiveContainer(targets[i], data);
        }
      }
    })
    .catch(() => {
      for (let i = 0; i < targets.length; i += 1) {
        targets[i].removeAttribute("data-ds-mounted");
      }
    });
}

/** Mount the previews now and after every instant navigation. */
function attachLifecycle() {
  mountAllPreviews(document);
  if (!subscribedToInstantNav && window.document$ && typeof window.document$.subscribe === "function") {
    subscribedToInstantNav = true;
    window.document$.subscribe((doc) => {
      mountAllPreviews(doc);
    });
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", attachLifecycle);
} else {
  attachLifecycle();
}
