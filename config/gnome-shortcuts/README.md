# gnome-shortcuts

Scorciatoie da tastiera di GNOME modificate rispetto ai valori predefiniti, esportate con `dconf dump`
(che salva solo i valori impostati dall'utente).

| File | Percorso dconf | Contenuto |
|---|---|---|
| `media-keys.dconf` | `/org/gnome/settings-daemon/plugins/media-keys/` | tasti multimediali e scorciatoie personalizzate (Emote) |
| `mutter.dconf` | `/org/gnome/mutter/keybindings/` | cambio modalità schermi, affiancamento finestre |
| `wm.dconf` | `/org/gnome/desktop/wm/keybindings/` | spazi di lavoro, spostamento finestre fra monitor |
| `ibus-emoji.dconf` | `/desktop/ibus/panel/emoji/` | scorciatoia del selettore emoji di IBus |

`bin/setup` li carica con `dconf load`. Le chiavi non presenti nei file restano come sono.

## Scorciatoie

- `Ctrl+Alt+P`: riproduzione/pausa (MPRIS, ad es. Strawberry).
- `Super+P` / tasto Display: cambio modalità schermi. Su Ubuntu il predefinito è `Ctrl+Alt+P`, che va in conflitto
  con la riproduzione: vince mutter e il tasto multimediale non arriva mai.
- `Super+1`…`Super+5`: vai allo spazio di lavoro; `Ctrl+Alt+←/→`: spazio di lavoro precedente/successivo.
- `Shift+Super+frecce`: sposta la finestra sul monitor adiacente.
- Affiancamento a sinistra/destra (`Super+←/→`) disattivato.
- `Super+.`: selettore emoji [Emote](https://snapcraft.io/emote) (scorciatoia personalizzata `emote`). IBus usa di
  default `Super+.` per la sua modalità emoji (la "e" sottolineata) e cattura il tasto: nel repo gli resta solo
  `Super+;`. Emote deve restare sempre in background (al primo avvio parte solo il processo, la finestra appare dal
  secondo), per questo `bin/setup` collega `home/.config/autostart/emote.desktop` in `~/.config/autostart/`.

## Aggiornare i file

Dopo aver cambiato una scorciatoia da Impostazioni (o con `gsettings`), salvarla nel repo:

```
dconf dump /org/gnome/settings-daemon/plugins/media-keys/ > ~/Dotfiles/config/gnome-shortcuts/media-keys.dconf
dconf dump /org/gnome/mutter/keybindings/ > ~/Dotfiles/config/gnome-shortcuts/mutter.dconf
dconf dump /org/gnome/desktop/wm/keybindings/ > ~/Dotfiles/config/gnome-shortcuts/wm.dconf
```

`ibus-emoji.dconf` va aggiornato a mano: `dconf dump /desktop/ibus/panel/emoji/` include anche le emoji preferite.

Il cambio modalità schermi (`switch-monitor`) non compare in Impostazioni → Tastiera: si modifica con `gsettings`
o con dconf Editor (`/org/gnome/mutter/keybindings/switch-monitor`).

## Problemi noti

- **La scorciatoia non ha effetto dopo aver liberato una combinazione**: `gsd-media-keys` non riprova a registrare un
  tasto che era occupato. Reimpostarla (o riavviare `org.gnome.SettingsDaemon.MediaKeys.service` con
  `systemctl --user restart`):
  ```
  gsettings set org.gnome.settings-daemon.plugins.media-keys play "[]"
  gsettings set org.gnome.settings-daemon.plugins.media-keys play "['<Control><Alt>p']"
  ```
- **Scorciatoie personalizzate**: `custom-keybindings` elenca i percorsi (qui `custom-keybindings/emote/`). Se su un'altra macchina ce ne
  sono già, `dconf load` sovrascrive l'elenco con quello del repo.
