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
