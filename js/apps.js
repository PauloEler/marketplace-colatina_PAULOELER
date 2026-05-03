/* ================================================================
   Apps — LinuxAI
   Terminal · Arquivos · AssistentIA · Editor
   ================================================================ */

const API = 'http://localhost:5000';

/* ── Shared helpers ────────────────────────────────────────── */
function esc(s) {
  return String(s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

async function apiFetch(path, opts) {
  const r = await fetch(API + path, opts);
  return r.json();
}

/* ── TERMINAL ───────────────────────────────────────────────── */
class TerminalApp {
  constructor(wid) {
    this._wid      = wid;
    this._history  = [];       // command history
    this._hIdx     = -1;
    this._cwd      = '~';
    this._aiCtx    = [];       // conversation with AI

    const root = document.querySelector(`.window[data-wid="${wid}"]`);
    this._out    = root.querySelector('.terminal-out');
    this._field  = root.querySelector('.terminal-field');
    this._ps     = root.querySelector('.terminal-ps');

    this._print('info',
      'LinuxAI Terminal  —  digite <span style="color:var(--accent)">?</span> ' +
      '<i>pergunta</i> para pedir ajuda à IA ou ' +
      '<span style="color:var(--accent)">help</span> para ver atalhos.\n');

    root.querySelector('.terminal-wrap').addEventListener('click', () => this._field.focus());
    this._field.addEventListener('keydown', e => this._onKey(e));
    this._field.focus();
  }

  _onKey(e) {
    if (e.key === 'Enter') {
      const cmd = this._field.value;
      this._field.value = '';
      if (cmd.trim()) { this._history.unshift(cmd); this._hIdx = -1; }
      this._run(cmd.trim());
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (this._hIdx < this._history.length - 1) {
        this._hIdx++;
        this._field.value = this._history[this._hIdx];
      }
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (this._hIdx > 0) { this._hIdx--; this._field.value = this._history[this._hIdx]; }
      else { this._hIdx = -1; this._field.value = ''; }
    } else if (e.ctrlKey && e.key === 'l') {
      e.preventDefault();
      this._out.innerHTML = '';
    }
  }

  async _run(cmd) {
    if (!cmd) return;

    /* Show prompt + command */
    this._appendLine(
      `<span class="t-prompt">${esc(this._ps.textContent)}</span>` +
      `<span class="t-cmd">${esc(cmd)}</span>`
    );

    if (cmd === 'help') {
      this._print('info',
        '? <texto>    — pergunta para a IA\n' +
        'clear        — limpar tela (ou Ctrl+L)\n' +
        'Todo comando Linux normal é executado pelo sistema.');
      return;
    }

    if (cmd === 'clear') { this._out.innerHTML = ''; return; }

    if (cmd === '?' || cmd.startsWith('? ')) {
      await this._askAI(cmd.slice(2).trim() || 'Como posso usar o terminal?');
      return;
    }

    try {
      const d = await apiFetch('/api/terminal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: cmd }),
      });

      if (d.cwd) { this._cwd = d.cwd; this._ps.textContent = this._makePS(d.cwd); }
      if (d.output) this._print(d.error ? 'err' : 'out', d.output);
    } catch {
      this._print('err', 'Backend offline — inicie o servidor Flask.');
    }
  }

  async _askAI(query) {
    this._print('ai-tag', '🤖 IA…');

    this._aiCtx.push({ role: 'user', content: query });

    const lineEl = document.createElement('div');
    lineEl.className = 't-ai';
    this._out.appendChild(lineEl);
    this._scroll();

    try {
      const res = await fetch(`${API}/api/ai/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: this._aiCtx,
          system:
            'Você é um assistente de terminal Linux embutido. ' +
            'Responda em português, de forma direta e concisa. ' +
            'Ao mostrar comandos use `backticks`. Sem markdown excessivo.',
        }),
      });

      const reader  = res.body.getReader();
      const decoder = new TextDecoder();
      let full = '';

      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        for (const line of decoder.decode(value).split('\n')) {
          if (!line.startsWith('data: ')) continue;
          const raw = line.slice(6);
          if (raw === '[DONE]') break;
          try { const { text } = JSON.parse(raw); full += text; lineEl.textContent = full; this._scroll(); }
          catch {}
        }
      }

      this._aiCtx.push({ role: 'assistant', content: full });
    } catch (err) {
      lineEl.textContent = 'Erro: ' + err.message;
      lineEl.className   = 't-stderr';
    }

    this._scroll();
  }

  _print(cls, text) {
    const line = document.createElement('div');
    line.className = 't-' + cls;
    if (cls === 'ai-tag' || cls === 'info') line.innerHTML = text;
    else line.textContent = text;
    this._out.appendChild(line);
    this._scroll();
  }

  _appendLine(html) {
    const d = document.createElement('div');
    d.innerHTML = html;
    this._out.appendChild(d);
    this._scroll();
  }

  _scroll() { this._out.scrollTop = this._out.scrollHeight; }

  _makePS(cwd) {
    const home = this._homeGuess();
    return (home && cwd.startsWith(home) ? '~' + cwd.slice(home.length) : cwd) + ' $ ';
  }

  _homeGuess() {
    /* Guess home dir from first successful `pwd` response that starts with /home */
    return window._linuxHomeDir || '/root';
  }
}

/* ── FILE MANAGER ───────────────────────────────────────────── */
class FilesApp {
  constructor(wid) {
    this._wid  = wid;
    this._path = '';
    this._nav  = [];
    this._navI = -1;

    const root  = document.querySelector(`.window[data-wid="${wid}"]`);
    this._grid  = root.querySelector('.files-grid');
    this._bar   = root.querySelector('.files-path-bar');

    root.querySelector('[data-act="back"]')   .addEventListener('click', () => this._go(-1));
    root.querySelector('[data-act="fwd"]')    .addEventListener('click', () => this._go(+1));
    root.querySelector('[data-act="home"]')   .addEventListener('click', () => this._load(''));
    root.querySelector('[data-act="refresh"]').addEventListener('click', () => this._load(this._path));

    this._load('');
  }

  async _load(path) {
    this._grid.innerHTML = '<div class="files-empty">⏳ Carregando…</div>';
    try {
      const d = await apiFetch(`/api/files?path=${encodeURIComponent(path)}`);
      if (d.error) { this._grid.innerHTML = `<div class="files-empty">⚠️ ${esc(d.error)}</div>`; return; }

      /* Navigation stack */
      this._nav  = this._nav.slice(0, this._navI + 1);
      this._nav.push(d.path);
      this._navI = this._nav.length - 1;

      this._path = d.path;
      this._render(d);
    } catch {
      this._grid.innerHTML = '<div class="files-empty">📡 Backend offline</div>';
    }
  }

  _render({ path, entries }) {
    this._bar.textContent = path;
    this._grid.innerHTML  = '';

    /* Parent dir shortcut */
    if (path && path !== '/') {
      const parent = path.replace(/\/[^/]+$/, '') || '/';
      this._addItem({ name: '..', type: 'dir', _target: parent });
    }

    entries.forEach(e => this._addItem({ ...e, _target: path.replace(/\/$/, '') + '/' + e.name }));

    if (!entries.length)
      this._grid.innerHTML += '<div class="files-empty">Pasta vazia</div>';
  }

  _addItem(e) {
    const div  = document.createElement('div');
    div.className = 'file-item';
    const icon = e.type === 'dir' ? '📁' : this._icon(e.name);
    div.innerHTML = `<div class="file-emoji">${icon}</div><div class="file-label" title="${esc(e.name)}">${esc(e.name)}</div>`;

    div.addEventListener('dblclick', () => {
      if (e.type === 'dir') this._load(e._target);
      else openApp('editor', { file: e._target, name: e.name });
    });
    div.addEventListener('click', () => {
      this._grid.querySelectorAll('.file-item').forEach(d => d.classList.remove('active'));
      div.classList.add('active');
    });

    this._grid.appendChild(div);
  }

  _go(delta) {
    const next = this._navI + delta;
    if (next < 0 || next >= this._nav.length) return;
    this._navI = next;
    this._path = this._nav[this._navI];
    apiFetch(`/api/files?path=${encodeURIComponent(this._path)}`)
      .then(d => this._render(d))
      .catch(() => {});
  }

  _icon(name) {
    const ext = name.split('.').pop().toLowerCase();
    return ({ py:'🐍', js:'📜', ts:'📘', html:'🌐', css:'🎨',
              json:'📋', md:'📄', txt:'📄', sh:'⚙️',
              png:'🖼️', jpg:'🖼️', jpeg:'🖼️', gif:'🖼️', svg:'🎨',
              zip:'📦', tar:'📦', gz:'📦',
              pdf:'📕', mp4:'🎬', mp3:'🎵', conf:'⚙️', env:'🔑' })[ext] || '📄';
  }
}

/* ── AI CHAT ─────────────────────────────────────────────────── */
class ChatApp {
  constructor(wid) {
    this._wid    = wid;
    this._msgs   = [];
    this._busy   = false;

    const root    = document.querySelector(`.window[data-wid="${wid}"]`);
    this._feed    = root.querySelector('.chat-msgs');
    this._input   = root.querySelector('.chat-textarea');
    this._sendBtn = root.querySelector('.chat-send');

    this._sendBtn.addEventListener('click', () => this._send());
    this._input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); this._send(); }
      /* auto-height */
      setTimeout(() => {
        this._input.style.height = 'auto';
        this._input.style.height = Math.min(this._input.scrollHeight, 118) + 'px';
      }, 0);
    });
  }

  async _send() {
    const text = this._input.value.trim();
    if (!text || this._busy) return;

    this._input.value = '';
    this._input.style.height = '';
    this._feed.querySelector('.chat-welcome')?.remove();

    this._addBubble('user', text);
    this._msgs.push({ role: 'user', content: text });

    this._busy = true;
    this._sendBtn.disabled = true;
    this._input.disabled   = true;

    const typingEl = this._addTyping();

    const assistEl = document.createElement('div');
    assistEl.className = 'msg assistant';
    assistEl.innerHTML = `<div class="msg-avatar">🤖</div><div class="msg-bubble"></div>`;
    const bubble = assistEl.querySelector('.msg-bubble');

    try {
      const res = await fetch(`${API}/api/ai/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages: this._msgs,
          system:
            'Você é um assistente pessoal inteligente integrado a um sistema Linux. ' +
            'Responda em português do Brasil de forma clara, útil e amigável. ' +
            'Use markdown quando enriquecer a resposta (listas, código, negrito).',
        }),
      });

      typingEl.remove();
      this._feed.appendChild(assistEl);

      const reader  = res.body.getReader();
      const decoder = new TextDecoder();
      let full = '';

      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        for (const line of decoder.decode(value).split('\n')) {
          if (!line.startsWith('data: ')) continue;
          const raw = line.slice(6);
          if (raw === '[DONE]') break;
          try { const { text } = JSON.parse(raw); full += text; bubble.innerHTML = this._md(full); this._scroll(); }
          catch {}
        }
      }

      this._msgs.push({ role: 'assistant', content: full });

    } catch (err) {
      typingEl.remove();
      this._feed.appendChild(assistEl);
      bubble.textContent = 'Erro: ' + err.message;
    }

    this._busy = false;
    this._sendBtn.disabled = false;
    this._input.disabled   = false;
    this._input.focus();
    this._scroll();
  }

  _addBubble(role, text) {
    const el = document.createElement('div');
    el.className = `msg ${role}`;
    el.innerHTML = `
      <div class="msg-avatar">${role === 'user' ? '👤' : '🤖'}</div>
      <div class="msg-bubble">${role === 'user' ? esc(text) : this._md(text)}</div>`;
    this._feed.appendChild(el);
    this._scroll();
    return el;
  }

  _addTyping() {
    const el = document.createElement('div');
    el.className = 'msg assistant';
    el.innerHTML = `<div class="msg-avatar">🤖</div>
      <div class="msg-bubble">
        <div class="typing-indicator">
          <div class="typing-dot"></div><div class="typing-dot"></div><div class="typing-dot"></div>
        </div>
      </div>`;
    this._feed.appendChild(el);
    this._scroll();
    return el;
  }

  _scroll() { this._feed.scrollTop = this._feed.scrollHeight; }

  _md(raw) {
    return raw
      /* order matters: fenced code first */
      .replace(/```[\w]*\n?([\s\S]*?)```/g, (_, c) => `<pre><code>${esc(c.trim())}</code></pre>`)
      .replace(/`([^`\n]+)`/g,              (_, c) => `<code>${esc(c)}</code>`)
      /* escaping remaining HTML */
      .replace(/(?<!<pre[\s\S]*?)&(?!amp;|lt;|gt;)/g, '&amp;')
      /* formatting */
      .replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\*([^*\n]+)\*/g,     '<em>$1</em>')
      .replace(/^### (.+)$/gm,       '<h3>$1</h3>')
      .replace(/^## (.+)$/gm,        '<h2>$1</h2>')
      .replace(/^# (.+)$/gm,         '<h1>$1</h1>')
      .replace(/^[-*] (.+)$/gm,      '<li>$1</li>')
      .replace(/((<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>')
      .replace(/\n/g,                '<br>');
  }
}

/* ── TEXT EDITOR ─────────────────────────────────────────────── */
class EditorApp {
  constructor(wid, { file, name } = {}) {
    this._wid      = wid;
    this._file     = file || null;
    this._modified = false;

    const root     = document.querySelector(`.window[data-wid="${wid}"]`);
    this._area     = root.querySelector('.editor-textarea');
    this._fname    = root.querySelector('.editor-filename');
    this._status   = root.querySelector('.editor-status');

    root.querySelector('[data-act="new"]') ?.addEventListener('click', () => this._new());
    root.querySelector('[data-act="save"]')?.addEventListener('click', () => this._save());

    this._area.addEventListener('input',   () => { this._modified = true; this._updateStatus(); });
    this._area.addEventListener('keydown', e => {
      if (e.ctrlKey && e.key === 's') { e.preventDefault(); this._save(); }
      if (e.key === 'Tab') {
        e.preventDefault();
        const s = this._area.selectionStart;
        const v = this._area.value;
        this._area.value = v.slice(0, s) + '  ' + v.slice(this._area.selectionEnd);
        this._area.selectionStart = this._area.selectionEnd = s + 2;
      }
    });

    if (file) this._loadFile(file, name);
    else this._updateStatus();
  }

  async _loadFile(path, name) {
    try {
      const d = await apiFetch(`/api/file/read?path=${encodeURIComponent(path)}`);
      if (d.error) { this._area.value = `// Erro: ${d.error}`; return; }
      this._area.value      = d.content;
      this._fname.textContent = name || path.split('/').pop();
      this._modified = false;
      this._updateStatus();
    } catch {
      this._area.value = '// Backend offline';
    }
  }

  async _save() {
    if (!this._file) { notify('Editor', 'Sem arquivo associado. Use Ctrl+S após abrir via Arquivos.'); return; }
    try {
      await apiFetch('/api/file/write', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: this._file, content: this._area.value }),
      });
      this._modified = false;
      this._updateStatus('Salvo ✓');
      setTimeout(() => this._updateStatus(), 2200);
    } catch {
      this._updateStatus('Erro ao salvar');
    }
  }

  _new() {
    this._area.value        = '';
    this._file              = null;
    this._fname.textContent = 'sem título';
    this._modified          = false;
    this._updateStatus();
  }

  _updateStatus(msg) {
    const lines = this._area.value.split('\n').length;
    const chars = this._area.value.length;
    this._status.innerHTML =
      `<span>${msg ?? (this._modified ? '● Modificado' : 'Pronto')}</span>` +
      `<span>Linhas: ${lines}</span><span>Chars: ${chars}</span>`;
  }
}

