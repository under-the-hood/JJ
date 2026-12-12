from datetime import timedelta

import pytest

from app.backend.core.auth import security
from tests.fixtures.users import access_session_headers, refresh_session_headers


@pytest.mark.asyncio
async def test_login(applicant_client, client, valid_login_payload):
    response = await client.post("/auth/login", json=valid_login_payload)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_logout(tenant_client):
    assert tenant_client.cookies.get("access_token") is not None
    assert tenant_client.cookies.get("csrf_access_token") is not None

    response = await tenant_client.post("/auth/logout")
    assert response.status_code == 200

    assert tenant_client.cookies.get("access_token") is None
    assert tenant_client.cookies.get("csrf_access_token") is None


@pytest.mark.asyncio
async def test_login_with_wrong_password(client, valid_login_payload):
    login = {
        **valid_login_payload,
        "password": "wrong_password"
    }

    response = await client.post("/auth/login", json=login)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_with_nonexistent_email(client, valid_login_payload):
    login = {
        **valid_login_payload,
        "email": "nonexistent_email@example.com"
    }

    response = await client.post("/auth/login", json=login)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_refresh(applicant_client, valid_login_payload):
    response = await applicant_client.post("/auth/login", json=valid_login_payload)
    assert response.status_code == 200

    old_access_token = security._decode_token(applicant_client.cookies.get("access_token"))
    refresh_token = security._decode_token(applicant_client.cookies.get("refresh_token"))
    assert refresh_token.type == "refresh"

    response = await applicant_client.post("auth/refresh", headers=refresh_session_headers(applicant_client))
    assert response.status_code == 200

    new_access_token = security._decode_token(applicant_client.cookies.get("access_token"))

    assert new_access_token.jti != old_access_token.jti


@pytest.mark.asyncio
async def test_refresh_access_token_works(applicant_client):
    response = await applicant_client.get("/users/me")
    assert response.status_code == 200

    response = await applicant_client.post("/auth/refresh", headers=refresh_session_headers(applicant_client))
    assert response.status_code == 200

    response = await applicant_client.get("/users/me", headers=access_session_headers(applicant_client))
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_refresh_updates_access_csrf_cookie(applicant_client):
    old_csrf = applicant_client.cookies.get("csrf_access_token")
    assert old_csrf is not None

    response = await applicant_client.post("/auth/refresh", headers=refresh_session_headers(applicant_client))
    assert response.status_code == 200

    new_csrf = applicant_client.cookies.get("csrf_access_token")
    assert new_csrf is not None
    assert old_csrf != new_csrf


@pytest.mark.asyncio
async def test_refresh_without_token(client):
    response = await client.post("/auth/refresh")
    assert response.status_code == 401
    assert response.json()["error_type"] == "MissingTokenError"


@pytest.mark.asyncio
async def test_refresh_with_invalid_token(applicant_client):
    headers = {
        **refresh_session_headers(applicant_client),
        "Cookie": "refresh_token=garbage"
    }
    response = await applicant_client.post("/auth/refresh", headers=headers)
    assert response.status_code == 422
    assert response.json()["error_type"] == "JWTDecodeError"


@pytest.mark.asyncio
async def test_refresh_with_expired_token(applicant_client):
    expired = security.create_refresh_token(uid="1", expiry=timedelta(seconds=-5))
    headers = {
        **refresh_session_headers(applicant_client),
        "Cookie": f"refresh_token={expired}"
    }
    response = await applicant_client.post("/auth/refresh", headers=headers)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_refresh_with_access_token(applicant_client):
    headers = {
        **access_session_headers(applicant_client),
        "Cookie": f"refresh_token={applicant_client.cookies.get('access_token')}"
    }
    response = await applicant_client.post("/auth/refresh", headers=headers)
    assert response.status_code == 401
    assert response.json()["error_type"] == "RefreshTokenRequiredError"


@pytest.mark.asyncio
async def test_refresh_without_csrf_token(applicant_client, client):
    headers = {
        "Cookie": f"refresh_token={applicant_client.cookies.get('refresh_token')}"
    }
    response = await client.post("/auth/refresh", headers=headers)
    assert response.status_code == 401
    assert response.json()["error_type"] == "MissingTokenError"


@pytest.mark.asyncio
async def test_logout_revokes_refresh_token(applicant_client, client):
    headers = refresh_session_headers(applicant_client)

    response = await applicant_client.post("/auth/logout")
    assert response.status_code == 200

    response = await client.post("/auth/refresh", headers=headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token has been revoked"


@pytest.mark.asyncio
async def test_logout_revokes_access_token(applicant_client, client):
    headers = access_session_headers(applicant_client)

    response = await applicant_client.get("/users/me", headers=headers)
    assert response.status_code == 200

    await applicant_client.post("auth/logout")

    response = await client.get("/users/me", headers=headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token has been revoked"


@pytest.mark.asyncio
async def test_refresh_nonexistent_user(client):
    token = security.create_refresh_token(uid="99999")
    headers = {
        "Cookie": f"refresh_token={token}",
        "X-CSRF-TOKEN": security._decode_token(token).csrf
    }
    response = await client.post("/auth/refresh", headers=headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


@pytest.mark.asyncio
async def test_logout_twice(applicant_client):
    old_token = {"Cookie": f"access_token={applicant_client.cookies.get('access_token')}"}

    first_response = await applicant_client.post("auth/logout")
    assert first_response.status_code == 200

    second_response = await applicant_client.post("auth/logout", headers=old_token)
    assert second_response.status_code == 200


@pytest.mark.asyncio
async def test_logout_with_invalid_token(applicant_client):
    token = {
        "Cookie": "access_token=garbage"
    }
    response = await applicant_client.post("/auth/logout", headers=token)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_logout_with_expired_token(applicant_client):
    expired = security.create_access_token(uid="1", expiry=timedelta(seconds=-5))
    expired_token = {
        "Cookie": f"access_token={expired}"
    }

    response = await applicant_client.post("/auth/logout", headers=expired_token)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_logout_blacklist_ttl(applicant_client, get_test_redis):
    token_jti = security._decode_token(applicant_client.cookies.get("access_token")).jti

    await applicant_client.post("/auth/logout")

    ttl = await get_test_redis.ttl(f"blacklist:{token_jti}")
    assert 0 < ttl <= 3600
