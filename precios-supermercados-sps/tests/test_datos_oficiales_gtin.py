"""Datos oficiales por GTIN: el texto de la tienda alarma, nunca llena un campo."""
from __future__ import annotations

import csv
import gzip
import io
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import datos_oficiales_gtin as oficial
from construir_tabla_maestra import Tarjeta

RAGU = "00036200013694"
SULA = "07421000800231"


def tarjeta(nombre: str, presentacion: str | None = None, marca: str | None = "Ragu", cadena: str = "colonial",
            ciudad: str = "sps") -> Tarjeta:
    return Tarjeta(ciudad, f"{cadena:0<24}"[:24], nombre, marca, presentacion, "Alimentos", (cadena,))


def usda(publicado: str = "16 oz/453 g", producto: str = "CLASSIC ALFREDO SAUCE", marca: str = "RAGU") -> oficial.Ficha:
    return oficial.Ficha("usda", (marca, "Mizkan America"), producto, publicado, "2024-01-01")


def off(publicado: str = "453 g", marca: str = "Ragú", **extra: bool) -> oficial.Ficha:
    return oficial.Ficha("off", (marca,), "Classic Alfredo", publicado, **extra)


@pytest.mark.parametrize(("texto", "total", "medida", "unidades"), [
    ("12.5 FL OZ/370 mL", "370", "ml", 1),
    ("16 oz/1 lbs/453.5 g", "453.5", "g", 1),
    ("10.5 ONZ", "297.67", "g", 1),
    ("16 OZA", "473.18", "ml", 1),
    ("6 x 330 ml", "1980", "ml", 6),
    ("1,5 L", "1500", "ml", 1),
    ("22.5 oz.", "637.86", "g", 1),
])
def test_contenido_prefiere_lo_metrico(texto: str, total: str, medida: str, unidades: int) -> None:
    leido = oficial.leer_contenido(texto)
    assert leido is not None
    assert (leido.total.quantize(Decimal("0.01")), leido.medida, leido.unidades) == (
        Decimal(total).quantize(Decimal("0.01")), medida, unidades)


@pytest.mark.parametrize("texto", ["", None, "12 unidades", "0 g", "vitamina B12"])
def test_sin_contenido_legible_no_se_inventa(texto: str | None) -> None:
    assert oficial.leer_contenido(texto) is None


def test_estados_segun_fuentes_independientes() -> None:
    def estado(**fichas: oficial.Ficha) -> str:
        return oficial.decidir(RAGU, fichas).estado

    assert estado(usda=usda(), off=off()) == oficial.CONFIRMADO
    assert estado(usda=usda()) == oficial.OFICIAL
    assert estado(off=off()) == oficial.UNA_FUENTE
    assert estado(off=off("")) == oficial.INCOMPLETO
    assert estado() == oficial.SIN_DATOS


def test_ficha_copiada_del_usda_no_es_segunda_fuente() -> None:
    dato = oficial.decidir(RAGU, {"usda": usda(), "off": off(del_usda=True)})
    assert (dato.estado, dato.fuentes) == (oficial.OFICIAL, ("usda",))


def test_fuentes_que_se_contradicen_van_a_conflicto() -> None:
    assert oficial.decidir(RAGU, {"usda": usda(), "off": off("30 g")}).estado == oficial.CONFLICTO
    assert oficial.decidir(RAGU, {"usda": usda(), "off": off(marca="Prego")}).estado == oficial.CONFLICTO
    # "INCA'S FOOD … 15 OZ" con 42.52 g: el propio USDA se equivoca.
    assert oficial.decidir(RAGU, {"usda": usda("42.52 g", "DRIED CORN, 15 OZ")}).estado == oficial.CONFLICTO


@pytest.mark.parametrize(("publicado", "nombre", "contradice"), [
    ("32 OZA", "ORGANIC COCONUT MILK 32 oz", False),  # onza líquida escrita a secas
    ("9.87 ONZ", "Butter Popcorn, 3.3 oz., 3-Count", False),
    ("0.97 ONZ", "Smoked Sticks, 6g Protein Per Serving, 0.97 oz.", False),
    ("15.909 ONZ", "14.5 Fluid Ounce 12 oz Syrup", True),
])
def test_nombre_del_usda_contra_su_contenido(publicado: str, nombre: str, contradice: bool) -> None:
    contenido = oficial.leer_contenido(publicado)
    assert contenido is not None
    assert oficial.nombre_contradice(contenido, nombre) is contradice


def test_union_acepta_la_tienda_que_escribio_mal_el_peso() -> None:
    dato = oficial.decidir(RAGU, {"usda": usda("800 g")})
    tarjetas = [tarjeta("Ragu Alfredo 800 g", "800 g"), tarjeta("RAGU Alfred 750g", "750 g", cadena="walmart")]
    assert oficial.proponer_union(dato, tarjetas) == []
    assert oficial.alarma(dato, tarjetas) == "medida"


