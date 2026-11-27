import os

import sublime
import sublime_plugin


class SidebarFollowFileListener(sublime_plugin.EventListener):
    """Seleziona nella sidebar il file attivo nell'editor (come "auto reveal" di VS Code)."""

    def on_activated_async(self, view):
        window = view.window()
        path = view.file_name()
        if not window or not path or view.settings().get("is_widget"):
            return
        if not window.is_sidebar_visible():
            return
        # solo file dentro le cartelle del progetto
        if not any(path.startswith(folder + os.sep) for folder in window.folders()):
            return
        window.run_command("reveal_in_side_bar")
