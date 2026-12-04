# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-04 a partir del catálogo publicado (San Pedro Sula: 2026-12-03T19:58:40.480041Z; Tegucigalpa: 2026-12-03T20:00:57.183640Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-03 11:27 | 8 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-03 11:26 | 8 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-03 19:37 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-03 11:18 | 8 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-03 11:19 | 8 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-03 11:37 | 8 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-03 19:43 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-03 19:50 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-03 11:19 | 8 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-03 11:22 | 8 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-03 11:26 | 8 | Al día |

## Fotos de producto

51,529 de 56,512 productos con foto (91 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31664 | 28619 | 3045 | 90 % | 21554 | 6855 | 131 |
| San Pedro Sula | Colonial | 8353 | 7125 | 1228 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6351 | 6118 | 233 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7343 | 7186 | 157 | 98 % |  |  |  |
| San Pedro Sula | PriceSmart | 1838 | 1581 | 257 | 86 % |  |  |  |
| San Pedro Sula | Walmart | 14592 | 13396 | 1196 | 92 % |  |  |  |
| Tegucigalpa | Total | 24848 | 22910 | 1938 | 92 % | 20273 | 2572 | 4 |
| Tegucigalpa | La Colonia | 7751 | 7563 | 188 | 98 % |  |  |  |
| Tegucigalpa | Paiz | 9435 | 9094 | 341 | 96 % |  |  |  |
| Tegucigalpa | PriceSmart | 1841 | 1582 | 259 | 86 % |  |  |  |
| Tegucigalpa | Walmart | 16564 | 15175 | 1389 | 92 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 13 | 21 |
| Precio por unidad: probable error | 7 | 9 | 6 | 7 | 24 | 53 |
| Precio por unidad: revisar | 26 | 21 | 16 | 3 | 28 | 94 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 91 | 46 | 113 | 22 | 366 | 638 |
| Corregido en la web | 7 | 5 | 1 | 5 | 6 | 24 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 8 | 13 | 22 |
| Precio por unidad: probable error | 14 | 27 | 8 | 29 | 78 |
| Precio por unidad: revisar | 25 | 19 | 2 | 23 | 69 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 40 | 25 | 360 | 454 |
| Corregido en la web | 5 | 29 | 3 | 29 | 66 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
