"""
Colore di progetto per le finestre di Sublime Text (simile a Peacock di VS Code).

Nel file .sublime-project, sotto "settings":

    "project_color": "#d234be"

Il plugin genera una variante dello schema di colori attivo (anche con
"color_scheme": "auto", seguendo chiaro/scuro) con il colore di progetto
applicato a margine sinistro, riga corrente, cursore e accento, e la usa
solo per le viste di quel progetto.

Gli schemi generati stanno in Packages/User/ProjectColor/ (esclusi da git).
"""
import colorsys
import os
import re

import sublime
import sublime_plugin

SETTING = "project_color"
APPLIED = "project_color_applied"
OUT_DIR = "ProjectColor"
# da incrementare quando cambiano i colori generati, per rigenerare gli schemi
VERSION = 2
POLL_MS = 2000

HEX_RE = re.compile(r"^#([0-9a-fA-F]{6})$")

_last_style = None
_running = False


def _hex_to_rgb(value):
    value = value.lstrip("#")[:6]
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _mix(color, background, amount):
    """Mescola color su background; amount = quota del colore (0..1)."""
    c, b = _hex_to_rgb(color), _hex_to_rgb(background)
    return "#{:02x}{:02x}{:02x}".format(*(round(c[i] * amount + b[i] * (1 - amount)) for i in range(3)))


def _base_scheme():
    """Nome del file dello schema globale effettivo (risolve "auto")."""
    prefs = sublime.load_settings("Preferences.sublime-settings")
    scheme = prefs.get("color_scheme", "Mariana.sublime-color-scheme")
    if scheme != "auto":
        return scheme
    try:
        style = sublime.ui_info()["theme"]["style"]
    except Exception:
        style = "light"
    key = "dark_color_scheme" if style == "dark" else "light_color_scheme"
    default = "Mariana.sublime-color-scheme" if style == "dark" else "Breakers.sublime-color-scheme"
    return prefs.get(key, default)


def _find_resource(scheme):
    if scheme.startswith("Packages/"):
        return scheme
    name = os.path.basename(scheme)
    found = [r for r in sublime.find_resources(name)
             if "/{}/".format(OUT_DIR) not in r and not r.startswith("Packages/User/")]
    return found[0] if found else None


def _generate(base_scheme, color):
    """Crea (se serve) lo schema derivato e ne restituisce il percorso risorsa."""
    base_name = os.path.splitext(os.path.basename(base_scheme))[0]
    file_name = "{} ({} v{}).sublime-color-scheme".format(base_name, color.lstrip("#").lower(), VERSION)
    resource = "Packages/User/{}/{}".format(OUT_DIR, file_name)
    path = os.path.join(sublime.packages_path(), "User", OUT_DIR, file_name)
    if os.path.isfile(path):
        return resource

    source = _find_resource(base_scheme)
    if not source or not source.endswith(".sublime-color-scheme"):
        print("[project_color] schema non supportato: {}".format(base_scheme))
        return None

    data = sublime.decode_value(sublime.load_resource(source))
    background = _resolve_background(data)

    data["name"] = "{} ({})".format(data.get("name", base_name), color)
    g = data.setdefault("globals", {})
    g["gutter"] = _mix(color, background, 0.18)
    g["line_highlight"] = _mix(color, background, 0.10)
    g["selection"] = _mix(color, background, 0.25)
    g["selection_border"] = _mix(color, background, 0.25)
    g["gutter_foreground_highlight"] = color
    g["caret"] = color
    g["accent"] = color

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(sublime.encode_value(data, True))
    return resource


def _resolve_background(data):
    """Sfondo dello schema in esadecimale (segue i rimandi a var())."""
    variables = data.get("variables", {})
    value = data.get("globals", {}).get("background", "#ffffff")
    for _ in range(5):
        match = re.match(r"^var\((.+)\)$", value.strip())
        if not match:
            break
        value = variables.get(match.group(1), "#ffffff")
    return _to_hex(value.strip()) or "#ffffff"


def _to_hex(value):
    """Converte #rrggbb[aa], rgb() e hsl() in #rrggbb; None se non riconosciuto."""
    if re.match(r"^#[0-9a-fA-F]{6}", value):
        return value[:7]
    if re.match(r"^#[0-9a-fA-F]{3}$", value):
        return "#" + "".join(ch * 2 for ch in value[1:])
    nums = [float(n) for n in re.findall(r"[\d.]+", value)]
    if value.startswith("rgb") and len(nums) >= 3:
        return "#{:02x}{:02x}{:02x}".format(*(int(n) for n in nums[:3]))
    if value.startswith("hsl") and len(nums) >= 3:
        r, g, b = colorsys.hls_to_rgb(nums[0] / 360, nums[2] / 100, nums[1] / 100)
        return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))
    return None


def _apply(view):
    # solo viste di editor: terminali Terminus, chat di TermMate, diff e
    # altre viste interne (scratch) hanno un proprio schema, non toccarle
    if (view.is_scratch()
            or view.settings().get("terminus_view")
            or view.settings().get("chatview_chat")):
        # ripulisce le chat colorate in precedenza (i terminali no: il loro
        # color_scheme è quello di Terminus, si sistemano riaprendoli)
        if view.settings().get(APPLIED) and not view.settings().get("terminus_view"):
            view.settings().erase("color_scheme")
            view.settings().erase(APPLIED)
        return

    color = view.settings().get(SETTING)
    if not color or not HEX_RE.match(color):
        if view.settings().get(APPLIED):
            view.settings().erase("color_scheme")
            view.settings().erase(APPLIED)
        return

    resource = _generate(_base_scheme(), color)
    if not resource or view.settings().get(APPLIED) == resource:
        return

    def set_scheme():
        view.settings().set("color_scheme", resource)
        view.settings().set(APPLIED, resource)

    # attesa breve perché Sublime registri il file appena creato
    sublime.set_timeout(set_scheme, 300)


def _apply_all():
    for window in sublime.windows():
        for view in window.views():
            _apply(view)


def _poll():
    global _last_style
    if not _running:
        return
    try:
        style = sublime.ui_info()["theme"]["style"]
    except Exception:
        style = None
    if style and style != _last_style:
        _last_style = style
        _apply_all()
    sublime.set_timeout_async(_poll, POLL_MS)


class ProjectColorListener(sublime_plugin.EventListener):

    def on_activated_async(self, view):
        _apply(view)

    def on_load_async(self, view):
        _apply(view)


def plugin_loaded():
    global _running
    _running = True
    sublime.set_timeout_async(_poll, 0)


def plugin_unloaded():
    global _running
    _running = False
