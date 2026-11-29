"""Beide wahr – schreibt gut.json und schlecht.json (ManyChat Dynamic Block v2) für das Format «Warum» (ab 30.11.2026).

Inhalt pro Datei: nur die Karte (Bild). Den Folgetext («Willst du auch das … Warum?» + Quer-Knopf)
liefert ManyChat selbst (seit 29.11.2026). ManyChat lädt die Datei per GET.

  python3 pipeline/dm_json.py pair.json <ordner-im-repo, z. B. karten/2026-11-30> <repo-wurzel>
  -> <repo-wurzel>/gut.json, <repo-wurzel>/schlecht.json
"""
import json, pathlib, sys

BASIS = "https://beidewahr.github.io/karten"


def block(bild_url):
    return {"version": "v2", "content": {"type": "instagram", "messages": [
        {"type": "image", "url": bild_url}],
        "actions": [], "quick_replies": []}}


def main(pair_path, ordner, wurzel):
    json.loads(pathlib.Path(pair_path).read_text(encoding="utf-8"))  # Prüfung: pair.json lesbar
    wurzel = pathlib.Path(wurzel)
    for kind in ("gut", "schlecht"):
        d = block(f"{BASIS}/{ordner.strip('/')}/{kind}.png")
        (wurzel / f"{kind}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ok", wurzel / "gut.json", wurzel / "schlecht.json")


if __name__ == "__main__":
    main(*sys.argv[1:4])
