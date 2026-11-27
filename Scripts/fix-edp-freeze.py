#!/usr/bin/env python3
#
# Sblocca lo schermo interno del laptop (eDP) quando resta congelato
# sull'ultima immagine mentre il monitor esterno continua a funzionare.
#
# Sintomo: nessun errore in journalctl, Mutter considera il pannello attivo,
# ma l'immagine non si aggiorna e il mouse non è visibile su di esso.
# Causa sospetta: PSR (Panel Self Refresh) di i915 incastrato.
#
# Lo script legge la configurazione corrente da Mutter, spegne per un attimo
# il pannello interno e lo riaccende con la stessa posizione/modalità,
# forzando un modeset. Le modifiche sono temporanee (method 1): la
# configurazione salvata in monitors.xml non viene toccata.
#
# Se il problema si ripete spesso, valutare i915.enable_psr=0 nei parametri
# di boot (verifica: sudo cat /sys/kernel/debug/dri/1/i915_edp_psr_status).
#
# Uso: ./fix-edp-freeze.py
#
import sys
import time

from gi.repository import Gio, GLib

BUS_NAME = "org.gnome.Mutter.DisplayConfig"
OBJ_PATH = "/org/gnome/Mutter/DisplayConfig"
METHOD_TEMPORARY = 1

proxy = Gio.DBusProxy.new_for_bus_sync(
    Gio.BusType.SESSION, Gio.DBusProxyFlags.NONE, None, BUS_NAME, OBJ_PATH, BUS_NAME, None
)


def get_state():
    return proxy.call_sync("GetCurrentState", None, Gio.DBusCallFlags.NONE, -1, None).unpack()


def apply(serial, logical_monitors):
    proxy.call_sync(
        "ApplyMonitorsConfig",
        GLib.Variant("(uua(iiduba(ssa{sv}))a{sv})", (serial, METHOD_TEMPORARY, logical_monitors, {})),
        Gio.DBusCallFlags.NONE,
        -1,
        None,
    )


def build_config(monitors, logical_monitors, skip=None):
    # Mappa connettore -> id della modalità corrente
    current_mode = {}
    for (connector, *_), modes, _props in monitors:
        for mode_id, *_rest, mode_props in modes:
            if mode_props.get("is-current"):
                current_mode[connector] = mode_id

    config = []
    for x, y, scale, transform, primary, lm_monitors, _props in logical_monitors:
        connectors = [m[0] for m in lm_monitors if m[0] != skip]
        if not connectors:
            continue
        config.append((x, y, scale, transform, primary,
                       [(c, current_mode[c], {}) for c in connectors]))

    # Mutter rifiuta layout che non partono da (0, 0)
    min_x = min(lm[0] for lm in config)
    min_y = min(lm[1] for lm in config)
    return [(x - min_x, y - min_y, *rest) for x, y, *rest in config]


serial, monitors, logical_monitors, _props = get_state()

builtin = [m[0][0] for m in monitors if m[2].get("is-builtin")]
if not builtin:
    sys.exit("Nessun pannello interno trovato.")
builtin = builtin[0]

active = {m[0] for lm in logical_monitors for m in lm[5]}
if builtin not in active:
    sys.exit(f"{builtin} non è attivo: niente da sbloccare.")
if len(active) < 2:
    sys.exit(f"{builtin} è l'unico schermo attivo: spegnerlo lascerebbe senza display.")

original = build_config(monitors, logical_monitors)

print(f"Spengo {builtin} ...")
apply(serial, build_config(monitors, logical_monitors, skip=builtin))
time.sleep(2)

print(f"Riaccendo {builtin} ...")
apply(get_state()[0], original)
print("Fatto.")
