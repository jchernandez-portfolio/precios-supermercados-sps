# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-25 a partir del catálogo publicado (San Pedro Sula: 2026-12-25T12:00:09.921108Z; Tegucigalpa: 2026-12-25T12:01:37.976828Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-24 11:29 | 24 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-24 11:26 | 24 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-24 23:01 | 12 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-24 11:18 | 24 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-24 11:19 | 24 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-24 11:39 | 24 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-24 23:08 | 12 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-24 23:15 | 12 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-24 11:18 | 24 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-24 11:22 | 24 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-24 11:26 | 24 | Al día |

## Fotos de producto

45,316 de 50,886 productos con foto (89 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 28951 | 25553 | 3398 | 88 % | 18971 | 6395 | 115 |
| San Pedro Sula | Colonial | 8135 | 6755 | 1380 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6359 | 5989 | 370 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7268 | 6907 | 361 | 95 % |  |  |  |
| San Pedro Sula | PriceSmart | 1714 | 1388 | 326 | 81 % |  |  |  |
| San Pedro Sula | Walmart | 12492 | 11318 | 1174 | 91 % |  |  |  |
| Tegucigalpa | Total | 21935 | 19763 | 2172 | 90 % | 17422 | 2285 | 4 |
| Tegucigalpa | La Colonia | 7615 | 7321 | 294 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9154 | 8635 | 519 | 94 % |  |  |  |
| Tegucigalpa | PriceSmart | 1693 | 1361 | 332 | 80 % |  |  |  |
| Tegucigalpa | Walmart | 13908 | 12525 | 1383 | 90 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 12 | 20 |
| Precio por unidad: probable error | 3 | 8 | 6 | 7 | 17 | 41 |
| Precio por unidad: revisar | 24 | 29 | 15 | 3 | 23 | 94 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 82 | 43 | 110 | 21 | 251 | 507 |
| Corregido en la web | 7 | 3 | 1 | 3 | 5 | 19 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 16 | 31 | 7 | 27 | 81 |
| Precio por unidad: revisar | 35 | 21 | 4 | 25 | 85 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 32 | 23 | 238 | 322 |
| Corregido en la web | 4 | 26 | 2 | 26 | 58 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
