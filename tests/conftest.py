import pytest
from models import User

@pytest.fixture
def dummy_user():
    return User(
        id="123456",
        ref_code="TEST01",
        created_at=1000,
        coin=1000
    )