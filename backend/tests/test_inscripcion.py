"""Pruebas de quién se puede inscribir en un torneo.

La pantalla ya no deja marcar a un inactivo, pero la regla vive en el backend:
aquí se comprueba que la API lo rechaza aunque alguien salte la pantalla.
El repositorio de participantes se sustituye por uno en memoria.
"""
import pytest

from app.servicios import torneos_servicio
from app.servicios.errores import ErrorDeNegocio

PARTICIPANTES = {
    1: {"id": 1, "nick": "Ana", "activo": True},
    2: {"id": 2, "nick": "Bea", "activo": True},
    3: {"id": 3, "nick": "Carla", "activo": False},
}


@pytest.fixture(autouse=True)
def participantes_en_memoria(monkeypatch):
    monkeypatch.setattr(
        torneos_servicio.participantes_repo,
        "listar_por_ids",
        lambda ids: [PARTICIPANTES[i] for i in ids if i in PARTICIPANTES],
    )


def test_dos_activos_se_pueden_inscribir():
    torneos_servicio._validar_inscritos([1, 2])


def test_un_inactivo_no_se_puede_inscribir():
    with pytest.raises(ErrorDeNegocio, match="Carla"):
        torneos_servicio._validar_inscritos([1, 2, 3])


def test_al_editar_un_inscrito_que_se_desactivo_puede_seguir():
    # Carla estaba inscrita antes de desactivarse: no se obliga a quitarla
    torneos_servicio._validar_inscritos([1, 2, 3], ya_inscritos=[1, 2, 3])
