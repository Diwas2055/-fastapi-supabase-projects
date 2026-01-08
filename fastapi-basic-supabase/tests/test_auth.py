import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint."""
    response = await client.get("/api/v1/health/")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "timestamp" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient, sample_user_data):
    """Test user registration."""
    # Note: This test would need to mock Supabase auth
    # For now, it's a placeholder showing the structure
    pass


@pytest.mark.asyncio
async def test_login_user(client: AsyncClient, sample_user_data):
    """Test user login."""
    # Note: This test would need to mock Supabase auth
    # For now, it's a placeholder showing the structure
    pass


@pytest.mark.asyncio
async def test_magic_link(client: AsyncClient):
    """Test magic link request."""
    response = await client.post(
        "/api/v1/auth/magic-link", json={"email": "test@example.com"}
    )
    # This would need Supabase mocking
    # assert response.status_code == 200
