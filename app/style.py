STYLESHEET = """
/* ── Base ── */
QMainWindow, QWidget {
    background: #1e1e2e;
    color: #cdd6f4;
    font-family: 'Inter', 'Segoe UI', 'Liberation Sans', sans-serif;
    font-size: 13px;
}

/* ── Top bar ── */
#topbar {
    background: #181825;
    border-bottom: 1px solid #313244;
}
#app-title {
    color: #cba6f7;
    font-weight: 600;
    font-size: 14px;
    padding-left: 4px;
}
#clock-label {
    color: #a6adc8;
    font-size: 12px;
    padding-right: 4px;
}

/* ── Sidebar header ── */
#sidebar-header {
    background: #181825;
    color: #7f849c;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    border-bottom: 1px solid #313244;
    padding-left: 10px;
    qproperty-alignment: AlignVCenter;
}

/* ── Tabs ── */
QTabWidget::pane { border: none; background: #1e1e2e; }
QTabBar           { background: #181825; }
QTabBar::tab {
    background: #181825;
    color: #6c7086;
    padding: 8px 22px;
    border: none;
    border-right: 1px solid #313244;
    font-size: 13px;
    min-width: 100px;
}
QTabBar::tab:selected {
    background: #1e1e2e;
    color: #cdd6f4;
    border-bottom: 2px solid #cba6f7;
}
QTabBar::tab:hover:!selected {
    background: #313244;
    color: #cdd6f4;
}

/* ── Terminal ── */
#term-out {
    background: #11111b;
    color: #cdd6f4;
    border: none;
    font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', 'Consolas', monospace;
    font-size: 13px;
    padding: 10px 14px;
}
#term-input-row { background: #11111b; border-top: 1px solid #313244; }
#term-ps {
    color: #cba6f7;
    font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
    font-size: 13px;
    padding-left: 10px;
}
#term-field {
    background: transparent; border: none;
    color: #cdd6f4;
    font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
    font-size: 13px;
    padding: 0 8px 0 0;
}

/* ── Chat ── */
#chat-out {
    background: #1e1e2e;
    color: #cdd6f4;
    border: none;
    font-family: 'Inter', sans-serif;
    font-size: 13px;
    padding: 16px 20px;
}
#chat-input-row {
    background: #181825;
    border-top: 1px solid #313244;
}
#chat-field {
    background: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 6px;
    font-family: 'Inter', sans-serif;
    font-size: 13px;
    padding: 8px 10px;
}
#chat-field:focus { border-color: #cba6f7; }
#send-btn {
    background: #9a6fd8;
    color: white; border: none;
    border-radius: 6px;
    font-weight: 500; font-size: 13px;
}
#send-btn:hover   { background: #cba6f7; }
#send-btn:disabled { background: #45475a; color: #6c7086; }

/* ── Editor ── */
#editor-toolbar {
    background: #181825;
    border-bottom: 1px solid #313244;
}
#editor-area {
    background: #1e1e2e;
    color: #cdd6f4;
    border: none;
    font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace;
    font-size: 13px;
    padding: 14px 18px;
    selection-background-color: #45475a;
}
#editor-filename { color: #a6adc8; font-size: 12px; padding-left: 6px; }
#editor-status {
    background: #9a6fd8;
    color: rgba(255,255,255,.85);
    font-size: 11px;
    padding-left: 10px;
}

/* ── File tree ── */
#file-tree {
    background: #181825;
    color: #cdd6f4;
    border: none;
    border-right: 1px solid #313244;
    font-size: 12px;
}
#file-tree::item           { padding: 3px 0; }
#file-tree::item:hover     { background: #313244; }
#file-tree::item:selected  { background: #45475a; color: #cdd6f4; }

/* ── Buttons (default) ── */
QPushButton {
    background: #45475a; color: #cdd6f4;
    border: none; border-radius: 4px;
    padding: 5px 14px; font-size: 12px;
}
QPushButton:hover   { background: #585b70; }
QPushButton:pressed { background: #313244; }

/* ── Scrollbar ── */
QScrollBar:vertical {
    background: transparent; width: 7px; margin: 0;
}
QScrollBar::handle:vertical {
    background: #45475a; border-radius: 3px; min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: transparent; height: 7px;
}
QScrollBar::handle:horizontal {
    background: #45475a; border-radius: 3px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

/* ── Splitter ── */
QSplitter::handle          { background: #313244; }
QSplitter::handle:horizontal { width: 1px; }
QSplitter::handle:vertical   { height: 1px; }

/* ── Status bar ── */
QStatusBar {
    background: #181825;
    color: #585b70;
    border-top: 1px solid #313244;
    font-size: 11px;
}

/* ── Line edit generic ── */
QLineEdit {
    background: #313244; color: #cdd6f4;
    border: 1px solid #45475a; border-radius: 4px;
    padding: 5px 8px; font-size: 13px;
}
QLineEdit:focus { border-color: #cba6f7; }
"""
