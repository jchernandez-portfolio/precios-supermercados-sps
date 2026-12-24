# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-24 a partir del catálogo publicado (San Pedro Sula: 2026-12-23T23:03:17.589782Z; Tegucigalpa: 2026-12-23T23:05:09.875743Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-23 11:28 | 11 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-23 11:26 | 11 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-23 11:26 | 11 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-23 11:18 | 11 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-23 11:19 | 11 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-23 11:39 | 11 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-23 11:34 | 11 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-23 11:41 | 11 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-23 11:19 | 11 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-23 20:03 | 3 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-23 20:07 | 2 | Al día |

## Fotos de producto

47,467 de 53,089 productos con foto (89 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 29957 | 26540 | 3417 | 89 % | 19873 | 6477 | 116 |
| San Pedro Sula | Colonial | 8181 | 6798 | 1383 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6359 | 5989 | 370 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7247 | 6885 | 362 | 95 % |  |  |  |
| San Pedro Sula | PriceSmart | 1783 | 1443 | 340 | 81 % |  |  |  |
| San Pedro Sula | Walmart | 13376 | 12203 | 1173 | 91 % |  |  |  |
| Tegucigalpa | Total | 23132 | 20927 | 2205 | 90 % | 18487 | 2382 | 4 |
| Tegucigalpa | La Colonia | 7543 | 7257 | 286 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9166 | 8662 | 504 | 95 % |  |  |  |
| Tegucigalpa | PriceSmart | 1696 | 1367 | 329 | 81 % |  |  |  |
| Tegucigalpa | Walmart | 15155 | 13719 | 1436 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 12 | 20 |
| Precio por unidad: probable error | 3 | 7 | 6 | 7 | 17 | 40 |
| Precio por unidad: revisar | 24 | 28 | 15 | 3 | 22 | 92 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 80 | 40 | 108 | 21 | 289 | 538 |
| Corregido en la web | 7 | 3 | 1 | 2 | 5 | 18 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 16 | 31 | 8 | 26 | 81 |
| Precio por unidad: revisar | 34 | 20 | 3 | 24 | 81 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 30 | 23 | 288 | 370 |
| Corregido en la web | 4 | 27 | 3 | 23 | 57 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
