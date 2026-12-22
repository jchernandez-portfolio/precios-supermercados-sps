"""Tabla maestra por código de barras: contraste de la tabla curada con las tiendas."""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from decimal import Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "construir_tabla_maestra", ROOT / "scripts" / "construir_tabla_maestra.py")
tm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = tm
SPEC.loader.exec_module(tm)

GTIN = "00750894621330"


def fila(marca="Mazola", producto="Margarina Reducida en Grasa Mazola", total="400", medida="g", unidades=1, gtin=GTIN):
    return tm.FilaCurada(gtin, gtin[1:], marca, producto, Decimal(total), medida, unidades)


def tarjeta(nombre, presentacion=None, cadenas=("walmart",), marca="Mazola", categoria="Alimentos", ciudad="sps", n="a"):
    return tm.Tarjeta(ciudad, n * 24, nombre, marca, presentacion, categoria, cadenas)


def test_dos_cadenas_independientes_confirman():
    r = tm.evaluar(fila(), [tarjeta("Margarina Mazola 400 Gr", "400 g", ("la_colonia",)),
                            tarjeta("Margarina Mazola - 400 g", "400 g", n="b")])
    assert (r.estado, r.motivos) == (tm.CONFIRMADA, [])


def test_walmart_y_paiz_son_una_sola_fuente():
    r = tm.evaluar(fila(), [tarjeta("Margarina Mazola - 400 g", "400 g", ("walmart", "paiz"))])
    assert r.estado == tm.UNA_FUENTE


@pytest.mark.parametrize(("total", "medida", "nombre", "categoria"), [
    ("198", "g", "Doritos Mazola 7 oz", "Alimentos"),
    ("355", "ml", "Refresco Mazola 12 oz", "Bebidas y tabaco"),
])
def test_redondeo_de_onzas_no_es_conflicto(total, medida, nombre, categoria):
    r = tm.evaluar(fila(total=total, medida=medida), [tarjeta(nombre, categoria=categoria)])
    assert "medida_distinta" not in r.motivos


def test_medida_distinta_va_a_revision():
    r = tm.evaluar(fila(), [tarjeta("Margarina Mazola 400 Gr", "400 g", ("la_colonia",)),
                            tarjeta("Margarina Mazola - 450 g", "450 g", n="b")])
    assert (r.estado, r.motivos) == (tm.REVISAR, ["medida_distinta_entre_tiendas"])
    assert tm.evaluar(fila(), [tarjeta("Margarina Mazola - 450 g", "450 g")]).motivos == ["medida_distinta"]


def test_paquete_con_contenido_por_pieza():
    f = fila(total="450", medida="ml", unidades=3)
    r = tm.evaluar(f, [tarjeta("Pasta Dental Mazola 3 Pack - 150 ml", "150 ml", categoria="Cuidado personal y belleza")])
    assert (r.estado, r.por_unidad) == (tm.UNA_FUENTE, Decimal(150))
    assert tm.nombre_estandar(f, r.por_unidad).endswith("Mazola, 3 x 150 ml")


def test_unidad_contra_paquete_no_se_mezcla():
    r = tm.evaluar(fila(), [tarjeta("Margarina Mazola 400 g", "400 g", ("la_colonia",)),
                            tarjeta("Margarina Mazola 6 Pack", None, n="b")])
    assert (r.estado, r.motivos) == (tm.REVISAR, ["empaque_distinto"])


def test_doy_pack_no_es_un_paquete():
    assert not tm.empaque_distinto(fila(), tarjeta("Limpiador Mazola Doy Pack 500 Ml"))
    assert tm.empaque_distinto(fila(), tarjeta("Jabón Mazola 400Gr Pack 4Un"))


def test_sabor_distinto_va_a_revision():
    r = tm.evaluar(fila(producto="Yogurt de Fresa Mazola"), [tarjeta("Yogurt Mazola Durazno 400 g", "400 g")])
    assert r.motivos == ["variante_distinta"]
    leche = fila(producto="Leche Semidescremada Mazola", total="946", medida="ml")
    assert tm.evaluar(leche, [tarjeta("Leche Mazola Semi-Descremada 946 ml", "946 ml")]).estado == tm.UNA_FUENTE


