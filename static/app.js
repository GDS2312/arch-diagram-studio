(() => {
  "use strict";

  const Core = window.ArchStudioCore;
  const STORAGE_KEY = "arch-diagram-studio-v1-state";
  const UI_THEME_KEY = "arch-diagram-studio-ui-theme";
  const IS_STATIC_MODE = Boolean(window.__ARCH_STATIC_MODE__);

  const LAYOUT_LABELS = {
    layered: "分层架构",
    dual_column: "左右双栏",
    swimlane: "阶段泳道",
    matrix: "对比矩阵",
  };

  const state = {
    diagram: null,
    activeTab: "basic",
    expandedLayerId: null,
    history: [],
    historyIndex: -1,
    pptxAvailable: !IS_STATIC_MODE,
  };

  const $ = (id) => document.getElementById(id);

  function clone(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function showToast(msg, type = "info", duration = 3400) {
    const box = $("toast-container");
    while (box.children.length >= 2) {
      box.firstElementChild.remove();
    }
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = msg;
    box.appendChild(el);
    setTimeout(() => el.remove(), duration);
  }

  function safeFilename(title, ext) {
    const clean = String(title || "政企架构图")
      .replace(/[\\/:*?"<>|\r\n]+/g, "")
      .trim()
      .slice(0, 40) || "政企架构图";
    const now = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    const stamp = `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}`;
    return `${clean}-${stamp}.${ext}`;
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1200);
  }

  // ---------------------------------------------------------------------------
  // History (Undo / Redo) & Persistence
  // ---------------------------------------------------------------------------

  function pushHistory(snap) {
    const serialized = JSON.stringify(snap);
    if (state.historyIndex >= 0 && state.history[state.historyIndex] === serialized) {
      return;
    }
    state.history = state.history.slice(0, state.historyIndex + 1);
    state.history.push(serialized);
    if (state.history.length > 40) {
      state.history.shift();
    }
    state.historyIndex = state.history.length - 1;
    updateHistoryButtons();
  }

  function updateHistoryButtons() {
    $("btn-undo").disabled = state.historyIndex <= 0;
    $("btn-redo").disabled = state.historyIndex >= state.history.length - 1;
  }

  function undo() {
    if (state.historyIndex <= 0) return;
    state.historyIndex -= 1;
    state.diagram = JSON.parse(state.history[state.historyIndex]);
    saveToLocalStorage();
    syncAllUI();
    updateHistoryButtons();
  }

  function redo() {
    if (state.historyIndex >= state.history.length - 1) return;
    state.historyIndex += 1;
    state.diagram = JSON.parse(state.history[state.historyIndex]);
    saveToLocalStorage();
    syncAllUI();
    updateHistoryButtons();
  }

  function saveToLocalStorage() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.diagram));
      const now = new Date();
      const pad = (n) => String(n).padStart(2, "0");
      $("autosave-status").textContent = `已自动保存 (${pad(now.getHours())}:${pad(now.getMinutes())}:${pad(now.getSeconds())})`;
    } catch (_) {
      // Ignore storage quota errors
    }
  }

  function commitChange(rebuildForm = false) {
    pushHistory(state.diagram);
    saveToLocalStorage();
    renderCanvas();
    renderPills();
    if (rebuildForm) {
      syncBasicAndGuardsForm();
      renderLayersEditor();
    }
  }

  // ---------------------------------------------------------------------------
  // UI Theme & Static/Local Mode Detection
  // ---------------------------------------------------------------------------

  function applyUiTheme(mode) {
    document.documentElement.setAttribute("data-ui-theme", mode);
    $("ui-theme-icon").textContent = mode === "dark" ? "☀️" : "🌙";
    try {
      localStorage.setItem(UI_THEME_KEY, mode);
    } catch (_) {}
  }

  function configureRuntimeMode() {
    const pptxBtn = $("btn-export-pptx");
    const hint = $("pptx-mode-hint");
    if (IS_STATIC_MODE) {
      state.pptxAvailable = false;
      pptxBtn.textContent = "PPTX (本机版可用)";
      pptxBtn.title = "在线纯静态版支持 SVG / 2× PNG / JSON 导出；运行本机 start.sh 可导出原生可编辑 .pptx";
      hint.textContent = "在线静态版：已完整支持纯矢量 SVG / 2× PNG / JSON 导出（原生 .pptx 请用本机 8800 版）";
      $("mode-subtitle").textContent = "零代码自动对齐 · 纯系统字体 · 纯静态在线版（SVG / 2× PNG / JSON）";
      return;
    }

    // Local server mode: verify health silently
    fetch("/api/health")
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data && data.pptx_export) {
          state.pptxAvailable = true;
          pptxBtn.textContent = "导出可编辑 PPTX";
          hint.textContent = "本机服务模式 (127.0.0.1:8800)：支持 100% 原生无阴影可编辑 .pptx 导出";
        } else {
          state.pptxAvailable = false;
          pptxBtn.textContent = "PPTX (本机版可用)";
        }
      })
      .catch(() => {
        state.pptxAvailable = false;
        pptxBtn.textContent = "PPTX (本机版可用)";
      });
  }

  // ---------------------------------------------------------------------------
  // Rendering: Template & Theme Pills, Canvas, Forms
  // ---------------------------------------------------------------------------

  function renderPills() {
    const tmplWrap = $("template-pills");
    tmplWrap.innerHTML = "";
    Core.TEMPLATES.forEach((t) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `choice-pill${state.diagram.id === t.id ? " active" : ""}`;
      btn.dataset.templateId = t.id;
      btn.textContent = t.shortName || t.name;
      btn.title = t.name;
      btn.addEventListener("click", () => loadTemplate(t.id));
      tmplWrap.appendChild(btn);
    });

    const themeWrap = $("theme-pills");
    themeWrap.innerHTML = "";
    Object.values(Core.THEMES).forEach((th) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `choice-pill${state.diagram.theme === th.id ? " active" : ""}`;
      btn.dataset.themeId = th.id;
      const dot = document.createElement("span");
      dot.className = "swatch-dot";
      dot.style.background = th.header_bg;
      btn.append(dot, document.createTextNode(th.name));
      btn.addEventListener("click", () => {
        state.diagram.theme = th.id;
        commitChange(false);
        showToast(`已切换画布主题：${th.name}`, "info", 2000);
      });
      themeWrap.appendChild(btn);
    });
  }

  function renderCanvas() {
    const svgMarkup = Core.renderDiagramSvg(state.diagram, { standalone: false });
    const container = $("svg-preview-container");
    container.innerHTML = svgMarkup;

    const layoutName = LAYOUT_LABELS[state.diagram.layout] || "分层架构";
    const themeName = (Core.THEMES[state.diagram.theme] || Core.THEMES.enterprise_blue).name;
    $("canvas-layout-badge").textContent = `${layoutName} · ${themeName} · 1600×900`;

    const layerCount = (state.diagram.layers || []).length;
    const cardCount = (state.diagram.layers || []).reduce((acc, l) => acc + (l.cards || []).length, 0);
    $("canvas-stats").textContent = `${layerCount} 栏/层 · ${cardCount} 张模块卡片`;

    // Bind click-to-edit shortcuts on SVG sections
    const svg = container.querySelector("svg");
    if (!svg) return;
    svg.querySelectorAll("[data-section]").forEach((node) => {
      node.addEventListener("click", () => {
        const sec = node.getAttribute("data-section");
        if (sec === "header") {
          switchTab("basic");
          $("inp-title").focus();
        } else {
          switchTab("guards");
        }
      });
    });
    svg.querySelectorAll("[data-layer-id]").forEach((node) => {
      node.addEventListener("click", () => {
        const lid = node.getAttribute("data-layer-id");
        state.expandedLayerId = lid;
        switchTab("layers");
        renderLayersEditor();
      });
    });
  }

  function populateColorSelect(sel, selectedKey) {
    sel.innerHTML = "";
    Object.entries(Core.ACCENT_PALETTE).forEach(([key, val]) => {
      const opt = document.createElement("option");
      opt.value = key;
      opt.textContent = val.label;
      if (key === selectedKey) opt.selected = true;
      sel.appendChild(opt);
    });
  }

  function syncBasicAndGuardsForm() {
    const d = state.diagram;
    $("inp-title").value = d.title || "";
    $("inp-subtitle").value = d.subtitle || "";
    $("inp-badge").value = d.badge || "";
    $("sel-layout").value = d.layout || "layered";
    $("chk-connectors").checked = Boolean(d.showConnectors);

    const lsb = d.leftSidebar || { enabled: false, title: "", color: "crimson", items: [] };
    $("chk-left-sb").checked = Boolean(lsb.enabled);
    populateColorSelect($("sel-left-sb-color"), lsb.color || "crimson");
    $("inp-left-sb-title").value = lsb.title || "";
    $("txt-left-sb-items").value = (lsb.items || []).join("\n");

    const rsb = d.rightSidebar || { enabled: false, title: "", color: "teal", items: [] };
    $("chk-right-sb").checked = Boolean(rsb.enabled);
    populateColorSelect($("sel-right-sb-color"), rsb.color || "teal");
    $("inp-right-sb-title").value = rsb.title || "";
    $("txt-right-sb-items").value = (rsb.items || []).join("\n");

    const f = d.footer || { enabled: true, badge: "核心结论", text: "" };
    $("chk-footer").checked = Boolean(f.enabled);
    $("inp-footer-badge").value = f.badge || "";
    $("txt-footer-text").value = f.text || "";
  }

  function renderLayersEditor() {
    const list = $("layers-editor-list");
    const layers = state.diagram.layers || [];
    $("layers-count-label").textContent = `共 ${layers.length} 个层级 / 栏位`;
    list.innerHTML = "";

    if (!state.expandedLayerId && layers.length) {
      state.expandedLayerId = layers[0].id;
    }

    layers.forEach((lyr, lIdx) => {
      const box = document.createElement("div");
      box.className = "layer-box";
      const isExpanded = state.expandedLayerId === lyr.id;
      const pal = Core.ACCENT_PALETTE[lyr.color] || Core.ACCENT_PALETTE.blue;

      const head = document.createElement("div");
      head.className = "layer-box-head";

      const left = document.createElement("div");
      left.className = "layer-head-left";
      const dot = document.createElement("span");
      dot.className = "swatch-dot";
      dot.style.background = pal.main;
      const titleSpan = document.createElement("span");
      titleSpan.className = "layer-title-text";
      titleSpan.textContent = `${lIdx + 1}. ${lyr.title || "未命名层级"} (${(lyr.cards || []).length}卡)`;
      left.append(dot, titleSpan);

      const actions = document.createElement("div");
      actions.className = "layer-head-actions";
      const mkBtn = (txt, title, disabled, cls, fn) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = `btn btn-xs ${cls}`;
        b.textContent = txt;
        b.title = title;
        b.disabled = disabled;
        b.addEventListener("click", (e) => {
          e.stopPropagation();
          fn();
        });
        return b;
      };

      actions.append(
        mkBtn("↑", "上移", lIdx === 0, "btn-subtle", () => moveLayer(lIdx, -1)),
        mkBtn("↓", "下移", lIdx === layers.length - 1, "btn-subtle", () => moveLayer(lIdx, 1)),
        mkBtn("删", "删除本层", layers.length <= 1, "btn-danger-ghost", () => deleteLayer(lIdx))
      );

      head.append(left, actions);
      head.addEventListener("click", () => {
        state.expandedLayerId = isExpanded ? null : lyr.id;
        renderLayersEditor();
      });
      box.appendChild(head);

      if (isExpanded) {
        const body = document.createElement("div");
        body.className = "layer-box-body";

        // Layer title & subtitle
        const row1 = document.createElement("div");
        row1.className = "field-row-2";

        const gTitle = document.createElement("div");
        gTitle.className = "field-group";
        gTitle.innerHTML = "<label>层级 / 栏位名称</label>";
        const inpT = document.createElement("input");
        inpT.type = "text";
        inpT.value = lyr.title || "";
        inpT.addEventListener("input", () => {
          lyr.title = inpT.value;
          titleSpan.textContent = `${lIdx + 1}. ${lyr.title || "未命名层级"} (${(lyr.cards || []).length}卡)`;
          commitChange(false);
        });
        gTitle.appendChild(inpT);

        const gSub = document.createElement("div");
        gSub.className = "field-group";
        gSub.innerHTML = "<label>副说明（选填）</label>";
        const inpS = document.createElement("input");
        inpS.type = "text";
        inpS.value = lyr.subtitle || "";
        inpS.addEventListener("input", () => {
          lyr.subtitle = inpS.value;
          commitChange(false);
        });
        gSub.appendChild(inpS);
        row1.append(gTitle, gSub);
        body.appendChild(row1);

        // Layer color + optional column / recommended switch
        const row2 = document.createElement("div");
        row2.className = "field-row-2";

        const gCol = document.createElement("div");
        gCol.className = "field-group";
        gCol.innerHTML = "<label>层级主题色</label>";
        const selColor = document.createElement("select");
        populateColorSelect(selColor, lyr.color || "blue");
        selColor.addEventListener("change", () => {
          lyr.color = selColor.value;
          dot.style.background = (Core.ACCENT_PALETTE[lyr.color] || Core.ACCENT_PALETTE.blue).main;
          commitChange(false);
        });
        gCol.appendChild(selColor);
        row2.appendChild(gCol);

        if (state.diagram.layout === "dual_column") {
          const gSide = document.createElement("div");
          gSide.className = "field-group";
          gSide.innerHTML = "<label>所在栏位</label>";
          const selSide = document.createElement("select");
          selSide.innerHTML = '<option value="left">左栏</option><option value="right">右栏</option>';
          selSide.value = lyr.column === "right" ? "right" : "left";
          selSide.addEventListener("change", () => {
            lyr.column = selSide.value;
            commitChange(false);
          });
          gSide.appendChild(selSide);
          row2.appendChild(gSide);
        } else if (state.diagram.layout === "matrix") {
          const gRec = document.createElement("div");
          gRec.className = "field-group";
          gRec.innerHTML = "<label>推荐标记</label>";
          const lblRec = document.createElement("label");
          lblRec.className = "check-label";
          const chkRec = document.createElement("input");
          chkRec.type = "checkbox";
          chkRec.checked = Boolean(lyr.recommended);
          chkRec.addEventListener("change", () => {
            lyr.recommended = chkRec.checked;
            commitChange(false);
          });
          lblRec.append(chkRec, document.createTextNode("高亮为「推荐方案」"));
          gRec.appendChild(lblRec);
          row2.appendChild(gRec);
        }
        body.appendChild(row2);

        // Cards section
        const cardBar = document.createElement("div");
        cardBar.className = "section-bar";
        cardBar.innerHTML = `<span class="section-count">模块卡片 (${(lyr.cards || []).length})</span>`;
        const addCardBtn = document.createElement("button");
        addCardBtn.type = "button";
        addCardBtn.className = "btn btn-xs btn-secondary";
        addCardBtn.textContent = "+ 添加卡片";
        addCardBtn.addEventListener("click", () => {
          lyr.cards = lyr.cards || [];
          lyr.cards.push({
            id: `c-${Date.now().toString(36)}`,
            title: "新模块卡片",
            color: lyr.color || "blue",
            tags: ["核心能力一", "核心能力二"],
          });
          commitChange(true);
        });
        cardBar.appendChild(addCardBtn);
        body.appendChild(cardBar);

        const cardsWrap = document.createElement("div");
        cardsWrap.className = "cards-sublist";

        (lyr.cards || []).forEach((card, cIdx) => {
          const crow = document.createElement("div");
          crow.className = "card-edit-row";

          const ctop = document.createElement("div");
          ctop.className = "card-edit-top";

          const cTitle = document.createElement("input");
          cTitle.type = "text";
          cTitle.value = card.title || "";
          cTitle.placeholder = "模块标题...";
          cTitle.addEventListener("input", () => {
            card.title = cTitle.value;
            commitChange(false);
          });

          const cColor = document.createElement("select");
          cColor.className = "mini-select";
          populateColorSelect(cColor, card.color || lyr.color || "blue");
          cColor.addEventListener("change", () => {
            card.color = cColor.value;
            commitChange(false);
          });

          const cDel = document.createElement("button");
          cDel.type = "button";
          cDel.className = "btn btn-xs btn-danger-ghost";
          cDel.textContent = "✕";
          cDel.title = "删除卡片";
          cDel.addEventListener("click", () => {
            lyr.cards.splice(cIdx, 1);
            commitChange(true);
          });

          ctop.append(cTitle, cColor, cDel);

          const cTags = document.createElement("input");
          cTags.type = "text";
          cTags.className = "card-tags-input";
          cTags.value = (card.tags || []).join("、");
          cTags.placeholder = "要点标签，用顿号或逗号分隔...";
          cTags.addEventListener("input", () => {
            card.tags = cTags.value
              .split(/[、,，;；]+/)
              .map((s) => s.trim())
              .filter(Boolean);
            commitChange(false);
          });

          crow.append(ctop, cTags);
          cardsWrap.appendChild(crow);
        });

        body.appendChild(cardsWrap);
        box.appendChild(body);
      }

      list.appendChild(box);
    });
  }

  function moveLayer(idx, delta) {
    const layers = state.diagram.layers;
    const target = idx + delta;
    if (target < 0 || target >= layers.length) return;
    const [moved] = layers.splice(idx, 1);
    layers.splice(target, 0, moved);
    state.expandedLayerId = moved.id;
    commitChange(true);
  }

  function deleteLayer(idx) {
    if (state.diagram.layers.length <= 1) {
      showToast("至少需要保留 1 个层级。", "error");
      return;
    }
    state.diagram.layers.splice(idx, 1);
    state.expandedLayerId = state.diagram.layers[0]?.id || null;
    commitChange(true);
  }

  function addLayer() {
    if (state.diagram.layers.length >= 6) {
      showToast("为保持 16:9 画面清晰，建议最多保留 6 个层级/栏位。", "error");
      return;
    }
    const newId = `layer-${Date.now().toString(36)}`;
    state.diagram.layers.push({
      id: newId,
      title: `新增层级 ${state.diagram.layers.length + 1}`,
      subtitle: "补充能力说明",
      color: "blue",
      column: state.diagram.layers.length % 2 === 0 ? "left" : "right",
      recommended: false,
      cards: [
        { id: `c-${Date.now().toString(36)}-1`, title: "核心模块 A", color: "blue", tags: ["关键能力一", "关键能力二"] },
        { id: `c-${Date.now().toString(36)}-2`, title: "核心模块 B", color: "teal", tags: ["关键能力三", "关键能力四"] },
      ],
    });
    state.expandedLayerId = newId;
    commitChange(true);
    showToast("已新增层级并自动对齐画布。", "success", 2200);
  }

  function switchTab(tabName) {
    state.activeTab = tabName;
    document.querySelectorAll(".etab").forEach((b) => {
      b.classList.toggle("active", b.dataset.tab === tabName);
    });
    ["basic", "layers", "guards"].forEach((t) => {
      $(`tab-${t}`).classList.toggle("hidden", t !== tabName);
    });
  }

  function syncAllUI() {
    renderPills();
    syncBasicAndGuardsForm();
    renderLayersEditor();
    renderCanvas();
  }

  function loadTemplate(templateId, silent = false) {
    const found = Core.TEMPLATES.find((t) => t.id === templateId) || Core.TEMPLATES[0];
    state.diagram = clone(found);
    state.expandedLayerId = state.diagram.layers[0]?.id || null;
    pushHistory(state.diagram);
    saveToLocalStorage();
    syncAllUI();
    if (!silent) {
      showToast(`已载入模板：${found.name}`, "success", 2400);
    }
  }

  // ---------------------------------------------------------------------------
  // Exports: SVG, 2x PNG (3200x1800), Native PPTX, JSON
  // ---------------------------------------------------------------------------

  function exportSvg() {
    const svgStr = Core.renderDiagramSvg(state.diagram, { standalone: true });
    const blob = new Blob([svgStr], { type: "image/svg+xml;charset=utf-8" });
    const fname = safeFilename(state.diagram.title, "svg");
    triggerDownload(blob, fname);
    showToast(`已导出纯矢量 SVG：${fname}`, "success");
  }

  function exportPng2x() {
    const svgStr = Core.renderDiagramSvg(state.diagram, { standalone: true });
    const svgBlob = new Blob([svgStr], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(svgBlob);
    const img = new Image();
    img.onload = () => {
      try {
        const canvas = document.createElement("canvas");
        canvas.width = Core.CANVAS_W * 2; // 3200
        canvas.height = Core.CANVAS_H * 2; // 1800
        const ctx = canvas.getContext("2d");
        ctx.scale(2, 2);
        ctx.drawImage(img, 0, 0, Core.CANVAS_W, Core.CANVAS_H);
        canvas.toBlob((pngBlob) => {
          URL.revokeObjectURL(url);
          if (!pngBlob) {
            showToast("PNG 渲染失败，请重试。", "error");
            return;
          }
          const fname = safeFilename(state.diagram.title, "png");
          triggerDownload(pngBlob, fname);
          showToast(`已导出超清 2× PNG (3200×1800)：${fname}`, "success");
        }, "image/png");
      } catch (err) {
        URL.revokeObjectURL(url);
        showToast(`PNG 导出异常：${err.message}`, "error");
      }
    };
    img.onerror = () => {
      URL.revokeObjectURL(url);
      showToast("SVG 转 PNG 失败，请重试。", "error");
    };
    img.src = url;
  }

  async function exportPptx() {
    if (!state.pptxAvailable) {
      showToast("当前为纯静态在线版，已完整支持 SVG / 2× PNG / JSON 导出；运行本机 start.sh (8800) 可一键导出 100% 原生可编辑 .pptx！", "info", 5200);
      return;
    }
    const btn = $("btn-export-pptx");
    btn.disabled = true;
    try {
      const res = await fetch("/api/export/pptx", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ diagram: state.diagram, save_local_copy: true }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.error || `HTTP ${res.status}`);
      }
      const blob = await res.blob();
      const rawName = res.headers.get("X-Export-Filename") || safeFilename(state.diagram.title, "pptx");
      const fname = decodeURIComponent(rawName);
      triggerDownload(blob, fname);
      showToast(`已导出 100% 原生无阴影可编辑 PPTX：${fname}`, "success", 4200);
    } catch (err) {
      showToast(`PPTX 导出失败：${err.message}`, "error");
    } finally {
      btn.disabled = false;
    }
  }

  function exportJson() {
    const blob = new Blob([JSON.stringify(state.diagram, null, 2)], { type: "application/json;charset=utf-8" });
    const fname = safeFilename(state.diagram.title, "json");
    triggerDownload(blob, fname);
    showToast(`已保存配置文件：${fname}`, "success");
  }

  function importJsonFile(file) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || "{}"));
        if (!parsed || !Array.isArray(parsed.layers) || !parsed.layers.length) {
          throw new Error("缺少有效的 layers 层级配置");
        }
        state.diagram = parsed;
        state.expandedLayerId = parsed.layers[0]?.id || null;
        commitChange(true);
        showToast(`已导入配置：${parsed.title || file.name}`, "success");
      } catch (err) {
        showToast(`导入 JSON 失败：${err.message}`, "error");
      }
    };
    reader.readAsText(file, "utf-8");
  }

  // ---------------------------------------------------------------------------
  // Event Binding & Boot
  // ---------------------------------------------------------------------------

  function bindEvents() {
    // Tabs
    document.querySelectorAll(".etab").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    // Basic inputs
    $("inp-title").addEventListener("input", (e) => {
      state.diagram.title = e.target.value;
      commitChange(false);
    });
    $("inp-subtitle").addEventListener("input", (e) => {
      state.diagram.subtitle = e.target.value;
      commitChange(false);
    });
    $("inp-badge").addEventListener("input", (e) => {
      state.diagram.badge = e.target.value;
      commitChange(false);
    });
    $("sel-layout").addEventListener("change", (e) => {
      state.diagram.layout = e.target.value;
      commitChange(true);
    });
    $("chk-connectors").addEventListener("change", (e) => {
      state.diagram.showConnectors = e.target.checked;
      commitChange(false);
    });

    // Sidebars & Footer
    const bindSidebar = (key, chkId, colorId, titleId, itemsId) => {
      const ensure = () => {
        state.diagram[key] = state.diagram[key] || { enabled: false, title: "", color: "blue", items: [] };
        return state.diagram[key];
      };
      $(chkId).addEventListener("change", (e) => {
        ensure().enabled = e.target.checked;
        commitChange(false);
      });
      $(colorId).addEventListener("change", (e) => {
        ensure().color = e.target.value;
        commitChange(false);
      });
      $(titleId).addEventListener("input", (e) => {
        ensure().title = e.target.value;
        commitChange(false);
      });
      $(itemsId).addEventListener("input", (e) => {
        ensure().items = e.target.value
          .split(/\r?\n/)
          .map((s) => s.trim())
          .filter(Boolean);
        commitChange(false);
      });
    };

    bindSidebar("leftSidebar", "chk-left-sb", "sel-left-sb-color", "inp-left-sb-title", "txt-left-sb-items");
    bindSidebar("rightSidebar", "chk-right-sb", "sel-right-sb-color", "inp-right-sb-title", "txt-right-sb-items");

    const ensureFooter = () => {
      state.diagram.footer = state.diagram.footer || { enabled: true, badge: "核心结论", text: "" };
      return state.diagram.footer;
    };
    $("chk-footer").addEventListener("change", (e) => {
      ensureFooter().enabled = e.target.checked;
      commitChange(false);
    });
    $("inp-footer-badge").addEventListener("input", (e) => {
      ensureFooter().badge = e.target.value;
      commitChange(false);
    });
    $("txt-footer-text").addEventListener("input", (e) => {
      ensureFooter().text = e.target.value;
      commitChange(false);
    });

    // Layer add & reset
    $("btn-add-layer").addEventListener("click", addLayer);
    $("btn-reset-template").addEventListener("click", () => loadTemplate(state.diagram.id || "ai_gateway_layered"));

    // Topbar actions
    $("btn-undo").addEventListener("click", undo);
    $("btn-redo").addEventListener("click", redo);
    $("btn-export-svg").addEventListener("click", exportSvg);
    $("btn-export-png").addEventListener("click", exportPng2x);
    $("btn-export-pptx").addEventListener("click", exportPptx);
    $("btn-export-json").addEventListener("click", exportJson);
    $("btn-import-json").addEventListener("click", () => $("hidden-json-input").click());
    $("hidden-json-input").addEventListener("change", (e) => {
      const f = e.target.files?.[0];
      if (f) importJsonFile(f);
      e.target.value = "";
    });

    $("btn-ui-theme").addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-ui-theme") || "light";
      applyUiTheme(cur === "dark" ? "light" : "dark");
    });

    // Keyboard shortcuts for Undo/Redo
    document.addEventListener("keydown", (e) => {
      const meta = e.metaKey || e.ctrlKey;
      if (!meta || e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
      if (e.key.toLowerCase() === "z" && !e.shiftKey) {
        e.preventDefault();
        undo();
      } else if ((e.key.toLowerCase() === "z" && e.shiftKey) || e.key.toLowerCase() === "y") {
        e.preventDefault();
        redo();
      }
    });
  }

  function boot() {
    applyUiTheme(localStorage.getItem(UI_THEME_KEY) || "light");
    configureRuntimeMode();
    bindEvents();

    // Restore saved diagram or load default template
    let restored = null;
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.layers) && parsed.layers.length) {
          restored = parsed;
        }
      }
    } catch (_) {}

    if (restored) {
      state.diagram = restored;
      state.expandedLayerId = restored.layers[0]?.id || null;
      pushHistory(state.diagram);
      syncAllUI();
    } else {
      loadTemplate("ai_gateway_layered", true);
    }
  }

  boot();
})();
