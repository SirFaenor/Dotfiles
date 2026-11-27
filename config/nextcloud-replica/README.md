# nextcloud-replica

Replica del Nextcloud remoto (Hetzner Storage Share, utente `manu`) sul disco esterno **Storage 6**, tramite `rclone sync` su WebDAV.

Parte **automaticamente quando il disco viene collegato** e montato; si può lanciare anche a mano.

## File

| Nel repo | Symlink | Cosa fa |
|---|---|---|
| `home/.local/bin/nextcloud-replica` | `~/.local/bin/nextcloud-replica` | script di replica |
| `home/.config/systemd/user/nextcloud-replica.service` | `~/.config/systemd/user/` | servizio utente agganciato al mount del disco |
| `config/nextcloud-replica/exclude.txt` | — (letto direttamente dal repo) | cartelle/pattern esclusi |

I symlink e l'abilitazione del servizio sono in `bin/setup`.

## Struttura sul disco

```
/media/sirfaenor/Storage 6/Nextcloud_Replica/
├── mirror/            copia speculare del server
├── _versions/<data>/  file cancellati o sovrascritti sul server in quel run
└── _logs/<data>.log   log completo di rclone
```

Quello che sparisce o cambia sul server non viene perso: finisce in `_versions/`. Le cartelle vuote in `_versions/` vengono rimosse; quelle vecchie si possono cancellare a mano quando non servono più.

## Come lanciarlo

**Automatico:** collega il disco. Arriva una notifica all'avvio e una alla fine.

**A mano, in background** (consigliato per giri lunghi: sopravvive alla chiusura del terminale, gira a bassa priorità, si ferma pulito se il disco viene scollegato):

```sh
systemctl --user start nextcloud-replica
```

**A mano, nel terminale** (si interrompe chiudendo il terminale):

```sh
nextcloud-replica              # replica vera
nextcloud-replica --dry-run    # mostra cosa farebbe, senza scrivere nulla
```

Gli argomenti extra vengono passati a rclone (es. `--dry-run`, `--bwlimit 5M`).

## Controllare l'avanzamento

```sh
nextcloud-replica --status
```

Mostra se è in corso, l'ultimo log, l'ultima riga di avanzamento (`12 GiB / 56 GiB, 22%, 8 MiB/s, ETA 1h28m`, aggiornata ogni minuto) e il numero di errori. Stampa anche il comando `tail -f` per seguire il log dal vivo.

Altri comandi utili:

```sh
systemctl --user status nextcloud-replica    # stato del servizio
journalctl --user -u nextcloud-replica       # avvii, esiti, errori
systemctl --user stop nextcloud-replica      # interrompe la replica
```

Interrompere o scollegare il disco a metà non fa danni: al giro successivo rclone riprende dai file mancanti.

## Esclusioni

Si modificano in `exclude.txt` (sintassi filtri rclone, una regola per riga):

```
/Cartella/**        cartella di primo livello
/Cartella/Sotto/**  sottocartella
node_modules/**     cartella con questo nome a qualunque profondità
*.tmp               pattern ovunque
```

Verificare l'effetto con `nextcloud-replica --dry-run`. Quello che è già sul disco e viene escluso dopo **non** viene cancellato: resta lì, non più aggiornato.

`/Foto - Memorie/**` è escluso solo temporaneamente per alleggerire il primo giro (~344 GiB): togliere la riga per includerlo.

## Setup su una nuova macchina

1. `sudo apt install rclone`
2. Su Nextcloud → Impostazioni → Sicurezza: creare una **password per app**.
3. Creare il remote (la password viene salvata offuscata in `~/.config/rclone/rclone.conf`, fuori dal repo):
   ```sh
   rclone config create nextcloud webdav \
     url=https://nx27355.your-storageshare.de/remote.php/dav/files/manu/ \
     vendor=nextcloud user=manu pass=PASSWORD_APP --obscure
   ```
4. Lanciare `bin/setup` (crea i symlink e abilita il servizio).
5. Sul disco deve esistere la cartella `Nextcloud_Replica/`: lo script si rifiuta di partire senza, per non scrivere mai sul disco interno se il disco non è montato.

## Note

- Il servizio è agganciato alla unit di mount `media-sirfaenor-Storage\x206.mount`: se il disco cambia etichetta o punto di mount vanno aggiornati `MOUNTPOINT` nello script e i nomi della unit nel `.service`.
- Il client desktop Nextcloud usa la sincronizzazione selettiva e non scarica tutto; la replica invece legge direttamente dal server, quindi include anche ciò che il client salta.
