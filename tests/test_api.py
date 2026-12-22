import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import db
from app.main import app

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.old=db.DB
        db.DB=Path(self.temp.name)/"test.db"
        self.ctx=TestClient(app)
        self.client=self.ctx.__enter__()
    def tearDown(self):
        self.ctx.__exit__(None,None,None)
        db.DB=self.old
        self.temp.cleanup()
    def test_health_and_ui(self):
        self.assertEqual(self.client.get("/api/health").json()["status"],"ok")
        self.assertIn("EvalForge",self.client.get("/").text)
    def test_run_and_persist(self):
        response=self.client.post("/api/runs",json={"version":"guarded"})
        self.assertEqual(response.status_code,201)
        r=response.json()
        self.assertEqual(r["passed"],12)
        self.assertEqual(self.client.get("/api/runs/"+r["id"]).json(),r)
    def test_case_crud(self):
        r=self.client.post("/api/cases",json={"name":"New","category":"Test","prompt":"Find remote Python internships","required_ids":["J101"]})
        self.assertEqual(r.status_code,201)
        i=r.json()["id"]
        run=self.client.post("/api/runs",json={"case_ids":[i]}).json()
        self.assertEqual(run["cases"],1)
        self.assertEqual(self.client.delete("/api/cases/"+i).status_code,200)
        self.assertEqual(self.client.get("/api/runs/"+run["id"]).status_code,200)
    def test_conversation_resume(self):
        r=self.client.post("/api/chat",json={"message":"Tell me details about J102"}).json()
        s=self.client.post("/api/chat",json={"message":"What skills are missing?","conversation_id":r["id"]}).json()
        self.assertEqual(s["messages"][-1]["result"]["output"]["missing_skills"],["llm","rag"])
        self.assertEqual(self.client.get("/api/conversations").json()[0]["id"],r["id"])
    def test_prompt_version(self):
        r=self.client.post("/api/prompts",json={"name":"v3","content":"Use tool references."})
        self.assertEqual(r.status_code,201)
        self.assertIn(r.json()["id"],[p["id"] for p in self.client.get("/api/prompts").json()])
    def test_unknown_case(self):
        self.assertEqual(self.client.post("/api/runs",json={"case_ids":["nonexistent"]}).status_code,400)
    def test_empty_suite(self):
        self.assertEqual(self.client.post("/api/runs",json={"case_ids":[]}).status_code,400)
    def test_bad_input(self):
        self.assertEqual(self.client.post("/api/chat",json={"message":"","version":"fake"}).status_code,422)
