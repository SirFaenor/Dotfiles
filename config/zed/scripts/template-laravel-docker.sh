#!/bin/bash
#
# Configura il progetto corrente con il template di Zed laravel-docker (templates/laravel-docker/),
# poi PHPStan (Larastan) e php-cs-fixer con bin/php-quality.sh di runtimes, perché le
# configurazioni dell'editor li eseguono nel container.
# Usato dal task globale di Zed "Configura progetto da template: laravel-docker".
#
# Uso, dalla root del progetto e nella shell HOST:
#   ~/.config/zed/scripts/template-laravel-docker.sh
#

SRC=~/.config/zed/templates/laravel-docker
SCRIPTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# file del template: copiati solo se mancano
echo "== Template laravel-docker"
(cd "$SRC" && find . -type f) | while read -r f; do
    if [ -e "$f" ]; then
        echo "già presente, non sovrascritto: $f"
    else
        mkdir -p "$(dirname "$f")" && cp "$SRC/$f" "$f" && echo "copiato: $f"
    fi
done

# PHPStan e php-cs-fixer: servono i container avviati
echo
echo "== PHPStan e php-cs-fixer"
if [ ! -f docker-compose.yaml ] && [ ! -f docker-compose.yml ] && [ ! -f compose.yaml ] && [ ! -f compose.yml ]; then
    echo "Nessun docker compose nel progetto: lanciare prima il task \"Configura docker del progetto (runtimes)\","
    echo "avviare i container (docker compose up -d) e rilanciare questo task."
elif ! bash "$SCRIPTS/runtimes.sh" php-quality.sh; then
    echo
    echo "PHPStan e php-cs-fixer non configurati (v. errore sopra): il resto del template è stato applicato,"
    echo "il task si può rilanciare senza problemi."
fi

echo
echo 'Fatto. Ctrl+Shift+P → "editor: restart language server"'
