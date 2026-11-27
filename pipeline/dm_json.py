"""Beide wahr – schreibt gut.json und schlecht.json (ManyChat Dynamic Block v2) für das Format «Warum» (ab 30.11.2026).

Inhalt pro Datei: Karte (Bild) + kurzer Text mit Hinweis auf das andere Warum und die nächste Ausgabe.
ManyChat lädt die Datei per GET und zeigt die Nachrichten unverändert an.

  python3 pipeline/dm_json.py pair.json <ordner-im-repo, z. B. karten/2026-11-30> <repo-wurzel>
  -> <repo-wurzel>/gut.json, <repo-wurzel>/schlecht.json
"""
import json, pathlib, sys

BASIS = "https://beidewahr.github.io/karten"


def block(bild_url, text):
    return {"version": "v2", "content": {"type": "instagram", "messages": [
        {"type": "image", "url": bild_url},
        {"type": "text", "text": text}],
        "actions": [], "quick_replies": []}}


def main(pair_path, ordner, wurzel):
    p = json.loads(pathlib.Path(pair_path).read_text(encoding="utf-8"))
    nr = int(p["nr"])
    weiter = f"Morgen um 19:30 kommt Nr. {nr + 1}."
    texte = {
        "gut": f"Willst du auch das schlechte Warum? Schreib S.\n{weiter}",
        "schlecht": f"Willst du auch das gute Warum? Schreib G.\n{weiter}",
    }
    wurzel = pathlib.Path(wurzel)
    for kind in ("gut", "schlecht"):
        d = block(f"{BASIS}/{ordner.strip('/')}/{kind}.png", texte[kind])
        (wurzel / f"{kind}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ok", wurzel / "gut.json", wurzel / "schlecht.json")


if __name__ == "__main__":
    main(*sys.argv[1:4])
