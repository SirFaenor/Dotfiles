"""
Esegue comandi al salvataggio dei file, configurati per progetto.

Configurazione nel file .sublime-project, sotto "settings":

    "run_on_save": [
        {
            "name": "php-cs-fixer",
            "selector": "embedding.php",
            "cmd": "docker compose exec -T web vendor/bin/php-cs-fixer fix /var/www/html/${relative_file}",
            "reload": true
        },
        {
            "name": "PHPStan",
            "selector": "embedding.php",
            "cmd": "docker compose exec -T web vendor/bin/phpstan analyse --error-format=raw --no-progress /var/www/html/${relative_file}",
            "errors": "^(?P<file>[^:]+):(?P<line>\\d+):(?P<message>.*)$",
            "path_prefix": "/var/www/html/"
        }
    ]

Chiavi di ogni comando:
- cmd:         comando shell; variabili ${file}, ${relative_file}, ${project_path}
- selector:    scope base dei file a cui si applica (es. "embedding.php" per PHP)
- reload:      ricarica il file al termine (per i comandi che lo modificano)
- errors:      regex per estrarre gli errori dall'output, con i gruppi
               file (opzionale), line e message; gli errori vengono mostrati
               nell'editor come annotazioni a fine riga
- path_prefix: prefisso da togliere ai percorsi restituiti da "errors"
               (es. il percorso del progetto dentro il container)
- timeout:     secondi prima di interrompere il comando (default 120)

I comandi vengono eseguiti in ordine, nella cartella del progetto che contiene il file
(la cartella in "folders", non quella del file .sublime-project).
"""
import html
import os
import re
import subprocess
import threading

import sublime
import sublime_plugin

SETTING = "run_on_save"
REGION_KEY = "run_on_save_errors"
STATUS_KEY = "run_on_save"

_running = set()
_pending = set()
_lock = threading.Lock()


def _project_path(window, path=None):
    """Cartella del progetto che contiene il file (il .sublime-project può stare altrove)."""
    folders = window.folders()
    if path:
        for folder in folders:
            if path.startswith(folder + os.sep):
                return folder
    return folders[0] if folders else None


def _expand(template, variables):
    for key, value in variables.items():
        template = template.replace("${%s}" % key, value)
    return template


class RunOnSaveListener(sublime_plugin.EventListener):

    def on_post_save_async(self, view):
        window = view.window()
        path = view.file_name()
        if not window or not path:
            return

        commands = view.settings().get(SETTING) or []
        commands = [c for c in commands if self._applies(view, c)]
        if not commands:
            return

        with _lock:
            if view.id() in _running:
                # salvataggio durante un'esecuzione: si ripete una volta alla fine
                _pending.add(view.id())
                return
            _running.add(view.id())

        try:
            while True:
                self._run_all(view, window, path, commands)
                with _lock:
                    if view.id() not in _pending:
                        break
                    _pending.discard(view.id())
        finally:
            with _lock:
                _running.discard(view.id())

    def _applies(self, view, command):
        # il selector si confronta con lo scope base del file (es. "embedding.php"
        # per i file PHP, "text.html.blade" per i Blade), non con il punto 0
        selector = command.get("selector")
        if not selector:
            return True
        base_scope = view.scope_name(0).split()[0] if view.size() else ""
        return sublime.score_selector(base_scope, selector) > 0

    def _run_all(self, view, window, path, commands):
        project_path = _project_path(window, path)
        if not project_path:
            return

        variables = {
            "file": path,
            "relative_file": os.path.relpath(path, project_path),
            "project_path": project_path,
        }

        view.erase_regions(REGION_KEY)
        errors = []
        failed = []

        for command in commands:
            name = command.get("name", "run_on_save")
            view.set_status(STATUS_KEY, "{}…".format(name))
            output, ok = self._execute(_expand(command["cmd"], variables), project_path,
                                       command.get("timeout", 120))
            print("[run_on_save] {}: {} ({})".format(name, "ok" if ok else "errore", variables["relative_file"]))

            if command.get("reload"):
                self._reload(view)

            if command.get("errors"):
                errors += self._parse_errors(command, output, variables["relative_file"], name)
            elif not ok:
                failed.append(name)
                print("[run_on_save] {} fallito:\n{}".format(name, output))

        self._show(view, errors, failed)

    def _execute(self, cmd, cwd, timeout):
        try:
            proc = subprocess.run(
                cmd, shell=True, cwd=cwd, timeout=timeout,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                stdin=subprocess.DEVNULL, universal_newlines=True,
            )
            return proc.stdout + proc.stderr, proc.returncode == 0
        except subprocess.TimeoutExpired:
            return "timeout dopo {}s".format(timeout), False

    def _reload(self, view):
        done = threading.Event()

        def revert():
            if not view.is_dirty():
                view.run_command("revert")
            done.set()

        sublime.set_timeout(revert, 0)
        done.wait(5)

    def _parse_errors(self, command, output, relative_file, name):
        pattern = re.compile(command["errors"], re.MULTILINE)
        prefix = command.get("path_prefix", "")
        errors = []
        for match in pattern.finditer(output):
            groups = match.groupdict()
            file = groups.get("file")
            if file:
                if prefix and file.startswith(prefix):
                    file = file[len(prefix):]
                if os.path.normpath(file) != os.path.normpath(relative_file):
                    continue
            errors.append((int(groups["line"]), "{}: {}".format(name, groups["message"].strip())))
        return errors

    def _show(self, view, errors, failed):
        def apply():
            regions, annotations = [], []
            for line, message in sorted(errors):
                point = view.text_point(max(line - 1, 0), 0)
                regions.append(view.line(point))
                annotations.append(html.escape(message))

            view.add_regions(
                REGION_KEY, regions, scope="region.redish", icon="dot",
                flags=sublime.DRAW_NO_FILL | sublime.DRAW_NO_OUTLINE | sublime.DRAW_SQUIGGLY_UNDERLINE,
                annotations=annotations, annotation_color="#e0556b",
            )

            parts = []
            if errors:
                parts.append("{} errori".format(len(errors)))
            if failed:
                parts.append("fallito: {} (vedi console)".format(", ".join(failed)))
            if parts:
                view.set_status(STATUS_KEY, "⚠ " + " · ".join(parts))
            else:
                view.erase_status(STATUS_KEY)

        sublime.set_timeout(apply, 0)
