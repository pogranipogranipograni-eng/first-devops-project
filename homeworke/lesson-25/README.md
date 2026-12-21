# Lesson 25 — homework

## `service_monitor.py`

Before you run the monitor, start the **local practice API** from **lesson 24** (`fake_api.py` from the PDF — section *Lokalne API do nauki*):

```bash
python3 fake_api.py
```

Leave it running (`http://127.0.0.1:8099`). The address in `config.yaml` must match that server.

Then:

```bash
export RAPORT_TOKEN=token-testowy-123
python3 service_monitor.py
```

Without `RAPORT_TOKEN`, the script exits with code **2**.

Logging (homework 3): `--poziom-logow` controls stderr; JSON lines go to **`logi/monitor.log`** (500 kB rotation, 5 backups). After sending an event, check:

```bash
python3 -c "import json,sys; [json.loads(l) for l in open('logi/monitor.log')]"
```