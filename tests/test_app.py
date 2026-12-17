from app import app


def test_home_page_shows_pipeline():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"Shipped by Jenkins" in response.data
    assert b"Docker build" in response.data


def test_health_returns_ok():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_info_has_build_details():
    client = app.test_client()
    data = client.get("/api/info").get_json()
    for key in ["build", "image", "commit", "container", "python"]:
        assert key in data
