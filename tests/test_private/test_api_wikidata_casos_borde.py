"""Tests privados: casos borde de la API Wikidata (GET /juegos, GET /juegos/<id>)."""
" claramente utilice IA para hacer los tests "


from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import pytest
import requests_mock


def _action(request):
    parsed = urlparse(request.url)
    qs = parse_qs(parsed.query)
    return (qs.get("action") or [""])[0], qs


def test_juegos_q_solo_espacios_equivale_a_sin_q(client):
    """GET /juegos?q= o solo espacios tras strip debe listar el catálogo completo (200, lista)."""
    for path in ("/juegos?q=", "/juegos?q=%20%20%20"):
        resp = client.get(path)
        assert resp.status_code == 200
        assert isinstance(resp.get_json(), list)


def test_juegos_fuente_wikidata_mayusculas(client, wikidata_mock):
    """fuente se normaliza a minúsculas: WIKIDATA debe comportarse como wikidata."""
    with patch("src.wikidata._persist_catalogo"):
        resp = client.get("/juegos?q=zelda&fuente=WIKIDATA")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)


def test_juegos_fuente_desconocida_busca_en_catalogo_local(client):
    """fuente distinta de wikidata usa filtro local (catálogo vacío → lista vacía)."""
    resp = client.get("/juegos?q=cualquiercosa&fuente=rawg")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_juegos_wikidata_busqueda_sin_resultados_200_vacia(client):
    """Wikidata devuelve search vacío → 200 y lista vacía (sin error)."""
    with requests_mock.Mocker() as m:
        m.get(
            "https://www.wikidata.org/w/api.php",
            json={"search": []},
        )
        resp = client.get("/juegos?q=nohaycoincidenciasxyz&fuente=wikidata")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_juegos_wikidata_resultados_que_no_son_videojuegos_200_vacia(client):
    """Hay ítems en la búsqueda pero ninguno es P31=Q7889 → 200 []."""
    not_game_qid = "Q11424"

    def responder(request, context):
        action, qs = _action(request)
        if action == "wbsearchentities":
            return {"search": [{"id": not_game_qid, "label": "Una película"}]}
        if action == "wbgetentities":
            props = (qs.get("props") or [""])[0]
            if props == "claims":
                return {
                    "entities": {
                        not_game_qid: {
                            "id": not_game_qid,
                            "claims": {
                                "P31": [
                                    {
                                        "mainsnak": {
                                            "datavalue": {"value": {"id": "Q11424"}}
                                        }
                                    }
                                ]
                            },
                        }
                    }
                }
        return {}

    with requests_mock.Mocker() as m:
        m.get(
            "https://www.wikidata.org/w/api.php",
            json=responder,
            additional_matcher=lambda req: "wikidata.org" in (req.url or ""),
        )
        resp = client.get("/juegos?q=pelicula&fuente=wikidata")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_juegos_wikidata_fallo_al_filtrar_por_tipo_502(client):
    """Error de red/API en wbgetentities (solo claims) durante el filtrado → 502."""
    with requests_mock.Mocker() as m:

        def responder(request, context):
            action, qs = _action(request)
            if action == "wbsearchentities":
                return {"search": [{"id": "Q1", "label": "algo"}]}
            if action == "wbgetentities":
                props = (qs.get("props") or [""])[0]
                if props == "claims":
                    context.status_code = 503
                    return {"error": "upstream"}
            return {}

        m.get(
            "https://www.wikidata.org/w/api.php",
            json=responder,
            additional_matcher=lambda req: "wikidata.org" in (req.url or ""),
        )
        resp = client.get("/juegos?q=fallofiltro&fuente=wikidata")
    assert resp.status_code == 502
    assert "error" in resp.get_json()


def test_juegos_wikidata_fallo_entidades_completas_502(client):
    """Filtrado OK pero falla la carga completa de entidades → 502."""
    game_qid = "Q9001"

    def responder(request, context):
        action, qs = _action(request)
        if action == "wbsearchentities":
            return {"search": [{"id": game_qid, "label": "G"}]}
        if action == "wbgetentities":
            props = (qs.get("props") or [""])[0]
            if props == "claims":
                return {
                    "entities": {
                        game_qid: {
                            "id": game_qid,
                            "claims": {
                                "P31": [
                                    {
                                        "mainsnak": {
                                            "datavalue": {"value": {"id": "Q7889"}}
                                        }
                                    }
                                ]
                            },
                        }
                    }
                }
            if "labels" in props and "claims" in props:
                context.status_code = 500
                return {}
        return {}

    with requests_mock.Mocker() as m:
        m.get(
            "https://www.wikidata.org/w/api.php",
            json=responder,
            additional_matcher=lambda req: "wikidata.org" in (req.url or ""),
        )
        resp = client.get("/juegos?q=juego&fuente=wikidata")
    assert resp.status_code == 502


@pytest.fixture
def catalogo_con_un_juego_mock(client, wikidata_mock):
    """Puebla el catálogo en memoria vía mock (persistencia no escribe a SQLite)."""
    with patch("src.wikidata._persist_catalogo"):
        client.get("/juegos?q=zelda&fuente=wikidata")


def test_juegos_ordenar_parametro_invalido_usa_defecto_id(catalogo_con_un_juego_mock, client):
    """ordenar fuera de ORDEN_VALIDOS_CATALOGO cae al valor por defecto (id) sin error."""
    resp = client.get("/juegos?ordenar=no_existe&orden=asc")
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data, list)
    assert len(data) >= 1
    ids = [j["id"] for j in data]
    assert ids == sorted(ids)


def test_juegos_orden_invalido_se_trata_como_asc(catalogo_con_un_juego_mock, client):
    """orden distinto de asc/desc se normaliza a asc (misma secuencia que orden=asc explícito)."""
    r1 = client.get("/juegos?ordenar=nombre&orden=asc")
    r2 = client.get("/juegos?ordenar=nombre&orden=zigzag")
    assert r1.status_code == 200 and r2.status_code == 200
    n1 = [j.get("nombre") or "" for j in r1.get_json()]
    n2 = [j.get("nombre") or "" for j in r2.get_json()]
    assert n1 == n2


def test_obtener_juego_entidad_existe_pero_no_es_videojuego_404(client):
    """GET /juegos/<id> con entidad Wikidata que no es instancia de videojuego → 404."""
    film_qid = "QFILM1"

    def responder(request, context):
        action, qs = _action(request)
        if action == "wbgetentities":
            return {
                "entities": {
                    film_qid: {
                        "id": film_qid,
                        "labels": {"es": {"value": "Una película"}},
                        "descriptions": {"es": {"value": "No es un juego"}},
                        "claims": {
                            "P31": [
                                {
                                    "mainsnak": {
                                        "datavalue": {"value": {"id": "Q11424"}}
                                    }
                                }
                            ]
                        },
                    }
                }
            }
        return {}

    with requests_mock.Mocker() as m:
        m.get(
            "https://www.wikidata.org/w/api.php",
            json=responder,
            additional_matcher=lambda req: "wikidata.org" in (req.url or ""),
        )
        resp = client.get(f"/juegos/{film_qid}")
    assert resp.status_code == 404
    assert resp.get_json().get("error")
