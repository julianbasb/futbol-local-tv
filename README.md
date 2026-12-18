# Lista local para Open TV + Ace Stream en la TV

Genera `futbol_local.m3u` a partir de la lista pública de Ciriaco AceStream y cambia cada enlace `acestream://<hash>` por la URL HLS del motor Ace Stream de la propia TV:

```
http://127.0.0.1:6878/ace/manifest.m3u8?id=<hash>
```

Así Open TV reproduce la lista usando el motor de la app Ace Stream instalada en la TV, sin necesidad de encender el PC.

## URL para Open TV

```
https://raw.githubusercontent.com/julianbasb/futbol-local-tv/main/futbol_local.m3u
```

En Open TV: **Proveedores → (editar proveedor o Agregar proveedor) → URL de lista M3U** y pegar la URL anterior.

## Requisitos en la TV

- Tener abierta la app oficial **Ace Stream** (`org.acestream.node`) y esperar a que termine de iniciar (la primera vez tarda un par de minutos).
- La app puede quedar en segundo plano; su motor sigue escuchando en `127.0.0.1:6878`. No la cierres forzadamente.
- Si reinicias la TV, vuelve a abrir Ace Stream una vez y después Open TV.

## Actualización

GitHub Actions ejecuta `actualizar_lista.py` cada 15 minutos y actualiza `futbol_local.m3u` cuando cambia la lista de Ciriaco. Si un canal cambia de hash, recarga el proveedor en Open TV (Proveedores → Editar → Guardar y cargar).
