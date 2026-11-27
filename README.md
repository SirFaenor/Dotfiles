# Dotfiles

Configurazione personale per Ubuntu (GNOME) con zsh/Oh My Zsh, editor (Zed, Sublime Text, VS Code), Firefox e Claude Code.

## Installazione

```bash
git clone <url-di-questo-repo> ~/Dotfiles
~/Dotfiles/bin/setup
```

`bin/setup` installa Oh My Zsh, imposta zsh come shell predefinita e crea i link simbolici dalla home verso i file del repo. Si può rilanciare senza problemi per aggiornare i link.

Il repo deve stare in `~/Dotfiles`: diversi file usano questo percorso.

## Struttura

| Cartella | Contenuto |
|---|---|
| `bin/` | `setup`, lo script di installazione |
| `home/` | file della home: `.zshrc`, `.bashrc`, `.bash_aliases`, `.functions`, script in `.local/bin`, unit systemd utente, launcher, estensione GNOME |
| `config/` | configurazioni delle applicazioni (Zed, Sublime Text, VS Code, Firefox, GNOME, Solaar, Claude Code, …), ognuna con il suo README dove serve |
| `Scripts/` | script di utilità per il sistema (scala del testo, wallpaper, fix hardware, pulizia Docker, …) |
| `ubuntu/` | appunti di configurazione di Ubuntu 24.04 |

## Dotfiles privati

Questo repo è pubblico, quindi non contiene niente che riguardi clienti, progetti o server: alias verso le cartelle dei progetti, variabili d'ambiente, host, istruzioni e memorie di Claude Code legate al lavoro.

Quelle configurazioni stanno in un repo **privato** separato, clonato in `~/Dotfiles-private`:

```
~/Dotfiles-private/
├── shell/
│   ├── .aliases      # alias e `source` privati
│   ├── .exports      # variabili d'ambiente (facoltativo)
│   └── .functions    # funzioni shell (facoltativo)
└── claude/
    ├── CLAUDE.md     # istruzioni globali di Claude Code
    └── memory/       # memorie globali di Claude Code
```

Come vengono usati:

- **Shell:** `home/.zshrc` e `home/.bashrc` caricano prima i file pubblici (`.bash_aliases`, `.functions`) e poi `~/Dotfiles-private/shell/.{exports,aliases,functions}`. I file privati vengono dopo, quindi possono sovrascrivere quelli pubblici. Quelli mancanti vengono ignorati.
- **Claude Code:** `bin/setup` collega `~/.claude/CLAUDE.md` e `~/.claude/memory` alla cartella `claude/` del repo privato.
- **Senza il repo privato** tutto funziona lo stesso: la shell parte senza errori e `bin/setup` mostra solo un avviso.

### Cosa va nel repo privato

Prima di aggiungere qualcosa a questo repo, chiedersi se è pubblicabile. Va in `~/Dotfiles-private`:

- alias e percorsi che contengono nomi di clienti o progetti;
- host, IP, utenti SSH, URL interni;
- istruzioni o memorie di Claude Code che descrivono progetti o infrastrutture.

Password, token e chiavi **non vanno in nessuno dei due repo**: restano nel password manager o nei file locali delle singole applicazioni (`~/.ssh`, `.env`, `rclone.conf`, …).

### Attenzione: Zed

`~/.config/zed` è un link a `config/zed`, e Zed salva da solo alcune informazioni in `settings.json`: per esempio le connessioni SSH vanno in `ssh_connections`. Prima di ogni commit conviene controllare il diff di quel file.