/* ── APP REGISTRY ─────────────────────────────────────────────── */
const APP_DEFS = {
  terminal: {
    label: 'Terminal', icon: '🖥️', w: 720, h: 480,
    html:   () => `
      <div class="terminal-wrap">
        <div class="terminal-out"></div>
        <div class="terminal-input-row">
          <span class="terminal-ps">~ $ </span>
          <input class="terminal-field" autocomplete="off" spellcheck="false">
        </div>
      </div>`,
    init: (wid) => new TerminalApp(wid),
  },
  files: {
    label: 'Arquivos', icon: '📁', w: 760, h: 520,
    html: () => `
      <div class="files-wrap">
        <div class="files-toolbar">
          <button class="icon-btn" data-act="back"   title="Voltar">◀</button>
          <button class="icon-btn" data-act="fwd"    title="Avançar">▶</button>
          <button class="icon-btn" data-act="home"   title="Home">🏠</button>
          <button class="icon-btn" data-act="refresh" title="Atualizar">↻</button>
          <div class="files-path-bar">/</div>
        </div>
        <div class="files-grid"></div>
      </div>`,
    init: (wid) => new FilesApp(wid),
  },
  chat: {
    label: 'AssistentIA', icon: '🤖', w: 640, h: 600,
    html: () => `
      <div class="chat-wrap">
        <div class="chat-msgs">
          <div class="chat-welcome">
            <div class="chat-welcome-emoji">🤖</div>
            <h3>Olá! Sou sua IA pessoal.</h3>
            <p>Posso ajudar com código, responder dúvidas, criar textos e muito mais. Como posso ajudar hoje?</p>
          </div>
        </div>
        <div class="chat-bar">
          <textarea class="chat-textarea" placeholder="Digite uma mensagem… (Enter para enviar, Shift+Enter nova linha)" rows="1"></textarea>
          <button class="chat-send">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <line x1="22" y1="2" x2="11" y2="13"/>
              <polygon points="22 2 15 22 11 13 2 9 22 2"/>
            </svg>
          </button>
        </div>
      </div>`,
    init: (wid) => new ChatApp(wid),
  },
  editor: {
    label: 'Editor', icon: '📝', w: 700, h: 540,
    html: (opts) => `
      <div class="editor-wrap">
        <div class="editor-toolbar">
          <button class="icon-btn" data-act="new"  title="Novo">＋</button>
          <button class="icon-btn" data-act="save" title="Salvar (Ctrl+S)">💾</button>
          <span class="editor-filename">${esc(opts?.name ?? 'sem título')}</span>
        </div>
        <textarea class="editor-textarea" spellcheck="false" placeholder="Comece a digitar…"></textarea>
        <div class="editor-status"></div>
      </div>`,
    init: (wid, opts) => new EditorApp(wid, opts),
  },
};

/* Opens (or focuses) an app window */
function openApp(appId, opts = {}) {
  const def = APP_DEFS[appId];
  if (!def) return;

  /* unique key: same file path → same window */
  const key = appId + (opts.file ?? '');

  wm.toggle(key, () => {
    const title = def.label + (opts.name ? ` — ${opts.name}` : '');
    const wid   = wm.create({
      appId: key, title, icon: def.icon,
      html: def.html(opts),
      width: def.w, height: def.h,
    });
    def.init(wid, opts);
    document.querySelector(`.dock-item[data-appid="${appId}"]`)?.classList.add('running');
    return wid;
  });
}
