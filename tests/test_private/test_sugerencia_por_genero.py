"""
Tests que debés implementar: sugerencia con filtro por género.
Completar los tests según el contrato de la API.
"""

import pytest
from src.sugerencias import CATALOGO_JUEGOS


def test_sugerencia_con_genero_solo_devuelve_ese_genero(client):
    # TODO: Sugerencia con ?genero=X solo debe devolver juegos de ese género
    CATALOGO_JUEGOS["Q1"] = {
        "id": "Q1",
        "nombre": "Warcraft",
        "genero": "estrategia",
        "fecha_lanzamiento": "1994-11-23"
    }
    CATALOGO_JUEGOS["Q2"] = {
        "id": "Q2",
        "nombre": "Doom",
        "genero": "shooter",
        "fecha_lanzamiento": "1993-12-10"
    }
    r = client.post("/usuarios", json={"nombre": "Usuario"})
    assert r.status_code == 201
    usuario_id = r.get_json()["id"]

    client.post(f"/usuarios/{usuario_id}/juegos", json={
        "juego_id": "Q1",
        "tengo": True,
        "quiero": False,
        "jugado": False,
        "me_gusta": False
    })
    client.post(f"/usuarios/{usuario_id}/juegos", json={
        "juego_id": "Q2",
        "tengo": True,
        "quiero": False,
        "jugado": False,
        "me_gusta": False
    })
    r = client.get(f"/usuarios/{usuario_id}/sugerencia?genero=estrategia")
    assert r.status_code == 200
    sugerencias = r.get_json()
    assert sugerencias["id"] == "Q1"
    assert sugerencias["genero"] == "estrategia"
    #pytest.skip("Implementar test")


def test_sugerencia_genero_sin_coincidencias_404(client):
    # TODO: Sin juegos del género pedido debe devolver 404
    CATALOGO_JUEGOS["Q3"] = {
        "id": "Q3",
        "nombre": "Counter-Strike",
        "genero": "shooter",
        "fecha_lanzamiento": "1999-08-24"
    }
    r = client.post("/usuarios", json={"nombre": "Usuario2"})
    assert r.status_code == 201
    usuario_id = r.get_json()["id"]
    client.post(f"/usuarios/{usuario_id}/juegos", json={
        "juego_id": "Q3",
        "tengo": True,
        "quiero": False,
        "jugado": False,
        "me_gusta": False
    })
    r = client.get(f"/usuarios/{usuario_id}/sugerencia?genero=Plataforma")
    assert r.status_code == 404
    #pytest.skip("Implementar test")
