"""
Worker thread para streaming de respostas Claude.
Emite sinais chunk(str) e done(str) — nunca bloqueia a UI.
"""

from PyQt6.QtCore import QThread, pyqtSignal
import anthropic


class AIWorker(QThread):
    chunk = pyqtSignal(str)   # texto parcial
    done  = pyqtSignal(str)   # texto completo ao finalizar
    error = pyqtSignal(str)

    def __init__(self, messages: list, system: str,
                 model: str = 'claude-sonnet-4-6', max_tokens: int = 2048):
        super().__init__()
        self._messages   = messages
        self._system     = system
        self._model      = model
        self._max_tokens = max_tokens

    def run(self):
        client = anthropic.Anthropic()
        full   = ''
        try:
            with client.messages.stream(
                model=self._model,
                max_tokens=self._max_tokens,
                system=self._system,
                messages=self._messages,
            ) as stream:
                for text in stream.text_stream:
                    full += text
                    self.chunk.emit(text)
            self.done.emit(full)
        except Exception as e:
            self.error.emit(str(e))
            self.done.emit(full)
