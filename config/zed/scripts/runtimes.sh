#!/bin/bash
#
# Esegue uno script di bin/ del repo atrioteam/runtimes sul progetto corrente, scaricando runtimes
# da GitHub a ogni esecuzione. Usato dai task globali di Zed, es.:
#   docker-config.sh  ambiente docker (web server, php, database)
#   php-quality.sh    PHPStan (Larastan) e php-cs-fixer
#
# Uso, dalla root del progetto e nella shell HOST:
#   ~/.config/zed/scripts/runtimes.sh <script> [argomenti dello script]
# - versione di runtimes (default: master):          RUNTIMES_REF=<branch|tag|commit> ...
# - copia locale di runtimes (per provare modifiche): RUNTIMES_DIR=<percorso> ...
#

set -e

SCRIPT="$1"
shift || true
[[ "$SCRIPT" =~ ^[A-Za-z0-9._-]+\.sh$ ]] || { echo "Uso: $0 <script di bin/ di runtimes> [argomenti]" >&2; exit 1; }

if [ -n "$RUNTIMES_DIR" ]; then
    exec bash "$RUNTIMES_DIR/bin/$SCRIPT" "$@"
fi

RUNTIMES_REPO=atrioteam/runtimes
RUNTIMES_REF="${RUNTIMES_REF:-master}"

# commit corrispondente al ref, per scaricare e indicare nei file generati una versione precisa.
# git ls-remote invece dell'API di GitHub, che senza autenticazione ha un limite di 60 richieste/ora per IP
if [[ "$RUNTIMES_REF" =~ ^[0-9a-f]{40}$ ]]; then
    SHA="$RUNTIMES_REF"
else
    SHA=$(GIT_TERMINAL_PROMPT=0 timeout 15 git ls-remote "https://github.com/$RUNTIMES_REPO.git" \
        "refs/heads/$RUNTIMES_REF" "refs/tags/$RUNTIMES_REF^{}" "refs/tags/$RUNTIMES_REF" 2>/dev/null \
        | head -n1 | cut -f1) || true
fi
if [[ ! "$SHA" =~ ^[0-9a-f]{40}$ ]]; then
    echo "ERRORE: impossibile leggere $RUNTIMES_REPO@$RUNTIMES_REF da GitHub (rete? ref inesistente?)." >&2
    exit 1
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
curl -fsSL --max-time 60 "https://codeload.github.com/$RUNTIMES_REPO/tar.gz/$SHA" \
    | tar -xz -C "$TMP" --strip-components=1 \
    || { echo "ERRORE: download di $RUNTIMES_REPO@$SHA non riuscito" >&2; exit 1; }
[ -f "$TMP/bin/$SCRIPT" ] \
    || { echo "ERRORE: $RUNTIMES_REPO@$RUNTIMES_REF non contiene bin/$SCRIPT" >&2; exit 1; }

echo "runtimes: $RUNTIMES_REPO@${SHA:0:7}"
echo
RUNTIMES_SOURCE="$RUNTIMES_REPO@${SHA:0:7}" bash "$TMP/bin/$SCRIPT" "$@"
