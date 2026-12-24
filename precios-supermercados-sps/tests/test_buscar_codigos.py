import json
import tempfile
import unittest
from pathlib import Path

from scripts import buscar_codigos as buscar


class Falso:
    """Responde lo que se le diga y anota qué códigos le pidieron."""

    def __init__(self, respuestas):
        self.respuestas, self.pedidos = {k: list(v) for k, v in respuestas.items()}, []

    def __call__(self, codigo):
        self.pedidos.append(codigo)
        return self.respuestas[codigo].pop(0)


SI = (200, {"balance": 9, "product": {"barcode": "1", "titles": {"en": "X"}}})
NO = (404, {"error": {"code": 404}, "balance": 9})
SALDO = (403, {"error": {"code": 403, "description": "Your account balance is empty"}})
CLAVE = (403, {"error": {"code": 403, "description": "JWT expired"}})
CAIDO = (503, {})


class Buscar(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.salida = self.dir / "r.jsonl"

    def corre(self, codigos, api, **k):
        return buscar.buscar(codigos, self.salida, api, espera=lambda s: None, hoy="2026-12-24", **k)

    def filas(self):
        return [json.loads(x) for x in self.salida.read_text().splitlines()]

    def test_guarda_la_respuesta_completa_y_lo_no_encontrado(self):
        r = self.corre(["a", "b"], Falso({"a": [SI], "b": [NO]}))
        self.assertEqual(r["motivo"], "completo")
        self.assertEqual(self.filas(), [
            {"codigo": "a", "fecha": "2026-12-24", "estado": 200, "producto": SI[1]["product"]},
            {"codigo": "b", "fecha": "2026-12-24", "estado": 404, "producto": None}])

    def test_no_vuelve_a_pagar_un_codigo_ya_buscado(self):
        self.corre(["a"], Falso({"a": [SI]}))
        api = Falso({"b": [NO]})
        self.corre(["a", "b"], api)
        self.assertEqual(api.pedidos, ["b"])
        self.assertEqual(len(self.filas()), 2)

    def test_sin_saldo_se_detiene_y_no_marca_el_codigo_como_buscado(self):
        r = self.corre(["a", "b", "c"], Falso({"a": [SI], "b": [SALDO]}))
        self.assertEqual(r["motivo"], "sin saldo")
        self.assertEqual([x["codigo"] for x in self.filas()], ["a"])

    def test_clave_mala_es_un_error(self):
        with self.assertRaisesRegex(buscar.ErrorDeServicio, "JWT expired"):
            self.corre(["a"], Falso({"a": [CLAVE]}))
        self.assertFalse(self.salida.exists() and self.filas())

    def test_reintenta_una_caida_y_si_sigue_se_detiene(self):
        self.corre(["a"], Falso({"a": [CAIDO, SI]}))
        self.assertEqual(self.filas()[0]["estado"], 200)
        with self.assertRaises(buscar.ErrorDeServicio):
            self.corre(["b"], Falso({"b": [CAIDO] * 9}))
        self.assertEqual(len(self.filas()), 1)

    def test_una_respuesta_sin_producto_no_se_guarda_como_encontrada(self):
        with self.assertRaises(buscar.ErrorDeServicio):
            self.corre(["a"], Falso({"a": [(200, {"balance": 1})]}))

    def test_respeta_el_limite_y_el_tiempo(self):
        r = self.corre(["a", "b"], Falso({"a": [NO], "b": [NO]}), limite=1)
        self.assertEqual((r["motivo"], r["buscados"]), ("límite", 1))
        r = self.corre(["a", "b"], Falso({"b": [NO]}), hasta=0, reloj=lambda: 1)
        self.assertEqual((r["motivo"], r["buscados"]), ("tiempo", 0))

    def test_resiste_una_linea_cortada(self):
        self.corre(["a"], Falso({"a": [SI]}))
        with self.salida.open("a") as f:
            f.write('{"codigo": "b", "fe')
        self.corre(["a", "b"], Falso({"b": [NO]}))
        self.assertEqual([x["codigo"] for x in self.filas()], ["a", "b"])


class Clave(unittest.TestCase):
    def test_quita_lo_que_se_pega_de_mas(self):
        self.assertEqual(buscar.limpia_clave(' "Bearer aa.b\nb.c c"\n'), "aa.bb.cc")

    def test_una_clave_sin_forma_de_clave_se_rechaza_sin_mostrarla(self):
        for mala in ("", "abc", "a.b", "a..c", "á.b.c"):
            with self.assertRaises(SystemExit) as e:
                buscar.limpia_clave(mala)
            if mala:
                self.assertNotIn(mala, str(e.exception))


class Lista(unittest.TestCase):
    def test_limpia_junta_y_dice_de_donde_salio(self):
        from scripts import lista_codigos as lista
        C, fuera = lista.junta([
            ("walmart", ["7501031311309", None, "7501031311308"]),
            ("colonial", ["7501031311309", "2000000000008"]),
        ])
        self.assertEqual(C, {"07501031311309": {"colonial": "sku", "walmart": "publicado"}})
        self.assertEqual(fuera, {"walmart": {"sin código": 1, "inválido": 1}, "colonial": {"uso interno": 1}})

    def test_forma_de_consulta(self):
        from scripts import lista_codigos as lista
        self.assertEqual(lista.consulta("07501031311309"), "7501031311309")
        self.assertEqual(lista.consulta("00041500000251"), "041500000251")
        self.assertEqual(lista.consulta("00000075082529"), "75082529")
        self.assertEqual(lista.consulta("17501031311306"), "17501031311306")


if __name__ == "__main__":
    unittest.main()
