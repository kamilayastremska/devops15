from app import app


def test_index_returns_200():
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert response.get_json()["service"] == "deadlineflow"


def test_health_returns_healthy():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_create_task():
    client = app.test_client()
    response = client.post("/tasks", json={"title": "Submit PR15"})
    assert response.status_code == 201
    titles = [t["title"] for t in client.get("/tasks").get_json()]
    assert "Submit PR15" in titles


def test_task_without_title_returns_400():
    response = app.test_client().post("/tasks", json={})
    assert response.status_code == 400


def test_metrics_exposed():
    client = app.test_client()
    client.get("/")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert b"app_requests_total" in response.data
