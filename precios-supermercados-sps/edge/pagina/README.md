# Súper Compras en Cloudflare (copia de prueba)

Sirve `super-compras/` desde Cloudflare Workers (archivos estáticos, sin código) junto
con sus precios (`datos/`) y las fotos v1 que faltaban en R2 (`fotos/`). La copia no
pide nada a GitHub, salvo el panel de revisión del dueño, que sigue leyendo su cola
pública. GitHub Pages sigue siendo la página oficial y no se toca.

`scripts/armar_pagina_cloudflare.py` arma el sitio: comprueba la huella de cada archivo
de precios y los límites del plan gratis (20,000 archivos, 25 MiB por archivo).

## Publicar

El workflow «Precios SPS - Publicar página de prueba en Cloudflare» corre al cambiar la
app en `main`, cuando «Sincronizar datos estáticos» publica precios nuevos, o a mano.
Necesita:

- `CLOUDFLARE_API_TOKEN` (secreto de GitHub): token con el permiso **Edit Cloudflare
  Workers**, limitado a esta cuenta.
- `R2_ACCOUNT_ID` (ya existe): es el identificador de la misma cuenta de Cloudflare.
- Un subdominio `workers.dev` activo en **Workers & Pages** de la cuenta.

## Probar en local

Con las ramas `portfolio-data` y `product-images` descargadas en `$DATOS` y `$FOTOS`:

```bash
python3 ../../scripts/armar_pagina_cloudflare.py --app ../../super-compras --publico publico \
  --datos "$DATOS/precios-supermercados-sps/published/rpi/v3" --fotos "$FOTOS/img" --salida sitio
npm ci --ignore-scripts && npx wrangler dev
```

`publico/` agrega cabeceras y `robots.txt` para que los buscadores y bots no indexen la
copia. Es un pedido, no un bloqueo: frenar descargas masivas exige un dominio propio.
