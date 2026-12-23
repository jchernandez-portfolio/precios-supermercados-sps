# Tabla maestra por código de barras

Un renglón por código de barras con marca, producto y contenido escritos siempre igual. Sirve para que
el mismo producto no salga repetido y para comparar lo que de verdad es igual. La tabla **no vive en este
repositorio** (es público): lo comprobado va a la base de datos (ver abajo). Aquí van las reglas, el avance y el plan.

## Reglas

1. Sin código de barras no entra. Un código es un renglón; Walmart y Paiz cuentan como una cadena.
2. **Verificado** exige una fuente oficial que muestre juntos el código, el producto y el contenido.
   Que varias cadenas coincidan no basta.
3. El nombre y la descripción que escriben las tiendas nunca son la verdad: sólo ayudan a ubicar el
   producto y avisan cuando algo no cuadra.
4. **Estandarizar no es verificar.** Todos los códigos deben quedar con el mismo formato; sólo los que
   tienen respaldo oficial se marcan como verificados.
5. Si la página de la marca confirma producto y contenido pero no el código, queda por confirmar.
6. No se paga por datos, no se lee la foto como método y no se salta ningún bloqueo de un sitio.

### De dónde sale cada código de barras

| Cadena | De dónde se toma | Programa | Códigos | Sólo ahí |
| --- | --- | --- | ---: | ---: |
| Walmart y Paiz | **Publicado:** campo `ean` del producto en walmart.com.hn y paiz.com.hn | `scrapers/walmart.py`, `scrapers/paiz.py` | 14,542 | 9,796 |
| La Colonia | **Publicado:** campo `ean` del producto en lacolonia.com | `scrapers/la_colonia.py` | 8,269 | 3,478 |
| Colonial | **Derivado:** su campo `barcode` viene vacío; se usa el `sku` sólo si es un código GS1 válido | `scrapers/colonial.py` | 7,471 | 2,849 |
| Comisariato Los Andes | **Reconstruido:** su `code` trae el código sin el último dígito; el programa lo calcula | `scrapers/comisariato_los_andes.py` | 5,630 | 2,684 |
| PriceSmart | No publica código de barras; sus productos no aportan códigos | `scrapers/pricesmart.py` | — | — |

Corte: catálogo del 22-dic-2026. El detalle está en las reglas 13 y 19 de `product-identity-standard-v1.md`.

- **Colonial, revisado a fondo el 23-dic-2026.** `products.json`, que es lo que lee la captura diaria, no incluye el campo
  `barcode`; por eso no servía para saber si existía. Está en la ficha de cada producto (`/products/<nombre>.js`): en 332
  fichas de todo el catálogo viene siempre vacío. Tampoco hay otro código en la página, las descripciones ni los
  programas propios del sitio que se leyeron. El código está en el `sku`: 8,469 de 9,181 son GS1 válidos (al azar sería
  cerca del 10 %) y 4,090 son iguales a uno que publica Walmart, Paiz o La Colonia.
- Que el último dígito sea correcto **no prueba nada en Comisariato**: lo calcula el programa.
- Un código derivado o reconstruido queda respaldado si otra cadena o una fuente oficial tiene el mismo. De los 5,533 que
  sólo aparecen en Colonial o sólo en Comisariato, 1,785 están en una fuente oficial y **3,748 siguen sin respaldo**.

### Fuentes que cuentan como oficiales

- Página o tienda oficial de la marca que muestre el código de barras.
- USDA FoodData Central, openFDA y NIH (EE. UU.).
- Listas de gobiernos: WIC (Minnesota, Oregón, Nebraska, Utah, California y Carolina del Norte) y licores
  de Iowa (EE. UU.), Columbia Británica y Quebec (Canadá).

Open Food Facts es de la comunidad: orienta, pero no verifica. GS1 (consulta gratis) no sirve para esto: en cinco
marcas de la región sólo mostró la empresa dueña del código, sin producto ni contenido.

### Formato estándar

