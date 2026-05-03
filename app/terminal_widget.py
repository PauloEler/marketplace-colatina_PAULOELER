"""
Terminal com execução real de comandos e IA integrada.
  Digite: comando Linux normal
  Digite: ? <pergunta>  para perguntar à IA
  Ctrl+L: limpar tela
"""

import os
import subprocess
from pathlib import Path

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLineEdit, QLabel
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QTextCursor, QTextCharFormat, QColor, QFont

from .ai_worker import AIWorker


class CmdRunner(QThread):
    finished = pyqtSignal(str, str, bool)   # stdout, stderr, is_error

    def __init__(self, cmd: str, cwd: str):
        super().__init__()
        self._cmd = cmd
        self._cwd = cwd

    def run(self):
        try:
            r = subprocess.run(
                self._cmd, shell=True, capture_output=True, text=True,
                cwd=self._cwd, timeout=30,
                env={**os.environ, 'TERM': 'dumb'},
            )
            self.finished.emit(r.stdout, r.stderr, r.returncode != 0)
        except subprocess.TimeoutExpired:
            self.finished.emit('', 'Timeout (30 s)\n', True)
        except Exception as e:
            self.finished.emit('', str(e) + '\n', True)


class TerminalWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._history : list[str] = []
        self._hidx    = -1
        self._cwd     = str(Path.home())
        self._ai_ctx  : list[dict] = []
        self._runner  = None
        self._ai_wk   = None
        self._setup_ui()
        self._print('info',
            'LinuxAI Terminal  —  ? <pergunta> para IA  |  help para ajuda\n\n')

    # ── UI ──────────────────────────────────────────────────────
    def _setup_ui(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.out = QTextEdit()
        self.out.setReadOnly(True)
        self.out.setObjectName('term-out')
        lay.addWidget(self.out)

        row = QWidget()
        row.setObjectName('term-input-row')
        rl  = QHBoxLayout(row)
        rl.setContentsMargins(0, 4, 8, 4)
        rl.setSpacing(0)

        self.ps = QLabel(self._make_ps())
        self.ps.setObjectName('term-ps')

        self.field = QLineEdit()
        self.field.setObjectName('term-field')
        self.field.returnPressed.connect(self._execute)
        self.field.installEventFilter(self)

        rl.addWidget(self.ps)
        rl.addWidget(self.field, 1)
        lay.addWidget(row)

        self.field.setFocus()

    # ── Event filter (history nav + Ctrl+L) ─────────────────────
    def eventFilter(self, obj, event):
        from PyQt6.QtCore import QEvent
        if obj is self.field and event.type() == QEvent.Type.KeyPress:
            k = event.key()
            if k == Qt.Key.Key_Up:
                if self._hidx < len(self._history) - 1:
                    self._hidx += 1
                    self.field.setText(self._history[self._hidx])
                return True
            if k == Qt.Key.Key_Down:
                if self._hidx > 0:
                    self._hidx -= 1
                    self.field.setText(self._history[self._hidx])
                elif self._hidx == 0:
                    self._hidx = -1
                    self.field.clear()
                return True
            if event.modifiers() == Qt.KeyboardModifier.ControlModifier and k == Qt.Key.Key_L:
                self.out.clear()
                return True
        return super().eventFilter(obj, event)

    # ── Command execution ────────────────────────────────────────
    def _execute(self):
        cmd = self.field.text().strip()
        self.field.clear()
        if not cmd:
            return

        self._history.insert(0, cmd)
        self._hidx = -1

        self._print('prompt', self._make_ps() + cmd + '\n')

        if cmd == 'help':
            self._print('info',
                '? <texto>   — perguntar para a IA\n'
                'clear       — limpar terminal (ou Ctrl+L)\n'
                'Todo comando Linux normal é executado.\n\n')
            return

        if cmd == 'clear':
            self.out.clear()
            return

        if cmd == '?' or cmd.startswith('? '):
            self._ask_ai(cmd[2:].strip() or 'Como posso usar o terminal?')
            return

        if cmd == 'cd' or cmd.startswith('cd ') or cmd.startswith('cd\t'):
            self._cd(cmd[2:].strip())
            return

        self._set_busy(True)
        self._runner = CmdRunner(cmd, self._cwd)
        self._runner.finished.connect(self._on_cmd_done)
        self._runner.start()

    def _cd(self, target: str):
        if not target or target == '~':
            target = str(Path.home())
        elif not target.startswith('/'):
            target = os.path.join(self._cwd, target)
        target = os.path.normpath(target)
        if os.path.isdir(target):
            self._cwd = target
            self.ps.setText(self._make_ps())
        else:
            self._print('err', f'cd: {target}: No such file or directory\n\n')

    def _on_cmd_done(self, stdout: str, stderr: str, is_err: bool):
        if stdout: self._print('out',  stdout)
        if stderr: self._print('err',  stderr)
        if stdout or stderr: self._print('out', '')
        self.ps.setText(self._make_ps())
        self._set_busy(False)

    # ── AI ───────────────────────────────────────────────────────
    def _ask_ai(self, query: str):
        self._print('ai_tag', '🤖 IA…\n')
        self._ai_ctx.append({'role': 'user', 'content': query})
        self._set_busy(True)
        self._ai_cursor_start()

        self._ai_wk = AIWorker(
            messages=self._ai_ctx,
            system=(
                'Você é um assistente de terminal Linux embutido. '
                'Responda em português, de forma direta e concisa. '
                'Use `backticks` para comandos. Sem markdown excessivo.'
            ),
        )
        self._ai_wk.chunk.connect(self._on_ai_chunk)
        self._ai_wk.done.connect(self._on_ai_done)
        self._ai_wk.error.connect(lambda e: self._print('err', f'Erro IA: {e}\n'))
        self._ai_wk.start()

    def _ai_cursor_start(self):
        c = self.out.textCursor()
        c.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor('#89b4fa'))
        c.setCharFormat(fmt)
        self.out.setTextCursor(c)

    def _on_ai_chunk(self, text: str):
        c = self.out.textCursor()
        c.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor('#89b4fa'))
        c.setCharFormat(fmt)
        c.insertText(text)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def _on_ai_done(self, full: str):
        self._ai_ctx.append({'role': 'assistant', 'content': full})
        self._print('out', '\n')
        self._set_busy(False)
        self._ai_wk = None

    # ── Helpers ──────────────────────────────────────────────────
    def _set_busy(self, busy: bool):
        self.field.setEnabled(not busy)
        if not busy:
            self.field.setFocus()

    def _print(self, kind: str, text: str):
        colors = {
            'prompt':  '#cba6f7',
            'out':     '#a6adc8',
            'err':     '#f38ba8',
            'info':    '#f9e2af',
            'ai_tag':  '#89b4fa',
        }
        c = self.out.textCursor()
        c.movePosition(QTextCursor.MoveOperation.End)
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(colors.get(kind, '#cdd6f4')))
        c.setCharFormat(fmt)
        c.insertText(text)
        self.out.setTextCursor(c)
        self.out.ensureCursorVisible()

    def _make_ps(self) -> str:
        home = str(Path.home())
        d = self._cwd.replace(home, '~') if self._cwd.startswith(home) else self._cwd
        return f'{d} $ '
