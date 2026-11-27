#!/bin/bash
#
# Backup dei file di configurazione non versionati dei progetti in ~/Progetti/dev/www
# (.env, .env.*, .envrc, auth.json, docker/php/php.ini) e dei .git/config, in ~/Progetti/Config/www.
# Mantiene la struttura delle cartelle; i file dei progetti rimossi restano nel backup.
#
# Eseguito ogni giorno alle 17:30 da backup-www-settings.timer (systemd utente), o a mano.

set -eo pipefail

SRC="$HOME/Progetti/dev/www"
DEST="$HOME/Progetti/Config"

[ -d "$SRC" ] || { echo "cartella non trovata: $SRC" >&2; exit 1; }
mkdir -p "$DEST"

# le esclusioni vengono prima di "*/", altrimenti rsync entra comunque nelle cartelle
COPIED=$(rsync -za --prune-empty-dirs \
    --exclude="vendor/" \
    --exclude="node_modules/" \
    --exclude="docker/data/" \
    --exclude=".env.example" \
    --include="*/" \
    --include=".env" \
    --include=".env.*" \
    --include=".envrc" \
    --include="auth.json" \
    --include="docker/php/php.ini" \
    --include=".git/config" \
    --exclude="*" \
    --out-format="%n" \
    "$SRC" "$DEST" | grep -v '/$' || true)

if [ -z "$COPIED" ]; then
    echo "Backup già aggiornato: nessun file copiato."
else
    echo "$COPIED"
    echo "File copiati: $(wc -l <<< "$COPIED")"
fi
