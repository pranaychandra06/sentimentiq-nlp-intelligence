
import io
import pytest
import database

from app import app
from sentiment_engine import analyze_sentiment


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_sentiment.db"
    )

    database.init_db()

    app.config["TESTING"] = True

    with app.test_client() as client:

        yield client


def test_positive_sentiment():

    result = analyze_sentiment(
        "I love this wonderful product."
    )

    assert result["sentiment"] == "Positive"


def test_negative_sentiment():

    result = analyze_sentiment(
        "I hate this terrible product."
    )

    assert result["sentiment"] == "Negative"


def test_neutral_sentiment():

    result = analyze_sentiment(
        "The meeting starts at 10 AM."
    )

    assert result["sentiment"] == "Neutral"


def test_empty_text():

    with pytest.raises(ValueError):

        analyze_sentiment("   ")


def test_home(client):

    response = client.get("/")

    assert response.status_code == 200


def test_health(client):

    response = client.get("/api/health")

    assert response.status_code == 200

    assert response.json["status"] == "online"


def test_analyze_api(client):

    response = client.post(
        "/api/analyze",
        json={"text": "This is amazing!"}
    )

    assert response.status_code == 200

    assert response.json["sentiment"] == "Positive"


def test_invalid_input(client):

    response = client.post(
        "/api/analyze",
        json={"text": ""}
    )

    assert response.status_code == 400


def test_history(client):

    client.post(
        "/api/analyze",
        json={"text": "Excellent service!"}
    )

    response = client.get("/api/history")

    assert response.status_code == 200

    assert len(response.json) == 1


def test_statistics(client):

    client.post(
        "/api/analyze",
        json={"text": "I love this."}
    )

    response = client.get("/api/statistics")

    assert response.json["total"] == 1

    assert response.json["positive"] == 1


def test_bulk_analysis(client):

    content = (
        "text\n"
        "I love this product\n"
        "This is terrible\n"
        "The meeting starts at 10 AM\n"
    )

    response = client.post(
        "/api/bulk",

        data={
            "file": (
                io.BytesIO(content.encode()),
                "reviews.csv"
            )
        },

        content_type="multipart/form-data"
    )

    assert response.status_code == 200

    assert response.json["total"] == 3


def test_export(client):

    client.post(
        "/api/analyze",
        json={"text": "Wonderful experience"}
    )

    response = client.get("/api/export")

    assert response.status_code == 200

    assert "text/csv" in response.content_type


def test_clear_history(client):

    client.post(
        "/api/analyze",
        json={"text": "Amazing product"}
    )

    response = client.delete("/api/history")

    assert response.status_code == 200

    history = client.get("/api/history")

    assert history.json == []
