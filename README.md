# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-11 a partir del catálogo publicado (San Pedro Sula: 2026-12-10T11:47:26.586846Z; Tegucigalpa: 2026-12-10T11:49:06.506348Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-10 11:30 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-10 11:26 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-10 11:25 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-10 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-10 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-10 11:39 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-10 11:32 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-10 11:39 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-10 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-10 11:22 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-10 11:26 | 0 | Al día |

## Fotos de producto

50,598 de 56,035 productos con foto (90 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31232 | 28006 | 3226 | 90 % | 21043 | 6752 | 130 |
| San Pedro Sula | Colonial | 7803 | 6627 | 1176 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6352 | 6098 | 254 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7377 | 7158 | 219 | 97 % |  |  |  |
| San Pedro Sula | PriceSmart | 1828 | 1523 | 305 | 83 % |  |  |  |
| San Pedro Sula | Walmart | 14461 | 13162 | 1299 | 91 % |  |  |  |
| Tegucigalpa | Total | 24803 | 22592 | 2211 | 91 % | 19992 | 2536 | 3 |
| Tegucigalpa | La Colonia | 7765 | 7510 | 255 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9324 | 8931 | 393 | 96 % |  |  |  |
| Tegucigalpa | PriceSmart | 1822 | 1518 | 304 | 83 % |  |  |  |
| Tegucigalpa | Walmart | 16512 | 14984 | 1528 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 6 | 8 | 7 | 7 | 21 | 49 |
| Precio por unidad: revisar | 21 | 28 | 18 | 3 | 28 | 98 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 84 | 47 | 111 | 21 | 361 | 624 |
| Corregido en la web | 6 | 5 | 1 | 3 | 7 | 22 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 9 | 13 | 23 |
| Precio por unidad: probable error | 17 | 30 | 8 | 27 | 82 |
| Precio por unidad: revisar | 31 | 24 | 2 | 28 | 85 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 30 | 36 | 22 | 352 | 440 |
| Corregido en la web | 5 | 27 | 3 | 30 | 65 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
