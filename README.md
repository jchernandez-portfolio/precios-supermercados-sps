# Errores de datos en Súper Compras

Actualizado automáticamente el 2027-01-01 a partir del catálogo publicado (San Pedro Sula: 2026-12-31T23:45:07.932278Z; Tegucigalpa: 2026-12-31T23:46:29.157368Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-31 11:32 | 12 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-31 11:25 | 12 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-31 11:25 | 12 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-31 11:18 | 12 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-31 11:18 | 12 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-31 11:43 | 12 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-31 11:32 | 12 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-31 11:40 | 12 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-31 11:18 | 12 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-31 11:22 | 12 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-31 11:27 | 12 | Al día |

## Fotos de producto

45,099 de 51,132 productos con foto (88 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 29049 | 25456 | 3593 | 88 % | 18886 | 6382 | 116 |
| San Pedro Sula | Colonial | 8148 | 6769 | 1379 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6326 | 5966 | 360 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7304 | 6893 | 411 | 94 % |  |  |  |
| San Pedro Sula | PriceSmart | 1747 | 1402 | 345 | 80 % |  |  |  |
| San Pedro Sula | Walmart | 12517 | 11213 | 1304 | 90 % |  |  |  |
| Tegucigalpa | Total | 22083 | 19643 | 2440 | 89 % | 17308 | 2282 | 4 |
| Tegucigalpa | La Colonia | 7598 | 7235 | 363 | 95 % |  |  |  |
| Tegucigalpa | Paiz | 9104 | 8585 | 519 | 94 % |  |  |  |
| Tegucigalpa | PriceSmart | 1696 | 1357 | 339 | 80 % |  |  |  |
| Tegucigalpa | Walmart | 14016 | 12441 | 1575 | 89 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 11 | 20 |
| Precio por unidad: probable error | 3 | 9 | 6 | 7 | 17 | 42 |
| Precio por unidad: revisar | 28 | 31 | 15 | 3 | 22 | 99 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 81 | 43 | 103 | 22 | 256 | 505 |
| Corregido en la web | 7 | 3 | 1 | 4 | 5 | 20 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 17 | 32 | 8 | 27 | 84 |
| Precio por unidad: revisar | 38 | 20 | 4 | 24 | 86 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 31 | 24 | 239 | 323 |
| Corregido en la web | 4 | 28 | 4 | 22 | 58 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
