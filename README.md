# Listas de fútbol para Open TV / IPTV

Repositorio con listas M3U generadas y actualizadas automáticamente a partir de listas públicas de Ace Stream.

## URL principal (Open TV en la TV)

```
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_local.m3u
```

- Contiene la unión sin duplicados de **Pinovski** (`hashes.m3u`) y **ezdakit/zukzeuk_listas** (`ezdakit.m3u`).
- Los enlaces apuntan al motor Ace Stream local de la TV: `http://127.0.0.1:6878/ace/manifest.m3u8?id=<hash>` (formato HLS que entiende ExoPlayer/Open TV).
- Es la URL que ya está puesta en el proveedor de Open TV.

## Otras listas del repositorio

| Archivo | Contenido | Cuándo usarla |
|---|---|---|
| `futbol_local.m3u` | Lista principal combinada, enlaces HLS para `127.0.0.1:6878` | Open TV en la TV con la app Ace Stream abierta; también en un móvil/PC con motor Ace Stream local |
| `futbol_ampliado.m3u` | Lista principal + catálogo experimental de Pinovski (más canales internacionales, más enlaces) | Si quieres el máximo número de canales; incluye más enlaces repetidos o de calidad variable |
| `futbol_ace.m3u` | Misma lista principal con enlaces originales `acestream://<hash>` | Apps que entienden enlaces Ace Stream directamente (Ace Stream, reproductores compatibles) o para copiar/consultar hashes |
| `futbol_http.m3u` | Solo enlaces HTTP(S) directos de `hashes-beta.m3u` | Cualquier app IPTV que no tenga motor Ace Stream (lista limitada y algunos enlaces pueden caducar) |
| `eventos_local.m3u` | Eventos de los próximos días con sus enlaces HLS para `127.0.0.1:6878` | Ver partidos/eventos concretos con sus opciones de canal |

URLs directas:

```
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_local.m3u
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_ampliado.m3u
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_ace.m3u
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_http.m3u
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/eventos_local.m3u
```

## Cómo funciona en la TV

1. Abre la app oficial **Ace Stream** (`org.acestream.node`) y espera a que termine de iniciar (la primera vez tarda un par de minutos).
2. Deja la app Ace Stream en segundo plano; su motor sigue escuchando en `127.0.0.1:6878`. No la cierres forzadamente.
3. Abre **Open TV** y reproduce desde el proveedor que apunta a `futbol_local.m3u`.
4. Si reinicias la TV, vuelve a abrir Ace Stream una vez y después Open TV.

La app Ace Stream puede quedarse en segundo plano; no hace falta encender el PC. El antiguo servidor del PC ya no es necesario para esta lista.

## En otros dispositivos ("donde sea")

- **Con app Ace Stream / motor local en el mismo dispositivo** (móvil Android, otro TV-box, PC): usa `futbol_local.m3u`. El motor debe estar escuchando en `127.0.0.1:6878` en ese dispositivo.
- **App IPTV sin motor Ace Stream** (VLC, Smart IPTV, etc.): los enlaces `acestream://` o `127.0.0.1:6878` no se pueden abrir sin motor. Para esas apps usa `futbol_http.m3u` (solo los enlaces directos que haya) o la lista legal de TDTChannels: `https://www.tdtchannels.com/lists/tv.m3u8`.
- **Sin instalar nada**: no existe una lista HTTP gratuita y fiable de DAZN/LaLiga premium; los canales de fútbol de estas listas dependen de Ace Stream (P2P).

## Actualización automática

GitHub Actions ejecuta `actualizar_lista.py` cada 15 minutos y también al hacer cambios en `main`. Descarga las fuentes, comprueba que traen enlaces válidos, regenera los `.m3u` y hace commit solo si cambian. Si la fuente principal falla, usa la otra fuente y conserva las listas anteriores si no hay datos suficientes.

Para forzar una actualización inmediata: pestaña **Actions → Actualizar listas → Run workflow**. En Open TV, después recarga el proveedor (Proveedores → Editar → Guardar y cargar).

## Notas

- Las listas originales de Ciriaco (`titoflorenn/ciriaco-acestream`) desaparecieron de GitHub el 27/12/2026 (HTTP 404); por eso se cambió a fuentes activas (Pinovski y ezdakit).
- Los enlaces son de terceros y pueden dejar de funcionar o cambiar de hash en cualquier momento. Usa solo contenido legal y autorizado en tu país.
