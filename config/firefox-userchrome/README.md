# firefox-userchrome

`userChrome.css` per l'interfaccia di Firefox.

| Nel repo | Symlink | Cosa fa |
|---|---|---|
| `userChrome.css` | `~/.mozilla/firefox/<profilo predefinito>/chrome/userChrome.css` | personalizzazioni CSS dell'interfaccia |

Il symlink è in `bin/setup`. Il profilo predefinito viene letto da `~/.mozilla/firefox/installs.ini` (`Default=`).

Firefox carica il file solo se `toolkit.legacyUserProfileCustomizations.stylesheets` è `true` in `about:config`. Le modifiche si vedono dopo il riavvio.

## Contenuto

- **Linea del container più corta**: con le schede verticali e il design Nova, la linea colorata del container sopra la scheda occupa tutta la larghezza quando la sidebar è espansa. Qui resta lunga quanto in modalità compressa (sopra la favicon), in tinta unita senza sfumatura.

## Debug

Per ispezionare l'interfaccia: Strumenti del browser (Ctrl+Shift+Alt+I, richiede `devtools.chrome.enabled` e `devtools.debugger.remote-enabled` in `about:config`). I selettori usano nomi interni di Firefox (`.tab-context-line`, `--tab-collapsed-background-width`, …) verificati su Firefox 160.
