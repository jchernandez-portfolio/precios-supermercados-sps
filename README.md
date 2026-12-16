# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-16 a partir del catálogo publicado (San Pedro Sula: 2026-12-16T11:52:40.469076Z; Tegucigalpa: 2026-12-16T11:55:14.596125Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-16 11:26 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-16 11:25 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-16 07:06 | 4 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-16 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-16 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-16 11:35 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-16 07:13 | 4 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-16 07:20 | 4 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-16 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-16 11:22 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-16 11:27 | 0 | Al día |

## Fotos de producto

50,554 de 56,249 productos con foto (90 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31508 | 28075 | 3433 | 89 % | 21080 | 6780 | 130 |
| San Pedro Sula | Colonial | 8200 | 6895 | 1305 | 84 % |  |  |  |
| San Pedro Sula | Los Andes | 6353 | 6092 | 261 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7328 | 7095 | 233 | 97 % |  |  |  |
| San Pedro Sula | PriceSmart | 1753 | 1452 | 301 | 83 % |  |  |  |
| San Pedro Sula | Walmart | 14610 | 13240 | 1370 | 91 % |  |  |  |
| Tegucigalpa | Total | 24741 | 22479 | 2262 | 91 % | 19879 | 2530 | 4 |
| Tegucigalpa | La Colonia | 7750 | 7485 | 265 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9214 | 8782 | 432 | 95 % |  |  |  |
| Tegucigalpa | PriceSmart | 1785 | 1480 | 305 | 83 % |  |  |  |
| Tegucigalpa | Walmart | 16478 | 14923 | 1555 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 12 | 20 |
| Precio por unidad: probable error | 6 | 9 | 7 | 7 | 20 | 49 |
| Precio por unidad: revisar | 25 | 26 | 17 | 3 | 24 | 95 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 91 | 46 | 108 | 20 | 360 | 625 |
| Corregido en la web | 7 | 5 | 1 | 3 | 5 | 21 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 9 | 12 | 23 |
| Precio por unidad: probable error | 16 | 33 | 8 | 27 | 84 |
| Precio por unidad: revisar | 31 | 22 | 2 | 26 | 81 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 32 | 23 | 357 | 441 |
| Corregido en la web | 5 | 28 | 3 | 24 | 60 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
