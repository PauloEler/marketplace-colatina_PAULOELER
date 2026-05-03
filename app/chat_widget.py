"""
Chat com IA — streaming em tempo real.
Enter envia, Shift+Enter nova linha.
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton
from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QTextCursor, QTextCharFormat, QColor

from .ai_worker import AIWorker

_SYSTEM = (
    'Você é um assistente pessoal inteligente rodando em um sistema Linux. '
    'Responda em português do Brasil de forma clara, útil e amigável. '
    'Use formatação de texto quando enriquecer a resposta (listas, negrito, código).'
)

_SEP = '\n' + '─' * 52 + '\n\n'


class ChatWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._msgs : list[dict] = []
        self._worker = None
        self._busy   = False
        self._setup_ui()
        self._sys_msg('🤖  Olá! Sou sua IA pessoal. Como posso ajudar?\n\n')

    # ── UI ──────────────────────────────────────────────────────
    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.out = QTextEdit()
        self.out.setReadOnly(True)
        self.out.setObjectName('chat-out')
        lay.addWidget(self.out)

        row = QWidget()
        row.setObjectName('chat-input-row')
        rl  = QHBoxLayout(row)
        rl.setContentsMargins(10, 8, 10, 10)
        rl.setSpacing(8)

        self.field = QTextEdit()
        self.field.setObjectName('chat-field')
        self.field.setFixedHeight(72)
        self.field.setPlaceholderText('Mensagem… (Enter envia, Shift+Enter nova linha)')
        self.field.installEventFilter(self)

        self.btn = QPushButton('Enviar')
        self.btn.setObjectName('send-btn')
        self.btn.setFixedWidth(88)
        self.btn.clicked.connect(self._send)

        rl.addWidget(self.field, 1)
        rl.addWidget(self.btn)
        lay.addWidget(row)

        self.field.setFocus()

    def eventFilter(self, obj, event):
        if obj is self.field and event.type() == QEvent.Type.KeyPress:
            if (event.key() == Qt.Key.Key_Return
                    and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier)):
                self._send()
                return True
        return super().eventFilter(obj, event)

    # ── Send ─────────────────────────────────────────────────────
    def _send(self):
        text = self.field.toPlainText().strip()
        if not text or self._busy:
            return
        self.field.clear()

        self._msgs.append({'role': 'user', 'content': text})
        self._user_msg(text)
        self._ai_header()

        self._busy = True
        self.btn.setEnabled(False)
        self.field.setEnabled(False)

        w = AIWorker(messages=self._msgs, system=_SYSTEM)
        w.chunk.connect(self._on_chunk)
        w.done.connect(self._on_done)
        w.error.connect(lambda e: self._sys_msg(f'Erro: {e}\n'))
        w.start()
        self._worker = w

    def _on_chunk(self, text: str):
        c = self.out.textCursor()
        c.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor('#cdd6f4'))
        c.setCharFormat(fmt)
        c.insertText(text)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def _on_done(self, full: str):
        self._msgs.append({'role': 'assistant', 'content': full})
        self._sep()
        self._busy = False
        self.btn.setEnabled(True)
        self.field.setEnabled(True)
        self.field.setFocus()
        self._worker = None

    # ── Formatting helpers ───────────────────────────────────────
    def _insert(self, text: str, color: str, bold: bool = False):
        c = self.out.textCursor()
        c.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        if bold:
            from PyQt6.QtGui import QFont
            fmt.setFontWeight(QFont.Weight.Bold)
        c.setCharFormat(fmt)
        c.insertText(text)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def _user_msg(self, text: str):
        self._insert('Você: ', '#cba6f7', bold=True)
        self._insert(text + '\n\n', '#cdd6f4')

    def _ai_header(self):
        self._insert('🤖 IA: ', '#89b4fa', bold=True)

    def _sys_msg(self, text: str):
        self._insert(text, '#a6adc8')

    def _sep(self):
        self._insert(_SEP, '#45475a')
