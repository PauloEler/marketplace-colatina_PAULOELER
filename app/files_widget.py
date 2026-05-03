"""
Gerenciador de arquivos — árvore de diretórios nativa do Qt.
Duplo-clique em arquivo emite file_opened(path).
"""

from pathlib import Path

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeView
from PyQt6.QtCore import QDir, pyqtSignal
from PyQt6.QtGui import QFileSystemModel


class FilesWidget(QWidget):
    file_opened = pyqtSignal(str)   # caminho absoluto do arquivo

    def __init__(self):
        super().__init__()
        self.setMinimumWidth(180)
        self._setup_ui()

    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        header = QLabel('  ARQUIVOS')
        header.setObjectName('sidebar-header')
        header.setFixedHeight(30)
        lay.addWidget(header)

        self.model = QFileSystemModel()
        root = str(Path.home())
        self.model.setRootPath(root)
        self.model.setFilter(
            QDir.Filter.AllEntries | QDir.Filter.NoDotAndDotDot
        )

        self.tree = QTreeView()
        self.tree.setObjectName('file-tree')
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(root))
        self.tree.setHeaderHidden(True)
        self.tree.setAnimated(True)
        self.tree.setIndentation(14)

        # Esconde colunas extras (tamanho, tipo, data)
        for col in range(1, self.model.columnCount()):
            self.tree.hideColumn(col)

        self.tree.activated.connect(self._on_activate)
        lay.addWidget(self.tree)

    def _on_activate(self, index):
        path = self.model.filePath(index)
        if not self.model.isDir(index):
            self.file_opened.emit(path)
