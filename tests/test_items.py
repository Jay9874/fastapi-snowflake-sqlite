from fastapi.testclient import TestClient


def test_items_crud_lifecycle(client: TestClient) -> None:
    # Create
    create_resp = client.post(
        "/api/v1/items",
        json={"name": "Widget", "description": "A test widget", "price": 19.99},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["id"] == 1
    assert created["name"] == "Widget"
    assert created["price"] == 19.99
    assert created["is_active"] is True
    assert "created_at" in created
    assert "updated_at" in created

    # List
    list_resp = client.get("/api/v1/items")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    # Get by ID
    get_resp = client.get(f"/api/v1/items/{created['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Widget"

    # Patch
    patch_resp = client.patch(
        f"/api/v1/items/{created['id']}",
        json={"price": 24.5, "is_active": False},
    )
    assert patch_resp.status_code == 200
    patched = patch_resp.json()
    assert patched["price"] == 24.5
    assert patched["is_active"] is False

    # Delete
    del_resp = client.delete(f"/api/v1/items/{created['id']}")
    assert del_resp.status_code == 204

    # Confirm 404 after delete
    not_found_resp = client.get(f"/api/v1/items/{created['id']}")
    assert not_found_resp.status_code == 404
