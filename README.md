# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-12 a partir del catálogo publicado (San Pedro Sula: 2026-12-11T11:48:35.518910Z; Tegucigalpa: 2026-12-11T11:50:52.384133Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-11 11:30 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-11 11:26 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-11 11:25 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-11 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-11 11:19 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-11 11:41 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-11 11:33 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-11 11:41 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-11 11:19 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-11 11:23 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-11 11:28 | 0 | Al día |

## Fotos de producto

48,444 de 53,869 productos con foto (90 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 30238 | 27001 | 3237 | 89 % | 20124 | 6670 | 130 |
| San Pedro Sula | Colonial | 7846 | 6654 | 1192 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6352 | 6097 | 255 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7378 | 7152 | 226 | 97 % |  |  |  |
| San Pedro Sula | PriceSmart | 1851 | 1544 | 307 | 83 % |  |  |  |
| San Pedro Sula | Walmart | 13447 | 12158 | 1289 | 90 % |  |  |  |
| Tegucigalpa | Total | 23631 | 21443 | 2188 | 91 % | 18942 | 2438 | 4 |
| Tegucigalpa | La Colonia | 7766 | 7507 | 259 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9171 | 8766 | 405 | 96 % |  |  |  |
| Tegucigalpa | PriceSmart | 1868 | 1559 | 309 | 83 % |  |  |  |
| Tegucigalpa | Walmart | 15291 | 13791 | 1500 | 90 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 6 | 8 | 7 | 7 | 20 | 48 |
| Precio por unidad: revisar | 21 | 26 | 17 | 3 | 26 | 93 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 84 | 46 | 111 | 21 | 321 | 583 |
| Corregido en la web | 7 | 5 | 1 | 3 | 4 | 20 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 9 | 13 | 23 |
| Precio por unidad: probable error | 16 | 30 | 8 | 27 | 81 |
| Precio por unidad: revisar | 31 | 24 | 2 | 28 | 85 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 30 | 22 | 309 | 390 |
| Corregido en la web | 5 | 27 | 3 | 28 | 63 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
