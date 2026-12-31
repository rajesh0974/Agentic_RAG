"""Browser API integration against a migrated PostgreSQL DB. Every test rolls back."""
import unittest
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.security import hash_password
from datetime import timedelta
from app.auth.sessions import issue_key, now
from app.core.database import engine, get_db
from app.main import app
from app.models import User


class WorkspaceAuthTests(unittest.TestCase):
    def setUp(self):
        self.connection = engine.connect()
        self.outer = self.connection.begin()
        self.db = Session(bind=self.connection, join_transaction_mode="create_savepoint")
        app.dependency_overrides[get_db] = lambda: self.db
        self.client = TestClient(app)
        self.password = "Demo12345"
        self.user = User(email=f"{uuid4()}@example.org", reg_no=uuid4().hex, student_name="Test Student",
                         course="Test", department="Test", college="Test", phone="123456789",
                         hashed_password=hash_password(self.password), role="student")
        self.db.add(self.user)
        self.db.commit()

    def tearDown(self):
        app.dependency_overrides.pop(get_db)
        self.client.close()
        self.db.close()
        self.outer.rollback()
        self.connection.close()

    def login(self, **changes):
        return self.client.post("/auth/login", json={"identifier": self.user.reg_no, "password": self.password, **changes})

    def headers(self, result):
        return {"Authorization": "Bearer "+result.json()["access_token"]}

    def test_roles_and_scoped_routes(self):
        for role in ("student", "faculty", "hod", "class_coordinator", "admin"):
            self.user.role = role
            self.db.commit()
            result = self.login()
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["role"], role)
            headers = self.headers(result)
            self.assertEqual(self.client.get("/auth/me", headers=headers).json()["role"], role)
            self.assertEqual(self.client.get("/workspace/admin/queries", headers=headers).status_code,
                             200 if role == "admin" else 403)

    def test_rotation_logout_and_old_email_contract(self):
        login = self.client.post("/auth/login", json={"email": self.user.email, "password": self.password})
        refresh = {"refresh_token": login.json()["refresh_token"]}
        renewed = self.client.post("/auth/refresh", json=refresh)
        self.assertEqual(renewed.status_code, 200)
        self.assertEqual(self.client.post("/auth/refresh", json=refresh).status_code, 401)
        self.assertEqual(self.client.get("/auth/me", headers=self.headers(login)).status_code, 401)
        self.client.post("/auth/logout", json={"refresh_token": renewed.json()["refresh_token"]})
        self.assertEqual(self.client.get("/auth/me", headers=self.headers(renewed)).status_code, 401)

    def test_conversation_stream_history_and_feedback(self):
        from unittest.mock import patch
        headers = self.headers(self.login())
        result = {"abstained": True, "citations": [], "confidence": 0.0,
                  "retrieved_count": 0, "answer": "Insufficient evidence"}
        with patch("app.rag.router.answer_for_user", return_value=result):
            stream = self.client.post("/workspace/stream", json={"question": "What is the test schedule?"}, headers=headers)
        self.assertEqual(stream.status_code, 200)
        self.assertIn("text/event-stream", stream.headers["content-type"])
        self.assertIn('"answer"', stream.text)
        messages = self.client.get("/workspace/messages", headers=headers).json()
        self.assertEqual(messages[0]["answer"], result["answer"])
        self.assertNotIn("trace", messages[0])
        feedback = self.client.post("/workspace/feedback", headers=headers,
                                    json={"message_id": messages[0]["id"], "rating": "missing source"})
        self.assertEqual(feedback.status_code, 200)

    def test_class_notice_and_event_lifecycle(self):
        self.user.role = "class_coordinator"
        self.user.class_assignment = "Test Class"
        self.db.commit()
        headers = self.headers(self.login())
        published = self.client.post("/auth/coordinator/notices", headers=headers, json={
            "title": "Physics assignment", "body": "Complete chapter two.",
            "category": "Assignment", "deadline": "2027-01-05T09:00:00Z"})
        self.assertEqual(published.status_code, 201)
        notice_id = published.json()["id"]
        endpoint = f"/workspace/notices/{notice_id}"
        self.assertEqual(self.client.post(endpoint+"/read", headers=headers).status_code, 200)
        self.assertTrue(next(n for n in self.client.get("/workspace/notices", headers=headers).json()
                             if n["id"] == notice_id)["read"])
        events = self.client.get("/workspace/events", headers=headers).json()
        self.assertIn(notice_id, [e.get("notice_id") for e in events])
        self.assertEqual(self.client.delete(endpoint, headers=headers).status_code, 204)
        self.assertNotIn(notice_id, [e.get("notice_id") for e in self.client.get("/workspace/events", headers=headers).json()])

    def test_lockout(self):
        for _ in range(4):
            self.assertEqual(self.login(password="Wrong").status_code, 401)
        locked = self.login(password="Wrong")
        self.assertEqual(locked.status_code, 429)
        self.assertGreater(int(locked.headers["Retry-After"]), 0)
        self.assertEqual(self.login().status_code, 429)

    def test_force_change_and_single_use_reset(self):
        self.user.must_change_password = True
        self.db.commit()
        login = self.login()
        self.assertTrue(login.json()["must_change_password"])
        headers = self.headers(login)
        self.assertEqual(self.client.get("/workspace/messages", headers=headers).status_code, 403)
        changed = self.client.post("/auth/change-password", headers=headers,
                                   json={"current_password": self.password, "new_password": "NewPassword123"})
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(self.client.get("/auth/me", headers=headers).status_code, 401)
        token = issue_key(self.db, self.user, "reset", now()+timedelta(minutes=5))
        self.db.commit()
        data = {"token": token, "new_password": "AnotherPassword123"}
        self.assertEqual(self.client.post("/auth/reset-password", json=data).status_code, 200)
        self.assertEqual(self.client.post("/auth/reset-password", json=data).status_code, 400)

