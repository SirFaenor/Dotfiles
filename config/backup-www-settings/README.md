# backup-www-settings

Backup dei file di configurazione che git non versiona dei progetti in `~/Progetti/dev/www`,
copiati in `~/Progetti/Config/www` con la stessa struttura di cartelle:

- `.env`, `.env.*` (escluso `.env.example`), `.envrc`
- `auth.json`
- `docker/php/php.ini`
- `.git/config`

Vengono saltati `vendor/`, `node_modules/` e `docker/data/`. I file dei progetti rimossi restano nel backup.

**Attenzione:** il backup contiene password e token, e sta sullo stesso disco dei progetti.

## File

| Nel repo | Symlink | Cosa fa |
|---|---|---|
| `Scripts/backup-www-settings.sh` | — (lanciato direttamente dal repo) | script di backup (rsync) |
| `home/.config/systemd/user/backup-www-settings.service` | `~/.config/systemd/user/` | servizio utente che lancia lo script |
| `home/.config/systemd/user/backup-www-settings.timer` | `~/.config/systemd/user/` | lo lancia ogni giorno alle 17:30 (o al primo avvio, se il pc era spento) |

I symlink e l'abilitazione del timer sono in `bin/setup`.

## Comandi

```sh
systemctl --user start backup-www-settings      # lancia subito (in background)
journalctl --user -u backup-www-settings -e     # esito e file copiati
systemctl --user list-timers backup-www-settings # prossima esecuzione
~/Dotfiles/Scripts/backup-www-settings.sh        # a mano, nel terminale
```