def test_union_dudosa_se_manda_a_revisar() -> None:
    dato = oficial.decidir(RAGU, {"usda": usda("800 g")})
    buena = tarjeta("Ragu Alfredo 800 g", "800 g")
    assert oficial.proponer_union(dato, [buena, tarjeta("Prego Alfredo 800 g", "800 g", "Prego")]) == ["marca_distinta"]
    assert oficial.proponer_union(dato, [buena, tarjeta("Ragu Alfredo 200 g", "200 g")]) == ["medida_muy_distinta"]
    assert oficial.proponer_union(dato, [buena, tarjeta("Ragu Alfredo 12 pack")]) == ["empaque_sin_confirmar"]
    assert oficial.proponer_union(dato, [buena, tarjeta("Ragu Alfredo fat free 800 g", "800 g")]) == [
        "variante_distinta"]
    assert oficial.proponer_union(dato, [tarjeta("Ragu Alfredo"), tarjeta("Ragu Alfredo Salsa")]) == [
        "ninguna_tienda_coincide"]


def _zip_usda(ruta: Path) -> Path:
    marcas = ("fdc_id", "brand_owner", "brand_name", "subbrand_name", "gtin_upc", "package_weight", "modified_date")
    filas = [
        ("1", "Mizkan", "RAGU", "", "036200013694", "15 oz/425 g", "2019-01-01"),
        ("2", "Mizkan", "RAGU", "", "00036200013694", "16 oz/453 g", "2022-01-01"),
        ("3", "Mizkan", "RAGU", "", "036200013694", "", "2024-01-01"),  # más nueva, pero sin contenido
        ("4", "Otra", "OTRA", "", "012345678905", "1 kg", "2024-01-01"),  # fuera del catálogo
    ]
    with zipfile.ZipFile(ruta, "w") as paquete:
        for nombre, columnas, datos in (
            ("branded_food.csv", marcas, filas),
            ("food.csv", ("fdc_id", "description"), [(f[0], f"ALFREDO {f[0]}") for f in filas]),
        ):
            texto = io.StringIO()
            csv.writer(texto).writerows([columnas, *datos])
            paquete.writestr(f"FoodData/{nombre}", texto.getvalue())
    return ruta


def test_usda_usa_la_ultima_version_que_declara_contenido(tmp_path: Path) -> None:
    fichas = oficial.leer_usda(_zip_usda(tmp_path / "u.zip"), frozenset({RAGU}))
    assert set(fichas) == {RAGU}
    assert (fichas[RAGU].producto, fichas[RAGU].publicado) == ("ALFREDO 2", "16 oz/453 g")


def _volcado(*filas: str) -> io.BytesIO:
    return io.BytesIO(gzip.compress("\n".join(filas).encode() + b"\n"))


def test_comunidad_lee_solo_el_catalogo_y_marca_lo_importado() -> None:
    fichas = oficial.leer_comunidad("off", _volcado(
        "code\tcreator\tproduct_name\tquantity\tbrands",
        "0036200013694\tusda-ndb-import\tAlfredo\t453 g\tRagu, Mizkan",
        "7421000800231\tkiliweb\tMalteada\t\tSula",
        "no-es-codigo\tx\tx\tx\tx",
        "0012345678905\tx\tOtro\t1 kg\tOtra",
    ), frozenset({RAGU, SULA}))
    assert set(fichas) == {RAGU, SULA}
    assert fichas[RAGU].del_usda and fichas[RAGU].marcas == ("Ragu", "Mizkan")
    assert not fichas[SULA].completa


def test_comunidad_con_otro_formato_se_rechaza() -> None:
    with pytest.raises(oficial.DatosOficialesError):
        oficial.leer_comunidad("off", _volcado("codigo\tnombre"), frozenset({RAGU}))


def test_fecha_usda_mas_reciente() -> None:
    pagina = "".join(f"/x/FoodData_Central_branded_food_csv_{f}.zip " for f in ("2025-12-18", "2026-10-29", "2026-04-30"))
    assert oficial.ultima_fecha_usda(pagina) == "2026-10-29"
    with pytest.raises(oficial.DatosOficialesError):
        oficial.ultima_fecha_usda("<html></html>")


def test_sin_usda_se_detiene_y_sin_otra_base_avisa() -> None:
    def falla() -> dict[str, oficial.Ficha]:
        raise OSError("red")

    with pytest.raises(oficial.DatosOficialesError):
        oficial.reunir(frozenset({RAGU}), {"usda": falla})
    fichas, fallas = oficial.reunir(frozenset({RAGU}), {"usda": lambda: {RAGU: usda()}, "off": falla})
    assert (set(fichas[RAGU]), fallas) == ({"usda"}, ["off"])


def test_archivos_no_llenan_nada_con_texto_de_tienda(tmp_path: Path) -> None:
    ciudades = {"sps": {
        RAGU: [tarjeta("Salsa Ragu 453 g", "453 g"), tarjeta("RAGU Alfredo 1l", "453 g", cadena="walmart")],
        SULA: [tarjeta("Malteada Sula 200 ml", "200 ml", "Sula"), tarjeta("SULA Malteada 6u", None, "Sula", "walmart")],
    }}
    resumen = oficial.generar(ciudades, {RAGU: {"usda": usda(producto="=ALFREDO")}}, [], tmp_path)
    with (tmp_path / "datos_oficiales.csv").open(encoding="utf-8-sig") as archivo:
        datos = list(csv.DictReader(archivo))
    assert [(d["codigo_barras"], d["marca"], d["producto"], d["contenido_total"]) for d in datos] == [
        ("0036200013694", "RAGU", "'=ALFREDO", "453")]
    pendientes = (tmp_path / "pendientes.csv").read_text(encoding="utf-8-sig")
    assert "7421000800231" in pendientes
    assert "Malteada" not in pendientes
    assert resumen["codigos_con_tarjetas_repetidas"]["sin_dato_oficial"] == 1
