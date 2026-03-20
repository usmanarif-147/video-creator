"""Basic API tests for the Video Creator microservice."""

import os
os.environ["STORAGE_PATH"] = "/tmp/video-creator-test-storage"

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "running" in resp.json()["message"].lower()


def test_list_languages():
    resp = client.get("/api/languages")
    assert resp.status_code == 200
    codes = [lang["code"] for lang in resp.json()]
    assert "en" in codes
    assert "hi" in codes
    assert "ur" in codes


def test_list_voices():
    resp = client.get("/api/voices")
    assert resp.status_code == 200
    assert len(resp.json()) > 0


def test_list_voices_filtered():
    resp = client.get("/api/voices?language=ur")
    assert resp.status_code == 200
    for v in resp.json():
        assert v["language"] == "ur"


def test_voice_status_no_sample():
    resp = client.get("/api/voice/status")
    assert resp.status_code == 200
    assert resp.json()["has_voice_sample"] is False


def test_generate_script():
    resp = client.post("/api/scripts/generate", json={
        "topic": "Personal Finance Tips",
        "language": "en",
        "num_scenes": 3,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["topic"] == "Personal Finance Tips"
    assert data["status"] == "draft"
    assert len(data["scenes"]) == 3


def test_get_script():
    # Generate first
    resp = client.post("/api/scripts/generate", json={
        "topic": "Saving Money",
        "language": "en",
        "num_scenes": 3,
    })
    script_id = resp.json()["id"]

    resp = client.get(f"/api/scripts/{script_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == script_id


def test_update_script():
    resp = client.post("/api/scripts/generate", json={
        "topic": "Old Topic",
        "language": "en",
        "num_scenes": 2,
    })
    script_id = resp.json()["id"]

    resp = client.put(f"/api/scripts/{script_id}", json={
        "topic": "New Topic",
    })
    assert resp.status_code == 200
    assert resp.json()["topic"] == "New Topic"


def test_approve_script():
    resp = client.post("/api/scripts/generate", json={
        "topic": "Investing Basics",
        "language": "en",
        "num_scenes": 2,
    })
    script_id = resp.json()["id"]

    resp = client.post(f"/api/scripts/{script_id}/approve")
    assert resp.status_code == 200
    assert resp.json()["status"] == "approved"


def test_cannot_edit_approved_script():
    resp = client.post("/api/scripts/generate", json={
        "topic": "Test",
        "language": "en",
        "num_scenes": 2,
    })
    script_id = resp.json()["id"]
    client.post(f"/api/scripts/{script_id}/approve")

    resp = client.put(f"/api/scripts/{script_id}", json={"topic": "Changed"})
    assert resp.status_code == 400


def test_list_videos():
    resp = client.get("/api/videos")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_video_not_found():
    resp = client.get("/api/videos/9999/status")
    assert resp.status_code == 404


def test_delete_video():
    # Create a script + video
    resp = client.post("/api/scripts/generate", json={
        "topic": "Delete Test",
        "language": "en",
        "num_scenes": 2,
    })
    # The video is auto-created with the script
    videos = client.get("/api/videos").json()
    if videos:
        vid_id = videos[-1]["id"]
        resp = client.delete(f"/api/videos/{vid_id}")
        assert resp.status_code == 200
