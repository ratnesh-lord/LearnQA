"""REST API tests against JSONPlaceholder (a free fake API).

Covers: status codes, response schema, CRUD, query filtering,
negative cases, headers and response time.
"""
import pytest
from jsonschema import validate

from api_tests.schemas import POST_SCHEMA, USER_SCHEMA

pytestmark = pytest.mark.api


def test_list_posts_returns_100_valid_posts(api):
    r = api.get("/posts")
    assert r.status_code == 200
    posts = r.json()
    assert len(posts) == 100
    for post in posts:
        validate(instance=post, schema=POST_SCHEMA)


def test_get_single_post(api):
    r = api.get("/posts/1")
    assert r.status_code == 200
    body = r.json()
    validate(instance=body, schema=POST_SCHEMA)
    assert body["id"] == 1


def test_filter_posts_by_user(api):
    r = api.get("/posts", params={"userId": 3})
    assert r.status_code == 200
    posts = r.json()
    assert posts, "expected at least one post for user 3"
    assert {p["userId"] for p in posts} == {3}


def test_create_post(api):
    payload = {"title": "QA portfolio", "body": "Created by pytest", "userId": 7}
    r = api.post("/posts", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 101  # JSONPlaceholder fakes the new id
    for key, value in payload.items():
        assert body[key] == value


def test_update_post_with_put(api):
    payload = {"id": 1, "title": "Updated", "body": "New body", "userId": 1}
    r = api.put("/posts/1", json=payload)
    assert r.status_code == 200
    assert r.json() == payload


def test_partial_update_with_patch(api):
    r = api.patch("/posts/1", json={"title": "Only title changed"})
    assert r.status_code == 200
    assert r.json()["title"] == "Only title changed"
    assert r.json()["userId"] == 1  # untouched field survives


def test_delete_post(api):
    r = api.delete("/posts/1")
    assert r.status_code == 200


def test_missing_post_returns_404(api):
    r = api.get("/posts/99999")
    assert r.status_code == 404
    assert r.json() == {}


def test_response_is_json_and_fast(api):
    r = api.get("/posts/1")
    assert "application/json" in r.headers["Content-Type"]
    assert r.elapsed.total_seconds() < 3, f"slow response: {r.elapsed}"


@pytest.mark.parametrize("user_id", [1, 5, 10])
def test_user_contract(api, user_id):
    r = api.get(f"/users/{user_id}")
    assert r.status_code == 200
    validate(instance=r.json(), schema=USER_SCHEMA)
