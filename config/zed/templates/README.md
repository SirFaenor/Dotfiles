# Template di progetto per Zed

Ogni cartella è un template: il suo contenuto viene copiato nella radice del progetto con il task
globale **"Configura progetto da template: <nome>"** (`Ctrl+Shift+P` → "task: spawn").
I file già presenti nel progetto non vengono sovrascritti: il task li elenca.

## laravel-docker

Progetti Laravel con docker compose (servizio PHP `web`, progetto montato in `/var/www/html`),
come quelli nati da base.atrio.

- `.zed/settings.json`: language server PHP (intelephense, phpactor, Laravel LSP), formatter
  php-cs-fixer nel container al salvataggio, Laravel LSP con il php del container.
- `.zed/phpstan-docker.php`: ponte tra phpactor (sull'host) e PHPStan nel container.
- `.zed/tasks.json`: test con artisan, PHPStan su tutto il progetto, shell nel container.
- `.phpactor.json`: PHPStan attivo tramite il ponte, php-cs-fixer di phpactor spento, diagnostiche
  proprie di phpactor spente (non conoscono i metodi magici di Laravel: falsi errori su scope, where…).
- `.mcp.json`: server MCP Laravel Boost per Claude Code, eseguito nel container (serve `laravel/boost`
  installato e il container avviato; di solito è in `.gitignore`, quindi va creato su ogni macchina).

Dopo la copia, il task (`scripts/template-laravel-docker.sh`) configura PHPStan (Larastan) e php-cs-fixer
con `bin/php-quality.sh` di atrioteam/runtimes, scaricato da GitHub (`scripts/runtimes.sh`): pacchetti
mancanti, `phpstan.neon.dist`, `.php-cs-fixer.dist.php`, baseline. Servono i container avviati; senza
docker compose nel progetto va lanciato prima il task "Configura docker del progetto (runtimes)".
Il task si può rilanciare: non sovrascrive nulla.

Da adattare se serve: nome del servizio (`web`, anche in `.mcp.json`), file di configurazione del fixer
(`.php-cs-fixer.dist.php`; con pint il comando diventa `vendor/bin/pint --quiet "$f" >&2`),
`PHPSTAN_DOCKER_SERVICE` / `PHPSTAN_DOCKER_WORKDIR` per il ponte.

Progetti con il codice montato in `/var/www` invece di `/var/www/html` (es. dga.it, con nginx):
in `.zed/phpstan-docker.php` cambiare il default di `$workdir` in `'/var/www'`
(si vede con `docker compose exec -T web pwd`). Formatter e task non vanno toccati: non indicano
una cartella e girano in quella di lavoro del container.

Dopo l'applicazione: `Ctrl+Shift+P` → "editor: restart language server".

Nota: phpactor crea da solo un `.phpactor.json` (PHPStan e php-cs-fixer con il php dell'host)
quando si accettano i suoi suggerimenti; se esiste già, va sostituito con quello del template.
