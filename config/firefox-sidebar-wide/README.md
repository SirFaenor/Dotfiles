# firefox-sidebar-wide

Tiene la sidebar di Firefox (schede verticali, modalità "espandi al passaggio del mouse") **fissata aperta quando la finestra è larga**, ad esempio massimizzata sul monitor ultrawide, e la riporta in "espandi al passaggio" quando la finestra torna stretta (schermo del laptop, finestra affiancata).

Non basta un `userChrome.css`: le etichette delle schede compaiono solo quando è Firefox a espandere la barra, quindi serve uno script privilegiato caricato tramite **autoconfig**.

## File

| Nel repo | Symlink | Cosa fa |
|---|---|---|
| `autoconfig.js` | `/usr/lib/firefox/defaults/pref/autoconfig.js` | abilita autoconfig e indica `mozilla.cfg` |
| `mozilla.cfg` | `/usr/lib/firefox/mozilla.cfg` | la logica (la prima riga è sempre ignorata da Firefox) |

I symlink in `/usr/lib/firefox` richiedono sudo e sono in `bin/setup`. Non fanno parte del pacchetto `firefox`, quindi gli aggiornamenti non li toccano.

## Comportamento

- A ogni ridimensionamento confronta la larghezza della finestra con `MIN_WIDTH` (2000 px CSS, in cima a `mozilla.cfg`).
- Sopra soglia fissa la sidebar aperta (come il click sul pulsante sidebar della toolbar); sotto soglia la rimette in "espandi al passaggio".
- Agisce solo quando la finestra attraversa la soglia: un'apertura o chiusura manuale resta valida finché la finestra non cambia categoria.
- Non fa nulla se `sidebar.visibility` non è `expand-on-hover` o se la sidebar è nascosta.

Dopo ogni modifica a `mozilla.cfg` va riavviato Firefox.

## Note

- Usa API interne di Firefox (`SidebarController`, `toggleExpandOnHover`, …) verificate su Firefox 160. Se un aggiornamento le cambia, lo script smette di funzionare e l'errore compare nella Console del browser (Ctrl+Shift+J), con prefisso `sidebar-wide:`.
- La logica sta direttamente in `mozilla.cfg` e non in un file separato: da Firefox 160 `loadSubScript` rifiuta gli URL `file://` ("Trying to load untrusted URI") ed `eval` è bloccato dalla CSP.
- Nello scope di autoconfig `console` non esiste: per gli errori usare `Cu.reportError`. Un'eccezione non gestita in `mozilla.cfg` fa comparire all'avvio "Failed to read the configuration file".
- Per disattivarlo: `sudo rm /usr/lib/firefox/defaults/pref/autoconfig.js /usr/lib/firefox/mozilla.cfg`.
