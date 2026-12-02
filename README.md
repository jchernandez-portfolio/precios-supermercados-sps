# Errores de datos en Súper Compras

Actualizado automáticamente el 2026-12-02 a partir del catálogo publicado (San Pedro Sula: 2026-12-01T11:45:27.262302Z; Tegucigalpa: 2026-12-01T11:48:01.732415Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2026-12-01 11:27 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2026-12-01 11:26 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2026-12-01 08:39 | 3 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2026-12-01 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2026-12-01 11:19 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2026-12-01 11:39 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2026-12-01 08:46 | 3 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2026-12-01 08:53 | 2 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2026-12-01 11:19 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-01 08:36 | 3 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-01 08:39 | 3 | Al día |

## Fotos de producto

52,077 de 56,779 productos con foto (92 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 31681 | 28765 | 2916 | 91 % | 21673 | 6883 | 130 |
| San Pedro Sula | Colonial | 8354 | 7130 | 1224 | 85 % |  |  |  |
| San Pedro Sula | Los Andes | 6353 | 6122 | 231 | 96 % |  |  |  |
| San Pedro Sula | La Colonia | 7230 | 7128 | 102 | 99 % |  |  |  |
| San Pedro Sula | PriceSmart | 1839 | 1590 | 249 | 86 % |  |  |  |
| San Pedro Sula | Walmart | 14680 | 13554 | 1126 | 92 % |  |  |  |
| Tegucigalpa | Total | 25098 | 23312 | 1786 | 93 % | 20624 | 2622 | 4 |
| Tegucigalpa | La Colonia | 7675 | 7538 | 137 | 98 % |  |  |  |
| Tegucigalpa | Paiz | 9443 | 9135 | 308 | 97 % |  |  |  |
| Tegucigalpa | PriceSmart | 1853 | 1602 | 251 | 86 % |  |  |  |
| Tegucigalpa | Walmart | 16830 | 15529 | 1301 | 92 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 8 | 13 | 21 |
| Precio por unidad: probable error | 7 | 8 | 6 | 7 | 25 | 53 |
| Precio por unidad: revisar | 26 | 24 | 17 | 3 | 30 | 100 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 90 | 47 | 113 | 22 | 369 | 641 |
| Corregido en la web | 7 | 5 | 1 | 5 | 7 | 25 |

## Tegucigalpa

| Problema | La Colonia | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 1 | 8 | 13 | 22 |
| Precio por unidad: probable error | 14 | 29 | 8 | 32 | 83 |
| Precio por unidad: revisar | 28 | 24 | 2 | 28 | 82 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 30 | 40 | 25 | 361 | 456 |
| Corregido en la web | 5 | 29 | 3 | 30 | 67 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