def test_falta_medida_solo_importa_en_consumibles():
    sin = fila(total="1", medida="unit")
    assert tm.evaluar(sin, [tarjeta("Margarina Mazola")]).motivos == ["falta_medida"]
    assert tm.evaluar(sin, [tarjeta("Margarina Mazola 400 g", "400 g")]).motivos == ["falta_medida_tienda_la_trae"]
    assert tm.evaluar(sin, [tarjeta("Muñeca Mazola", categoria="Juguetes")]).estado == tm.SIN_MEDIDA
    rollos = fila(total="1", medida="unit", unidades=24)
    assert tm.evaluar(rollos, [tarjeta("Papel Mazola 24 Rollos", categoria="Limpieza")]).estado == tm.SIN_MEDIDA


def test_marca_y_producto_ajenos():
    r = tm.evaluar(fila(), [tarjeta("Co-Diovan 160/25 14 Comprimidos", marca="Novartis")])
    assert r.motivos == ["marca_distinta", "posible_otro_producto"]
    jerry = fila(marca="Tom and Jerry", producto="Vaso Tom and Jerry")
    assert tm.comparar_marca(jerry, tarjeta("Vaso Vidrio", marca="Tom Jerry")) is True
    assert tm.comparar_marca(fila(), tarjeta("Vaso", marca="Supplier Brand")) is None


def test_codigo_interno_y_sin_tienda():
    assert tm.evaluar(fila(), []).estado == tm.SIN_TIENDA
    assert tm.evaluar(fila(gtin="02000000000008"), []).motivos == ["codigo_interno_de_tienda"]


def test_nombre_estandar_agrega_la_marca_una_sola_vez():
    assert tm.nombre_estandar(fila()) == "Margarina Reducida en Grasa Mazola, 400 g"
    assert tm.nombre_estandar(fila(producto="Margarina")) == "Margarina Mazola, 400 g"
    assert tm.nombre_estandar(fila(marca="Genérico", producto="Mecha", medida="unit", total="1")) == "Mecha"


def _tabla(path, *filas):
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle).writerows([tm.COLUMNAS_TABLA, *filas])
    return path


@pytest.mark.parametrize("mala", [
    ("0750894621331", "M", "P", "400 g", "1"),
    ("0750894621330", "M", "P", "cuatro g", "1"),
    ("0750894621330", "M", "P", "400 lb", "1"),
    ("0750894621330", "M", "P", "400 g", "x"),
])
def test_tabla_ilegible_se_rechaza(tmp_path, mala):
    with pytest.raises(tm.TablaMaestraError):
        tm.leer_tabla(_tabla(tmp_path / "t.csv", mala))


def test_codigo_repetido_con_otro_largo_se_rechaza(tmp_path):
    with pytest.raises(tm.TablaMaestraError, match="repetido"):
        tm.leer_tabla(_tabla(tmp_path / "t.csv", ("0750894621330", "M", "P", "400 g", "1"),
                             ("750894621330", "M", "P", "400 g", "1")))


def test_corrida_completa(tmp_path):
    tabla = _tabla(tmp_path / "t.csv", ("0750894621330", "Mazola", "Margarina Mazola", "400 g", "1"))
    columnas = ["id", "product_name", "brand", "presentation", "category", "retailers"]
    search = tmp_path / "s.json"
    search.write_text(json.dumps({"columns": columnas, "retailers": ["la_colonia", "walmart"], "rows": [
        ["aaaaaaaa11", "Margarina Mazola 400 Gr", "Mazola", "400 g", "Alimentos", [0]],
        ["bbbbbbbb11", "Margarina Mazola - 400 g", "Mazola", "400 g", "Alimentos", [1]],
        ["cccccccc11", "Maíz El Migo 240 g", "El Migo", "240 g", "Alimentos", [1]],
    ]}), encoding="utf-8")
    codigos = tmp_path / "b.json"
    codigos.write_text(json.dumps({"id_prefix_length": 8, "codes": {
        GTIN: ["aaaaaaaa", "bbbbbbbb"], "00012656001065": "cccccccc"}}), encoding="utf-8")
    salida = tmp_path / "out"
    assert tm.main(["--tabla", str(tabla), "--ciudad", f"sps={search},{codigos}", "--salida", str(salida)]) == 0
    resumen = json.loads((salida / "resumen.json").read_text(encoding="utf-8"))
    assert resumen["estados"] == {tm.CONFIRMADA: 1}
    assert resumen["codigos_nuevos"] == 1
    assert resumen["tarjetas_repetidas_por_estado"] == {tm.CONFIRMADA: 1, "sin_fila_en_la_tabla": 0}
    with (salida / "tabla_maestra.csv").open(encoding="utf-8-sig", newline="") as handle:
        (row,) = csv.DictReader(handle)
    assert (row["codigo_barras"], row["tarjetas_repetidas"]) == ("0750894621330", "1")
