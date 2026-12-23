# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-23 a partir del catálogo publicado (San Pedro Sula: 2026-12-22T23:14:23.274632Z; Tegucigalpa: 2026-12-22T23:16:11.660615Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-22 11:27 | 11 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-22 11:26 | 11 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-22 11:23 | 11 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-22 11:18 | 11 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-22 11:19 | 11 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-22 11:37 | 11 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-22 11:29 | 11 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-22 11:35 | 11 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-22 11:19 | 11 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-22 11:22 | 11 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-22 11:26 | 11 | Al día |

## Fotos de producto

45,585 de 51,021 productos con foto (89 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 29096 | 25785 | 3311 | 89 % | 19113 | 6477 | 124 |
| San Pedro Sula | Colonial | 8162 | 6829 | 1333 | 84 % |  |  |  |
| San Pedro Sula | Los Andes | 6359 | 6045 | 314 | 95 % |  |  |  |
| San Pedro Sula | La Colonia | 7278 | 6969 | 309 | 96 % |  |  |  |
| San Pedro Sula | PriceSmart | 1720 | 1384 | 336 | 80 % |  |  |  |
| San Pedro Sula | Walmart | 12374 | 11245 | 1129 | 91 % |  |  |  |
| Tegucigalpa | Total | 21925 | 19800 | 2125 | 90 % | 17447 | 2296 | 4 |
| Tegucigalpa | La Colonia | 7633 | 7345 | 288 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9126 | 8646 | 480 | 95 % |  |  |  |
| Tegucigalpa | PriceSmart | 1718 | 1379 | 339 | 80 % |  |  |  |
| Tegucigalpa | Walmart | 13867 | 12522 | 1345 | 90 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 6 | 8 | 7 | 7 | 19 | 47 |
| Precio por unidad: revisar | 24 | 27 | 18 | 3 | 24 | 96 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 86 | 43 | 110 | 21 | 254 | 514 |
| Corregido en la web | 7 | 5 | 1 | 2 | 5 | 20 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 17 | 31 | 7 | 26 | 81 |
| Precio por unidad: revisar | 31 | 21 | 4 | 25 | 81 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 30 | 30 | 23 | 235 | 318 |
| Corregido en la web | 5 | 27 | 3 | 24 | 59 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