- **Marca:** una sola forma de escribirla. **Producto:** tipo, variante y marca, en español.
- **Contenido:** gramos o mililitros. Lo que se vende por pieza (pañales, rasuradoras, bolsitas de té,
  artículos del hogar, ropa) va en unidades; ahí no "falta" el peso.
- **Palabras:** un solo término por tipo de producto (Pasta Dental, Gel de Baño, Ketchup, Bombillo, Rasuradora,
  Toallas Sanitarias, Aromatizante, Camiseta). En plural lo que viene en cantidad (Galletas, Pañales). Sin tamaños
  ni paréntesis en el nombre.
- **Origen del nombre:** cada renglón dice si salió de una fuente oficial, de una sin confirmar o de la tabla
  anterior, que casi siempre lo tomó del texto de la tienda.
- **Marca por identificar** reemplaza a "Genérico" cuando no se sabe la marca.

## Avance (catálogo del 22-dic-2026, corte del 23-dic)

| Estado | Códigos | En 2 o más cadenas |
| --- | ---: | ---: |
| Verificado | 4,310 | 1,151 |
| Para agregar, completo | 136 | 2 |
| Para agregar, sin tamaño | 15 | 0 |
| Por confirmar, con tamaño | 1,800 | 851 |
| Por confirmar, sin tamaño | 3,268 | 1,594 |
| Sin datos oficiales | 15,978 | 3,102 |
| **Total** | **25,507** | **6,700** |

### Resultado de la fase 1

Ningún código cambió de estado: la fase corrige cómo está escrito, no lo que está comprobado.

| Dato | Códigos |
| --- | ---: |
| Con marca, producto y contenido | 23,401 |
| Sin contenido conocido | 1,864 |
| Sin marca o con marca por identificar | 1,297 |
| Sin nombre (no se llenan con el texto de las tiendas) | 1,018 |
| Mismo nombre y contenido con distinto código, sin unir | 778 en 338 grupos |

Un mismo código puede estar en varias filas. De los completos, 4,438 cuentan como 1 unidad porque se venden por
pieza y la tabla no decía otra cantidad.

Pendientes: 21,061. Las fuentes masivas (USDA, openFDA, NIH, Open Food Facts) ya se cruzaron con los
25,507 códigos. La búsqueda marca por marca fue la que empezó por los que están en varias cadenas.

Verificados según el origen del código: EE. UU. y Canadá 32 %, México 9 %, Centroamérica casi 0 %. Las
marcas de la región casi nunca publican el código de barras; por eso ahí hace falta otra vía.

### Avance de la fase 3 (23-dic-2026)

183 códigos nuevos con fuente oficial, leyendo los sitios de las marcas y dos listas de licores de Canadá. A otros
2 que ya la tenían se les completó el tamaño.

- **Publican código y contenido:** Kraft Heinz, Nivea, Curitas, Trust, Pedigree México, Clorox (EE. UU.), Finish,
  Armor All, Chef Craft, Four Paws, Olay, Tesa y las listas de licores de Columbia Británica y Quebec.
- **Publican el código, pero no el contenido:** Koleston, Wet n Wild, Glad, Herbal Essences y Smirnoff. Siguen por
  confirmar.
- La mayoría de los sitios leídos no muestra el código de barras o rechaza la lectura automática. No se insiste.

## Plan para los 21,061 pendientes

Cubre todos los códigos, estén en una cadena o en varias. Cada pendiente cae en uno de estos grupos:

| Grupo | Códigos |
| --- | ---: |
| Marcas propias de Walmart | 2,576 |
| Otras marcas, en 2 o más cadenas | 5,547 |
| Otras marcas, en una sola cadena | 12,923 |
| Para agregar, sin tamaño | 15 |

