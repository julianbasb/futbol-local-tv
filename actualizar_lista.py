#!/usr/bin/env python3
"""Genera futbol_local.m3u a partir de la lista pública de Ciriaco.

Convierte cada enlace acestream://<hash> en la URL HLS del motor Ace Stream
que corre en la propia TV (127.0.0.1:6878), para que Open TV pueda abrirlo
sin depender de un PC.
"""
import re
import sys
import urllib.request
from pathlib import Path

SOURCE = "https://raw.githubusercontent.com/titoflorenn/ciriaco-acestream/main/canales.m3u"
OUTPUT = Path(__file__).resolve().parent / "futbol_local.m3u"
ACESTREAM_RE = re.compile(r"^acestream://([0-9a-fA-F]{40})/?\s*$")
ENGINE_RE = re.compile(
    r"^http://(?:127\.0\.0\.1|localhost):6878/ace/(?:getstream\?id|manifest\.m3u8\?id)=([0-9a-fA-F]{40})\s*$"
)
LOCAL_URL = "http://127.0.0.1:6878/ace/manifest.m3u8?id={}"


def main():
    req = urllib.request.Request(SOURCE, headers={"User-Agent": "Mozilla/5.0 (OpenTV-local-playlist)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read().decode("utf-8-sig", errors="replace")

    out = []
    header = False
    rewritten = 0
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#EXTM3U"):
            header = True
            out.append(line.rstrip("\r"))
            continue
        m = ACESTREAM_RE.match(s) or ENGINE_RE.match(s)
        if m:
            out.append(LOCAL_URL.format(m.group(1)))
            rewritten += 1
            continue
        out.append(line.rstrip("\r"))

    if not header:
        out.insert(0, "#EXTM3U")
    if rewritten == 0:
        print("No se encontro ningun enlace Ace Stream en la lista de origen", file=sys.stderr)
        return 1

    OUTPUT.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("Generado {} con {} enlaces locales".format(OUTPUT.name, rewritten))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
