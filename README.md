# Errores de datos en Súper Compras

Actualizado automáticamente el 2027-01-01 a partir del catálogo publicado (San Pedro Sula: 2027-01-01T11:55:16.611329Z; Tegucigalpa: 2027-01-01T11:57:40.449989Z).

- [`errores_detectados.csv`](errores_detectados.csv): todo lo que la revisión automática encuentra hoy, una fila por producto y supermercado, con enlace al producto.
- [`errores_confirmados.csv`](errores_confirmados.csv): errores revisados a mano, de dónde vienen (súper o Súper Compras) y su estado.
- [`historial.csv`](historial.csv): cuántos errores había en cada publicación.
- [`frescura.csv`](frescura.csv): última captura aceptada de cada supermercado, día a día.
- [`fotos.csv`](fotos.csv): cobertura de fotos por ciudad y supermercado, día a día.

## Captura diaria

✅ Todos los supermercados se capturaron hoy.

| Ciudad | Supermercado | Sucursal | Última captura (UTC) | Horas | Estado |
|---|---|---|---|---:|---|
| San Pedro Sula | La Colonia | la_colonia_sps | 2027-01-01 11:29 | 0 | Al día |
| San Pedro Sula | Colonial | colonial_sps | 2027-01-01 11:25 | 0 | Al día |
| San Pedro Sula | Walmart | walmart_sps | 2027-01-01 11:24 | 0 | Al día |
| San Pedro Sula | PriceSmart | pricesmart_sps | 2027-01-01 11:18 | 0 | Al día |
| San Pedro Sula | Los Andes | comisariato_los_andes_sps | 2027-01-01 11:18 | 0 | Al día |
| Tegucigalpa | La Colonia | la_colonia_tgu | 2027-01-01 11:40 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_ffaa | 2027-01-01 11:30 | 0 | Al día |
| Tegucigalpa | Walmart | walmart_tgu_el_sauce | 2027-01-01 11:37 | 0 | Al día |
| Tegucigalpa | PriceSmart | pricesmart_tgu | 2027-01-01 11:18 | 0 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_multiplaza | 2026-12-31 11:22 | 24 | Al día |
| Tegucigalpa | Paiz | paiz_tgu_proceres | 2026-12-31 11:27 | 24 | Al día |

## Fotos de producto

40,143 de 45,920 productos con foto (87 %). Las fotos v2 se publican en dos tamaños; hd = detalle real para 800 px, sd = suficiente para tarjetas, low = foto chica.

| Ciudad | Supermercado | Productos | Con foto | Sin foto | % | hd | sd | low |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| San Pedro Sula | Total | 29014 | 25368 | 3646 | 87 % | 18878 | 6303 | 116 |
| San Pedro Sula | Colonial | 8142 | 6767 | 1375 | 83 % |  |  |  |
| San Pedro Sula | Los Andes | 6243 | 5888 | 355 | 94 % |  |  |  |
| San Pedro Sula | La Colonia | 7297 | 6889 | 408 | 94 % |  |  |  |
| San Pedro Sula | PriceSmart | 1752 | 1400 | 352 | 80 % |  |  |  |
| San Pedro Sula | Walmart | 12593 | 11233 | 1360 | 89 % |  |  |  |
| Tegucigalpa | Total | 16906 | 14775 | 2131 | 87 % | 13741 | 984 | 1 |
| Tegucigalpa | Paiz | 9104 | 8586 | 518 | 94 % |  |  |  |
| Tegucigalpa | PriceSmart | 1731 | 1381 | 350 | 80 % |  |  |  |
| Tegucigalpa | Walmart | 14024 | 12438 | 1586 | 89 % |  |  |  |

## San Pedro Sula

| Problema | Colonial | La Colonia | Los Andes | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|---:|---:|
| Peso o volumen imposible | 0 | 0 | 0 | 9 | 11 | 20 |
| Precio por unidad: probable error | 3 | 8 | 6 | 7 | 16 | 40 |
| Precio por unidad: revisar | 27 | 31 | 15 | 3 | 22 | 98 |
| Medida mal escrita por el súper | 0 | 0 | 0 | 0 | 1 | 1 |
| Sin presentación | 80 | 42 | 99 | 22 | 256 | 499 |
| Corregido en la web | 7 | 3 | 1 | 3 | 5 | 19 |

## Tegucigalpa

| Problema | Paiz | PriceSmart | Walmart | Total |
|---|---:|---:|---:|---:|
| Peso o volumen imposible | 2 | 10 | 12 | 24 |
| Precio por unidad: probable error | 32 | 8 | 29 | 69 |
| Precio por unidad: revisar | 19 | 3 | 24 | 46 |
| Medida mal escrita por el súper | 0 | 0 | 1 | 1 |
| Sin presentación | 28 | 25 | 233 | 286 |
| Corregido en la web | 28 | 2 | 26 | 56 |

## Qué significa cada problema

- **Peso o volumen imposible** (gravedad alta): La medida que se muestra no puede ser real (más de 50 kg o 60 L en un producto de súper): el súper escribió mal la medida o un código se leyó como peso.
- **Precio por unidad: probable error** (gravedad alta): El precio por kg/L es 100 veces mayor o 20 veces menor que el de su tipo de producto: el tamaño o el precio están mal publicados.
- **Precio por unidad: revisar** (gravedad media): El precio por kg/L es entre 20 y 100 veces mayor que el de su tipo: puede ser error o un producto muy pequeño (té en sobres, repuestos, pegamento).
- **Medida mal escrita por el súper** (gravedad media): El nombre trae un espacio dentro del número ("40 0Ml") y no se puede leer la medida.
- **Distinto entre ciudades** (gravedad media): El mismo producto del mismo súper sale por libra en una ciudad y no en la otra.
- **Sin presentación** (gravedad baja): El nombre termina en un número sin unidad ("Ensure 237"): no se sabe qué mide.
- **Corregido en la web** (gravedad info): El súper publica mal la medida ("1100 Lt", "397 Oz" que son gramos) y la web la corrige con un patrón seguro; sigue mal en el súper.
