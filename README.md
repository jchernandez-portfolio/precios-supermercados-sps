# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-30 a partir del catálogo publicado (San Pedro Sula: 2026-12-29T23:48:57.817294Z; Tegucigalpa: 2026-12-29T23:51:16.232891Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-29 11:27 | 12 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-29 11:25 | 12 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-29 11:23 | 12 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-29 11:17 | 12 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-29 11:18 | 12 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-29 11:38 | 12 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-29 11:30 | 12 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-29 11:36 | 12 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-29 11:18 | 12 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-29 11:22 | 12 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-29 11:27 | 12 | Al día |

## Fotos de producto

45,085 de 50,931 productos con foto (89 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 28923 | 25419 | 3504 | 88 % | 18863 | 6368 | 116 |
| San Pedro Sula | Colonial | 8154 | 6767 | 1387 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6326 | 5967 | 359 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7185 | 6809 | 376 | 95 % |  |  |  |
| San Pedro Sula | PriceSmart | 1741 | 1400 | 341 | 80 % |  |  |  |
| San Pedro Sula | Walmart | 12483 | 11236 | 1247 | 90 % |  |  |  |
| Tegucigalpa | Total | 22008 | 19666 | 2342 | 89 % | 17347 | 2264 | 4 |
| Tegucigalpa | La Colonia | 7504 | 7177 | 327 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9126 | 8612 | 514 | 94 % |  |  |  |
| Tegucigalpa | PriceSmart | 1719 | 1380 | 339 | 80 % |  |  |  |
| Tegucigalpa | Walmart | 14009 | 12485 | 1524 | 89 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 3 | 9 | 6 | 7 | 17 | 42 |
| Precio por unidad: revisar | 26 | 28 | 15 | 3 | 23 | 95 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 80 | 40 | 104 | 21 | 255 | 500 |
| Corregido en la web | 7 | 2 | 1 | 3 | 5 | 18 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 16 | 30 | 8 | 25 | 79 |
| Precio por unidad: revisar | 37 | 21 | 3 | 25 | 86 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 30 | 24 | 239 | 322 |
| Corregido en la web | 4 | 27 | 4 | 25 | 60 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
