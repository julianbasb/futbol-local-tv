#!/usr/bin/env python3
"""Genera las listas M3U del repositorio desde fuentes públicas actualizadas.

Fuentes:
- Pinovski/Pinovski-acestream -> hashes.m3u (principal, curada).
- ezdakit/zukzeuk_listas -> ezdakit.m3u (complementaria: Elcano + Icastresana).
- Pinovski hashes-experimental-sport-tv.m3u (catálogo ampliado, opcional).
- Pinovski hashes-beta.m3u (enlaces HTTP(S) directos, sin Ace Stream).
- ezdakit_eventos.m3u (eventos de los próximos días con sus enlaces).

Salidas:
- futbol_local.m3u     Unión Pinovski + ezdakit, URLs HLS del motor local (127.0.0.1:6878).
- futbol_ampliado.m3u  Lo anterior + catálogo experimental, URLs HLS locales.
- futbol_ace.m3u       Lista principal con enlaces acestream:// originales.
- futbol_http.m3u      Solo enlaces HTTP(S) directos para reproductores IPTV sin motor.
- eventos_local.m3u    Eventos con enlaces HLS locales.
"""
import os
import re
import sys
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SOURCES = {
    "pinovski": "https://raw.githubusercontent.com/Pinovski/Pinovski-acestream/main/hashes.m3u",
    "pinovski_beta": "https://raw.githubusercontent.com/Pinovski/Pinovski-acestream/main/hashes-beta.m3u",
    "pinovski_exp": "https://raw.githubusercontent.com/Pinovski/Pinovski-acestream/main/hashes-experimental-sport-tv.m3u",
    "ezdakit": "https://raw.githubusercontent.com/ezdakit/zukzeuk_listas/main/ezdakit.m3u",
    "ezdakit_eventos": "https://raw.githubusercontent.com/ezdakit/zukzeuk_listas/main/ezdakit_eventos.m3u",
}

OUT_LOCAL = BASE_DIR / "futbol_local.m3u"
OUT_AMPLIADO = BASE_DIR / "futbol_ampliado.m3u"
OUT_ACE = BASE_DIR / "futbol_ace.m3u"
OUT_HTTP = BASE_DIR / "futbol_http.m3u"
OUT_EVENTOS = BASE_DIR / "eventos_local.m3u"

ACE_RE = re.compile(r"^acestream://([0-9a-fA-F]{40})(?:[/?#].*)?$")
ENGINE_RE = re.compile(
    r"^https?://(?:127\.0\.0\.1|localhost):6878/ace/(?:getstream|manifest\.m3u8)\?[^\s]*?\b(?:id|content_id)=([0-9a-fA-F]{40})"
)
LOCAL_URL = "http://127.0.0.1:6878/ace/manifest.m3u8?id={}"
MIN_MAIN_ENTRIES = 20


def log(msg):
    print(msg, flush=True)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (OpenTV-local-playlist)"})
    try:
        with urllib.request.urlopen(req, timeout=35) as r:
            if getattr(r, "status", 200) != 200:
                log("AVISO: %s devolvio HTTP %s" % (url, r.status))
                return None
            data = r.read()
        if not data:
            log("AVISO: %s devolvio una respuesta vacia" % url)
            return None
        return data.decode("utf-8-sig", errors="replace")
    except Exception as e:
        log("AVISO: no se pudo descargar %s (%r)" % (url, e))
        return None


def parse_entries(text):
    """Devuelve pares (linea #EXTINF, url) de una lista M3U."""
    entries = []
    extinf = None
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("#EXTINF"):
            extinf = raw.rstrip("\r")
        elif s.startswith("#") or not s:
            continue
        else:
            if extinf is not None:
                entries.append((extinf, s))
                extinf = None
    return entries


def extract_hash(url):
    url = url.strip()
    m = ACE_RE.match(url) or ENGINE_RE.match(url)
    return m.group(1).lower() if m else None


def combine(entries_lists):
    """Une entradas con hash Ace Stream valido, sin repetir hash."""
    out = []
    seen = set()
    for entries in entries_lists:
        for extinf, url in entries:
            h = extract_hash(url)
            if not h or h in seen:
                continue
            seen.add(h)
            out.append((extinf, h))
    return out


def render_local(entries, note):
    lines = [
        "#EXTM3U",
        "# CANALES: %d" % len(entries),
        "# FUENTE: %s" % note,
        "# URLs HLS para el motor Ace Stream local (127.0.0.1:6878).",
    ]
    for extinf, h in entries:
        lines.append(extinf)
        lines.append(LOCAL_URL.format(h))
    return "\n".join(lines) + "\n"


def render_ace(entries, note):
    lines = [
        "#EXTM3U",
        "# CANALES: %d" % len(entries),
        "# FUENTE: %s" % note,
    ]
    for extinf, h in entries:
        lines.append(extinf)
        lines.append("acestream://%s" % h)
    return "\n".join(lines) + "\n"


