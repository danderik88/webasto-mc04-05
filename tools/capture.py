#!/usr/bin/env python3
"""Sniffer capture helper for a Home Assistant instance (stdlib only).

  capture.py add [host]      add the sniffer to HA (ESPHome integration, key from secrets.yaml)
  capture.py export [hours]  history of the sniffer entities -> captures/<timestamp>.csv
  capture.py test            self-check of the CSV merge

Env: HA_URL (default http://homeassistant.local:8123), HA_TOKEN_FILE (default ~/.ha-token).
"""
import csv, json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("HA_URL", "http://homeassistant.local:8123")
PREFIX = ("sensor.webasto_sniffer_", "select.webasto_sniffer_")


def api(path, body=None):
    token = open(os.path.expanduser(os.environ.get("HA_TOKEN_FILE", "~/.ha-token"))).read().strip()
    req = urllib.request.Request(URL + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def add(host="webasto-sniffer.local"):
    key = re.search(r'^api_key:\s*"?([^"\n]+)', open(os.path.join(ROOT, "secrets.yaml")).read(), re.M).group(1)
    flow = api("/api/config/config_entries/flow", {"handler": "esphome", "show_advanced_options": False})
    step = api("/api/config/config_entries/flow/" + flow["flow_id"], {"host": host, "port": 6053})
    if step.get("step_id") == "encryption_key":
        step = api("/api/config/config_entries/flow/" + flow["flow_id"], {"noise_psk": key})
    if step.get("type") == "create_entry":
        print("Sniffer aggiunto a HA:", step["title"])
    else:
        print("Non aggiunto:", step.get("reason") or step.get("errors") or step)
        sys.exit(1)


def merge(history):
    """history = list of per-entity state lists -> rows (time, entity values...), forward-filled."""
    events = sorted((s["last_changed"], s["entity_id"], s["state"]) for ent in history for s in ent)
    cols = sorted({e for _, e, _ in events}, key=lambda e: (not e.startswith("select."), e))
    cur, rows = {}, []
    for t, e, v in events:
        cur[e] = v
        rows.append([t] + [cur.get(c, "") for c in cols])
    return ["time"] + [c.split(".", 1)[1].replace("webasto_sniffer_", "") for c in cols], rows


def export(hours=24):
    ids = [s["entity_id"] for s in api("/api/states") if s["entity_id"].startswith(PREFIX)]
    if not ids:
        sys.exit("Nessuna entità dello sniffer in HA: prima 'capture.py add'.")
    start = (datetime.now(timezone.utc) - timedelta(hours=float(hours))).isoformat()
    hist = api("/api/history/period/%s?filter_entity_id=%s&minimal_response&no_attributes"
               % (urllib.request.quote(start), ",".join(ids)))
    for ent, eid in zip(hist, ids):          # minimal_response drops entity_id after the first state
        for s in ent:
            s.setdefault("entity_id", ent[0].get("entity_id", eid))
    header, rows = merge(hist)
    os.makedirs(os.path.join(ROOT, "captures"), exist_ok=True)
    out = os.path.join(ROOT, "captures", datetime.now().strftime("%Y%m%d-%H%M") + ".csv")
    with open(out, "w", newline="") as f:
        csv.writer(f).writerows([header] + rows)
    print("%d cambi salvati in %s" % (len(rows), out))


def test():
    h = [[{"entity_id": "sensor.webasto_sniffer_x7_6_nero_on", "state": "0.1", "last_changed": "t1"},
          {"entity_id": "sensor.webasto_sniffer_x7_6_nero_on", "state": "12.3", "last_changed": "t3"}],
         [{"entity_id": "select.webasto_sniffer_azione_in_corso", "state": "Accensione", "last_changed": "t2"}]]
    header, rows = merge(h)
    assert header == ["time", "azione_in_corso", "x7_6_nero_on"], header
    assert rows == [["t1", "", "0.1"], ["t2", "Accensione", "0.1"], ["t3", "Accensione", "12.3"]], rows
    print("OK")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["help"]
    {"add": add, "export": export, "test": test}.get(cmd, lambda *a: print(__doc__))(*args)