| Fase | Qué se hace | Alcance | Estado |
| --- | --- | --- | --- |
| 1 | **Estandarizar todo:** misma forma de escribir marca, producto, contenido y categoría; unidades donde corresponde; detectar marcas duplicadas y renglones vacíos. Lo no verificado queda marcado. | 25,507 | Hecha el 23-dic-2026 |
| 2 | **Marcas propias de Walmart** (Mainstays, Great Value, Equate, Suli y otras): el dueño de la marca es la cadena, así que su ficha sería la fuente oficial, sólo para esas marcas. | 2,576 | Se dejó para después (decisión del dueño, 23-dic-2026) |
| 3 | **Empresa por empresa**, de la que más pendientes tiene a la que menos, sin importar en cuántas cadenas esté. Las 200 primeras reúnen cerca del 45 % y las 500 primeras cerca del 64 % de lo que no es marca propia de Walmart. | 18,470 | En curso |
| 4 | **GS1 (Verified by GS1):** prueba a mano con 30 códigos. Tope de 30 consultas al día; antes de usarlo en serio hay que leer sus condiciones completas. Sería sólo para comprobar, sin copiar sus textos. | 30 | En manos del dueño |
| 5 | **Lo que quede:** decidir si la etiqueta del empaque cuenta como fuente oficial. Contactar fabricantes es la última opción. | Por medir | Requiere decisión |
| 6 | **Mantenimiento:** códigos nuevos del catálogo entran estandarizados y las fuentes oficiales se vuelven a cruzar; sólo se guardan cambios, con historial. | Continuo | Pendiente |

La meta de estandarizar el 100 % es alcanzable. Verificar el 100 % gratis no se puede prometer: depende
de que exista una fuente oficial con el código. Cada fase se mide y se reporta antes de seguir.

## Dónde se guarda

Tabla `verified_products` en Turso: un renglón por código de barras, **sólo con lo que tiene fuente oficial** y
está completo (marca, producto y contenido). Al 23-dic-2026 son 4,455 códigos listos para cargar; otros 6 tienen
fuente oficial pero les falta el tamaño. Lo que está por confirmar no entra.

- Cada carga compara y escribe **sólo lo que cambió**. El valor anterior queda en `verified_product_changes`.
- Cada envío es una parte y sólo toca los códigos que nombra; quitar uno exige pedirlo expresamente.
- La carga es manual: workflow `precios-supermercados-sps-verified-products.yml` (sin marcar «guardar» sólo compara).
  Los datos viven en un repositorio privado del dueño y viajan por partes como entrada de esa corrida: nunca se
  imprimen y en los registros sólo salen cantidades. Las partes van de una en una.
- **Pendiente:** la primera carga. Turso tiene bloqueadas las escrituras hasta que empiece enero de 2027 y cargar
  necesita el permiso del dueño. Escribe unas 4,500 filas; el tope mensual es de 10 millones.
- La página todavía no lee esta tabla.

### Coincidencias no oficiales (`matched_products`)

Tabla aparte para códigos repetidos **sin fuente oficial** en los que coinciden tres cosas: el contenido que dicen dos o
más cadenas, el del archivo maestro y el de Open Food Facts (o sus sitios hermanos de belleza, mascotas y hogar). El
dueño aprobó el 23-dic-2026 trabajar 448; 415 pasaron también la revisión de nombre y marca y 33 siguen por confirmar.

- **No son verificados** y no suman en el avance. En productos que sí tienen contenido oficial, la combinación acertó en
  226 de 227; el nombre y la marca no tienen esa medición.
- Un código con fuente oficial no entra, y si estaba sale en la siguiente carga de esta tabla. Quien lea ambas debe
  preferir `verified_products`. El valor anterior queda en `matched_product_changes`.
- Usa la misma carga manual: el campo `schema` del archivo decide la tabla y cada una rechaza los datos de la otra.
- **Pendiente:** cargar los 415, después de los verificados y con otro permiso del dueño.
- Open Food Facts tiene licencia abierta (ODbL): si estos datos se publican, hay que citar la fuente.

## Cómo llega a la página

Los códigos repetidos ya revisados se unen con `config/homologation/uniones-verificadas-v1.json` (309 al
23-dic-2026), que el motor aplica en cada refresco de homologación. Los nombres de la tabla todavía no se
muestran en la página.
