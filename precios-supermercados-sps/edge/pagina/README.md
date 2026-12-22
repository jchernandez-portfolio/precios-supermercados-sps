# Súper Compras en Cloudflare (copia de prueba)

Sirve los mismos archivos de `super-compras/` desde Cloudflare Workers (archivos
estáticos, sin código). GitHub Pages sigue siendo la página oficial y no se toca.
Los precios se siguen leyendo de la rama pública `portfolio-data`: mover los datos es
el paso siguiente, y hasta entonces el repositorio no puede ser privado.

## Publicar

Workflow manual «Precios SPS - Publicar página de prueba en Cloudflare». Necesita:

- `CLOUDFLARE_API_TOKEN` (secreto de GitHub): token con el permiso **Edit Cloudflare
  Workers**, limitado a esta cuenta.
- `R2_ACCOUNT_ID` (ya existe): es el identificador de la misma cuenta de Cloudflare.
- Un subdominio `workers.dev` activo en **Workers & Pages** de la cuenta.

## Probar en local

```bash
mkdir -p sitio && cp -R ../../super-compras/. publico/. sitio/ && npm ci --ignore-scripts && npx wrangler dev
```

`publico/` agrega cabeceras y `robots.txt` para que los buscadores y bots no indexen la
copia. Es un pedido, no un bloqueo: frenar descargas masivas exige un dominio propio.
