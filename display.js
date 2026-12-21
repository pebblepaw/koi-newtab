'use strict';

(() => {
  // Optional power-user toggle: set to true to show Import/Export .yaml buttons in the UI.
  // Dragging and dropping a .yaml file onto the Messages box works either way.
  const SHOW_YAML_BUTTONS = false;
  const CLOSE_MS = 160;

  const displayKey = 'koi-display';
  const greetingKey = 'greeting';
  const koi = window.__koi;

  const greetingHeading = document.querySelector('h1');
  const pondSearch = document.querySelector('#search');
  const searchStatus = document.querySelector('#search-status');
  const tuneBtn = document.querySelector('#tune');
  const dialog = document.querySelector('#settings');

  const greetingCard = document.querySelector('#greeting-card');
  const greetingSwitch = document.querySelector('#show-greeting');
  const greetingSub = document.querySelector('#greeting-sub');
  const greetingDrawer = document.querySelector('#greeting-drawer');

  const nameInput = document.querySelector('#greeting-name');
  const segControl = document.querySelector('#mode-seg');
  const segButtons = [...document.querySelectorAll('[data-seg-mode]')];
  const messagesDrawer = document.querySelector('#messages-drawer');
  const linesBox = document.querySelector('#greeting-lines');
  const clearBtn = document.querySelector('#clear-lines');
  const resetBtn = document.querySelector('#reset-lines');
  const importBtn = document.querySelector('#import-yaml');
  const exportBtn = document.querySelector('#export-yaml');
  const yamlFile = document.querySelector('#yaml-file');
  const yamlStatus = document.querySelector('#yaml-status');

  const searchSwitch = document.querySelector('#show-search');
  const cancelBtn = document.querySelector('#cancel');
  const saveBtn = document.querySelector('#save');

  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let closeTimer = null;
  let statusTimer = null;
  let backdropPointerDown = false;

  if (importBtn) importBtn.hidden = !SHOW_YAML_BUTTONS;
  if (exportBtn) exportBtn.hidden = !SHOW_YAML_BUTTONS;

  function readDisplay() {
    try {
      return JSON.parse(localStorage.getItem(displayKey)) || {};
    } catch {
      return {};
    }
  }

  function cleanLines(text) {
    return text
      .split(/\r?\n/)
      .map(line => line.trim().slice(0, 160))
      .filter(Boolean)
      .slice(0, 40);
  }

  function defaultTemplateLines() {
    if (!koi || typeof koi.greetings !== 'function') return [];
    return koi.greetings(new Date().getHours(), '{name}').slice(0, 40);
  }

  function sameLines(a, b) {
    return a.length === b.length && a.every((line, i) => line === b[i]);
  }

  function parseSimpleYaml(text) {
    const out = { name: null, lines: [] };
    let sawYamlKey = false;
    for (const rawLine of text.split(/\r?\n/)) {
      const trimmed = rawLine.trim();
      if (!trimmed || trimmed.startsWith('#')) continue;
      const nameMatch = trimmed.match(/^name:\s*(.*)$/i);
      if (nameMatch) {
        sawYamlKey = true;
        out.name = nameMatch[1].trim().replace(/^["']|["']$/g, '').slice(0, 40);
        continue;
      }
      if (/^lines:\s*$/i.test(trimmed)) {
        sawYamlKey = true;
        continue;
      }
      const itemMatch = trimmed.match(/^-\s+(.*)$/);
      if (itemMatch) {
        const value = itemMatch[1].trim().replace(/^["']|["']$/g, '').slice(0, 160);
        if (value) out.lines.push(value);
        continue;
      }
      if (!sawYamlKey) {
        out.lines.push(trimmed.slice(0, 160));
      }
    }
    out.lines = out.lines.slice(0, 40);
    return out;
  }

  function serializeSimpleYaml(name, lines) {
    const quote = s => `"${s.replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"`;
    const rows = [];
    if (name.trim()) rows.push(`name: ${quote(name.trim())}`);
    rows.push('lines:');
    for (const line of lines) rows.push(`  - ${quote(line)}`);
    return rows.join('\n') + '\n';
  }

  let display = readDisplay();

  // Draft state while dialog is open
  let draft = {
    greeting: true,
    search: false,
    name: '',
    tab: 'plain', // 'plain' | 'messages'
    useDefaultDeck: true,
    defaultSnapshot: []
  };

  function applyDisplay(shouldFocusSearch = false) {
    greetingHeading.hidden = display.greeting === false;
    pondSearch.hidden = display.search !== true;
    if (pondSearch.hidden && searchStatus) searchStatus.hidden = true;
    if (shouldFocusSearch && !pondSearch.hidden && !dialog.open && pondSearch.elements?.q) {
      pondSearch.elements.q.focus({ preventScroll: true });
    }
  }

  function flashStatus(message) {
    yamlStatus.textContent = message;
    yamlStatus.hidden = false;
    clearTimeout(statusTimer);
    statusTimer = setTimeout(() => {
      yamlStatus.hidden = true;
    }, 2600);
  }

  function syncDraftUI() {
    greetingSwitch.setAttribute('aria-checked', String(draft.greeting));
    searchSwitch.setAttribute('aria-checked', String(draft.search));
    greetingCard.classList.toggle('is-active', draft.greeting);
    greetingDrawer.classList.toggle('is-open', draft.greeting);
    greetingDrawer.setAttribute('aria-hidden', String(!draft.greeting));

    segControl.dataset.mode = draft.tab;
    for (const btn of segButtons) {
      btn.setAttribute('aria-pressed', String(btn.dataset.segMode === draft.tab));
    }

    const showMessages = draft.greeting && draft.tab === 'messages';
    messagesDrawer.classList.toggle('is-open', showMessages);
    messagesDrawer.setAttribute('aria-hidden', String(!showMessages));

    const lines = cleanLines(linesBox.value);
    const isModified = !draft.useDefaultDeck && !sameLines(lines, draft.defaultSnapshot);
    clearBtn.hidden = lines.length === 0;
    resetBtn.hidden = !isModified && lines.length > 0;

    // Live, human subtitle inside the Greeting stone card
    const cleanName = draft.name.trim();
    if (!draft.greeting) {
      greetingSub.textContent = 'Off';
      greetingSub.classList.add('is-muted');
    } else if (draft.tab === 'plain') {
      greetingSub.textContent = koi.timeGreeting(new Date().getHours(), cleanName);
      greetingSub.classList.remove('is-muted');
    } else if (lines.length === 0) {
      greetingSub.textContent = 'Type a line below, or uses default messages';
      greetingSub.classList.add('is-muted');
    } else {
      const label = draft.useDefaultDeck
        ? `${lines.length} rotating messages`
        : `${lines.length} custom ${lines.length === 1 ? 'message' : 'messages'}`;
      greetingSub.textContent = cleanName ? `${label} · ${cleanName}` : label;
      greetingSub.classList.remove('is-muted');
    }
  }

  function openDialog() {
    clearTimeout(closeTimer);
    const saved = koi.greetingSettings();
    const defaults = defaultTemplateLines();
    const hasCustomLines = saved.mode === 'custom' || (saved.mode === 'plain' && saved.lines.length > 0);

    draft = {
      greeting: display.greeting !== false,
      search: display.search === true,
      name: saved.name || '',
      tab: saved.mode === 'plain' ? 'plain' : 'messages',
      useDefaultDeck: saved.mode === 'rotate' || !hasCustomLines,
      defaultSnapshot: defaults
    };

    nameInput.value = draft.name;
    linesBox.value = (hasCustomLines ? saved.lines : defaults).join('\n');
    yamlStatus.hidden = true;
    syncDraftUI();

    if (!dialog.open) dialog.showModal();
    requestAnimationFrame(() => dialog.classList.add('is-open'));
    greetingSwitch.focus();
  }

  function closeDialog() {
    if (!dialog.open) return;
    dialog.classList.remove('is-open');
    const finish = () => {
      if (dialog.open) dialog.close();
    };
    clearTimeout(closeTimer);
    if (reducedMotion.matches) {
      finish();
    } else {
      closeTimer = setTimeout(finish, CLOSE_MS);
    }
  }

  function loadYamlText(text, sourceLabel) {
    const parsed = parseSimpleYaml(text);
    if (parsed.name !== null) {
      draft.name = parsed.name;
      nameInput.value = parsed.name;
    }
    if (parsed.lines.length > 0) {
      linesBox.value = parsed.lines.join('\n');
      draft.useDefaultDeck = sameLines(parsed.lines, draft.defaultSnapshot);
      draft.tab = 'messages';
      draft.greeting = true;
      flashStatus(`Imported ${parsed.lines.length} lines from ${sourceLabel}`);
    } else if (parsed.name !== null) {
      flashStatus(`Imported name from ${sourceLabel}`);
    } else {
      flashStatus('No lines found in file');
    }
    syncDraftUI();
  }

  // Event bindings
  tuneBtn.addEventListener('click', openDialog);
  cancelBtn.addEventListener('click', closeDialog);

  dialog.addEventListener('cancel', event => {
    event.preventDefault();
    closeDialog();
  });

  // Only dismiss on backdrop click if pointerdown ALSO began on the backdrop
  // (prevents textarea resize-drags or text selections ending outside from closing the dialog)
  dialog.addEventListener('pointerdown', event => {
    backdropPointerDown = event.target === dialog;
  });

  dialog.addEventListener('click', event => {
    if (backdropPointerDown && event.target === dialog) closeDialog();
    backdropPointerDown = false;
  });

  dialog.addEventListener('close', () => {
    dialog.classList.remove('is-open');
    backdropPointerDown = false;
    tuneBtn.focus();
  });

  greetingSwitch.addEventListener('click', () => {
    draft.greeting = !draft.greeting;
    syncDraftUI();
  });

  searchSwitch.addEventListener('click', () => {
    draft.search = !draft.search;
    syncDraftUI();
  });

  nameInput.addEventListener('input', () => {
    draft.name = nameInput.value.slice(0, 40);
    syncDraftUI();
  });

  for (const btn of segButtons) {
    btn.addEventListener('click', () => {
      draft.tab = btn.dataset.segMode;
      syncDraftUI();
    });
  }

  linesBox.addEventListener('input', () => {
    const current = cleanLines(linesBox.value);
    draft.useDefaultDeck = sameLines(current, draft.defaultSnapshot);
    syncDraftUI();
  });

  clearBtn.addEventListener('click', () => {
    linesBox.value = '';
    draft.useDefaultDeck = false;
    syncDraftUI();
    linesBox.focus();
  });

  resetBtn.addEventListener('click', () => {
    linesBox.value = draft.defaultSnapshot.join('\n');
    draft.useDefaultDeck = true;
    syncDraftUI();
  });

  if (importBtn) importBtn.addEventListener('click', () => yamlFile.click());

  if (yamlFile) {
    yamlFile.addEventListener('change', async () => {
      const file = yamlFile.files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        loadYamlText(text, file.name);
      } catch {
        flashStatus('Could not read file');
      }
      yamlFile.value = '';
    });
  }

  // Drag-and-drop .yaml / .txt directly onto the messages editor (kept as quiet power-user backup)
  linesBox.addEventListener('dragover', event => {
    event.preventDefault();
    linesBox.classList.add('is-drop');
  });
  linesBox.addEventListener('dragleave', () => linesBox.classList.remove('is-drop'));
  linesBox.addEventListener('drop', async event => {
    event.preventDefault();
    linesBox.classList.remove('is-drop');
    const file = event.dataTransfer?.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      loadYamlText(text, file.name);
    } catch {
      flashStatus('Could not read dropped file');
    }
  });

  if (exportBtn) {
    exportBtn.addEventListener('click', () => {
      const lines = cleanLines(linesBox.value);
      const yaml = serializeSimpleYaml(draft.name, lines);
      const blob = new Blob([yaml], { type: 'text/yaml;charset=utf-8' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'koi-greetings.yaml';
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      flashStatus('Saved koi-greetings.yaml');
    });
  }

  saveBtn.addEventListener('click', () => {
    display = { greeting: draft.greeting, search: draft.search };
    const cleanName = draft.name.trim().slice(0, 40);
    const lines = cleanLines(linesBox.value);
    const isDefault = draft.useDefaultDeck || sameLines(lines, draft.defaultSnapshot);

    let mode = 'plain';
    let savedLines = [];
    if (draft.tab === 'messages') {
      if (isDefault) {
        mode = 'rotate';
        savedLines = [];
      } else {
        mode = 'custom';
        savedLines = lines;
      }
    } else if (!isDefault && lines.length > 0) {
      savedLines = lines;
    }

    try {
      localStorage.setItem(displayKey, JSON.stringify(display));
      localStorage.setItem(greetingKey, JSON.stringify({ mode, name: cleanName, lines: savedLines }));
    } catch {
      // The choices still apply to this tab when storage is unavailable.
    }

    applyDisplay();
    if (koi && typeof koi.greet === 'function') koi.greet();
    closeDialog();
  });

  window.addEventListener('storage', event => {
    if (event.key === displayKey || event.key === null) {
      display = readDisplay();
      applyDisplay();
    }
    if (event.key === greetingKey || event.key === null) {
      if (koi && typeof koi.greet === 'function') koi.greet();
    }
  });

  applyDisplay(true);
})();
