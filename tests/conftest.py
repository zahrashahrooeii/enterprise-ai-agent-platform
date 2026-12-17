import os
import sys

os.environ["DATABASE_URL"] = "sqlite:///./test_platform.db"
os.environ["LLM_PROVIDER"] = "rules"
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest  # noqa: E402

from app.db.models import Base  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.seed import seed  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def database():
    Base.metadata.drop_all(engine)
    seed()
    yield
    engine.dispose()
    if os.path.exists("test_platform.db"):
        os.remove("test_platform.db")
