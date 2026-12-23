"""Uniones verificadas con datos oficiales: suman ofertas revisadas y nada más."""
from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import pytest

from precios_supermercados.product_homologation import SourceProductRecord
from precios_supermercados.product_homologation_persistence import build_homologation_rows, records_from_product_rows
from precios_supermercados.product_identity_v2 import build_brand_lexicon, profile_product_v2, resolve_gtin_group
from precios_supermercados.size_decisions import OfferEvidence, SizeDecision
from precios_supermercados.uniones_verificadas import (
    DEFAULT_PATH,
    UnionVerificadaError,
    leer_uniones,
    uniones_vigentes,
)

MOSTAZA = "00041500000251"
NOMBRES = {"comisariato_los_andes": "Frenchs yellow mustard 14oz.", "la_colonia": "Mostaza Frenchs Clásica Bote 14 Oz"}


def ofertas(nombres: dict[str, str]) -> list:
    records = [SourceProductRecord(source_record_id=store, supermarket_id=store, source_name=name, barcode=MOSTAZA)
               for store, name in nombres.items()]
    lexicon = build_brand_lexicon(records)
    return [profile_product_v2(record, brand_lexicon=lexicon) for record in records]


def quedan(nombres: dict[str, str], decision: SizeDecision | None = None, **kwargs) -> set[str]:
    result, _ = resolve_gtin_group(MOSTAZA, ofertas(nombres), decision, **kwargs)
    return {member.record.supermarket_id for member in result[0]}


def decidir(valor: str, **kwargs) -> SizeDecision:
    return SizeDecision(MOSTAZA, "size", Decimal(valor), "g", **kwargs)


def test_une_ofertas_revisadas_que_el_texto_separa() -> None:
    assert quedan(NOMBRES, unions={}) == set()
    assert quedan(NOMBRES) == set(NOMBRES)


def test_si_un_super_cambia_el_nombre_la_union_deja_de_aplicar() -> None:
    assert quedan({**NOMBRES, "la_colonia": "Mostaza Frenchs Con Miel 14 Oz"}) == set()


def test_una_oferta_sin_revisar_que_choca_sale_sola() -> None:
    otra = {**NOMBRES, "colonial": "HEINZ Relish Dulce 900g"}
    assert quedan(otra) == set(NOMBRES)


def test_la_oferta_con_otro_tamano_toma_el_contenido_oficial() -> None:
    union = uniones_vigentes()[MOSTAZA]
    nombres = {**NOMBRES, "la_colonia": "Mostaza Frenchs Clásica Bote 12 Oz"}
    union = replace(union, ofertas=union.ofertas | {("la_colonia", "mostaza frenchs clasica bote 12 oz")})
    details: dict[str, object] = {}
    resolve_gtin_group(MOSTAZA, ofertas(nombres), unions={MOSTAZA: union}, details=details)
    assert [value.total_base for value in details["corrections"].values()] == [Decimal(396)]


def test_la_decision_guardada_manda_sobre_el_registro() -> None:
    assert quedan(NOMBRES, SizeDecision(MOSTAZA, "different_products")) == set()
    details: dict[str, object] = {}
    resolve_gtin_group(MOSTAZA, ofertas(NOMBRES), decidir("500"), details=details)
    assert {value.total_base for value in details["corrections"].values()} == {Decimal(500)}


def test_la_foto_que_contradice_el_tamano_sigue_aparte() -> None:
    nombres = {**NOMBRES, "walmart": "Mostaza Amarilla Clásica French's - 396 g"}
    foto = OfferEvidence("la_colonia", Decimal(226), "g", "human")
    union = uniones_vigentes()[MOSTAZA]
    union = replace(union, ofertas=union.ofertas | {("walmart", "mostaza amarilla clasica french s 396 g")})
    kept = quedan(nombres, decidir("396", evidence=(foto,)), unions={MOSTAZA: union})
    assert kept == {"comisariato_los_andes", "walmart"}


