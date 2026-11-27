# Bluloco Light per Sublime Text

Color scheme Bluloco Light per Sublime Text 4, nelle varianti normale e corsivo.

È una conversione del tema [Bluloco Light](https://github.com/uloco/theme-bluloco-light) di **uloco** per VS Code: colori e regole provengono dall'originale, distribuito con licenza LGPL-3.0, che si applica anche a questo pacchetto (vedi `LICENSE`).

## Uso

Copiare (o collegare) la cartella in `Packages/` di Sublime Text e impostare nelle Preferences:

```json
"color_scheme": "Bluloco Light.sublime-color-scheme"
```

oppure, per seguire la modalità chiaro/scuro del sistema:

```json
"color_scheme": "auto",
"light_color_scheme": "Bluloco Light.sublime-color-scheme"
```

## Rigenerare gli schemi

`tools/vscode2sublime.py` converte un tema VS Code in `.sublime-color-scheme`:

```sh
python3 tools/vscode2sublime.py <tema-vscode>.json "Bluloco Light.sublime-color-scheme" "Bluloco Light"
```

I file del tema VS Code si trovano nell'estensione installata, in `~/.vscode/extensions/uloco.theme-bluloco-light-*/themes/`.
