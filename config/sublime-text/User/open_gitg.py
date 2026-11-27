import os
import subprocess

import sublime
import sublime_plugin


class OpenGitgCommand(sublime_plugin.WindowCommand):
    """Apre gitg sul repository del progetto corrente."""

    def run(self):
        path = self._target_dir()
        if not path:
            sublime.status_message("gitg: nessuna cartella di progetto")
            return

        try:
            # gitg installato da Flathub (la versione apt crashava)
            subprocess.Popen(
                ["flatpak", "run", "org.gnome.gitg", path],
                cwd=path,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        except FileNotFoundError:
            sublime.error_message("flatpak non trovato nel PATH")

    def _target_dir(self):
        # prima cartella del progetto; in mancanza, la cartella del file aperto
        folders = self.window.folders()
        if folders:
            return folders[0]
        view = self.window.active_view()
        if view and view.file_name():
            return os.path.dirname(view.file_name())
        return None