def render_http(entries, note):
    lines = [
        "#EXTM3U",
        "# CANALES: %d" % len(entries),
        "# FUENTE: %s" % note,
    ]
    for extinf, url in entries:
        lines.append(extinf)
        lines.append(url)
    return "\n".join(lines) + "\n"


def write_if_changed(path, content):
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.write_text(content, encoding="utf-8", newline="\n")
    return True


def set_summary(text):
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary_path:
        return
    try:
        with Path(summary_path).open("a", encoding="utf-8") as f:
            f.write(text + "\n")
    except Exception:
        pass


def main():
    changed = []

    pin_text = fetch(SOURCES["pinovski"])
    ez_text = fetch(SOURCES["ezdakit"])
    pin_entries = parse_entries(pin_text) if pin_text else []
    ez_entries = parse_entries(ez_text) if ez_text else []
    main_entries = combine([pin_entries, ez_entries])

    log("Pinovski hashes.m3u: %d entradas" % len(pin_entries))
    log("ezdakit.m3u: %d entradas" % len(ez_entries))
    log("Lista principal combinada (sin duplicados): %d enlaces" % len(main_entries))

    if len(main_entries) < MIN_MAIN_ENTRIES:
        log("ERROR: no hay suficientes datos en las fuentes principales; se conservan las listas anteriores.")
        set_summary("⚠️ No se pudo actualizar: fuentes principales no disponibles. Se conservan las listas anteriores.")
        return 0

    notes = []
    if pin_entries:
        notes.append("Pinovski hashes.m3u (%d)" % len(pin_entries))
    if ez_entries:
        notes.append("ezdakit/zukzeuk_listas (%d)" % len(ez_entries))
    main_note = " + ".join(notes)

    if write_if_changed(OUT_LOCAL, render_local(main_entries, main_note)):
        changed.append(OUT_LOCAL.name)
    if write_if_changed(OUT_ACE, render_ace(main_entries, main_note)):
        changed.append(OUT_ACE.name)

    # Lista ampliada: principal + catalogo experimental
    exp_text = fetch(SOURCES["pinovski_exp"])
    exp_entries = parse_entries(exp_text) if exp_text else []
    ampliado = list(main_entries)
    seen = {h for _, h in ampliado}
    for extinf, url in exp_entries:
        h = extract_hash(url)
        if h and h not in seen:
            seen.add(h)
            ampliado.append((extinf, h))
    log("Pinovski experimental: %d entradas -> lista ampliada: %d enlaces" % (len(exp_entries), len(ampliado)))
    amp_note = main_note + (" + Pinovski experimental (%d)" % len(exp_entries) if exp_entries else "")
    if write_if_changed(OUT_AMPLIADO, render_local(ampliado, amp_note)):
        changed.append(OUT_AMPLIADO.name)

    # Enlaces HTTP(S) directos (sin motor Ace Stream)
    beta_text = fetch(SOURCES["pinovski_beta"])
    beta_entries = parse_entries(beta_text) if beta_text else []
    http_entries = []
    seen_urls = set()
    for extinf, url in beta_entries:
        low = url.lower()
        if not low.startswith(("http://", "https://")):
            continue
        if ":6878/ace/" in low:
            continue
        if url in seen_urls:
            continue
        seen_urls.add(url)
        http_entries.append((extinf, url))
    if http_entries:
        log("Enlaces HTTP directos: %d" % len(http_entries))
        if write_if_changed(OUT_HTTP, render_http(http_entries, "Pinovski hashes-beta.m3u")):
            changed.append(OUT_HTTP.name)
    else:
        log("AVISO: sin enlaces HTTP directos esta vez; se conserva %s" % OUT_HTTP.name)

    # Eventos (ezdakit_eventos.m3u)
    ev_text = fetch(SOURCES["ezdakit_eventos"])
    ev_entries = parse_entries(ev_text) if ev_text else []
    ev_clean = []
    ev_seen = set()
    for extinf, url in ev_entries:
        h = extract_hash(url)
        if h and (extinf, h) not in ev_seen:
            ev_seen.add((extinf, h))
            ev_clean.append((extinf, h))
    if ev_clean:
        log("Eventos: %d enlaces" % len(ev_clean))
        if write_if_changed(OUT_EVENTOS, render_local(ev_clean, "ezdakit_eventos.m3u")):
            changed.append(OUT_EVENTOS.name)
    else:
        log("AVISO: sin eventos esta vez; se conserva %s" % OUT_EVENTOS.name)

    log("Archivos actualizados: " + (", ".join(changed) if changed else "ninguno (sin cambios)"))
    set_summary(
        "✅ Listas actualizadas: %d enlaces principales · %d ampliados · %d eventos · archivos cambiados: %s"
        % (len(main_entries), len(ampliado), len(ev_clean), ", ".join(changed) if changed else "ninguno")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
