"""Validación del token de identidad OIDC con claves generadas al vuelo."""
import asyncio
import base64
import hashlib
import hmac
import json
import time

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException

from app import auth

ISSUER = "https://auth.example.test/application/o/robotics/"
CLIENT_ID = "robotics-test"
NONCE = "nonce-de-prueba"
METADATA = {"issuer": ISSUER, "jwks_uri": "https://auth.example.test/jwks/"}

CLAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTRA_CLAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _jwk(clave, kid="k1"):
    datos = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(clave.public_key()))
    return {**datos, "kid": kid, "use": "sig", "alg": "RS256"}


@pytest.fixture(autouse=True)
def proveedor(monkeypatch):
    monkeypatch.setattr(
        auth,
        "settings",
        auth.AuthSettings(
            enabled=True,
            app_base_url="https://robotics.example.test",
            issuer_url=ISSUER.rstrip("/"),
            client_id=CLIENT_ID,
            client_secret="secreto-de-prueba",
            scopes="openid profile email",
            session_cookie_name="edumind_robotics_session",
            session_secret="a" * 64,
            session_max_age=3600,
        ),
    )
    monkeypatch.setattr(
        auth, "_jwks_cache", (time.time() + 600, {"keys": [_jwk(CLAVE)]})
    )


def _claims(**cambios):
    ahora = int(time.time())
    base = {
        "iss": ISSUER,
        "aud": CLIENT_ID,
        "sub": "usuario-1",
        "iat": ahora,
        "exp": ahora + 300,
        "nonce": NONCE,
    }
    base.update(cambios)
    return {k: v for k, v in base.items() if v is not None}


def _firmar(claims, clave=CLAVE, algoritmo="RS256", kid="k1"):
    return jwt.encode(claims, clave, algorithm=algoritmo, headers={"kid": kid})


def _validar(token):
    return asyncio.run(auth._validate_id_token(token, NONCE, METADATA))


def _b64(datos):
    return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()


def _hs256_a_mano(claims, secreto):
    """PyJWT se niega a firmar HS256 con una clave pública; se hace a mano."""
    cabecera = {"alg": "HS256", "typ": "JWT", "kid": "k1"}
    cuerpo = f"{_b64(json.dumps(cabecera).encode())}.{_b64(json.dumps(claims).encode())}"
    firma = hmac.new(secreto, cuerpo.encode(), hashlib.sha256).digest()
    return f"{cuerpo}.{_b64(firma)}"


def test_acepta_un_token_valido():
    assert _validar(_firmar(_claims()))["sub"] == "usuario-1"


def test_acepta_un_token_con_at_hash():
    # Los proveedores OIDC pueden incluir «at_hash» junto al token de acceso.
    assert _validar(_firmar(_claims(at_hash="abc")))["sub"] == "usuario-1"


@pytest.mark.parametrize(
    "cambios",
    [
        {"aud": "otra-app"},
        {"aud": None},
        {"iss": "https://malo.example.test/"},
        {"iss": None},
        {"exp": int(time.time()) - 3600},
        {"exp": None},
        {"nonce": "otro"},
        {"nonce": None},
    ],
)
def test_rechaza_datos_incorrectos_o_ausentes(cambios):
    with pytest.raises(HTTPException) as error:
        _validar(_firmar(_claims(**cambios)))
    assert error.value.status_code == 401


def test_rechaza_firma_de_otra_clave():
    with pytest.raises(HTTPException) as error:
        _validar(_firmar(_claims(), clave=OTRA_CLAVE))
    assert error.value.status_code == 401


def test_rechaza_kid_desconocido():
    with pytest.raises(HTTPException) as error:
        _validar(_firmar(_claims(), kid="no-existe"))
    assert error.value.status_code == 401


@pytest.mark.parametrize("formato", ["PEM", "DER"])
def test_rechaza_hs256_firmado_con_la_clave_publica(formato):
    secreto = CLAVE.public_key().public_bytes(
        getattr(serialization.Encoding, formato),
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    with pytest.raises(HTTPException) as error:
        _validar(_hs256_a_mano(_claims(), secreto))
    assert error.value.status_code == 401


def test_rechaza_token_sin_firma():
    with pytest.raises(HTTPException) as error:
        _validar(jwt.encode(_claims(), None, algorithm="none", headers={"kid": "k1"}))
    assert error.value.status_code == 401


def test_rechaza_otro_algoritmo_aunque_la_clave_sea_buena():
    with pytest.raises(HTTPException) as error:
        _validar(_firmar(_claims(), algoritmo="RS512"))
    assert error.value.status_code == 401


def test_rechaza_basura():
    with pytest.raises(HTTPException) as error:
        _validar("esto-no-es-un-token")
    assert error.value.status_code == 401
