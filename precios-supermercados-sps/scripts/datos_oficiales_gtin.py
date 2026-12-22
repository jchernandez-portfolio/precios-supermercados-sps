#!/usr/bin/env python3
"""Marca, producto y contenido por código de barras, sin usar el texto de las tiendas.

Amplía la idea de ``preparar_volcados.py`` (sólo marca, corría en una PC): baja una
vez los volcados públicos completos, se queda con los códigos del catálogo público
y guarda los tres datos. Corre en GitHub Actions; no usa llaves, Turso ni IA.

Fuentes:

- USDA FoodData Central (Branded Foods): lo que declara el dueño de la marca.
- Open Food Facts y sus bases hermanas: lo que la comunidad copia de la etiqueta.
  Las fichas que Open Food Facts importó del USDA no cuentan como segunda fuente.

Estados: ``confirmado`` (USDA y la comunidad coinciden en marca y contenido),
``oficial`` (sólo USDA, completo y sin contradicciones), ``conflicto`` (las fuentes
se contradicen), ``una_fuente`` (sólo la comunidad), ``incompleto`` y ``sin_datos``.

El texto de las tiendas nunca llena un campo. Sólo se usa de alarma y para decidir
si las tarjetas repetidas de un código se proponen para unir o para revisar. El
resultado es una propuesta: no cambia el catálogo.

    python scripts/datos_oficiales_gtin.py --datos DIR/published/rpi/v3 --salida DIR
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from typing import BinaryIO

sys.path.insert(0, str(Path(__file__).resolve().parent))

import construir_tabla_maestra as maestra
from precios_supermercados.identifiers import canonicalize_gtin
from precios_supermercados.product_homologation import fold_text

USDA_PAGINA = "https://fdc.nal.usda.gov/download-datasets"
USDA_ARCHIVO = "https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_branded_food_csv_{fecha}.zip"
_USDA_FECHA_RE = re.compile(r"FoodData_Central_branded_food_csv_(\d{4}-\d{2}-\d{2})\.zip")
COMUNIDAD = {
    "off": "https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz",
    "obf": "https://static.openbeautyfacts.org/data/en.openbeautyfacts.org.products.csv.gz",
    "opff": "https://static.openpetfoodfacts.org/data/en.openpetfoodfacts.org.products.csv.gz",
    "opf": "https://static.openproductsfacts.org/data/en.openproductsfacts.org.products.csv.gz",
}
CIUDADES = {"sps": "", "tgu": "cities/tegucigalpa"}
AGENTE = "RPI-datos-oficiales/1.0"

CONFIRMADO = "confirmado"
OFICIAL = "oficial"
CONFLICTO = "conflicto"
UNA_FUENTE = "una_fuente"
INCOMPLETO = "incompleto"
SIN_DATOS = "sin_datos"
SEGUROS = frozenset({CONFIRMADO, OFICIAL})

_METRICAS = {
    "kg": ("g", "1000"), "kgm": ("g", "1000"), "g": ("g", "1"), "gr": ("g", "1"), "grs": ("g", "1"),
    "grm": ("g", "1"), "mg": ("g", "0.001"), "l": ("ml", "1000"), "lt": ("ml", "1000"), "ltr": ("ml", "1000"),
    "cl": ("ml", "10"), "ml": ("ml", "1"), "mlt": ("ml", "1"), "cc": ("ml", "1"),
}
_IMPERIALES = {
    "fl oz": ("ml", "29.5735295625"), "oza": ("ml", "29.5735295625"), "oz": ("g", "28.349523125"),
    "onz": ("g", "28.349523125"), "lb": ("g", "453.59237"), "lbs": ("g", "453.59237"), "lbr": ("g", "453.59237"),
    "pint": ("ml", "473.176473"), "quart": ("ml", "946.352946"), "gal": ("ml", "3785.411784"),
}
_CONTENIDO_RE = re.compile(
    r"(?i)(?<![\w.])(?:(\d{1,3})\s*[x×]\s*)?(\d+(?:[.,]\d+)?|\.\d+)\s*"
    r"(fl\.?\s*oz|kgm|kg|grm|grs|gr|mg|g|ltr|lt|l|cl|mlt|ml|cc|oza|onz|oz|lbs|lbr|lb|pint|quart|gal)\b")
# Las etiquetas del motor están en español; estos productos suelen venir rotulados en inglés.
_VARIANTES_INGLES = {
    "sin azucar": re.compile(r"(?i)\b(?:sugar[\s-]*free|no sugar|unsweetened|zero sugar|sf)\b"),
    "sin grasa": re.compile(r"(?i)\b(?:fat[\s-]*free|non[\s-]*fat|sin grasa)\b"),
    "bajo en grasa": re.compile(r"(?i)\b(?:low[\s-]*fat|reduced fat|bajo en grasa)\b"),
    "bajo en sodio": re.compile(r"(?i)\b(?:less sodium|low sodium|no salt|bajo en sodio|sin sal)\b"),
}
# Una diferencia mayor entre tienda y dato oficial no parece un error de dedo: puede ser otro producto.
RAZON_MAXIMA = Decimal("1.25")

COLUMNAS_DATOS = (
    "codigo_barras", "estado", "marca", "producto", "contenido_total", "medida", "unidades", "fuentes",
    "contenido_publicado", "fecha_usda", "alarma_tiendas", "cadenas", "enlace",
)
COLUMNAS_PENDIENTES = ("codigo_barras", "prefijo", "estado", "motivo", "cadenas", "categoria")
COLUMNAS_UNIONES = (
    "ciudad", "codigo_barras", "propuesta", "motivos", "marca", "producto", "contenido_total", "medida",
    "tarjetas", "publicado_por_tienda",
)


class DatosOficialesError(RuntimeError):
    """Falta una entrada indispensable o vino con otro formato."""


@dataclass(frozen=True, slots=True)
class Contenido:
    total: Decimal
    medida: str  # g o ml
    unidades: int = 1
    onza_ambigua: bool = False  # "oz" a secas: puede ser peso o líquido


@dataclass(frozen=True, slots=True)
class Ficha:
    fuente: str
    marcas: tuple[str, ...]
    producto: str
    publicado: str
    fecha: str = ""
    del_usda: bool = False  # ficha de la comunidad importada del USDA

    @property
    def contenido(self) -> Contenido | None:
        return leer_contenido(self.publicado)

    @property
    def completa(self) -> bool:
        return bool(self.marcas and self.producto and self.contenido)


@dataclass(frozen=True, slots=True)
class Dato:
    gtin: str
    estado: str
    motivo: str = ""
    ficha: Ficha | None = None
    fuentes: tuple[str, ...] = ()


# ------------------------------------------------------------------ contenido y marca


def leer_contenidos(texto: str | None) -> list[Contenido]:
    """Todas las medidas del texto, primero las métricas."""
    metricos, imperiales = [], []
    for piezas, numero, unidad in _CONTENIDO_RE.findall(texto or ""):
        clave = re.sub(r"\s+", " ", unidad.lower().replace(".", " ")).strip()
        clave = "fl oz" if clave.startswith("fl") else clave
        medida, factor = _METRICAS.get(clave) or _IMPERIALES[clave]
        unidades = int(piezas or 1)
        total = Decimal(numero.replace(",", ".")) * Decimal(factor) * unidades
        if total <= 0:
            continue
        (metricos if clave in _METRICAS else imperiales).append(
            Contenido(total, medida, unidades, onza_ambigua=clave in {"oz", "onz"}))
    return metricos + imperiales


def leer_contenido(texto: str | None) -> Contenido | None:
    """"12.5 FL OZ/370 mL" → 370 ml. Prefiere lo métrico; "6 x 330 ml" → 1980 ml en 6."""
    return next(iter(leer_contenidos(texto)), None)


def _en(contenido: Contenido, medida: str) -> Decimal | None:
    """Total en ``medida``; sólo una onza a secas puede leerse como peso o como líquido."""
    if contenido.medida == medida:
        return contenido.total
    if contenido.onza_ambigua and medida == "ml":
        return contenido.total * maestra.ONZA["volume_ml"] / maestra.ONZA["mass_g"]
    return None


def mismo_contenido(a: Contenido, b: Contenido) -> bool:
    for medida in (a.medida, b.medida):
        x, y = _en(a, medida), _en(b, medida)
        if x is not None and y is not None and abs(x - y) / max(x, y) <= maestra.TOLERANCIA:
            return True
    return False


def nombre_contradice(contenido: Contenido, nombre: str) -> bool:
    """El nombre declara medidas y ninguna cuadra, ni sola ni por piezas ("3.3 oz., 3-Count")."""
    medidas = leer_contenidos(nombre)
    piezas = {int(n) for n in re.findall(r"(?<![\d.])(\d{1,2})(?![\d.])", nombre)} | {1}
    return bool(medidas) and not any(
        mismo_contenido(contenido, Contenido(m.total * n, m.medida, n, m.onza_ambigua))
        for m in medidas for n in piezas if n)


def _compacta(texto: str) -> str:
    return re.sub(r"[^a-z0-9]", "", fold_text(texto) or "")


def misma_marca(unas: Iterable[str], otras: Iterable[str]) -> bool:
    a = [c for c in map(_compacta, unas) if len(c) > 1]
    b = [c for c in map(_compacta, otras) if len(c) > 1]
    return any(x in y or y in x for x in a for y in b)


# ------------------------------------------------------------------ fuentes


def _gtin(codigo: str) -> str | None:
    codigo = codigo.strip()
    return canonicalize_gtin(codigo.lstrip("0").zfill(13)) if codigo.isdigit() and len(codigo) <= 14 else None


def leer_usda(archivo: Path, codigos: frozenset[str]) -> dict[str, Ficha]:
    """Última versión de cada código; entre versiones prefiere la que declara contenido."""
    csv.field_size_limit(1 << 30)
    elegidas: dict[str, tuple[tuple[bool, str], str, dict[str, str]]] = {}
    with zipfile.ZipFile(archivo) as paquete:
        def filas(nombre: str) -> Iterator[dict[str, str]]:
            ruta = next((n for n in paquete.namelist() if n.rsplit("/", 1)[-1] == nombre), None)
            if ruta is None:
                raise DatosOficialesError(f"el volcado del USDA no trae {nombre}")
            with paquete.open(ruta) as binario:
                yield from csv.DictReader(io.TextIOWrapper(binario, encoding="utf-8", newline=""))

        for fila in filas("branded_food.csv"):
            gtin = _gtin(fila["gtin_upc"])
            if gtin is None or gtin not in codigos:
                continue
            orden = (leer_contenido(fila["package_weight"]) is not None, fila["modified_date"])
            if gtin not in elegidas or orden >= elegidas[gtin][0]:
                elegidas[gtin] = (orden, fila["fdc_id"], fila)
        ids = {fdc_id for _, fdc_id, _ in elegidas.values()}
        nombres = {f["fdc_id"]: f["description"] for f in filas("food.csv") if f["fdc_id"] in ids}
    return {
        gtin: Ficha("usda", tuple(m for m in dict.fromkeys(
            (fila["brand_name"].strip(), fila["subbrand_name"].strip(), fila["brand_owner"].strip())) if m),
            nombres.get(fdc_id, "").strip(), fila["package_weight"].strip(), fila["modified_date"])
        for gtin, (_, fdc_id, fila) in elegidas.items()
    }


def leer_comunidad(fuente: str, binario: BinaryIO, codigos: frozenset[str]) -> dict[str, Ficha]:
    """Recorre el volcado mientras se descarga: no se guarda en disco ni se carga entero."""
    texto = io.TextIOWrapper(gzip.GzipFile(fileobj=binario), encoding="utf-8", errors="replace", newline="\n")
    columnas = texto.readline().rstrip("\r\n").split("\t")
    marca = next((c for c in ("brands", "brands_en") if c in columnas), None)
    if columnas[0] != "code" or "product_name" not in columnas or marca is None:
        raise DatosOficialesError(f"el volcado {fuente} cambió de formato")
    fichas: dict[str, Ficha] = {}
    for linea in texto:
        gtin = _gtin(linea.split("\t", 1)[0])
        if gtin is None or gtin not in codigos:
            continue
        fila = dict(zip(columnas, linea.rstrip("\r\n").split("\t")))
        ficha = Ficha(fuente, tuple(m.strip() for m in fila.get(marca, "").split(",") if m.strip()),
                      fila.get("product_name", "").strip(), fila.get("quantity", "").strip(),
                      del_usda="usda" in fila.get("creator", "").lower())
        if gtin not in fichas or (ficha.completa and not fichas[gtin].completa):
            fichas[gtin] = ficha
    return fichas


def _abrir(url: str) -> BinaryIO:
    return urllib.request.urlopen(  # noqa: S310 - direcciones fijas de este archivo
        urllib.request.Request(url, headers={"User-Agent": AGENTE}), timeout=120)


def ultima_fecha_usda(pagina: str) -> str:
    fechas = _USDA_FECHA_RE.findall(pagina)
    if not fechas:
        raise DatosOficialesError("la página del USDA no lista el volcado de marcas")
    return max(fechas)


def bajar_usda(codigos: frozenset[str]) -> dict[str, Ficha]:
    with _abrir(USDA_PAGINA) as respuesta:
        fecha = ultima_fecha_usda(respuesta.read().decode("utf-8", "replace"))
    with tempfile.TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "usda.zip"
        with _abrir(USDA_ARCHIVO.format(fecha=fecha)) as respuesta, archivo.open("wb") as destino:
            shutil.copyfileobj(respuesta, destino, 1 << 20)
        print(f"usda: volcado {fecha}", flush=True)
        return leer_usda(archivo, codigos)


def bajar_comunidad(fuente: str, codigos: frozenset[str]) -> dict[str, Ficha]:
    with _abrir(COMUNIDAD[fuente]) as respuesta:
        return leer_comunidad(fuente, respuesta, codigos)


def reunir(codigos: frozenset[str], lectores: Mapping[str, Callable[[], dict[str, Ficha]]],
           ) -> tuple[dict[str, dict[str, Ficha]], list[str]]:
    """Lee todas las bases a la vez. Sin USDA no hay resultado; si falla otra, se avisa y se sigue."""
    fichas: dict[str, dict[str, Ficha]] = {}
    fallas = []
    with ThreadPoolExecutor(max_workers=len(lectores)) as grupo:
        tareas = {fuente: grupo.submit(lector) for fuente, lector in lectores.items()}
        for fuente, tarea in tareas.items():
            try:
                encontradas = tarea.result()
            except (OSError, EOFError, zipfile.BadZipFile, DatosOficialesError) as error:
                if fuente == "usda":
                    raise DatosOficialesError(f"no se pudo leer el USDA: {error}") from error
                fallas.append(fuente)
                print(f"{fuente}: falló ({type(error).__name__}); se sigue sin esa base", flush=True)
                continue
            print(f"{fuente}: {len(encontradas)} códigos del catálogo", flush=True)
            for gtin, ficha in encontradas.items():
                fichas.setdefault(gtin, {})[fuente] = ficha
    return fichas, fallas


# ------------------------------------------------------------------ decisión


def decidir(gtin: str, fichas: Mapping[str, Ficha]) -> Dato:
    usda = fichas.get("usda")
    # Con el USDA presente, lo que la comunidad copió de ahí no agrega nada.
    comunidad = [f for n, f in fichas.items() if n != "usda" and not (usda and f.del_usda)]
    completas = [f for f in comunidad if f.completa]
    fuentes = tuple(f.fuente for f in ([usda] if usda else []) + comunidad)
    if usda and usda.completa:
        contenido = usda.contenido
        assert contenido is not None
        if nombre_contradice(contenido, usda.producto):
            return Dato(gtin, CONFLICTO, "el USDA declara dos contenidos", usda, fuentes)
        for otra in comunidad:
            if otra.contenido and not mismo_contenido(contenido, otra.contenido):
                return Dato(gtin, CONFLICTO, f"contenido: USDA {usda.publicado} / {otra.fuente} {otra.publicado}",
                            usda, fuentes)
            if otra.marcas and not misma_marca(usda.marcas, otra.marcas):
                return Dato(gtin, CONFLICTO, f"marca: USDA {usda.marcas[0]} / {otra.fuente} {otra.marcas[0]}",
                            usda, fuentes)
        return Dato(gtin, CONFIRMADO if completas else OFICIAL, "", usda, fuentes)
    if completas:
        return Dato(gtin, UNA_FUENTE, "sólo la comunidad lo declara completo", completas[0], fuentes)
    if fichas:
        return Dato(gtin, INCOMPLETO, "falta marca, producto o contenido", usda or next(iter(fichas.values())), fuentes)
    return Dato(gtin, SIN_DATOS, "ninguna base tiene el código")


def _fila(dato: Dato) -> maestra.FilaCurada:
    assert dato.ficha is not None
    contenido = dato.ficha.contenido
    assert contenido is not None
    return maestra.FilaCurada(dato.gtin, dato.gtin[1:], dato.ficha.marcas[0], dato.ficha.producto,
                              contenido.total, contenido.medida, contenido.unidades)


def _razon(fila: maestra.FilaCurada, tarjeta: maestra.Tarjeta) -> Decimal | None:
    """Cuántas veces cabe la medida menor en la mayor; ``None`` si son unidades distintas (g contra ml)."""
    razones = [max(f.total_base, fila.total) / min(f.total_base, fila.total)
               for f in maestra._firmas(tarjeta) if f.dimension == maestra.DIMENSION[fila.medida] and f.total_base > 0]
    return min(razones, default=None)


def alarma(dato: Dato, tarjetas: Sequence[maestra.Tarjeta]) -> str:
    if dato.estado not in SEGUROS:
        return ""
    fila = _fila(dato)
    avisos = []
    if any(maestra.comparar_medida(fila, t)[0] is False for t in tarjetas):
        avisos.append("medida")
    if any(maestra.comparar_marca(fila, t) is False for t in tarjetas):
        avisos.append("marca")
    return "; ".join(avisos)


def variantes(nombre: str) -> frozenset[str]:
    return maestra._variantes(nombre) | {v for v, patron in _VARIANTES_INGLES.items() if patron.search(nombre)}


def proponer_union(dato: Dato, tarjetas: Sequence[maestra.Tarjeta]) -> list[str]:
    """Motivos para que una persona revise antes de unir; vacío = se propone unir."""
    fila = _fila(dato)
    motivos = []
    if any(maestra.comparar_marca(fila, t) is False for t in tarjetas):
        motivos.append("marca_distinta")
    # Aunque sólo una tienda la nombre ("fat free", "sin azúcar"), puede ser otro producto.
    if len({variantes(t.nombre) for t in tarjetas}) > 1:
        motivos.append("variante_distinta")
    medidas = [(maestra.comparar_medida(fila, t)[0], t) for t in tarjetas]
    if not any(coincide for coincide, _ in medidas):
        motivos.append("ninguna_tienda_coincide")
    if any(maestra.empaque_distinto(fila, t) and not coincide for coincide, t in medidas):
        motivos.append("empaque_sin_confirmar")
    for coincide, tarjeta in medidas:
        if coincide is False:
            razon = _razon(fila, tarjeta)
            if razon is None or razon > RAZON_MAXIMA:
                motivos.append("medida_muy_distinta")
                break
    return motivos


# ------------------------------------------------------------------ salida


def _celda(valor: object) -> object:
    # Texto de terceros que se abre en Excel: que nunca se lea como fórmula.
    return f"'{valor}" if isinstance(valor, str) and valor.startswith(("=", "+", "-", "@", "\t")) else valor


def _escribir(ruta: Path, columnas: Sequence[str], filas: Iterable[Sequence[object]]) -> None:
    with ruta.open("w", encoding="utf-8-sig", newline="") as destino:
        salida = csv.writer(destino)
        salida.writerow(columnas)
        salida.writerows([_celda(v) for v in fila] for fila in filas)


def _numero(valor: Decimal) -> str:
    return format(valor.quantize(Decimal("0.01")).normalize(), "f")


def _medidas(dato: Dato) -> tuple[str, str, object]:
    contenido = dato.ficha.contenido if dato.ficha else None
    return (_numero(contenido.total), contenido.medida, contenido.unidades) if contenido else ("", "", "")


def _enlace(dato: Dato) -> str:
    if "usda" in dato.fuentes:
        return f"https://fdc.nal.usda.gov/food-search?query={dato.gtin.lstrip('0')}"
    sitio = {"off": "food", "obf": "beauty", "opff": "petfood", "opf": "products"}.get(next(iter(dato.fuentes), ""))
    return f"https://world.open{sitio}facts.org/product/{dato.gtin[1:]}" if sitio else ""


def generar(ciudades: Mapping[str, Mapping[str, Sequence[maestra.Tarjeta]]],
            fichas: Mapping[str, Mapping[str, Ficha]], fallas: Sequence[str], salida: Path) -> dict[str, object]:
    tarjetas: dict[str, list[maestra.Tarjeta]] = {}
    for catalogo in ciudades.values():
        for gtin, propias in catalogo.items():
            tarjetas.setdefault(gtin, []).extend(propias)
    cadenas = {g: len({c for t in ts for c in t.cadenas}) for g, ts in tarjetas.items()}
    datos = {g: decidir(g, fichas.get(g, {})) for g in sorted(tarjetas)}
    por_visibles = sorted(datos.values(), key=lambda d: (-cadenas[d.gtin], d.gtin))

    salida.mkdir(parents=True, exist_ok=True)
    _escribir(salida / "datos_oficiales.csv", COLUMNAS_DATOS, (
        (d.gtin[1:], d.estado, d.ficha.marcas[0] if d.ficha.marcas else "", d.ficha.producto, *_medidas(d),
         " + ".join(d.fuentes), d.ficha.publicado, d.ficha.fecha, alarma(d, tarjetas[d.gtin]), cadenas[d.gtin],
         _enlace(d))
        for d in por_visibles if d.ficha is not None))
    _escribir(salida / "pendientes.csv", COLUMNAS_PENDIENTES, (
        (d.gtin[1:], d.gtin[1:8], d.estado, d.motivo, cadenas[d.gtin], tarjetas[d.gtin][0].categoria or "")
        for d in por_visibles if d.estado not in SEGUROS))

    uniones = []
    propuestas: Counter[str] = Counter()
    for ciudad, catalogo in ciudades.items():
        for gtin, propias in sorted(catalogo.items()):
            if len(propias) < 2:
                continue
            dato = datos[gtin]
            if dato.estado not in SEGUROS:
                propuestas["sin_dato_oficial"] += 1
                continue
            motivos = proponer_union(dato, propias)
            propuestas["revisar" if motivos else "unir"] += 1
            total, medida, _ = _medidas(dato)
            uniones.append((
                ciudad, gtin[1:], "revisar" if motivos else "unir", "; ".join(motivos), dato.ficha.marcas[0],
                dato.ficha.producto, total, medida, " ".join(t.tarjeta_id for t in propias),
                " | ".join(f"{', '.join(t.cadenas)}: {t.nombre} [{t.presentacion or 'sin medida'}]" for t in propias)))
    _escribir(salida / "uniones_propuestas.csv", COLUMNAS_UNIONES, sorted(uniones, key=lambda u: (u[2] != "unir", u[:2])))

    resumen: dict[str, object] = {
        "schema": "rpi-datos-oficiales-gtin/v1",
        "codigos": len(datos),
        "estados": dict(sorted(Counter(d.estado for d in datos.values()).items())),
        "en_dos_o_mas_cadenas": dict(sorted(Counter(
            d.estado for d in datos.values() if cadenas[d.gtin] > 1).items())),
        "con_alarma_de_tiendas": sum(bool(alarma(d, tarjetas[d.gtin])) for d in datos.values()),
        "codigos_con_tarjetas_repetidas": dict(sorted(propuestas.items())),
        "bases_que_fallaron": list(fallas),
    }
    (salida / "resumen.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (salida / "resumen.md").write_text(resumen_md(resumen), encoding="utf-8")
    return resumen


def resumen_md(resumen: Mapping[str, object]) -> str:
    estados, visibles = resumen["estados"], resumen["en_dos_o_mas_cadenas"]
    uniones = resumen["codigos_con_tarjetas_repetidas"]
    lineas = ["## Datos oficiales por código de barras", "", "| Estado | Códigos | En 2+ cadenas |", "|---|---:|---:|"]
    lineas += [f"| {e} | {estados.get(e, 0):,} | {visibles.get(e, 0):,} |"
               for e in (CONFIRMADO, OFICIAL, CONFLICTO, UNA_FUENTE, INCOMPLETO, SIN_DATOS)]
    lineas += ["", "**Códigos con tarjetas repetidas (por ciudad):** "
               + ", ".join(f"{n.replace('_', ' ')} {v:,}" for n, v in uniones.items())]
    if resumen["bases_que_fallaron"]:
        lineas += ["", f"⚠️ Bases que fallaron en esta corrida: {', '.join(resumen['bases_que_fallaron'])}"]
    lineas += ["", "Es una propuesta: no cambia Turso ni la página. Fuentes: USDA FoodData Central; "
               "Open Food Facts y bases hermanas (licencia ODbL).", ""]
    return "\n".join(lineas)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Marca, producto y contenido por código, sin texto de tiendas")
    parser.add_argument("--datos", type=Path, required=True, help="carpeta published/rpi/v3 del catálogo público")
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args(argv)
    ciudades = {}
    for ciudad, carpeta in CIUDADES.items():
        base = args.datos / carpeta
        ciudades[ciudad] = maestra.leer_ciudad(ciudad, base / "search.json", base / "barcodes.json")
    codigos = frozenset(g for catalogo in ciudades.values() for g in catalogo)
    if not codigos:
        raise DatosOficialesError("el catálogo público no trae códigos de barras")
    lectores: dict[str, Callable[[], dict[str, Ficha]]] = {"usda": lambda: bajar_usda(codigos)}
    for fuente in COMUNIDAD:
        lectores[fuente] = lambda fuente=fuente: bajar_comunidad(fuente, codigos)
    fichas, fallas = reunir(codigos, lectores)
    print(json.dumps(generar(ciudades, fichas, fallas, args.salida), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
