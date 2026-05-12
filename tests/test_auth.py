import pytest
from httpx import AsyncClient


pytestmark = pytest.mark.asyncio


SIGNUP_PAYLOAD = {
    "phone_number": "010-1234-5678",
    "password": "strong-password",
    "name": "Gildong Hong",
}


async def signup(client: AsyncClient, payload: dict | None = None):
    return await client.post("/api/v1/auth/signup", json=payload or SIGNUP_PAYLOAD)


async def login(client: AsyncClient, phone_number: str = "01012345678", password: str = "strong-password"):
    return await client.post(
        "/api/v1/auth/login",
        json={"phone_number": phone_number, "password": password},
    )


async def test_signup_success_and_duplicate_phone_number(client: AsyncClient):
    response = await signup(client)

    assert response.status_code == 201
    body = response.json()
    assert body["phone_number"] == "+821012345678"
    assert body["name"] == "Gildong Hong"
    assert "hashed_password" not in body

    duplicate_response = await signup(
        client,
        {
            "phone_number": "+821012345678",
            "password": "strong-password",
            "name": "Another User",
        },
    )
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["code"] == "PHONE_NUMBER_ALREADY_REGISTERED"


async def test_signup_rejects_invalid_phone_number(client: AsyncClient):
    response = await signup(
        client,
        {
            "phone_number": "not-a-phone-number",
            "password": "strong-password",
            "name": "Gildong Hong",
        },
    )

    assert response.status_code == 422


async def test_login_and_me(client: AsyncClient):
    await signup(client)

    login_response = await login(client)
    assert login_response.status_code == 200
    token_pair = login_response.json()
    assert token_pair["token_type"] == "bearer"
    assert token_pair["access_token"]
    assert token_pair["refresh_token"]

    me_without_token = await client.get("/api/v1/auth/me")
    assert me_without_token.status_code == 401

    me_response = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token_pair['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["phone_number"] == "+821012345678"


async def test_login_rejects_wrong_password(client: AsyncClient):
    await signup(client)

    response = await login(client, password="wrong-password")

    assert response.status_code == 401
    assert response.json()["code"] == "INVALID_CREDENTIALS"


async def test_refresh_rotates_token_and_rejects_reuse(client: AsyncClient):
    await signup(client)
    login_response = await login(client)
    refresh_token = login_response.json()["refresh_token"]

    refresh_response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 200
    new_tokens = refresh_response.json()
    assert new_tokens["access_token"]
    assert new_tokens["refresh_token"]
    assert new_tokens["refresh_token"] != refresh_token

    reuse_response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert reuse_response.status_code == 401
    assert reuse_response.json()["code"] == "INVALID_REFRESH_TOKEN"


async def test_logout_revokes_refresh_token(client: AsyncClient):
    await signup(client)
    login_response = await login(client)
    refresh_token = login_response.json()["refresh_token"]

    logout_response = await client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert logout_response.status_code == 204

    refresh_response = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_response.status_code == 401
