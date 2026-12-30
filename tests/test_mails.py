import pytest


@pytest.mark.asyncio
async def test_get_mails(tenant_client):
    response = await tenant_client.get("/mails/my")
    assert response.status_code == 200

    user_response = await tenant_client.get("/users/me")
    user_data = user_response.json()["info"]

    mails_data = response.json()["mails"]
    assert len(mails_data) == 1

    assert mails_data[0]["body"] == f"Hello, {user_data['name']}!\n Thank you for joining us. Now you can find the best candidates for your vacancies. Start by creating your first vacancy!"
    assert user_data["id"] == mails_data[0]["recipient_id"]
    assert mails_data[0]["subject"] == "Welcome to JJ!"


@pytest.mark.asyncio
async def test_get_mails_without_auth(client):
    response = await client.get("/mails/my")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_mails_of_another_user(applicant_client, tenant_client):
    applicant_response = await applicant_client.get("/mails/my")
    assert applicant_response.status_code == 200

    tenant_response = await tenant_client.get("/mails/my")
    assert tenant_response.status_code == 200

    applicant_info_response = await applicant_client.get("/users/me")
    assert applicant_info_response.status_code == 200

    tenant_info_response = await tenant_client.get("/users/me")
    assert tenant_info_response.status_code == 200

    applicant_data = applicant_info_response.json()["info"]
    tenant_data = tenant_info_response.json()["info"]

    applicant_mails = applicant_response.json()["mails"]
    tenant_mails = tenant_response.json()["mails"]

    assert all(mail["recipient_id"] == applicant_data["id"] for mail in applicant_mails)
    assert all(mail["recipient_id"] == tenant_data["id"] for mail in tenant_mails)


@pytest.mark.asyncio
async def test_get_mails_with_limit_and_offset(applicant_client, valid_password_payload):
    response = await applicant_client.patch("/users/me/password", json=valid_password_payload)
    assert response.status_code == 200

    response = await applicant_client.get("/mails/my", params={"limit": 1})
    assert response.status_code == 200

    data = response.json()
    assert len(data["mails"]) == 1
    assert data["mails"][0]["subject"] == "Your password has been changed"

    response = await applicant_client.get("/mails/my", params={"limit": 1, "offset": 1})
    assert response.status_code == 200

    data = response.json()
    assert len(data["mails"]) == 1
    assert data["mails"][0]["subject"] == "Welcome to JJ!"


@pytest.mark.asyncio
async def test_get_mails_with_offset_out_of_range(applicant_client):
    response = await applicant_client.get("/mails/my")
    assert response.status_code == 200
    assert len(response.json()["mails"]) > 0

    second_response = await applicant_client.get("/mails/my", params={"offset": len(response.json()["mails"])+1})
    assert second_response.status_code == 200
    assert second_response.json()["mails"] == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "limit, offset, expected_status_code",
    [
        (0, 0, 422),
        (101, 0, 422),
        (1, -1, 422)
    ]
)
async def test_get_mails_with_invalid_limit_and_offset(applicant_client, limit, offset, expected_status_code):
    response = await applicant_client.get("/mails/my", params={"limit": limit, "offset": offset})
    assert response.status_code == expected_status_code
