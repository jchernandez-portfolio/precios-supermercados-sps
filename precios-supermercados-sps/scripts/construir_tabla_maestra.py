#!/usr/bin/env python3
"""Tabla maestra por código de barras: contrasta la tabla curada con las tiendas.

Prototipo de sólo lectura: no consulta ni escribe Turso, no usa IA ni red. Parte
de una tabla curada (``codigo_barras``, ``Marca Homologada``,
``Producto Homologado``, ``medida_oficial``, ``unidad``) y de los índices
públicos del catálogo (``search.json`` + ``barcodes.json`` por ciudad), y deja:

- ``tabla_maestra.csv``: una fila por GTIN con campos separados, nombre estándar
  armado siempre con la misma fórmula, estado y motivos;
- ``por_revisar.csv``: sólo las filas con un problema, las más visibles primero;
- ``codigos_nuevos.csv``: códigos del catálogo que la tabla curada no tiene;
- ``mismo_nombre_otro_codigo.csv``: candidatos a ser el mismo producto con otro
  código; no se unen solos;
- ``resumen.json``.

Convención de la tabla curada: ``medida_oficial`` es el contenido TOTAL y
``unidad`` cuántas piezas trae ("2130 ml", 6 = seis de 355 ml). "1 unit" quiere
decir que no hay medida.

La tabla curada nunca se corrige aquí: una diferencia manda la fila a revisión.
Que una tienda coincida respalda el dato, pero no lo prueba: la tabla curada pudo
salir de esa misma tienda. Por eso "confirmada" exige dos cadenas independientes
(Walmart y Paiz comparten catálogo y cuentan como una).

    python scripts/construir_tabla_maestra.py --tabla tabla.csv \\
        --ciudad sps=DIR/sps-search.json,DIR/sps-barcodes.json --salida DIR
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from precios_supermercados.gtin_policy import SHARED_PRODUCT_MASTERS, restricted_circulation_reason
from precios_supermercados.identifiers import canonicalize_gtin
from precios_supermercados.product_homologation import (
    PresentationSignature,
    SourceProductRecord,
    fold_text,
    normalize_brand,
)
from precios_supermercados.product_identity_v2 import resolve_presentation_v2
from precios_supermercados.product_master import golden_variant_labels

COLUMNAS_TABLA = ("codigo_barras", "Marca Homologada", "Producto Homologado", "medida_oficial", "unidad")
COLUMNAS_SALIDA = (
    "codigo_barras", "marca", "producto", "contenido_total", "medida", "unidades", "contenido_por_unidad",
    "nombre_estandar", "categoria", "estado", "motivos", "cadenas", "tarjetas_repetidas", "nombres_en_tiendas",
)
# Categorías en las que un producto sin gramos ni mililitros necesita revisión.
CONSUMIBLES = frozenset({
    "Alimentos", "Bebidas y tabaco", "Limpieza", "Cuidado personal y belleza", "Mascotas",
})
SIN_MARCA = "Genérico"
MARCAS_DE_RELLENO = frozenset({"supplier brand"})  # la tienda no supo la marca
_EMPAQUE_RE = re.compile(
    r"(?i)\b(\d{1,3})\s*-?\s*(?:pack|pk|paq)\b|\bpack\s+(?:de\s+)?(\d{1,3})\s*(?:u|un|und|uds?|unidades)\b")
TOLERANCIA = Decimal("0.03")  # redondeo de etiqueta: 355 ml contra 12 oz, 198.4 g contra 7 oz
ONZA = {"mass_g": Decimal("28.349523125"), "volume_ml": Decimal("29.5735295625")}
DIMENSION = {"g": "mass_g", "ml": "volume_ml"}

CONFIRMADA = "confirmada"
UNA_FUENTE = "una_fuente"
SIN_MEDIDA = "sin_medida"
SIN_TIENDA = "sin_tienda"
REVISAR = "revisar"


class TablaMaestraError(ValueError):
    """Entrada con un formato que no se puede usar sin adivinar."""


@dataclass(frozen=True, slots=True)
class FilaCurada:
    gtin: str
    codigo: str
    marca: str
    producto: str
    total: Decimal
    medida: str  # g, ml o unit
    unidades: int

    @property
    def tiene_medida(self) -> bool:
        return self.medida in DIMENSION

    @property
    def piezas(self) -> int:
        """Piezas del paquete; "240 unit" en 3 paquetes son 240."""
        return self.unidades if self.tiene_medida else max(int(self.total), self.unidades)


@dataclass(frozen=True, slots=True)
class Tarjeta:
    """Una tarjeta del catálogo público; ``cadenas`` ya la agrupó el motor."""

    ciudad: str
    tarjeta_id: str
    nombre: str
    marca: str | None
    presentacion: str | None
    categoria: str | None
    cadenas: tuple[str, ...]


@dataclass(slots=True)
class Resultado:
    fila: FilaCurada
    estado: str
    motivos: list[str] = field(default_factory=list)
    por_unidad: Decimal | None = None
    tarjetas: Sequence[Tarjeta] = ()


def leer_tabla(path: Path) -> dict[str, FilaCurada]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        faltan = [c for c in COLUMNAS_TABLA if c not in (reader.fieldnames or ())]
        if faltan:
            raise TablaMaestraError(f"faltan columnas: {', '.join(faltan)}")
        filas: dict[str, FilaCurada] = {}
        for numero, row in enumerate(reader, start=2):
            codigo = row["codigo_barras"].strip()
            gtin = canonicalize_gtin(codigo)
            if gtin is None:
                raise TablaMaestraError(f"línea {numero}: código de barras inválido")
            if gtin in filas:
                raise TablaMaestraError(f"línea {numero}: código de barras repetido")
            partes = row["medida_oficial"].split()
            try:
                total, unidades = Decimal(partes[0]), int(row["unidad"])
            except (IndexError, InvalidOperation, ValueError):
                raise TablaMaestraError(f"línea {numero}: medida o unidad ilegible") from None
            if len(partes) != 2 or partes[1] not in {*DIMENSION, "unit"} or total <= 0 or unidades <= 0:
                raise TablaMaestraError(f"línea {numero}: medida o unidad ilegible")
            filas[gtin] = FilaCurada(gtin, codigo, row["Marca Homologada"].strip(),
                                     row["Producto Homologado"].strip(), total, partes[1], unidades)
    return filas


def leer_ciudad(ciudad: str, search: Path, barcodes: Path) -> dict[str, list[Tarjeta]]:
    indice = json.loads(search.read_text(encoding="utf-8"))
    codigos = json.loads(barcodes.read_text(encoding="utf-8"))
    largo = codigos["id_prefix_length"]
    por_prefijo: dict[str, Tarjeta] = {}
    for valores in indice["rows"]:
        row = dict(zip(indice["columns"], valores))
        por_prefijo[row["id"][:largo]] = Tarjeta(
            ciudad, row["id"], row["product_name"], row["brand"], row["presentation"], row["category"],
            tuple(indice["retailers"][i] for i in row["retailers"]),
        )
    salida: dict[str, list[Tarjeta]] = {}
    for gtin, ids in codigos["codes"].items():
        # Un código en varias tarjetas trae la lista de prefijos.
        encontradas = [por_prefijo[i] for i in ([ids] if isinstance(ids, str) else ids) if i in por_prefijo]
        if encontradas:
            salida[gtin] = encontradas
    return salida


def familia(cadena: str) -> str:
    """Walmart y Paiz publican el mismo catálogo: son una sola fuente."""
    return next((nombre for nombre, miembros in SHARED_PRODUCT_MASTERS.items() if cadena in miembros), cadena)


def _cerca(a: Decimal, b: Decimal) -> bool:
    return abs(a - b) / max(a, b) <= TOLERANCIA


def _firmas(tarjeta: Tarjeta) -> list[PresentationSignature]:
    """Medidas que declara la tarjeta: la del nombre y la publicada, por separado."""
    firmas = []
    for texto in (tarjeta.nombre, tarjeta.presentacion):
        if not texto:
            continue
        firma, _ = resolve_presentation_v2(SourceProductRecord(
            source_record_id=tarjeta.tarjeta_id, supermarket_id=tarjeta.cadenas[0], source_name=texto,
            source_category=tarjeta.categoria,
        ))
        if firma is not None and firma.dimension != "count":
            firmas.append(firma)
    return firmas


def comparar_medida(fila: FilaCurada, tarjeta: Tarjeta) -> tuple[bool | None, Decimal | None]:
    """(coincide, contenido por unidad). ``None`` = la tienda no declara medida."""
    firmas = _firmas(tarjeta)
    if not firmas or not fila.tiene_medida:
        return None, None
    dimension = DIMENSION[fila.medida]
    for firma in firmas:
        factor = ONZA[dimension] if firma.dimension == "ounce" else Decimal(1)
        if firma.dimension not in {"ounce", dimension}:
            continue
        total = firma.total_base * factor
        if firma.pack_count > 1 and firma.pack_count == fila.unidades and _cerca(total, fila.total):
            return True, total / firma.pack_count
        if _cerca(total, fila.total):
            return True, None
        # "3 Pack - 150 ml": la tienda publica el contenido de cada pieza.
        if fila.unidades > 1 and _cerca(total * fila.unidades, fila.total):
            return True, total
    return False, None


def _compacto(texto: str | None) -> str:
    return (fold_text(texto) or "").replace(" ", "")


def comparar_marca(fila: FilaCurada, tarjeta: Tarjeta) -> bool | None:
    """``None`` = la tienda no trae marca y el nombre tampoco la muestra."""
    curada = _compacto(fila.marca)
    if curada in _compacto(tarjeta.nombre):
        return True
    publicada = normalize_brand(tarjeta.marca)
    if publicada is None or publicada in MARCAS_DE_RELLENO:
        return None
    # "Tom and Jerry" / "Tom Jerry": basta con que una contenga las palabras de la otra.
    palabras, otras = set(publicada.split()), set((fold_text(fila.marca) or "").split())
    if palabras <= otras or otras <= palabras:
        return True
    publicada = publicada.replace(" ", "")
    return curada in publicada or publicada in curada


def _marca_ajena(fila: FilaCurada, tarjeta: Tarjeta) -> bool:
    """La tienda da una marca que la fila «Genérico» no menciona en ningún lado."""
    publicada = normalize_brand(tarjeta.marca)
    return (publicada is not None and publicada not in MARCAS_DE_RELLENO
            and publicada.replace(" ", "") not in _compacto(fila.producto))


def empaque_distinto(fila: FilaCurada, tarjeta: Tarjeta) -> bool:
    """La tienda vende un paquete de otro número de piezas ("6 Pack" contra 1)."""
    piezas = {int(a or b) for a, b in _EMPAQUE_RE.findall(tarjeta.nombre)}
    return bool(piezas) and not piezas & {fila.unidades, fila.piezas}


def _raices(texto: str) -> set[str]:
    # "PROTEXJabonAvena" → "PROTEX Jabon Avena": Colonial y Los Andes pegan palabras.
    separado = re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ0-9])", " ", texto)
    return {t[:4] for t in (fold_text(separado) or "").split() if len(t) >= 4 and not t[0].isdigit()}


def mismo_producto(fila: FilaCurada, tarjeta: Tarjeta) -> bool:
    """Falso sólo si el nombre de la tienda no comparte ninguna palabra."""
    tienda = _raices(tarjeta.nombre)
    return not tienda or bool(tienda & _raices(f"{fila.producto} {fila.marca}"))


def _variantes(nombre: str) -> frozenset[str]:
    return golden_variant_labels(re.sub(r"(?i)\bsemi[\s-]*descremad", "semidescremad", nombre))


def evaluar(fila: FilaCurada, tarjetas: Sequence[Tarjeta]) -> Resultado:
    resultado = Resultado(fila, REVISAR, tarjetas=tarjetas)
    motivos = resultado.motivos
    if restricted_circulation_reason(fila.gtin):
        motivos.append("codigo_interno_de_tienda")
    if not tarjetas:
        resultado.estado = REVISAR if motivos else SIN_TIENDA
        return resultado

    marcas = [comparar_marca(fila, t) for t in tarjetas]
    if fila.marca == SIN_MARCA:
        if any(_marca_ajena(fila, t) for t in tarjetas):
            motivos.append("generico_con_marca_en_tienda")
    elif False in marcas and True not in marcas:
        motivos.append("marca_distinta")
    if any(marca is not True and not mismo_producto(fila, t) for marca, t in zip(marcas, tarjetas)):
        motivos.append("posible_otro_producto")

    if any(empaque_distinto(fila, t) for t in tarjetas):
        motivos.append("empaque_distinto")

    propias = _variantes(fila.producto)
    if any(propias and (otras := _variantes(t.nombre)) and not propias & otras for t in tarjetas):
        motivos.append("variante_distinta")

    a_favor: set[str] = set()
    en_contra = False
    for tarjeta in tarjetas:
        coincide, por_unidad = comparar_medida(fila, tarjeta)
        if coincide:
            a_favor.update(familia(c) for c in tarjeta.cadenas)
            resultado.por_unidad = resultado.por_unidad or por_unidad
        elif coincide is False:
            en_contra = True
    consumible = any(t.categoria in CONSUMIBLES for t in tarjetas)
    if en_contra:
        motivos.append("medida_distinta_entre_tiendas" if a_favor else "medida_distinta")
    if not fila.tiene_medida and consumible:
        if any(_firmas(t) for t in tarjetas):
            motivos.append("falta_medida_tienda_la_trae")
        elif fila.piezas == 1:  # "24 rollos" o "10 bolsas" ya es un tamaño
            motivos.append("falta_medida")

    if not motivos:
        if not fila.tiene_medida:
            resultado.estado = SIN_MEDIDA
        else:
            resultado.estado = CONFIRMADA if len(a_favor) >= 2 else UNA_FUENTE
    return resultado


def _numero(valor: Decimal) -> str:
    return format(valor.quantize(Decimal("0.01")).normalize(), "f")


def nombre_estandar(fila: FilaCurada, por_unidad: Decimal | None = None) -> str:
    """«Producto Marca, contenido», siempre con la misma fórmula."""
    nombre = fila.producto
    if fila.marca != SIN_MARCA and _compacto(fila.marca) not in _compacto(nombre):
        nombre = f"{nombre} {fila.marca}"
    if fila.tiene_medida:
        if fila.unidades > 1 and por_unidad is not None:
            return f"{nombre}, {fila.unidades} x {_numero(por_unidad)} {fila.medida}"
        nombre = f"{nombre}, {_numero(fila.total)} {fila.medida}"
        return f"{nombre} ({fila.unidades} unidades)" if fila.unidades > 1 else nombre
    return f"{nombre}, {fila.piezas} unidades" if fila.piezas > 1 else nombre


def _repetidas(tarjetas: Iterable[Tarjeta]) -> int:
    """Tarjetas de más: sólo debería haber una por ciudad."""
    return sum(n - 1 for n in Counter(t.ciudad for t in tarjetas).values())


def fila_salida(r: Resultado) -> dict[str, object]:
    f = r.fila
    return {
        "codigo_barras": f.codigo, "marca": f.marca, "producto": f.producto,
        "contenido_total": _numero(f.total) if f.tiene_medida else "",
        "medida": f.medida if f.tiene_medida else "",
        "unidades": f.piezas,
        "contenido_por_unidad": _numero(r.por_unidad) if r.por_unidad is not None else "",
        "nombre_estandar": nombre_estandar(f, r.por_unidad),
        "categoria": next((t.categoria for t in r.tarjetas if t.categoria), ""),
        "estado": r.estado, "motivos": "; ".join(r.motivos),
        "cadenas": ", ".join(sorted({c for t in r.tarjetas for c in t.cadenas})),
        "tarjetas_repetidas": _repetidas(r.tarjetas),
        "nombres_en_tiendas": " | ".join(sorted({t.nombre for t in r.tarjetas})),
    }


def construir(tabla: Mapping[str, FilaCurada], catalogo: Mapping[str, Sequence[Tarjeta]]) -> list[Resultado]:
    return [evaluar(fila, catalogo.get(gtin, ())) for gtin, fila in tabla.items()]


def mismo_nombre(resultados: Sequence[Resultado]) -> list[list[Resultado]]:
    """Códigos distintos con nombre y medida idénticos: candidatos, nunca se unen solos."""
    grupos: defaultdict[str, list[Resultado]] = defaultdict(list)
    for r in resultados:
        if r.fila.tiene_medida and r.tarjetas:
            grupos[_compacto(nombre_estandar(r.fila))].append(r)
    return [g for g in grupos.values() if len(g) > 1]


def resumir(resultados: Sequence[Resultado], catalogo: Mapping[str, Sequence[Tarjeta]],
            nuevos: Sequence[str]) -> dict[str, object]:
    repetidas: Counter[str] = Counter()
    for r in resultados:
        if extra := _repetidas(r.tarjetas):
            repetidas[r.estado] += extra
    sin_fila = sum(_repetidas(catalogo[g]) for g in nuevos)
    gemelos = mismo_nombre(resultados)
    return {
        "filas": len(resultados),
        "codigos_en_catalogo": len(catalogo),
        "codigos_nuevos": len(nuevos),
        "estados": dict(Counter(r.estado for r in resultados).most_common()),
        "motivos": dict(Counter(m for r in resultados for m in r.motivos).most_common()),
        "tarjetas_repetidas_por_estado": {**dict(repetidas.most_common()), "sin_fila_en_la_tabla": sin_fila},
        "mismo_nombre_otro_codigo": {"grupos": len(gemelos), "codigos": sum(map(len, gemelos))},
    }


def _escribir(path: Path, columnas: Sequence[str], filas: Iterable[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columnas)
        writer.writeheader()
        writer.writerows(filas)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Construye la tabla maestra por código de barras (sólo lectura).")
    parser.add_argument("--tabla", type=Path, required=True)
    parser.add_argument("--ciudad", action="append", required=True, metavar="NOMBRE=SEARCH,BARCODES")
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args(argv)

    catalogo: defaultdict[str, list[Tarjeta]] = defaultdict(list)
    for opcion in args.ciudad:
        ciudad, _, rutas = opcion.partition("=")
        search, _, barcodes = rutas.partition(",")
        if not (ciudad and search and barcodes):
            parser.error("--ciudad necesita NOMBRE=SEARCH,BARCODES")
        for gtin, tarjetas in leer_ciudad(ciudad, Path(search), Path(barcodes)).items():
            catalogo[gtin].extend(tarjetas)
    try:
        tabla = leer_tabla(args.tabla)
    except TablaMaestraError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    resultados = construir(tabla, catalogo)
    nuevos = sorted(catalogo.keys() - tabla.keys())
    args.salida.mkdir(parents=True, exist_ok=True)
    _escribir(args.salida / "tabla_maestra.csv", COLUMNAS_SALIDA, map(fila_salida, resultados))
    revisar = sorted((r for r in resultados if r.estado == REVISAR),
                     key=lambda r: (-_repetidas(r.tarjetas), -len({c for t in r.tarjetas for c in t.cadenas}),
                                    r.fila.gtin))
    _escribir(args.salida / "por_revisar.csv", COLUMNAS_SALIDA, map(fila_salida, revisar))
    _escribir(args.salida / "codigos_nuevos.csv", ("codigo_barras", "categoria", "cadenas", "nombres_en_tiendas"), (
        {"codigo_barras": g, "categoria": next((t.categoria for t in catalogo[g] if t.categoria), ""),
         "cadenas": ", ".join(sorted({c for t in catalogo[g] for c in t.cadenas})),
         "nombres_en_tiendas": " | ".join(sorted({t.nombre for t in catalogo[g]}))} for g in nuevos))
    _escribir(args.salida / "mismo_nombre_otro_codigo.csv", ("grupo", *COLUMNAS_SALIDA), (
        {"grupo": n, **fila_salida(r)} for n, grupo in enumerate(mismo_nombre(resultados), start=1) for r in grupo))
    resumen = resumir(resultados, catalogo, nuevos)
    (args.salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
