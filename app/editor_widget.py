"""
Editor de texto simples com suporte a Ctrl+S, Tab→espaços
e barra de status com info de linha/coluna.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QPlainTextEdit, QLabel, QPushButton, QFileDialog,
)
from PyQt6.QtCore import Qt


class EditorWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._path     : str | None = None
        self._modified = False
        self._setup_ui()
        self._update_status()

    # ── UI ──────────────────────────────────────────────────────
    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Toolbar
        tb  = QWidget()
        tb.setObjectName('editor-toolbar')
        tb.setFixedHeight(36)
        tbl = QHBoxLayout(tb)
        tbl.setContentsMargins(8, 4, 8, 4)
        tbl.setSpacing(6)

        for label, slot in [('Novo', self._new), ('Abrir', self._open), ('Salvar', self._save)]:
            b = QPushButton(label)
            b.clicked.connect(slot)
            tbl.addWidget(b)

        self.fname = QLabel('sem título')
        self.fname.setObjectName('editor-filename')
        tbl.addWidget(self.fname, 1)
        lay.addWidget(tb)

        # Editor
        self.area = QPlainTextEdit()
        self.area.setObjectName('editor-area')
        self.area.setTabStopDistance(28.0)
        self.area.textChanged.connect(self._on_change)
        self.area.cursorPositionChanged.connect(self._update_status)
        lay.addWidget(self.area)

        # Status bar
        self.status = QLabel()
        self.status.setObjectName('editor-status')
        self.status.setFixedHeight(22)
        lay.addWidget(self.status)

    # ── Key shortcuts ────────────────────────────────────────────
    def keyPressEvent(self, e):
        if e.modifiers() == Qt.KeyboardModifier.ControlModifier:
            if e.key() == Qt.Key.Key_S:
                self._save(); return
        super().keyPressEvent(e)

    # ── Public API (called by main window) ───────────────────────
    def load_file(self, path: str):
        try:
            with open(path, encoding='utf-8', errors='replace') as f:
                self.area.setPlainText(f.read())
            self._path     = path
            self._modified = False
            self.fname.setText(path.split('/')[-1])
            self._update_status('Carregado')
        except Exception as e:
            self._update_status(f'Erro: {e}')

    # ── Actions ──────────────────────────────────────────────────
    def _new(self):
        self.area.clear()
        self._path     = None
        self._modified = False
        self.fname.setText('sem título')
        self._update_status()

    def _open(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Abrir arquivo')
        if path:
            self.load_file(path)

    def _save(self):
        if not self._path:
            path, _ = QFileDialog.getSaveFileName(self, 'Salvar arquivo')
            if not path:
                return
            self._path = path
            self.fname.setText(path.split('/')[-1])
        try:
            with open(self._path, 'w', encoding='utf-8') as f:
                f.write(self.area.toPlainText())
            self._modified = False
            self._update_status('Salvo ✓')
        except Exception as e:
            self._update_status(f'Erro: {e}')

    def _on_change(self):
        self._modified = True
        self._update_status()

    def _update_status(self, msg: str = ''):
        cur   = self.area.textCursor()
        line  = cur.blockNumber() + 1
        col   = cur.columnNumber() + 1
        chars = len(self.area.toPlainText())
        state = msg or ('● Modificado' if self._modified else 'Pronto')
        self.status.setText(f'  {state}   Ln {line}, Col {col}   {chars} chars')
