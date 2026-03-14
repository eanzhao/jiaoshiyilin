(function () {
  const data = window.JIAOSHI_YILIN_DATA;
  const commentaryData = window.JIAOSHI_YILIN_COMMENTARY || { meta: {}, entries: {} };

  if (!data) {
    throw new Error("未找到焦氏易林数据。");
  }

  const trigramList = data.trigrams;
  const hexagramList = data.hexagrams;
  const trigramMap = new Map(trigramList.map((item) => [item.name, item]));
  const hexByCombo = new Map(hexagramList.map((item) => [`${item.upper}|${item.lower}`, item]));
  const hexByName = new Map(hexagramList.map((item) => [item.name, item]));
  const entryMap = new Map(data.entries.map((item) => [item.key, item]));
  const commentaryMap = new Map(Object.entries(commentaryData.entries || {}));
  let currentResultModel = null;
  let copyFeedbackTimer = null;

  const state = {
    frontUpper: "",
    frontLower: "",
    backUpper: "",
    backLower: "",
  };

  const elements = {
    frontBuilder: document.getElementById("front-builder"),
    backBuilder: document.getElementById("back-builder"),
    openInfoModal: document.getElementById("open-info-modal"),
    infoModal: document.getElementById("info-modal"),
    closeInfoModal: document.getElementById("close-info-modal"),
    resultsTitle: document.getElementById("results-title"),
    resultsMeta: document.getElementById("results-meta"),
    results: document.getElementById("results"),
    copyResults: document.getElementById("copy-results"),
    metaPanel: document.getElementById("meta-panel"),
    clearFront: document.getElementById("clear-front"),
    clearBack: document.getElementById("clear-back"),
    swap: document.getElementById("swap-hexagrams"),
    entryModal: document.getElementById("entry-modal"),
    closeEntryModal: document.getElementById("close-entry-modal"),
    entryModalBody: document.getElementById("entry-modal-body"),
  };

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function keyOf(fromName, toName) {
    return `${fromName}->${toName}`;
  }

  function getHex(side) {
    const upper = state[`${side}Upper`];
    const lower = state[`${side}Lower`];
    if (!upper || !lower) {
      return null;
    }
    return hexByCombo.get(`${upper}|${lower}`) || null;
  }

  function getLines(hexagram) {
    const upper = trigramMap.get(hexagram.upper);
    const lower = trigramMap.get(hexagram.lower);
    return [...lower.lines, ...upper.lines].reverse();
  }

  function renderLineStack(hexagram) {
    return `<div class="hex-lines">${getLines(hexagram)
      .map((line) => `<span class="yao${line ? "" : " broken"}"></span>`)
      .join("")}</div>`;
  }

  function buildSelectOptions(selected) {
    const options = ['<option value="">请选择</option>'];
    for (const trigram of trigramList) {
      const current = selected === trigram.name ? " selected" : "";
      options.push(
        `<option value="${trigram.name}"${current}>${trigram.symbol} ${trigram.name}卦 · ${trigram.nature}</option>`
      );
    }
    return options.join("");
  }

  function renderParagraphs(text, className) {
    return String(text || "")
      .split(/\n+/)
      .map((part) => part.trim())
      .filter(Boolean)
      .map((part) => `<p class="${className}">${escapeHtml(part)}</p>`)
      .join("");
  }

  function renderHexCard(hexagram) {
    if (!hexagram) {
      return `
        <div class="hex-card empty" aria-hidden="true">
          <div class="hex-lines placeholder">
            <span class="yao faint"></span>
            <span class="yao faint"></span>
            <span class="yao faint"></span>
            <span class="yao faint"></span>
            <span class="yao faint"></span>
            <span class="yao faint"></span>
          </div>
        </div>
      `;
    }

    return `
      <div class="hex-card">
        ${renderLineStack(hexagram)}
        <div class="hex-meta">
          <h3>${hexagram.name}</h3>
        </div>
      </div>
    `;
  }

  function renderBuilder(side) {
    const title = side === "front" ? "前卦" : "后卦";
    const upperKey = `${side}Upper`;
    const lowerKey = `${side}Lower`;
    const hexagram = getHex(side);
    const mount = side === "front" ? elements.frontBuilder : elements.backBuilder;

    mount.innerHTML = `
      <div class="builder-shell">
        <div class="builder-controls">
          <div class="select-grid">
            <div class="select-field">
              <label for="${side}-upper">${title}上卦</label>
              <select id="${side}-upper" name="${upperKey}">
                ${buildSelectOptions(state[upperKey])}
              </select>
            </div>
            <div class="select-field">
              <label for="${side}-lower">${title}下卦</label>
              <select id="${side}-lower" name="${lowerKey}">
                ${buildSelectOptions(state[lowerKey])}
              </select>
            </div>
          </div>
        </div>
        <div class="builder-preview">
          ${renderHexCard(hexagram)}
        </div>
      </div>
    `;

    mount.querySelector(`#${side}-upper`).addEventListener("change", (event) => {
      state[upperKey] = event.target.value;
      update();
    });

    mount.querySelector(`#${side}-lower`).addEventListener("change", (event) => {
      state[lowerKey] = event.target.value;
      update();
    });
  }

  function renderEntryCard(entry, contextLabel) {
    const badges = [];
    if (contextLabel) {
      badges.push(`<span class="badge">${escapeHtml(contextLabel)}</span>`);
    }
    if (entry.corrected) {
      badges.push('<span class="badge corrected">已校订</span>');
    }

    return `
      <article
        class="entry-card"
        tabindex="0"
        role="button"
        data-entry-key="${escapeHtml(entry.key)}"
        aria-label="查看${escapeHtml(entry.from)}之${escapeHtml(entry.to)}释义"
      >
        <div class="entry-head">
          <h3 class="entry-title">${escapeHtml(entry.from)}之${escapeHtml(entry.to)}</h3>
          <div class="entry-meta">${badges.join("")}</div>
        </div>
        <p class="entry-text">${escapeHtml(entry.text)}</p>
      </article>
    `;
  }

  function renderAtlasCard(hexagram) {
    return `
      <article class="atlas-card">
        <div class="atlas-top">
          ${renderLineStack(hexagram)}
          <div class="atlas-meta">
            <h3>第${hexagram.number}卦 · ${hexagram.name}</h3>
            <p>${hexagram.upper}上${hexagram.lower}下</p>
          </div>
        </div>
        <div class="atlas-actions">
          <button type="button" data-set-front="${hexagram.name}">设为前卦</button>
          <button type="button" data-set-back="${hexagram.name}">设为后卦</button>
        </div>
      </article>
    `;
  }

  function computeResultModel() {
    const frontHex = getHex("front");
    const backHex = getHex("back");

    if (frontHex && backHex) {
      return {
        mode: "pair",
        title: `${frontHex.name}之${backHex.name}`,
        meta: "",
        entries: [entryMap.get(keyOf(frontHex.name, backHex.name))],
      };
    }

    if (frontHex) {
      return {
        mode: "front",
        title: `${frontHex.name}之六十四卦`,
        meta: "",
        entries: hexagramList.map((hexagram) => entryMap.get(keyOf(frontHex.name, hexagram.name))),
      };
    }

    if (backHex) {
      return {
        mode: "back",
        title: `六十四卦之${backHex.name}`,
        meta: "",
        entries: hexagramList.map((hexagram) => entryMap.get(keyOf(hexagram.name, backHex.name))),
      };
    }

    return {
      mode: "atlas",
      title: "六十四卦总览",
      meta: "",
      entries: [],
    };
  }

  function buildCopyText(model) {
    const entries = model.entries.filter(Boolean);
    if (!entries.length) {
      return "";
    }

    const blocks = entries.map((entry) => `${entry.from}之${entry.to}\n${entry.text}`);
    return [model.title, ...blocks].join("\n\n");
  }

  async function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      return;
    }

    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.top = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand("copy");
    textarea.remove();
  }

  function setCopyButtonState(label, copied) {
    elements.copyResults.setAttribute("data-tooltip", label);
    elements.copyResults.setAttribute("title", label);
    elements.copyResults.setAttribute("aria-label", label);
    elements.copyResults.classList.toggle("is-copied", copied);
    if (copyFeedbackTimer) {
      window.clearTimeout(copyFeedbackTimer);
      copyFeedbackTimer = null;
    }
    if (copied) {
      copyFeedbackTimer = window.setTimeout(() => {
        setCopyButtonState("复制结果", false);
      }, 1800);
    }
  }

  function renderResults() {
    const model = computeResultModel();
    currentResultModel = model;
    elements.resultsTitle.textContent = model.title;
    elements.resultsMeta.textContent = model.meta;
    elements.copyResults.hidden = model.mode === "atlas";
    if (!elements.copyResults.hidden) {
      setCopyButtonState("复制结果", false);
    }

    const frontHex = getHex("front");
    const backHex = getHex("back");

    if (model.mode === "atlas") {
      elements.results.className = "results atlas-grid";
      elements.results.innerHTML = hexagramList.map(renderAtlasCard).join("");
      bindAtlasActions();
      return;
    }

    elements.results.className = model.mode === "pair" ? "results" : "results grid";
    elements.results.innerHTML = model.entries
      .filter(Boolean)
      .map((entry) => {
        let label = "";
        if (model.mode === "front") {
          const target = hexByName.get(entry.to);
          label = `后卦 · 第${target.number}卦 ${target.name}`;
        } else if (model.mode === "back") {
          const source = hexByName.get(entry.from);
          label = `前卦 · 第${source.number}卦 ${source.name}`;
        }
        return renderEntryCard(entry, label);
      })
      .join("");
    bindResultCards();
  }

  function bindAtlasActions() {
    elements.results.querySelectorAll("[data-set-front]").forEach((button) => {
      button.addEventListener("click", () => {
        setHexToSide("front", button.dataset.setFront);
      });
    });
    elements.results.querySelectorAll("[data-set-back]").forEach((button) => {
      button.addEventListener("click", () => {
        setHexToSide("back", button.dataset.setBack);
      });
    });
  }

  function setHexToSide(side, hexName) {
    const hexagram = hexByName.get(hexName);
    if (!hexagram) {
      return;
    }
    state[`${side}Upper`] = hexagram.upper;
    state[`${side}Lower`] = hexagram.lower;
    update();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function openEntryModal(entryKey) {
    const entry = entryMap.get(entryKey);
    if (!entry) {
      return;
    }

    const commentary = commentaryMap.get(entryKey) || null;
    const sourceLabel = commentary?.sourceLabel || commentaryData.meta.sourceLabel || "释义来源";
    const sourceUrl = commentary?.sourceUrl || "";
    const sourceLink = sourceUrl
      ? `<a class="entry-modal-source" href="${escapeHtml(sourceUrl)}" target="_blank" rel="noreferrer">${escapeHtml(sourceLabel)}</a>`
      : "";

    let noteHtml = "";
    if (!commentary) {
      noteHtml = '<p class="entry-modal-note is-muted">这一条暂未接入可核验的释义来源。</p>';
    } else if (commentary.status === "note") {
      noteHtml = renderParagraphs(commentary.note, "entry-modal-note");
    } else {
      noteHtml =
        '<p class="entry-modal-note is-muted">《易林註》此条作“無註”，当前先保留卦辞原文，不额外冒充定本释义。</p>';
    }

    elements.entryModalBody.innerHTML = `
      <div class="entry-modal-head">
        <p class="panel-kicker">卦辞释义</p>
        <h2>${escapeHtml(entry.from)}之${escapeHtml(entry.to)}</h2>
      </div>
      <section class="entry-modal-section">
        <h3>卦辞</h3>
        ${renderParagraphs(entry.text, "entry-modal-text")}
      </section>
      <section class="entry-modal-section">
        <div class="entry-modal-section-head">
          <h3>释义</h3>
          ${sourceLink}
        </div>
        ${noteHtml}
      </section>
    `;

    if (!elements.entryModal.open) {
      elements.entryModal.showModal();
    }
  }

  function bindResultCards() {
    elements.results.querySelectorAll(".entry-card").forEach((card) => {
      const open = () => openEntryModal(card.dataset.entryKey || "");
      card.addEventListener("click", open);
      card.addEventListener("keydown", (event) => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          open();
        }
      });
    });
  }

  function syncUrl() {
    const params = new URLSearchParams();
    if (state.frontUpper) params.set("fu", state.frontUpper);
    if (state.frontLower) params.set("fd", state.frontLower);
    if (state.backUpper) params.set("bu", state.backUpper);
    if (state.backLower) params.set("bd", state.backLower);

    const next = params.toString() ? `?${params.toString()}` : window.location.pathname;
    window.history.replaceState({}, "", next);
  }

  function hydrateFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const nextState = {
      frontUpper: params.get("fu") || "",
      frontLower: params.get("fd") || "",
      backUpper: params.get("bu") || "",
      backLower: params.get("bd") || "",
    };

    for (const key of Object.keys(nextState)) {
      if (nextState[key] && !trigramMap.has(nextState[key])) {
        nextState[key] = "";
      }
      state[key] = nextState[key];
    }
  }

  function renderMetaPanel() {
    const sourceItems = data.meta.sources
      .map((item) => `<li><a href="${item.url}" target="_blank" rel="noreferrer">${escapeHtml(item.label)}</a></li>`)
      .join("");

    elements.metaPanel.innerHTML = `
      <p>数据来源</p>
      <ul>${sourceItems}</ul>
    `;
  }

  function update() {
    renderBuilder("front");
    renderBuilder("back");
    renderResults();
    syncUrl();
  }

  function clearSide(side) {
    state[`${side}Upper`] = "";
    state[`${side}Lower`] = "";
    update();
  }

  function bindToolbar() {
    elements.clearFront.addEventListener("click", () => clearSide("front"));
    elements.clearBack.addEventListener("click", () => clearSide("back"));
    elements.swap.addEventListener("click", () => {
      const next = {
        frontUpper: state.backUpper,
        frontLower: state.backLower,
        backUpper: state.frontUpper,
        backLower: state.frontLower,
      };
      Object.assign(state, next);
      update();
    });

    elements.copyResults.addEventListener("click", async () => {
      if (!currentResultModel || currentResultModel.mode === "atlas") {
        return;
      }
      const text = buildCopyText(currentResultModel);
      if (!text) {
        return;
      }
      try {
        await copyText(text);
        setCopyButtonState("已复制", true);
      } catch (error) {
        setCopyButtonState("复制失败", false);
      }
    });
  }

  function bindInfoModal() {
    elements.openInfoModal.addEventListener("click", () => {
      elements.infoModal.showModal();
    });

    elements.closeInfoModal.addEventListener("click", () => {
      elements.infoModal.close();
    });

    elements.infoModal.addEventListener("click", (event) => {
      if (event.target === elements.infoModal) {
        elements.infoModal.close();
      }
    });
  }

  function bindEntryModal() {
    elements.closeEntryModal.addEventListener("click", () => {
      elements.entryModal.close();
    });

    elements.entryModal.addEventListener("click", (event) => {
      if (event.target === elements.entryModal) {
        elements.entryModal.close();
      }
    });
  }

  function init() {
    hydrateFromUrl();
    renderMetaPanel();
    bindToolbar();
    bindInfoModal();
    bindEntryModal();
    update();
  }

  init();
})();
