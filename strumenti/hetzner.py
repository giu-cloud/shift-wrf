"""Macchine a noleggio Hetzner Cloud per Phoenician (12/12/2026, prova di costo C1.1).

    python hetzner.py crea ccx33 NOME     -> crea la macchina (chiave SSH nel file ./chiave), stampa l'IP
    python hetzner.py distruggi NOME      -> cancella macchina e chiave SSH con quel nome
    python hetzner.py guardia [ORE]       -> cancella ogni macchina del progetto accesa da più di ORE ore (6)

Il token sta nel segreto HCLOUD_TOKEN. Tutte le macchine hanno l'etichetta phoenician=1.
Una macchina si paga finché esiste, anche spenta: per questo si cancella, non si spegne.
"""
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.request

API = "https://api.hetzner.cloud/v1"
TOKEN = os.environ.get("HCLOUD_TOKEN", "")
LUOGHI = ["fsn1", "nbg1", "hel1"]

AVVIO = """#cloud-config
runcmd:
  - curl -fsSL https://get.docker.com | sh
  - touch /root/pronta
"""


def chiama(metodo, via, dati=None):
    req = urllib.request.Request(API + via, method=metodo, data=json.dumps(dati).encode() if dati is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read()
            return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        corpo = e.read().decode(errors="replace")
        raise RuntimeError(f"{metodo} {via}: {e.code} {corpo}") from None


def crea(tipo, nome):
    if not TOKEN:
        sys.exit("manca il segreto HCLOUD_TOKEN")
    # una sola macchina alla volta durante la prova
    gia = chiama("GET", "/servers?label_selector=phoenician%3D1")["servers"]
    if gia:
        sys.exit("c'è già una macchina accesa (" + ", ".join(s["name"] for s in gia) + "): non ne creo un'altra")
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", "chiave"], check=True)
    pub = open("chiave.pub").read().strip()
    k = chiama("POST", "/ssh_keys", {"name": nome, "public_key": pub, "labels": {"phoenician": "1"}})["ssh_key"]
    ultimo = None
    for luogo in LUOGHI:
        try:
            r = chiama("POST", "/servers", {"name": nome, "server_type": tipo, "image": "ubuntu-24.04", "location": luogo,
                                            "ssh_keys": [k["id"]], "user_data": AVVIO, "labels": {"phoenician": "1"}})
            break
        except RuntimeError as e:
            ultimo = e
            print("non disponibile a", luogo, ":", e, file=sys.stderr)
    else:
        chiama("DELETE", f"/ssh_keys/{k['id']}")
        sys.exit(f"nessun luogo disponibile per {tipo}: {ultimo}")
    sid = r["server"]["id"]
    for _ in range(90):
        s = chiama("GET", f"/servers/{sid}")["server"]
        if s["status"] == "running":
            print(s["public_net"]["ipv4"]["ip"])
            print(f"creata {nome} ({tipo}) a {(s.get('datacenter') or s.get('location') or {}).get('name', '?') if isinstance(s.get('datacenter') or s.get('location'), dict) else '?'}", file=sys.stderr)
            return
        time.sleep(5)
    sys.exit("la macchina non si è accesa in 7 minuti (la cancella il passo finale)")


def distruggi(nome):
    if not TOKEN:
        print("niente token: niente da cancellare")
        return
    for s in chiama("GET", f"/servers?name={nome}")["servers"]:
        ore = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(s["created"])).total_seconds() / 3600
        chiama("DELETE", f"/servers/{s['id']}")
        print(f"cancellata la macchina {nome} ({s['server_type']['name']}), accesa per {ore:.2f} ore")
    for k in chiama("GET", f"/ssh_keys?name={nome}")["ssh_keys"]:
        chiama("DELETE", f"/ssh_keys/{k['id']}")


def guardia(ore_max=6.0):
    if not TOKEN:
        print("niente token")
        return
    adesso = dt.datetime.now(dt.timezone.utc)
    for s in chiama("GET", "/servers")["servers"]:   # tutte, non solo quelle con l'etichetta
        ore = (adesso - dt.datetime.fromisoformat(s["created"])).total_seconds() / 3600
        if ore > ore_max:
            chiama("DELETE", f"/servers/{s['id']}")
            print(f"GUARDIA: cancellata {s['name']} ({s['server_type']['name']}), accesa da {ore:.1f} ore")
        else:
            print(f"accesa: {s['name']} da {ore:.1f} ore")
    for k in chiama("GET", "/ssh_keys?label_selector=phoenician%3D1")["ssh_keys"]:
        if (adesso - dt.datetime.fromisoformat(k["created"])).total_seconds() / 3600 > ore_max and \
                not chiama("GET", f"/servers?name={k['name']}")["servers"]:
            chiama("DELETE", f"/ssh_keys/{k['id']}")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "crea":
        crea(sys.argv[2], sys.argv[3])
    elif c == "distruggi":
        distruggi(sys.argv[2])
    elif c == "guardia":
        guardia(float(sys.argv[2]) if len(sys.argv) > 2 else 6.0)
