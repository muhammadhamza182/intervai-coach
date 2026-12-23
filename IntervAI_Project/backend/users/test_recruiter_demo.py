"""Integration smoke tests for the synthetic recruiter environment."""
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.conf import settings
from django.core.management import call_command
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from quizzes.models import QuizQuestion
from interviews.models import InterviewQuestion

@override_settings(RECRUITER_DEMO=True, SECURE_SSL_REDIRECT=False)
class RecruiterDemoTests(TestCase):
    def test_synthetic_end_to_end_flow(self):
        password = "synthetic-test-only-password-2026"
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory), patch.dict(os.environ, {"DEMO_PASSWORD": password}):
            call_command("seed_recruiter_demo", verbosity=0)
            client = APIClient()
            self.assertEqual(client.get("/healthz/").status_code, 200)
            self.assertEqual(client.post("/api/users/register/", {}, format="json").status_code, 403)
            token = client.post("/api/token/", {"username": "candidate@example.invalid", "password": password}, format="json")
            self.assertEqual(token.status_code, 200, token.data)
            client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.data['access']}")
            me = client.get("/api/users/me/")
            self.assertEqual(me.status_code, 200)
            self.assertEqual(me.data["latest_resume"]["score"], 82)
            quiz = client.post("/api/quizzes/start/", {}, format="json")
            self.assertIn(quiz.status_code, (200, 201), quiz.data)
            qid = quiz.data["session_id"]
            # Use only test database answers to exercise the server's grading.
            options = {str(q.id): q.correct_answer for q in QuizQuestion.objects.filter(session_id=qid)}
            self.assertTrue(options)
            submitted = client.post("/api/quizzes/submit/", {"session_id":qid,"answers":options},format="json")
            self.assertEqual(submitted.status_code,200,submitted.data)
            self.assertTrue(submitted.data["passed"])
            interview = client.post("/api/interviews/start/",{},format="json")
            self.assertIn(interview.status_code,(200,201),interview.data)
            sid=interview.data["session_id"]
            questions=InterviewQuestion.objects.filter(session_id=sid)
            self.assertEqual(questions.count(),8)
            answers={str(q.id): "This is an educational synthetic answer. I would investigate requirements, validate behavior, and explain the trade-offs." for q in questions}
            report=client.post("/api/interviews/submit/",{"session_id":sid,"answers":answers},format="json")
            self.assertEqual(report.status_code,200,report.data)
            self.assertIn("score",report.data)
            self.assertEqual(client.get("/api/interviews/latest/").status_code,200)
            sample=settings.BASE_DIR.parent / "samples" / "Demo_Candidate_Resume.pdf"
            upload=SimpleUploadedFile("fictional_resume.pdf",sample.read_bytes(),content_type="application/pdf")
            analysis=client.post("/api/resumes/upload/",{"file":upload,"job_role":"Software Developer","years_experience":"0"},format="multipart")
            self.assertEqual(analysis.status_code,201,analysis.data)
            self.assertIn("score",analysis.data)
            employer=APIClient()
            login=employer.post("/api/token/",{"username":"recruiter@example.invalid","password":password},format="json")
            self.assertEqual(login.status_code,200,login.data)
            employer.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
            profiles=employer.get("/api/profiles/public/")
            self.assertEqual(profiles.status_code,200)
            self.assertTrue(profiles.data["results"])
