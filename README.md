# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-14 a partir del catálogo publicado (San Pedro Sula: 2026-12-13T11:46:50.797387Z; Tegucigalpa: 2026-12-13T11:50:46.011514Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-13 11:29 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-13 11:25 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-13 07:41 | 4 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-13 11:17 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-13 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-13 11:39 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-13 07:53 | 3 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-13 08:01 | 3 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-13 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-13 11:21 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-13 11:26 | 0 | Al día |

## Fotos de producto

48,463 de 54,042 productos con foto (90 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 30493 | 27118 | 3375 | 89 % | 20199 | 6708 | 130 |
| San Pedro Sula | Colonial | 8236 | 6935 | 1301 | 84 % |  |  |  |
| San Pedro Sula | Los Andes | 6352 | 6096 | 256 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7402 | 7168 | 234 | 97 % |  |  |  |
| San Pedro Sula | PriceSmart | 1827 | 1514 | 313 | 83 % |  |  |  |
| San Pedro Sula | Walmart | 13435 | 12128 | 1307 | 90 % |  |  |  |
| Tegucigalpa | Total | 23549 | 21345 | 2204 | 91 % | 18832 | 2453 | 3 |
| Tegucigalpa | La Colonia | 7858 | 7590 | 268 | 97 % |  |  |  |
| Tegucigalpa | Paiz | 9219 | 8785 | 434 | 95 % |  |  |  |
| Tegucigalpa | PriceSmart | 1838 | 1521 | 317 | 83 % |  |  |  |
| Tegucigalpa | Walmart | 15182 | 13695 | 1487 | 90 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 12 | 21 |
| Precio por unidad: probable error | 5 | 9 | 7 | 7 | 20 | 48 |
| Precio por unidad: revisar | 25 | 27 | 17 | 3 | 25 | 97 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 90 | 46 | 109 | 20 | 318 | 583 |
| Corregido en la web | 7 | 5 | 1 | 3 | 4 | 20 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 2 | 9 | 13 | 24 |
| Precio por unidad: probable error | 16 | 31 | 8 | 27 | 82 |
| Precio por unidad: revisar | 30 | 24 | 2 | 28 | 84 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 29 | 31 | 23 | 304 | 387 |
| Corregido en la web | 5 | 29 | 3 | 28 | 65 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
