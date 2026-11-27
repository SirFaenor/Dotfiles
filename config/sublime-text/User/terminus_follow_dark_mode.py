import sublime

# Terminus rigenera il tema "adaptive" solo quando cambia il valore di
# "color_scheme": con "auto" il valore non cambia mai, quindi qui si controlla
# lo stile dell'interfaccia e si rigenera il tema quando passa da light a dark
# e viceversa.

POLL_MS = 2000
_last_style = None
_running = False


def _current_style():
    try:
        return sublime.ui_info()["theme"]["style"]
    except Exception:
        return None


def _poll():
    global _last_style
    if not _running:
        return

    style = _current_style()
    if style and style != _last_style:
        if _last_style is not None:
            window = sublime.active_window()
            if window:
                window.run_command("terminus_generate_theme", {"force": True})
        _last_style = style

    sublime.set_timeout_async(_poll, POLL_MS)


def plugin_loaded():
    global _running, _last_style
    _running = True
    _last_style = _current_style()
    sublime.set_timeout_async(_poll, POLL_MS)


def plugin_unloaded():
    global _running
    _running = False
