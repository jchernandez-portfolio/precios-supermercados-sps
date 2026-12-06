# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-06 a partir del catálogo publicado (San Pedro Sula: 2026-12-05T11:48:40.653161Z; Tegucigalpa: 2026-12-05T11:50:37.164631Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-05 11:29 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-05 11:26 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-05 11:24 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-05 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-05 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-05 11:39 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-05 11:31 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-05 11:38 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-05 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-05 11:22 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-05 11:26 | 0 | Al día |

## Fotos de producto

51,136 de 56,233 productos con foto (91 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31309 | 28243 | 3066 | 90 % | 21257 | 6777 | 130 |
| San Pedro Sula | Colonial | 7882 | 6724 | 1158 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6363 | 6114 | 249 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7341 | 7168 | 173 | 98 % |  |  |  |
| San Pedro Sula | PriceSmart | 1877 | 1592 | 285 | 85 % |  |  |  |
| San Pedro Sula | Walmart | 14557 | 13328 | 1229 | 92 % |  |  |  |
| Tegucigalpa | Total | 24924 | 22893 | 2031 | 92 % | 20260 | 2567 | 4 |
| Tegucigalpa | La Colonia | 7768 | 7557 | 211 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9468 | 9108 | 360 | 96 % |  |  |  |
| Tegucigalpa | PriceSmart | 1889 | 1609 | 280 | 85 % |  |  |  |
| Tegucigalpa | Walmart | 16578 | 15144 | 1434 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 12 | 20 |
| Precio por unidad: probable error | 6 | 8 | 6 | 7 | 20 | 47 |
| Precio por unidad: revisar | 21 | 23 | 16 | 3 | 27 | 90 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 86 | 46 | 114 | 23 | 360 | 629 |
| Corregido en la web | 7 | 5 | 1 | 3 | 6 | 22 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 8 | 13 | 22 |
| Precio por unidad: probable error | 18 | 24 | 8 | 26 | 76 |
| Precio por unidad: revisar | 29 | 24 | 2 | 27 | 82 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 40 | 25 | 358 | 452 |
| Corregido en la web | 5 | 30 | 3 | 31 | 69 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
