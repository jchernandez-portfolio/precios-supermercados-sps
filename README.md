# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-07 a partir del catálogo publicado (San Pedro Sula: 2026-12-06T22:09:16.567814Z; Tegucigalpa: 2026-12-06T22:11:30.182892Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-06 11:27 | 10 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-06 11:26 | 10 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-06 11:24 | 10 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-06 11:18 | 10 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-06 11:18 | 10 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-06 11:39 | 10 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-06 11:31 | 10 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-06 11:38 | 10 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-06 11:18 | 10 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-06 21:57 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-06 22:01 | 0 | Al día |

## Fotos de producto

51,157 de 56,327 productos con foto (91 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31406 | 28296 | 3110 | 90 % | 21292 | 6794 | 130 |
| San Pedro Sula | Colonial | 7939 | 6768 | 1171 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6363 | 6113 | 250 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7374 | 7197 | 177 | 98 % |  |  |  |
| San Pedro Sula | PriceSmart | 1893 | 1588 | 305 | 84 % |  |  |  |
| San Pedro Sula | Walmart | 14552 | 13318 | 1234 | 92 % |  |  |  |
| Tegucigalpa | Total | 24921 | 22861 | 2060 | 92 % | 20222 | 2574 | 4 |
| Tegucigalpa | La Colonia | 7845 | 7627 | 218 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9447 | 9074 | 373 | 96 % |  |  |  |
| Tegucigalpa | PriceSmart | 1873 | 1581 | 292 | 84 % |  |  |  |
| Tegucigalpa | Walmart | 16526 | 15096 | 1430 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 6 | 8 | 6 | 7 | 20 | 47 |
| Precio por unidad: revisar | 22 | 24 | 16 | 3 | 26 | 91 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 87 | 46 | 113 | 24 | 360 | 630 |
| Corregido en la web | 7 | 5 | 1 | 3 | 6 | 22 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 8 | 13 | 22 |
| Precio por unidad: probable error | 18 | 24 | 8 | 26 | 76 |
| Precio por unidad: revisar | 30 | 24 | 2 | 27 | 83 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 40 | 25 | 358 | 452 |
| Corregido en la web | 5 | 29 | 3 | 30 | 67 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
