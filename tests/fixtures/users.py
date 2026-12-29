import pytest


@pytest.fixture(autouse=True)
def sync_user(mocker):
    return mocker.patch("app.backend.helpers.celery_tasks.meilisearch.user.sync_user_task.delay")

@pytest.fixture(autouse=True)
def delete_user(mocker):
    return mocker.patch("app.backend.helpers.celery_tasks.meilisearch.user.delete_user_task.delay")


@pytest.fixture
def valid_user_payload():
    return {
            "email": "new_account@example.com",
            "name": "Someone",
            "password": "12345678",
            "repeat_password": "12345678",
            "role": "tenant"
        }

@pytest.fixture
def valid_login_payload():
    return {
        "email": "applicant_account@example.com",
        "password": "12345678"
    }

@pytest.fixture
def valid_password_payload():
    return {
        "old_password": "12345678",
        "new_password": "12345678",
        "repeat_new_password": "12345678"
    }

@pytest.fixture
def valid_update_user_payload():
    return {
        "new_name": "Artur",
        "new_role": "tenant"
    }


async def get_id(client):
    response = await client.get("/users/me")
    return response.json()["info"]["id"]


def access_session_headers(client):
    return {
        "Cookie": f"access_token={client.cookies.get('access_token')}",
        "X-CSRF-TOKEN": client.cookies.get("csrf_access_token"),
    }

def refresh_session_headers(client):
    return {
        "Cookie": f"refresh_token={client.cookies.get('refresh_token')}",
        "X-CSRF-TOKEN": client.cookies.get("csrf_refresh_token"),
    }
