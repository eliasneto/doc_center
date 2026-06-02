(function () {
  var form = document.querySelector("[data-sm-document-form]");

  if (!form) {
    return;
  }

  var subcategoryOptionsUrl = form.getAttribute("data-subcategory-options-url") || "";
  var attachmentUploadUrl = form.getAttribute("data-attachment-upload-url") || "";
  var linkOptionsUrl = form.getAttribute("data-link-options-url") || "";
  var typeSelect = form.querySelector('select[name="document_type"]');
  var subcategorySelect = form.querySelector('select[name="subcategory"]');
  var refreshButton = form.querySelector("[data-sm-refresh-subcategories]");
  var contentField = form.querySelector("[data-sm-editor-input]");
  var editorModeInput = form.querySelector("[data-sm-editor-mode-input]");
  var editor = form.querySelector("[data-sm-editor]");
  var visualPanel = form.querySelector("[data-sm-editor-visual-panel]");
  var htmlPanel = form.querySelector("[data-sm-editor-html-panel]");
  var visualEditor = form.querySelector("[data-sm-visual-editor]");
  var htmlEditor = form.querySelector("[data-sm-html-editor]");
  var modeButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-mode]"));
  var commandButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-command]"));
  var blockButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-block]"));
  var calloutButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-callout]"));
  var insertButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-insert]"));
  var tableButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-editor-table-action]"));
  var statusPill = form.querySelector("[data-sm-editor-status]");
  var csrfInput = form.querySelector('input[name="csrfmiddlewaretoken"]');
  var attachmentModal = form.querySelector("[data-sm-attachment-modal]");
  var attachmentLabelInput = form.querySelector("[data-sm-attachment-label]");
  var attachmentFileInput = form.querySelector("[data-sm-attachment-file]");
  var attachmentSubmitButton = form.querySelector("[data-sm-attachment-submit]");
  var attachmentCloseButtons = Array.prototype.slice.call(
    form.querySelectorAll("[data-sm-attachment-close]")
  );
  var attachmentError = form.querySelector("[data-sm-attachment-error]");
  var linkModal = form.querySelector("[data-sm-link-modal]");
  var linkModeButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-link-mode]"));
  var linkPanels = Array.prototype.slice.call(form.querySelectorAll("[data-sm-link-panel]"));
  var linkLabelInput = form.querySelector("[data-sm-link-label]");
  var linkExternalUrlInput = form.querySelector("[data-sm-link-external-url]");
  var linkInternalSelect = form.querySelector("[data-sm-link-internal-select]");
  var linkSubmitButton = form.querySelector("[data-sm-link-submit]");
  var linkCloseButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-link-close]"));
  var linkError = form.querySelector("[data-sm-link-error]");
  var focusToggleButtons = Array.prototype.slice.call(form.querySelectorAll("[data-sm-focus-toggle]"));
  var createScreen = form.closest(".dc-sm-documents--create");
  var currentMode = editorModeInput && editorModeInput.value === "html" ? "html" : "visual";
  var currentLinkMode = "external";
  var isFocusMode = false;
  var savedLinkRange = null;
  var cachedLinkOptions = null;
  if (!editor || !contentField || !visualEditor || !htmlEditor || !visualPanel || !htmlPanel) {
    return;
  }

  visualEditor.setAttribute("data-placeholder", editor.getAttribute("data-placeholder") || "");
  visualEditor.innerHTML = contentField.value || "";
  htmlEditor.value = contentField.value || "";

  function focusVisualEditor() {
    if (currentMode === "visual") {
      visualEditor.focus();
    }
  }

  function renderFocusToggleState() {
    focusToggleButtons.forEach(function (button) {
      button.classList.toggle("is-active", isFocusMode);
      button.setAttribute("aria-pressed", isFocusMode ? "true" : "false");
      button.textContent = isFocusMode ? "Fechar foco" : "Expandir editor";
    });
  }

  function setFocusMode(nextState) {
    isFocusMode = !!nextState;
    form.classList.toggle("is-focus-mode", isFocusMode);
    if (createScreen) {
      createScreen.classList.toggle("is-focus-mode", isFocusMode);
    }
    if (document.body) {
      document.body.classList.toggle("is-editor-focus-mode", isFocusMode);
    }
    renderFocusToggleState();
    if (isFocusMode) {
      focusVisualEditor();
    }
  }

  function toggleFocusMode() {
    setFocusMode(!isFocusMode);
  }

  function prepareVisualSelection() {
    if (currentMode !== "visual") {
      setEditorMode("visual");
    }
    focusVisualEditor();
    restoreSelectionRange();
  }

  function getCurrentEditorRange() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0) {
      return null;
    }

    var range = selection.getRangeAt(0);
    if (!visualEditor.contains(range.commonAncestorContainer)) {
      return null;
    }

    return range;
  }

  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function escapeAttribute(value) {
    return escapeHtml(value);
  }

  function sanitizeEditorUrl(rawValue, options) {
    var value = String(rawValue || "").trim();
    var allowMailto = !!(options && options.allowMailto);
    var allowRelative = !!(options && options.allowRelative);

    if (!value) {
      return "";
    }

    if (allowRelative && value.charAt(0) === "/") {
      return value;
    }

    try {
      var parsedUrl = new URL(value, window.location.origin);
      var protocol = (parsedUrl.protocol || "").toLowerCase();
      if (protocol === "http:" || protocol === "https:") {
        return value.charAt(0) === "/" ? parsedUrl.pathname + parsedUrl.search + parsedUrl.hash : parsedUrl.toString();
      }
      if (allowMailto && protocol === "mailto:") {
        return value;
      }
    } catch (error) {
      return "";
    }

    return "";
  }

  function syncRefreshButton() {
    if (!refreshButton || !typeSelect) {
      return;
    }

    refreshButton.disabled = !typeSelect.value;
  }

  function setSubcategoryLoadingState(isLoading) {
    if (!refreshButton) {
      return;
    }

    refreshButton.disabled = isLoading || !typeSelect || !typeSelect.value;
    refreshButton.textContent = isLoading ? "Atualizando..." : "Atualizar subcategorias";
  }

  function rebuildSubcategoryOptions(options, selectedValue) {
    if (!subcategorySelect) {
      return;
    }

    subcategorySelect.innerHTML = "";

    var emptyOption = document.createElement("option");
    emptyOption.value = "";
    emptyOption.textContent = "Selecione uma subcategoria";
    subcategorySelect.appendChild(emptyOption);

    options.forEach(function (option) {
      var optionNode = document.createElement("option");
      optionNode.value = String(option.id);
      optionNode.textContent = option.label;
      if (selectedValue && String(option.id) === String(selectedValue)) {
        optionNode.selected = true;
      }
      subcategorySelect.appendChild(optionNode);
    });

    if (options.length === 0) {
      subcategorySelect.value = "";
      subcategorySelect.setAttribute("disabled", "disabled");
    } else {
      subcategorySelect.removeAttribute("disabled");
      if (selectedValue) {
        subcategorySelect.value = String(selectedValue);
      }
    }
  }

  function normalizeVisualMarkup(html) {
    return (html || "").trim();
  }

  function syncFromVisualToStorage() {
    var nextHtml = normalizeVisualMarkup(visualEditor.innerHTML);
    htmlEditor.value = nextHtml;
    contentField.value = nextHtml;
  }

  function syncFromHtmlToStorage() {
    var nextHtml = (htmlEditor.value || "").trim();
    contentField.value = nextHtml;
    visualEditor.innerHTML = nextHtml;
  }

  function setEditorMode(mode) {
    var nextMode = mode === "html" ? "html" : "visual";
    var modeChanged = currentMode !== nextMode;
    currentMode = nextMode;
    if (editorModeInput) {
      editorModeInput.value = currentMode;
    }

    if (currentMode === "html") {
      if (modeChanged) {
        syncFromVisualToStorage();
      }
      visualPanel.classList.add("is-hidden");
      htmlPanel.classList.remove("is-hidden");
      if (modeChanged) {
        htmlEditor.value = contentField.value;
      }
      if (statusPill) {
        statusPill.textContent = "HTML avancado ativo";
      }
      htmlEditor.focus();
    } else {
      if (modeChanged) {
        syncFromHtmlToStorage();
      }
      htmlPanel.classList.add("is-hidden");
      visualPanel.classList.remove("is-hidden");
      if (statusPill) {
        statusPill.textContent = "Editor visual ativo";
      }
      focusVisualEditor();
    }

    modeButtons.forEach(function (button) {
      var isActive = button.getAttribute("data-sm-editor-mode") === currentMode;
      button.classList.toggle("is-active", isActive);
      button.setAttribute("aria-selected", isActive ? "true" : "false");
    });
    refreshToolbarState();
  }

  function refreshSubcategories() {
    if (!typeSelect || !typeSelect.value || !subcategorySelect || !subcategoryOptionsUrl) {
      return;
    }

    var previousSubcategory = subcategorySelect.value;
    var requestUrl = new URL(subcategoryOptionsUrl, window.location.origin);
    requestUrl.searchParams.set("document_type_id", typeSelect.value);

    setSubcategoryLoadingState(true);

    window
      .fetch(requestUrl.toString(), {
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("Nao foi possivel carregar as subcategorias.");
        }
        return response.json();
      })
      .then(function (payload) {
        var options = payload && payload.results ? payload.results : [];
        var hasPreviousValue = options.some(function (item) {
          return String(item.id) === String(previousSubcategory);
        });
        rebuildSubcategoryOptions(options, hasPreviousValue ? previousSubcategory : "");
      })
      .catch(function () {
        window.alert("Nao foi possivel atualizar as subcategorias agora. Tente novamente.");
      })
      .finally(function () {
        setSubcategoryLoadingState(false);
      });
  }

  function exec(command, value) {
    prepareVisualSelection();
    if (command === "bold" || command === "italic" || command === "underline") {
      if (applyInlineFormat(command)) {
        saveSelectionRange();
        syncFromVisualToStorage();
        return;
      }
    }
    document.execCommand(command, false, value || null);
    saveSelectionRange();
    syncFromVisualToStorage();
    refreshToolbarState();
  }

  function insertHtmlSnippet(html) {
    prepareVisualSelection();
    document.execCommand("insertHTML", false, html);
    saveSelectionRange();
    syncFromVisualToStorage();
    refreshToolbarState();
  }

  function createCallout(kind) {
    var labelMap = {
      success: "Sucesso",
      warning: "Aviso",
      danger: "Atencao",
    };
    var label = labelMap[kind] || "Destaque";
    insertHtmlSnippet(
      '<div class="dc-doc-callout dc-doc-callout--' +
        kind +
        '"><strong>' +
        label +
        "</strong><p>Descreva aqui a informacao principal do bloco.</p></div><p></p>"
    );
  }

  function insertTable() {
    insertHtmlSnippet(
      '<table class="dc-doc-table"><tbody><tr><th>Coluna 1</th><th>Coluna 2</th></tr><tr><td>Conteudo</td><td>Conteudo</td></tr></tbody></table><p></p>'
    );
  }

  function renderLinkError(message) {
    if (!linkError) {
      return;
    }
    linkError.textContent = message || "";
    linkError.classList.toggle("is-hidden", !message);
  }

  function saveSelectionRange() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0) {
      savedLinkRange = null;
      return;
    }

    var range = selection.getRangeAt(0);
    if (!visualEditor.contains(range.commonAncestorContainer)) {
      savedLinkRange = null;
      return;
    }
    savedLinkRange = range.cloneRange();
  }

  function restoreSelectionRange() {
    if (!savedLinkRange) {
      return false;
    }

    var selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(savedLinkRange);
    return true;
  }

  function getSelectedEditorText() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0) {
      return "";
    }
    return selection.toString().trim();
  }

  function syncSelectionToWrapper(wrapper) {
    var selection = window.getSelection();
    var range = document.createRange();
    range.selectNodeContents(wrapper);
    selection.removeAllRanges();
    selection.addRange(range);
    savedLinkRange = range.cloneRange();
  }

  function resolveNodeElement(node) {
    if (!node) {
      return null;
    }
    return node.nodeType === 1 ? node : node.parentElement;
  }

  function nodeHasAncestorTag(node, tagName) {
    var element = resolveNodeElement(node);
    if (!element || !visualEditor.contains(element)) {
      return false;
    }

    var closestMatch = element.closest(tagName);
    return !!(closestMatch && visualEditor.contains(closestMatch));
  }

  function queryCommandStateSafe(command) {
    try {
      return document.queryCommandState(command);
    } catch (error) {
      return false;
    }
  }

  function getCurrentBlockTagName() {
    var range = getCurrentEditorRange();
    if (!range) {
      return "";
    }

    var element = resolveNodeElement(range.startContainer);
    while (element && element !== visualEditor) {
      var tagName = (element.tagName || "").toLowerCase();
      if (tagName === "p" || tagName === "h2" || tagName === "h3") {
        return tagName.toUpperCase();
      }
      element = element.parentElement;
    }
    return "";
  }

  function setToolbarButtonState(button, isActive) {
    button.classList.toggle("is-active", !!isActive);
    button.setAttribute("aria-pressed", isActive ? "true" : "false");
  }

  function refreshToolbarState() {
    if (currentMode !== "visual") {
      commandButtons.forEach(function (button) {
        setToolbarButtonState(button, false);
      });
      blockButtons.forEach(function (button) {
        setToolbarButtonState(button, false);
      });
      return;
    }

    var range = getCurrentEditorRange();
    var currentBlock = getCurrentBlockTagName();
    var startNode = range ? range.startContainer : null;
    var endNode = range ? range.endContainer : null;
    var isBoldActive = queryCommandStateSafe("bold") ||
      (startNode && endNode && nodeHasAncestorTag(startNode, "strong") && nodeHasAncestorTag(endNode, "strong"));
    var isItalicActive = queryCommandStateSafe("italic") ||
      (startNode && endNode && nodeHasAncestorTag(startNode, "em") && nodeHasAncestorTag(endNode, "em"));
    var isUnderlineActive = queryCommandStateSafe("underline") ||
      (startNode && endNode && nodeHasAncestorTag(startNode, "u") && nodeHasAncestorTag(endNode, "u"));

    commandButtons.forEach(function (button) {
      var command = button.getAttribute("data-sm-editor-command");
      var isActive = false;
      if (command === "bold") {
        isActive = !!isBoldActive;
      } else if (command === "italic") {
        isActive = !!isItalicActive;
      } else if (command === "underline") {
        isActive = !!isUnderlineActive;
      } else if (
        command === "insertUnorderedList" ||
        command === "insertOrderedList" ||
        command === "justifyLeft" ||
        command === "justifyCenter" ||
        command === "justifyRight"
      ) {
        isActive = queryCommandStateSafe(command);
      }
      setToolbarButtonState(button, isActive);
    });

    blockButtons.forEach(function (button) {
      var block = button.getAttribute("data-sm-editor-block") || "";
      setToolbarButtonState(button, !!block && block === currentBlock);
    });
  }

  function applyInlineFormat(command) {
    var tagMap = {
      bold: "strong",
      italic: "em",
      underline: "u",
    };
    var tagName = tagMap[command];
    var range = getCurrentEditorRange();
    if (!tagName || !range || range.collapsed) {
      return false;
    }

    var wrapper = document.createElement(tagName);
    wrapper.appendChild(range.extractContents());
    range.insertNode(wrapper);
    syncSelectionToWrapper(wrapper);
    refreshToolbarState();
    return true;
  }

  function setLinkMode(mode) {
    currentLinkMode = mode === "internal" ? "internal" : "external";
    linkModeButtons.forEach(function (button) {
      var isActive = button.getAttribute("data-sm-link-mode") === currentLinkMode;
      button.classList.toggle("is-active", isActive);
      button.setAttribute("aria-selected", isActive ? "true" : "false");
    });
    linkPanels.forEach(function (panel) {
      panel.classList.toggle("is-hidden", panel.getAttribute("data-sm-link-panel") !== currentLinkMode);
    });
  }

  function loadInternalLinkOptions() {
    if (!linkInternalSelect || cachedLinkOptions || !linkOptionsUrl) {
      return Promise.resolve();
    }

    linkInternalSelect.innerHTML = '<option value="">Carregando documentos...</option>';
    return window
      .fetch(linkOptionsUrl, {
        headers: {
          "X-Requested-With": "XMLHttpRequest",
        },
      })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("Nao foi possivel carregar os documentos internos.");
        }
        return response.json();
      })
      .then(function (payload) {
        cachedLinkOptions = payload && payload.results ? payload.results : [];
        linkInternalSelect.innerHTML = '<option value="">Selecione um documento</option>';
        cachedLinkOptions.forEach(function (item) {
          var option = document.createElement("option");
          option.value = item.url;
          option.textContent = item.title + " - " + item.document_type_name + " (" + item.status + ")";
          option.setAttribute("data-link-label", item.title);
          linkInternalSelect.appendChild(option);
        });
      });
  }

  function openLinkModal() {
    prepareVisualSelection();
    saveSelectionRange();
    if (!linkModal) {
      return;
    }

    renderLinkError("");
    linkModal.classList.remove("is-hidden");
    var selectedText = getSelectedEditorText();
    if (linkLabelInput) {
      linkLabelInput.value = selectedText;
    }
    if (linkExternalUrlInput) {
      linkExternalUrlInput.value = "";
    }
    if (linkInternalSelect) {
      linkInternalSelect.value = "";
    }
    setLinkMode("external");
    if (linkLabelInput) {
      linkLabelInput.focus();
    }
    loadInternalLinkOptions().catch(function (error) {
      renderLinkError(error.message || "Nao foi possivel carregar os documentos internos.");
    });
  }

  function closeLinkModal() {
    if (!linkModal) {
      return;
    }
    linkModal.classList.add("is-hidden");
    renderLinkError("");
  }

  function applyEditorLink(url, label, isExternal) {
    prepareVisualSelection();

    var linkLabel = label && label.trim() ? label.trim() : getSelectedEditorText() || url;
    var targetAttr = isExternal ? ' target="_blank"' : "";
    var relAttr = isExternal ? ' rel="noopener noreferrer"' : "";
    var snippet =
      '<a href="' +
      escapeAttribute(url) +
      '"' +
      targetAttr +
      relAttr +
      ">" +
      escapeHtml(linkLabel) +
      "</a>";

    insertHtmlSnippet(snippet);
  }

  function createLink() {
    openLinkModal();
  }

  function insertImage() {
    prepareVisualSelection();
    var imageUrl = window.prompt("Informe a URL da imagem:");
    if (!imageUrl) {
      return;
    }
    var safeUrl = sanitizeEditorUrl(imageUrl, {
      allowRelative: true,
    });
    if (!safeUrl) {
      window.alert("Informe uma URL de imagem valida em http(s) ou um caminho interno iniciado por /.");
      return;
    }
    insertHtmlSnippet(
      '<p class="dc-doc-image"><img src="' +
        escapeAttribute(safeUrl) +
        '" alt="Imagem do documento"></p><p></p>'
    );
  }

  function renderAttachmentError(message) {
    if (!attachmentError) {
      return;
    }
    attachmentError.textContent = message || "";
    attachmentError.classList.toggle("is-hidden", !message);
  }

  function openAttachmentModal() {
    if (!attachmentModal) {
      return;
    }
    renderAttachmentError("");
    attachmentModal.classList.remove("is-hidden");
    if (attachmentLabelInput) {
      attachmentLabelInput.value = "";
      attachmentLabelInput.focus();
    }
    if (attachmentFileInput) {
      attachmentFileInput.value = "";
    }
  }

  function closeAttachmentModal() {
    if (!attachmentModal) {
      return;
    }
    attachmentModal.classList.add("is-hidden");
    renderAttachmentError("");
  }

  function syncAttachmentLabelFromFile() {
    if (!attachmentFileInput || !attachmentLabelInput || !attachmentFileInput.files.length) {
      return;
    }
    if (attachmentLabelInput.value.trim()) {
      return;
    }

    var fileName = attachmentFileInput.files[0].name || "";
    var sanitizedName = fileName.replace(/\.[^/.]+$/, "");
    attachmentLabelInput.value = sanitizedName;
  }

  function insertAttachment() {
    openAttachmentModal();
  }

  function uploadAttachment() {
    if (!attachmentUploadUrl || !attachmentFileInput || !attachmentFileInput.files.length) {
      renderAttachmentError("Selecione um arquivo para anexar.");
      return;
    }

    var chosenFile = attachmentFileInput.files[0];
    var chosenLabel = attachmentLabelInput && attachmentLabelInput.value.trim()
      ? attachmentLabelInput.value.trim()
      : chosenFile.name;

    var payload = new window.FormData();
    payload.append("attachment", chosenFile);
    payload.append("label", chosenLabel);

    if (attachmentSubmitButton) {
      attachmentSubmitButton.disabled = true;
      attachmentSubmitButton.textContent = "Enviando...";
    }

    window
      .fetch(attachmentUploadUrl, {
        method: "POST",
        body: payload,
        headers: {
          "X-CSRFToken": csrfInput ? csrfInput.value : "",
          "X-Requested-With": "XMLHttpRequest",
        },
      })
      .then(function (response) {
        return response.json().then(function (payloadData) {
          return {
            ok: response.ok,
            payload: payloadData,
          };
        });
      })
      .then(function (result) {
        if (!result.ok) {
          throw new Error(result.payload && result.payload.error ? result.payload.error : "Nao foi possivel anexar o arquivo.");
        }

        insertHtmlSnippet(
          '<p class="dc-doc-attachment"><a href="' +
            escapeAttribute(result.payload.url) +
            '" target="_blank" rel="noopener noreferrer">Anexo: ' +
            escapeHtml(chosenLabel) +
            "</a></p><p></p>"
        );
        closeAttachmentModal();
      })
      .catch(function (error) {
        renderAttachmentError(error.message || "Nao foi possivel anexar o arquivo.");
      })
      .finally(function () {
        if (attachmentSubmitButton) {
          attachmentSubmitButton.disabled = false;
          attachmentSubmitButton.textContent = "Inserir anexo";
        }
      });
  }

  function submitLinkModal() {
    var linkUrl = "";
    var label = linkLabelInput ? linkLabelInput.value : "";
    var isExternal = currentLinkMode === "external";

    if (currentLinkMode === "external") {
      linkUrl = sanitizeEditorUrl(
        linkExternalUrlInput ? linkExternalUrlInput.value : "",
        {
          allowMailto: true,
        }
      );
      if (!linkUrl) {
        renderLinkError("Informe uma URL externa valida em http(s) ou mailto.");
        return;
      }
    } else {
      linkUrl = linkInternalSelect ? linkInternalSelect.value : "";
      if (!linkUrl) {
        renderLinkError("Selecione um documento interno para criar o link.");
        return;
      }
      if ((!label || !label.trim()) && linkInternalSelect && linkInternalSelect.selectedOptions.length) {
        label = linkInternalSelect.selectedOptions[0].getAttribute("data-link-label") || label;
      }
    }

    applyEditorLink(linkUrl, label, isExternal);
    closeLinkModal();
  }

  function closestCell() {
    var selection = window.getSelection();
    if (!selection || selection.rangeCount === 0) {
      return null;
    }
    var node = selection.anchorNode;
    while (node && node !== visualEditor) {
      if (node.nodeType === 1 && (node.tagName === "TD" || node.tagName === "TH")) {
        return node;
      }
      node = node.parentNode;
    }
    return null;
  }

  function runTableAction(action) {
    prepareVisualSelection();

    var cell = closestCell();
    if (!cell) {
      window.alert("Selecione primeiro uma celula da tabela para alterar linhas ou colunas.");
      return;
    }

    var row = cell.parentNode;
    var table = cell.closest("table");
    var cellIndex = Array.prototype.indexOf.call(row.children, cell);

    if (action === "add-row") {
      var nextRow = row.cloneNode(true);
      Array.prototype.forEach.call(nextRow.children, function (item) {
        item.innerHTML = "Novo valor";
      });
      row.parentNode.insertBefore(nextRow, row.nextSibling);
    }

    if (action === "remove-row") {
      if (row.parentNode.children.length <= 1) {
        window.alert("A tabela precisa manter pelo menos uma linha.");
        return;
      }
      row.parentNode.removeChild(row);
    }

    if (action === "add-column") {
      Array.prototype.forEach.call(table.rows, function (tableRow) {
        var referenceCell = tableRow.children[cellIndex] || tableRow.lastElementChild;
        var nextCell = referenceCell.cloneNode(true);
        nextCell.innerHTML = tableRow.rowIndex === 0 ? "Nova coluna" : "Novo valor";
        tableRow.insertBefore(nextCell, referenceCell.nextSibling);
      });
    }

    if (action === "remove-column") {
      if (row.children.length <= 1) {
        window.alert("A tabela precisa manter pelo menos uma coluna.");
        return;
      }
      Array.prototype.forEach.call(table.rows, function (tableRow) {
        if (tableRow.children[cellIndex]) {
          tableRow.removeChild(tableRow.children[cellIndex]);
        }
      });
    }

    syncFromVisualToStorage();
    saveSelectionRange();
    refreshToolbarState();
  }

  function preserveEditorSelectionOnPointerDown(button) {
    button.addEventListener("mousedown", function (event) {
      if (currentMode !== "visual") {
        return;
      }
      saveSelectionRange();
      event.preventDefault();
    });
  }

  modeButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      setEditorMode(button.getAttribute("data-sm-editor-mode"));
    });
  });

  commandButtons.forEach(function (button) {
    preserveEditorSelectionOnPointerDown(button);
    button.addEventListener("click", function () {
      exec(button.getAttribute("data-sm-editor-command"));
    });
  });

  blockButtons.forEach(function (button) {
    preserveEditorSelectionOnPointerDown(button);
    button.addEventListener("click", function () {
      var block = button.getAttribute("data-sm-editor-block") || "P";
      exec("formatBlock", "<" + block.toLowerCase() + ">");
    });
  });

  calloutButtons.forEach(function (button) {
    preserveEditorSelectionOnPointerDown(button);
    button.addEventListener("click", function () {
      createCallout(button.getAttribute("data-sm-editor-callout"));
    });
  });

  insertButtons.forEach(function (button) {
    preserveEditorSelectionOnPointerDown(button);
    button.addEventListener("click", function () {
      var action = button.getAttribute("data-sm-editor-insert");
      if (action === "table") {
        insertTable();
      }
      if (action === "link") {
        createLink();
      }
      if (action === "image") {
        insertImage();
      }
      if (action === "attachment") {
        insertAttachment();
      }
    });
  });

  tableButtons.forEach(function (button) {
    preserveEditorSelectionOnPointerDown(button);
    button.addEventListener("click", function () {
      runTableAction(button.getAttribute("data-sm-editor-table-action"));
    });
  });

  attachmentCloseButtons.forEach(function (button) {
    button.addEventListener("click", closeAttachmentModal);
  });

  linkModeButtons.forEach(function (button) {
    button.addEventListener("click", function () {
      setLinkMode(button.getAttribute("data-sm-link-mode"));
    });
  });

  linkCloseButtons.forEach(function (button) {
    button.addEventListener("click", closeLinkModal);
  });

  if (linkSubmitButton) {
    linkSubmitButton.addEventListener("click", submitLinkModal);
  }

  if (attachmentFileInput) {
    attachmentFileInput.addEventListener("change", syncAttachmentLabelFromFile);
  }

  if (attachmentSubmitButton) {
    attachmentSubmitButton.addEventListener("click", uploadAttachment);
  }

  if (refreshButton) {
    refreshButton.addEventListener("click", refreshSubcategories);
  }

  if (typeSelect) {
    typeSelect.addEventListener("change", syncRefreshButton);
  }

  focusToggleButtons.forEach(function (button) {
    button.addEventListener("click", toggleFocusMode);
  });

  visualEditor.addEventListener("input", function () {
    syncFromVisualToStorage();
    refreshToolbarState();
  });
  visualEditor.addEventListener("mouseup", function () {
    saveSelectionRange();
    refreshToolbarState();
  });
  visualEditor.addEventListener("keyup", function () {
    saveSelectionRange();
    refreshToolbarState();
  });
  document.addEventListener("selectionchange", function () {
    if (currentMode !== "visual") {
      return;
    }
    if (getCurrentEditorRange()) {
      saveSelectionRange();
      refreshToolbarState();
    }
  });
  htmlEditor.addEventListener("input", syncFromHtmlToStorage);

  form.addEventListener("submit", function () {
    if (currentMode === "html") {
      syncFromHtmlToStorage();
    } else {
      syncFromVisualToStorage();
    }
  });

  syncRefreshButton();
  if (subcategorySelect && !typeSelect.value) {
    subcategorySelect.setAttribute("disabled", "disabled");
  }
  renderFocusToggleState();
  setEditorMode(currentMode);
})();
