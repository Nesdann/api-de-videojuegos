"""Tests privados: casos borde de usuarios."""


def test_obtener_usuario_existente(client):
    """Obtener un usuario que existe debe devolver 200 con sus datos."""
    r = client.post("/usuarios", json={"nombre": "Ana"})
    usuario_id = r.get_json()["id"]

    r = client.get(f"/usuarios/{usuario_id}")
    assert r.status_code == 200
    assert r.get_json()["nombre"] == "Ana"
    assert r.get_json()["id"] == usuario_id


def test_obtener_usuario_inexistente(client):
    """Obtener un usuario con id que no existe debe devolver 404."""
    r = client.get("/usuarios/99999")
    assert r.status_code == 404




def test_crear_usuario_sin_nombre_400(client):
    """POST con body pero sin campo nombre debe devolver 400."""
    r = client.post("/usuarios", json={"otro_campo": "valor"})
    assert r.status_code == 400


def test_crear_usuario_devuelve_id_y_nombre(client):
    """El usuario creado debe tener id y nombre en la respuesta."""
    r = client.post("/usuarios", json={"nombre": "Carlos"})
    assert r.status_code == 201
    data = r.get_json()
    assert "id" in data
    assert data["nombre"] == "Carlos"


def test_crear_multiples_usuarios_ids_distintos(client):
    """Dos usuarios creados deben tener ids diferentes."""
    r1 = client.post("/usuarios", json={"nombre": "Ana"})
    r2 = client.post("/usuarios", json={"nombre": "Luis"})
    assert r1.get_json()["id"] != r2.get_json()["id"]


def test_actualizar_usuario_inexistente_404(client):
    """PUT sobre un usuario que no existe debe devolver 404."""
    r = client.put("/usuarios/99999", json={"nombre": "Nuevo"})
    assert r.status_code == 404



def test_actualizar_usuario_cambia_nombre(client):
    """PUT con nombre nuevo debe actualizar y devolver el usuario con el nombre nuevo."""
    r = client.post("/usuarios", json={"nombre": "Ana"})
    usuario_id = r.get_json()["id"]

    r = client.put(f"/usuarios/{usuario_id}", json={"nombre": "Ana Actualizada"})
    assert r.status_code == 200
    assert r.get_json()["nombre"] == "Ana Actualizada"


def test_eliminar_usuario_inexistente_404(client):
    """DELETE sobre un usuario que no existe debe devolver 404."""
    r = client.delete("/usuarios/99999")
    assert r.status_code == 404


def test_eliminar_usuario_lo_borra(client):
    """Después de eliminar un usuario, obtenerlo debe devolver 404."""
    r = client.post("/usuarios", json={"nombre": "Ana"})
    usuario_id = r.get_json()["id"]

    r = client.delete(f"/usuarios/{usuario_id}")
    assert r.status_code == 200

    # verificar que ya no existe
    r = client.get(f"/usuarios/{usuario_id}")
    assert r.status_code == 404


def test_eliminar_usuario_no_afecta_otros(client):
    """Eliminar un usuario no debe eliminar a los demás."""
    r1 = client.post("/usuarios", json={"nombre": "Ana"})
    r2 = client.post("/usuarios", json={"nombre": "Luis"})
    id_ana = r1.get_json()["id"]
    id_luis = r2.get_json()["id"]

    client.delete(f"/usuarios/{id_ana}")

    # Luis sigue existiendo
    r = client.get(f"/usuarios/{id_luis}")
    assert r.status_code == 200
    assert r.get_json()["nombre"] == "Luis"
