import unittest

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.services.auth import get_password_hash


class MonitorWorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.session_factory = sessionmaker(bind=self.engine)

        with self.session_factory() as db:
            db.add(
                User(
                    username="functional-test-user",
                    hashed_password=get_password_hash("functional-test-password"),
                )
            )
            db.commit()

        app.dependency_overrides[get_db] = self.override_get_db
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app),
            base_url="http://testserver",
        )

    async def asyncTearDown(self):
        await self.client.aclose()
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=self.engine)
        self.engine.dispose()

    def override_get_db(self):
        with self.session_factory() as db:
            yield db

    async def test_login_and_monitor_crud_workflow(self):
        login = await self.client.post(
            "/auth/login",
            data={
                "username": "functional-test-user",
                "password": "functional-test-password",
            },
        )
        self.assertEqual(login.status_code, 200)
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        profile = await self.client.get("/auth/me", headers=headers)
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.json()["username"], "functional-test-user")

        created = await self.client.post(
            "/monitors/",
            headers=headers,
            json={"name": "functional monitor", "url": "http://8.8.8.8/health"},
        )
        self.assertEqual(created.status_code, 201)
        monitor_id = created.json()["id"]

        stats = await self.client.get("/monitors/stats", headers=headers)
        self.assertEqual(stats.status_code, 200)
        self.assertEqual(stats.json()["total_monitors"], 1)

        rejected = await self.client.put(
            f"/monitors/{monitor_id}",
            headers=headers,
            json={"url": "http://127.0.0.1/admin"},
        )
        self.assertEqual(rejected.status_code, 422)

        updated = await self.client.put(
            f"/monitors/{monitor_id}",
            headers=headers,
            json={"name": "updated monitor"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["name"], "updated monitor")

        deleted = await self.client.delete(f"/monitors/{monitor_id}", headers=headers)
        self.assertEqual(deleted.status_code, 204)

        missing = await self.client.get(f"/monitors/{monitor_id}", headers=headers)
        self.assertEqual(missing.status_code, 404)


if __name__ == "__main__":
    unittest.main()