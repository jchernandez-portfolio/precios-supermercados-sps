# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-27 a partir del catálogo publicado (San Pedro Sula: 2026-12-27T11:48:38.151137Z; Tegucigalpa: 2026-12-27T11:50:26.013188Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-27 11:28 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-27 11:25 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-27 11:25 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-27 11:17 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-27 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-27 11:38 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-27 11:32 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-27 11:39 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-27 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-26 18:57 | 16 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-26 19:02 | 16 | Al día |

## Fotos de producto

45,064 de 50,622 productos con foto (89 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 28833 | 25438 | 3395 | 88 % | 18883 | 6369 | 116 |
| San Pedro Sula | Colonial | 8185 | 6798 | 1387 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6330 | 5968 | 362 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7183 | 6812 | 371 | 95 % |  |  |  |
| San Pedro Sula | PriceSmart | 1715 | 1396 | 319 | 81 % |  |  |  |
| San Pedro Sula | Walmart | 12412 | 11247 | 1165 | 91 % |  |  |  |
| Tegucigalpa | Total | 21789 | 19626 | 2163 | 90 % | 17326 | 2246 | 4 |
| Tegucigalpa | La Colonia | 7512 | 7196 | 316 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9149 | 8636 | 513 | 94 % |  |  |  |
| Tegucigalpa | PriceSmart | 1723 | 1392 | 331 | 81 % |  |  |  |
| Tegucigalpa | Walmart | 13778 | 12410 | 1368 | 90 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 11 | 20 |
| Precio por unidad: probable error | 3 | 9 | 6 | 7 | 17 | 42 |
| Precio por unidad: revisar | 26 | 29 | 15 | 3 | 23 | 96 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 80 | 40 | 107 | 21 | 251 | 499 |
| Corregido en la web | 7 | 2 | 1 | 3 | 5 | 18 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 17 | 31 | 8 | 27 | 83 |
| Precio por unidad: revisar | 37 | 21 | 3 | 25 | 86 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 31 | 24 | 235 | 319 |
| Corregido en la web | 4 | 26 | 3 | 24 | 57 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
