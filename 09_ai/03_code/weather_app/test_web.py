from .main import app


def test_city():
    client = app.test_client()
    assert "Казань — 0 °C" in client.get("/", query_string={"city": "Казань"}).text
    assert "нет данных" in client.get("/", query_string={"city": "N"}).text
    assert "Демонстрационные" in client.get("/").text
