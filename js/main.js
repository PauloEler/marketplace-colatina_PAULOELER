/* ================================================================
   Main — LinuxAI Desktop
   ================================================================ */

/* ── Clock & Date ─────────────────────────────────────────────── */
function tick() {
  const now = new Date();
  document.getElementById('clock').textContent =
    String(now.getHours()).padStart(2,'0') + ':' + String(now.getMinutes()).padStart(2,'0');

  const days = ['Dom','Seg','Ter','Qua','Qui','Sex','Sáb'];
  const mons = ['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez'];
  document.getElementById('date-display').textContent =
    `${days[now.getDay()]}, ${now.getDate()} ${mons[now.getMonth()]}`;
}
tick();
setInterval(tick, 15_000);

/* ── Notifications ────────────────────────────────────────────── */
function notify(title, body, ms = 4000) {
  const el = document.createElement('div');
  el.className = 'notif';
  el.innerHTML = `<div class="notif-title">${title}</div><div class="notif-body">${body}</div>`;
  el.addEventListener('click', () => el.remove());
  document.getElementById('notifications').appendChild(el);
  setTimeout(() => el.remove(), ms);
}
window.notify = notify;

/* ── Dock ──────────────────────────────────────────────────────── */
const DOCK = [
  { id: 'terminal', icon: '🖥️', label: 'Terminal'    },
  { id: 'files',    icon: '📁', label: 'Arquivos'    },
  { id: 'chat',     icon: '🤖', label: 'AssistentIA' },
  { id: 'editor',   icon: '📝', label: 'Editor'      },
];

const dockEl = document.getElementById('dock-inner');
DOCK.forEach(app => {
  const item = document.createElement('div');
  item.className = 'dock-item';
  item.dataset.appid = app.id;
  item.innerHTML = `${app.icon}<span class="dock-tip">${app.label}</span>`;
  item.addEventListener('click', () => openApp(app.id));
  dockEl.appendChild(item);
});

/* ── App Launcher ──────────────────────────────────────────────── */
const LAUNCHER_APPS = [
  { id: 'terminal', icon: '🖥️', label: 'Terminal',    bg: '#11111b' },
  { id: 'files',    icon: '📁', label: 'Arquivos',    bg: '#1a1133' },
  { id: 'chat',     icon: '🤖', label: 'AssistentIA', bg: '#0f1a33' },
  { id: 'editor',   icon: '📝', label: 'Editor',      bg: '#0f2d1a' },
];

const grid = document.getElementById('launcher-grid');
LAUNCHER_APPS.forEach(app => {
  const item = document.createElement('div');
  item.className = 'launcher-item';
  item.innerHTML = `
    <div class="launcher-icon" style="background:${app.bg}">${app.icon}</div>
    <div class="launcher-label">${app.label}</div>`;
  item.addEventListener('click', () => { openApp(app.id); launcher(false); });
  grid.appendChild(item);
});

let _launcherOpen = false;
function launcher(force) {
  _launcherOpen = force !== undefined ? force : !_launcherOpen;
  document.getElementById('app-launcher').classList.toggle('hidden', !_launcherOpen);
  if (_launcherOpen) document.getElementById('launcher-input').focus();
}

document.getElementById('app-menu-btn').addEventListener('click', () => launcher());
document.querySelector('.launcher-backdrop')?.addEventListener('click', () => launcher(false));

document.getElementById('launcher-input').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  document.querySelectorAll('.launcher-item').forEach(el => {
    el.style.display = el.querySelector('.launcher-label').textContent.toLowerCase().includes(q) ? '' : 'none';
  });
});

/* ── Global keyboard shortcuts ─────────────────────────────────── */
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && _launcherOpen) launcher(false);
  if (e.ctrlKey && e.key === 'F2')         launcher();
});

/* ── AI Status probe ───────────────────────────────────────────── */
async function checkBackend() {
  const pill = document.getElementById('ai-status');
  try {
    const r = await fetch(`${API}/api/ping`, { signal: AbortSignal.timeout(3000) });
    if (r.ok) {
      pill.className   = 'status-pill online';
      pill.innerHTML   = '<span class="status-dot"></span> IA';
      pill.title       = 'Backend conectado';
      window._linuxHomeDir = (await r.json()).home;
    } else throw new Error();
  } catch {
    pill.className = 'status-pill offline';
    pill.innerHTML = '<span class="status-dot"></span> Offline';
    pill.title     = 'Backend offline — execute backend/start.sh';
  }
}
checkBackend();
setInterval(checkBackend, 30_000);

/* ── Boot ──────────────────────────────────────────────────────── */
notify('LinuxAI', 'Sistema iniciado. Bem-vindo!');
setTimeout(() => openApp('chat'),     400);
setTimeout(() => openApp('terminal'), 800);
