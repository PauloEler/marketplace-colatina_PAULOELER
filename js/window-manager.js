/* ================================================================
   Window Manager — LinuxAI
   ================================================================ */

class WindowManager {
  constructor() {
    this.windows = new Map();
    this._idSeq  = 0;
    this._topZ   = 100;
    this._container = document.getElementById('windows-container');
  }

  /* Create a new window and return its numeric id */
  create({ appId, title, icon = '', html, width = 700, height = 500, onClose } = {}) {
    const id = ++this._idSeq;

    const offset = (this.windows.size % 8) * 28;
    const x = 60 + offset;
    const y = 30 + offset;

    const el = document.createElement('div');
    el.className = 'window';
    el.dataset.wid = id;
    el.style.cssText = `left:${x}px;top:${y}px;width:${width}px;height:${height}px;z-index:${++this._topZ}`;

    el.innerHTML = `
      <div class="win-titlebar">
        <div class="win-controls">
          <button class="win-btn close"    data-act="close"   ></button>
          <button class="win-btn minimize" data-act="minimize"></button>
          <button class="win-btn maximize" data-act="maximize"></button>
        </div>
        <div class="win-title">${icon} ${title}</div>
      </div>
      <div class="win-body">${html}</div>
      <div class="win-resize"></div>
    `;

    this._container.appendChild(el);

    const win = { id, el, appId, minimized: false, maximized: false,
                  _savedStyle: null, onClose };
    this.windows.set(id, win);

    this._bindDrag(el);
    this._bindResize(el);
    this._bindButtons(el, id);
    el.addEventListener('mousedown', () => this.focus(id), true);
    this.focus(id);

    return id;
  }

  focus(id) {
    this.windows.forEach(w => w.el.classList.remove('focused'));
    const win = this.windows.get(id);
    if (!win) return;
    win.el.classList.add('focused');
    win.el.style.zIndex = ++this._topZ;
  }

  toggle(appId, createFn) {
    /* If the app is already open, focus / unminimize it */
    for (const [, win] of this.windows) {
      if (win.appId !== appId) continue;
      if (win.minimized) {
        win.minimized = false;
        win.el.classList.remove('minimized');
      }
      this.focus(win.id);
      return;
    }
    createFn();
  }

  _bindButtons(el, id) {
    el.querySelectorAll('.win-btn').forEach(btn => {
      btn.addEventListener('click', e => {
        e.stopPropagation();
        const win = this.windows.get(id);
        if (!win) return;

        switch (btn.dataset.act) {
          case 'close':
            el.remove();
            this.windows.delete(id);
            win.onClose?.();
            document.querySelector(`.dock-item[data-appid="${win.appId}"]`)?.classList.remove('running');
            break;

          case 'minimize':
            win.minimized = !win.minimized;
            el.classList.toggle('minimized', win.minimized);
            break;

          case 'maximize':
            win.maximized = !win.maximized;
            if (win.maximized) {
              win._savedStyle = { left: el.style.left, top: el.style.top,
                                  width: el.style.width, height: el.style.height };
              const area = document.getElementById('desktop-area');
              Object.assign(el.style, {
                left: '0', top: '0',
                width: area.offsetWidth + 'px',
                height: area.offsetHeight + 'px',
              });
              el.classList.add('maximized');
            } else {
              Object.assign(el.style, win._savedStyle);
              el.classList.remove('maximized');
            }
            break;
        }
      });
    });
  }

  _bindDrag(el) {
    const bar = el.querySelector('.win-titlebar');
    let dragging = false, ox = 0, oy = 0, sx = 0, sy = 0;

    bar.addEventListener('mousedown', e => {
      if (e.target.classList.contains('win-btn')) return;
      dragging = true;
      ox = parseInt(el.style.left) || 0;
      oy = parseInt(el.style.top)  || 0;
      sx = e.clientX; sy = e.clientY;
      e.preventDefault();
    });

    document.addEventListener('mousemove', e => {
      if (!dragging) return;
      el.style.left = (ox + e.clientX - sx) + 'px';
      el.style.top  = (oy + e.clientY - sy) + 'px';
    });

    document.addEventListener('mouseup', () => { dragging = false; });
  }

  _bindResize(el) {
    const handle = el.querySelector('.win-resize');
    let resizing = false, sx = 0, sy = 0, sw = 0, sh = 0;

    handle.addEventListener('mousedown', e => {
      resizing = true;
      sx = e.clientX; sy = e.clientY;
      sw = el.offsetWidth; sh = el.offsetHeight;
      e.preventDefault(); e.stopPropagation();
    });

    document.addEventListener('mousemove', e => {
      if (!resizing) return;
      el.style.width  = Math.max(320, sw + e.clientX - sx) + 'px';
      el.style.height = Math.max(220, sh + e.clientY - sy) + 'px';
    });

    document.addEventListener('mouseup', () => { resizing = false; });
  }
}

const wm = new WindowManager();
