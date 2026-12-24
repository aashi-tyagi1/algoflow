import os
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Ensure test environment uses SQLite and has no real LLM key
os.environ["ENVIRONMENT"] = "test"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"
os.environ["GEMINI_API_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["SECRET_KEY"] = "test-secret-key-for-pytest-only-1234567890"

import app.models  # noqa: F401, E402
from app.core.database import Base, get_db  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402
from app.models.problem import Problem, TestCase  # noqa: E402


@pytest_asyncio.fixture()
async def db_session():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as session:
        # Seed a sample problem for tests
        prob = Problem(
            title="Sum Two Numbers",
            slug="sum-two-numbers",
            difficulty="easy",
            topic_tags=["arrays", "math"],
            statement="Read two integers a and b from stdin and print a + b.",
            constraints="-1000 <= a, b <= 1000",
            examples=[{"input": "2 3", "output": "5"}],
            hints_meta={
                "level_1": "Read the two numbers from standard input.",
                "level_2": "Use simple integer addition.",
                "level_3": "a, b = map(int, input().split()); print(a + b)",
                "level_4": "# TODO: read a, b\n# TODO: print sum",
                "level_5": "Full solution: print(sum(map(int, input().split()))).",
            },
            expected_time_complexity="O(1)",
            expected_space_complexity="O(1)",
            supported_languages=["python", "cpp", "java"],
            starter_code={"python": "a, b = map(int, input().split())\nprint(a + b)\n"},
        )
        session.add(prob)
        await session.flush()
        session.add_all([
            TestCase(problem_id=prob.id, input_data="2 3\n", expected_output="5", is_hidden=False, label="basic", order_index=0),
            TestCase(problem_id=prob.id, input_data="-4 10\n", expected_output="6", is_hidden=True, label="negative", order_index=1),
        ])
        await session.commit()
        yield session

    await engine.dispose()


@pytest_asyncio.fixture()
async def client(db_session: AsyncSession):
    async def override_get_db():
        try:
            yield db_session
            await db_session.commit()
        except Exception:
            await db_session.rollback()
            raise

    fastapi_app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=fastapi_app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    fastapi_app.dependency_overrides.clear()


@pytest_asyncio.fixture()
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    res = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "tester@algoflow.dev",
            "username": "tester",
            "password": "password123",
            "full_name": "Test User",
        },
    )
    assert res.status_code == 201
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
