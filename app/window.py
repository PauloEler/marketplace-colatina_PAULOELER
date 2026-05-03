"""
Janela principal — LinuxAI Desktop
Layout: top bar | [sidebar arquivos | tabs(terminal · chat · editor)]
"""

import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QSplitter, QLabel,
)
from PyQt6.QtCore import Qt, QTimer

from .terminal_widget import TerminalWidget
from .chat_widget     import ChatWidget
from .files_widget    import FilesWidget
from .editor_widget   import EditorWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('LinuxAI')
        self.resize(1280, 780)
        self._build_ui()
        self._start_clock()

    # ── Build UI ─────────────────────────────────────────────────
    def _build_ui(self):
        root = QWidget()
        vl   = QVBoxLayout(root)
        vl.setContentsMargins(0, 0, 0, 0)
        vl.setSpacing(0)

        vl.addWidget(self._make_topbar())

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Sidebar — file browser
        self.files = FilesWidget()
        splitter.addWidget(self.files)

        # Main tabs
        self.tabs     = QTabWidget()
        self.terminal = TerminalWidget()
        self.chat     = ChatWidget()
        self.editor   = EditorWidget()

        self.tabs.addTab(self.terminal, '🖥  Terminal')
        self.tabs.addTab(self.chat,     '🤖  AssistentIA')
        self.tabs.addTab(self.editor,   '📝  Editor')

        splitter.addWidget(self.tabs)
        splitter.setSizes([220, 1060])
        splitter.setChildrenCollapsible(False)

        vl.addWidget(splitter)
        self.setCentralWidget(root)

        # Wire file-open signal
        self.files.file_opened.connect(self._open_in_editor)

        self.statusBar().showMessage('LinuxAI iniciado  —  ANTHROPIC_API_KEY necessária para IA')

    # ── Top bar ──────────────────────────────────────────────────
    def _make_topbar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName('topbar')
        bar.setFixedHeight(36)

        hl = QHBoxLayout(bar)
        hl.setContentsMargins(12, 0, 12, 0)

        title = QLabel('LinuxAI')
        title.setObjectName('app-title')

        self.clock_lbl = QLabel()
        self.clock_lbl.setObjectName('clock-label')

        hl.addWidget(title)
        hl.addStretch()
        hl.addWidget(self.clock_lbl)
        return bar

    # ── Clock ────────────────────────────────────────────────────
    def _start_clock(self):
        self._tick()
        t = QTimer(self)
        t.timeout.connect(self._tick)
        t.start(15_000)

    def _tick(self):
        now  = datetime.datetime.now()
        days = ['Dom','Seg','Ter','Qua','Qui','Sex','Sáb']
        mons = ['Jan','Fev','Mar','Abr','Mai','Jun','Jul','Ago','Set','Out','Nov','Dez']
        self.clock_lbl.setText(
            f"{now.strftime('%H:%M')}  {days[now.weekday()]} {now.day} {mons[now.month-1]}"
        )

    # ── Slots ────────────────────────────────────────────────────
    def _open_in_editor(self, path: str):
        self.editor.load_file(path)
        self.tabs.setCurrentWidget(self.editor)
        self.statusBar().showMessage(f'Aberto: {path}')