def test_una_cadena_con_dos_productos_del_mismo_codigo_no_se_une() -> None:
    members = ofertas(NOMBRES)
    repetida = replace(members[0], record=replace(members[0].record, source_record_id="otra"))
    remaining = resolve_gtin_group(MOSTAZA, [*members, repetida])[0][0]
    assert "comisariato_los_andes" not in {member.record.supermarket_id for member in remaining}


def test_los_perfiles_quedan_listos_para_comparar() -> None:
    rows = build_homologation_rows(records_from_product_rows([
        (1, "comisariato_los_andes", NOMBRES["comisariato_los_andes"], "Frenchs", "UN", "Salsas", MOSTAZA),
        (2, "la_colonia", NOMBRES["la_colonia"], "Frenchs", "14 Oz", "Aderezos", MOSTAZA),
    ]), updated_at_utc="2026-12-22T00:00:00Z")
    assert {row.comparison_status for row in rows} == {"ready"}
    assert len({row.canonical_product_id for row in rows}) == 1


def test_tambien_une_productos_que_se_venden_por_unidades(tmp_path: Path) -> None:
    """Rasuradoras, pañales o bolsitas de té: el contenido oficial se cuenta en unidades."""
    nombres = {"colonial": "GILLETTE Rasuradora UltraGrip8UN", "la_colonia": "Prestobarba Gillette Ultragrip 3 8Un",
               "walmart": "Máquina de Afeitar Desechable Prestobarba Ultragrip3 - 8 Uds"}
    path = tmp_path / "uniones.json"
    path.write_text(json.dumps({"schema": "rpi-uniones-verificadas/v1", "aprobado_por": "human:x", "aprobado_utc": "x",
                                "uniones": [{"gtin": MOSTAZA, "marca": "Gillette", "producto": "Ultragrip 3",
                                             "valor": "8", "unidad": "unit", "fuente": "https://gillette.com.mx/",
                                             "ofertas": nombres}]}), encoding="utf-8")
    assert quedan(nombres, unions={}) != set(nombres)
    assert quedan(nombres, unions=leer_uniones(path)) == set(nombres)


def test_registro_del_repositorio_es_valido() -> None:
    uniones = leer_uniones(DEFAULT_PATH)
    assert len(uniones) == 309
    # Revisadas y descartadas: pepperoni original/de pavo, galleta simple/ajonjolí, etc.
    assert not {"00037600398855", "00059290573732", "00041449301976", "00051500040065",
                "00068437389082", "00036200219294"} & set(uniones)
    # Tercera tanda: tés por bolsitas, y contenido de listas oficiales de EE. UU. (Iowa, California).
    assert (uniones["00072310001671"].decision.net_content_value, uniones["00072310001671"].decision.net_content_unit) \
        == (Decimal(20), "unit")
    assert uniones["00665072630144"].decision.net_content_value == Decimal(397)
    # Segunda tanda: caja sola/paquete de 2, otro aroma, otra línea, tinte/retocador.
    assert not {"00016000435094", "00037000800699", "07509552889598", "08901526566068"} & set(uniones)


@pytest.mark.parametrize("cambio", [
    {"gtin": "00041500000252"}, {"unidad": "oz"}, {"valor": "0"}, {"valor": "x"}, {"fuente": "nota"},
    {"ofertas": {"la_colonia": "Mostaza"}}, {"ofertas": {"la_colonia": "a", "otro": "b"}}, {"extra": 1},
])
def test_registro_invalido_falla_cerrado(tmp_path: Path, cambio: dict[str, object]) -> None:
    document = json.loads(DEFAULT_PATH.read_text(encoding="utf-8"))
    document["uniones"] = [{**document["uniones"][0], **cambio}]
    path = tmp_path / "uniones.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(UnionVerificadaError):
        leer_uniones(path)


def test_registro_sin_aprobacion_o_repetido_falla(tmp_path: Path) -> None:
    document = json.loads(DEFAULT_PATH.read_text(encoding="utf-8"))
    path = tmp_path / "uniones.json"
    for malo in ({**document, "aprobado_por": ""}, {**document, "uniones": document["uniones"][:1] * 2}):
        path.write_text(json.dumps(malo), encoding="utf-8")
        with pytest.raises(UnionVerificadaError):
            leer_uniones(path)
