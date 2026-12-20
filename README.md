# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-20 a partir del catálogo publicado (San Pedro Sula: 2026-12-20T11:47:48.739592Z; Tegucigalpa: 2026-12-20T11:50:04.257671Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-20 11:27 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-20 11:26 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-20 11:25 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-20 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-20 11:19 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-20 11:36 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-20 11:34 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-20 11:41 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-20 11:19 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-20 11:23 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-20 11:27 | 0 | Al día |

## Fotos de producto

48,388 de 53,709 productos con foto (90 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 30440 | 27191 | 3249 | 89 % | 20291 | 6693 | 129 |
| San Pedro Sula | Colonial | 8206 | 6899 | 1307 | 84 % |  |  |  |
| San Pedro Sula | Los Andes | 6359 | 6093 | 266 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7343 | 7096 | 247 | 97 % |  |  |  |
| San Pedro Sula | PriceSmart | 1805 | 1461 | 344 | 81 % |  |  |  |
| San Pedro Sula | Walmart | 13484 | 12365 | 1119 | 92 % |  |  |  |
| Tegucigalpa | Total | 23269 | 21197 | 2072 | 91 % | 18717 | 2421 | 4 |
| Tegucigalpa | La Colonia | 7766 | 7476 | 290 | 96 % |  |  |  |
| Tegucigalpa | Paiz | 9345 | 8869 | 476 | 95 % |  |  |  |
| Tegucigalpa | PriceSmart | 1799 | 1461 | 338 | 81 % |  |  |  |
| Tegucigalpa | Walmart | 14977 | 13688 | 1289 | 91 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 13 | 22 |
| Precio por unidad: probable error | 6 | 8 | 7 | 7 | 19 | 47 |
| Precio por unidad: revisar | 24 | 26 | 17 | 3 | 28 | 98 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 89 | 44 | 112 | 21 | 289 | 555 |
| Corregido en la web | 7 | 5 | 1 | 2 | 5 | 20 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 11 | 13 | 26 |
| Precio por unidad: probable error | 17 | 32 | 7 | 27 | 83 |
| Precio por unidad: revisar | 32 | 21 | 4 | 26 | 83 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 30 | 39 | 23 | 280 | 372 |
| Corregido en la web | 5 | 25 | 3 | 23 | 56 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
