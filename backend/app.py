"""
LinuxAI — Backend Flask
Executa comandos, serve arquivos, faz streaming de respostas Claude.
"""

from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import subprocess
import os
import json
from pathlib import Path

import anthropic

app = Flask(__name__)
CORS(app)

client   = anthropic.Anthropic()
HOME_DIR = str(Path.home())
_cwd     = HOME_DIR   # mutable working directory per session


# ── Ping ─────────────────────────────────────────────────────────
@app.get('/api/ping')
def ping():
    return jsonify({'status': 'ok', 'home': HOME_DIR})


# ── Terminal ──────────────────────────────────────────────────────
@app.post('/api/terminal')
def terminal():
    global _cwd
    cmd = (request.json or {}).get('command', '').strip()
    if not cmd:
        return jsonify({'output': '', 'cwd': _cwd, 'error': False})

    # Handle `cd` without a subprocess (it must change _cwd)
    if cmd == 'cd' or cmd.startswith('cd ') or cmd.startswith('cd\t'):
        raw = cmd[2:].strip()
        target = HOME_DIR if (not raw or raw == '~') else (
            os.path.normpath(os.path.join(_cwd, raw)) if not raw.startswith('/') else raw
        )
        if os.path.isdir(target):
            _cwd = target
            return jsonify({'output': '', 'cwd': _cwd, 'error': False})
        return jsonify({'output': f'cd: {target}: No such file or directory\n',
                        'cwd': _cwd, 'error': True})

    try:
        r = subprocess.run(
            cmd, shell=True, capture_output=True, text=True,
            cwd=_cwd, timeout=30,
            env={**os.environ, 'TERM': 'dumb', 'HOME': HOME_DIR},
        )
        out = r.stdout + r.stderr
        return jsonify({'output': out, 'cwd': _cwd, 'error': r.returncode != 0})
    except subprocess.TimeoutExpired:
        return jsonify({'output': 'Timeout (30 s)\n', 'cwd': _cwd, 'error': True})
    except Exception as e:
        return jsonify({'output': str(e) + '\n', 'cwd': _cwd, 'error': True})


# ── File system ────────────────────────────────────────────────────
@app.get('/api/files')
def list_files():
    path = request.args.get('path', '') or HOME_DIR
    try:
        entries = []
        with os.scandir(path) as it:
            for e in sorted(it, key=lambda x: (not x.is_dir(follow_symlinks=False),
                                                x.name.lower())):
                if e.name.startswith('.'):
                    continue
                try:
                    entries.append({
                        'name': e.name,
                        'type': 'dir' if e.is_dir(follow_symlinks=False) else 'file',
                        'size': e.stat().st_size,
                    })
                except OSError:
                    pass
        return jsonify({'path': path, 'entries': entries})
    except PermissionError:
        return jsonify({'path': path, 'entries': [], 'error': 'Permissão negada'})
    except FileNotFoundError:
        return jsonify({'path': HOME_DIR, 'entries': [], 'error': 'Caminho não encontrado'})


@app.get('/api/file/read')
def read_file():
    path = request.args.get('path', '')
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            return jsonify({'content': f.read()})
    except Exception as e:
        return jsonify({'error': str(e)})


@app.post('/api/file/write')
def write_file():
    data    = request.json or {}
    path    = data.get('path', '')
    content = data.get('content', '')
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'error': str(e)})


# ── AI streaming ────────────────────────────────────────────────────
@app.post('/api/ai/stream')
def ai_stream():
    body     = request.json or {}
    messages = body.get('messages', [])
    system   = body.get('system',
        'Você é um assistente pessoal inteligente. '
        'Responda em português do Brasil de forma útil e amigável.')

    def _generate():
        try:
            with client.messages.stream(
                model='claude-sonnet-4-6',
                max_tokens=2048,
                system=system,
                messages=messages,
            ) as stream:
                for chunk in stream.text_stream:
                    yield f'data: {json.dumps({"text": chunk})}\n\n'
            yield 'data: [DONE]\n\n'
        except Exception as e:
            yield f'data: {json.dumps({"text": f"Erro: {e}"})}\n\n'
            yield 'data: [DONE]\n\n'

    return Response(
        _generate(),
        mimetype='text/event-stream',
        headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'},
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000, threaded=True)
