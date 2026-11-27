<?php
/*
 * Ponte tra phpactor (che gira sull'host) e PHPStan nel container docker del progetto.
 *
 * phpactor lancia "php <bin> analyse ..." con i percorsi dell'host: impostando questo file
 * come "language_server_phpstan.bin", la chiamata viene girata a
 * "docker compose exec -T <servizio> vendor/bin/phpstan ..." con i percorsi del container.
 * Il file temporaneo con il buffer non salvato (--tmp-file) viene copiato nel container via stdin.
 *
 * Variabili d'ambiente (facoltative):
 *   PHPSTAN_DOCKER_SERVICE  servizio docker compose con PHP (default: web)
 *   PHPSTAN_DOCKER_WORKDIR  cartella del progetto nel container (default: /var/www/html)
 *
 * Non usa l'autoload del progetto: gira anche con un php dell'host più vecchio di quello richiesto.
 */

$service = getenv('PHPSTAN_DOCKER_SERVICE') ?: 'web';
$workdir = rtrim(getenv('PHPSTAN_DOCKER_WORKDIR') ?: '/var/www/html', '/');
$root = rtrim(getcwd(), '/'); // phpactor esegue PHPStan dalla radice del progetto

// percorso dell'host -> percorso nel container
$toContainer = function (string $path) use ($root, $workdir): string {
    return str_starts_with($path, $root . '/') ? $workdir . substr($path, strlen($root)) : $path;
};

$args = array_slice($argv, 1);
$tmpContent = null;

foreach ($args as $i => $arg) {
    if (str_starts_with($arg, '--tmp-file=')) {
        $tmpContent = (string) @file_get_contents(substr($arg, strlen('--tmp-file=')));
        $args[$i] = '--tmp-file=$TMPFILE'; // creato nel container, v. sotto
    } elseif (str_starts_with($arg, '--instead-of=')) {
        $args[$i] = '--instead-of=' . $toContainer(substr($arg, strlen('--instead-of=')));
    } elseif (str_starts_with($arg, '--configuration=')) {
        $args[$i] = '--configuration=' . $toContainer(substr($arg, strlen('--configuration=')));
    } elseif (str_starts_with($arg, '/')) {
        $args[$i] = $toContainer($arg);
    }
}

// comando nel container; $TMPFILE resta da espandere alla shell del container
$quoted = array_map(
    fn ($a) => str_contains($a, '$TMPFILE') ? '"' . $a . '"' : escapeshellarg($a),
    $args
);
$phpstan = 'vendor/bin/phpstan ' . implode(' ', $quoted);

$script = $tmpContent === null
    ? 'exec ' . $phpstan
    : 'TMPFILE=$(mktemp --suffix=.php) && trap \'rm -f "$TMPFILE"\' EXIT && cat > "$TMPFILE" && ' . $phpstan;

$cmd = ['docker', 'compose', 'exec', '-T', '-w', $workdir, $service, 'sh', '-c', $script];

$process = proc_open($cmd, [0 => ['pipe', 'r'], 1 => STDOUT, 2 => STDERR], $pipes, $root);
if (!is_resource($process)) {
    fwrite(STDERR, "phpstan-docker: impossibile eseguire docker compose\n");
    exit(2);
}
fwrite($pipes[0], $tmpContent ?? '');
fclose($pipes[0]);

exit(proc_close($process));
