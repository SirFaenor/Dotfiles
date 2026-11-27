"""
Crea un file .sublime-project da un template e lo apre nella finestra corrente.

Template: ~/Dotfiles/config/sublime-text/templates/*.sublime-project
Segnaposto sostituiti:
- ${folder}: percorso assoluto della cartella aperta
- ${color}:  colore di progetto (da peacock.color in .vscode/settings.json,
             altrimenti uno a caso dalla palette)

Il progetto viene salvato nella cartella indicata dal setting "projects_dir"
(Preferences), di default ~/Progetti/Config/Sublime Projects, con il nome
della cartella aperta.
"""
import json
import os
import random

import sublime
import sublime_plugin

TEMPLATES_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "templates")
DEFAULT_PROJECTS_DIR = "~/Progetti/Config/Sublime Projects"
PALETTE = ["#d234be", "#1a73e8", "#0f9d58", "#f4511e", "#8e24aa", "#00897b", "#e53935", "#fb8c00"]


def _templates():
    if not os.path.isdir(TEMPLATES_DIR):
        return []
    return sorted(f[:-len(".sublime-project")] for f in os.listdir(TEMPLATES_DIR)
                  if f.endswith(".sublime-project"))


def _vscode_color(folder):
    path = os.path.join(folder, ".vscode", "settings.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            color = sublime.decode_value(f.read()).get("peacock.color")
    except Exception:
        return None
    return color if isinstance(color, str) and color.startswith("#") and len(color) == 7 else None


class ProjectFromTemplateCommand(sublime_plugin.WindowCommand):

    def run(self):
        if self.window.project_file_name():
            sublime.status_message("Questa finestra ha già un progetto: {}".format(
                os.path.basename(self.window.project_file_name())))
            return

        folders = self.window.folders()
        if not folders:
            sublime.error_message("Apri prima una cartella (File → Open Folder).")
            return
        self.folder = folders[0]

        projects_dir = os.path.expanduser(
            sublime.load_settings("Preferences.sublime-settings").get("projects_dir", DEFAULT_PROJECTS_DIR))
        self.target = os.path.join(projects_dir, os.path.basename(self.folder) + ".sublime-project")

        if os.path.exists(self.target):
            # progetto già creato in passato: lo apre e basta
            self._open()
            return

        self.templates = _templates()
        if not self.templates:
            sublime.error_message("Nessun template in {}".format(os.path.realpath(TEMPLATES_DIR)))
            return
        if len(self.templates) == 1:
            self._create(0)
        else:
            self.window.show_quick_panel(self.templates, self._create,
                                         placeholder="Template per {}".format(os.path.basename(self.folder)))

    def _create(self, index):
        if index < 0:
            return
        with open(os.path.join(TEMPLATES_DIR, self.templates[index] + ".sublime-project"), encoding="utf-8") as f:
            content = f.read()

        color = _vscode_color(self.folder) or random.choice(PALETTE)
        # json.dumps per inserire il percorso in modo sicuro dentro una stringa JSON
        content = content.replace("${folder}", json.dumps(self.folder)[1:-1]).replace("${color}", color)
        sublime.decode_value(content)  # verifica che il risultato sia valido

        os.makedirs(os.path.dirname(self.target), exist_ok=True)
        with open(self.target, "w", encoding="utf-8") as f:
            f.write(content)
        self._open()

    def _open(self):
        self.window.run_command("open_project_or_workspace", {"file": self.target, "new_window": False})
