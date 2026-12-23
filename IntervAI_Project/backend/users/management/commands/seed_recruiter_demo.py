import os
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from django.core.files import File
from resumes.models import Resume
from quizzes.models import QuizSession
from interviews.models import InterviewSession
from profiles.models import CandidateProfile

class Command(BaseCommand):
    help = "Create two fictional, non-admin demo accounts using your private runtime password."

    def handle(self, *args, **kwargs):
        if not settings.RECRUITER_DEMO:
            raise CommandError("Only available in recruiter demo mode.")
        password = os.environ.get("DEMO_PASSWORD", "")
        if len(password) < 12:
            raise CommandError("Set DEMO_PASSWORD to a unique password of at least 12 characters.")
        User = get_user_model()
        for key, role, first, last in [
            ("candidate", "jobseeker", "Demo", "Candidate"),
            ("recruiter", "employer", "Demo", "Recruiter"),
            ("sample-profile", "jobseeker", "Fictional", "Profile"),
        ]:
            email = f"{key}@example.invalid"
            user, _ = User.objects.get_or_create(username=email)
            user.email = email
            user.first_name = first
            user.last_name = last
            user.role = role
            user.email_verified = True
            user.is_active = True
            user.is_staff = False
            user.is_superuser = False
            if key == "sample-profile":
                user.set_unusable_password()
            else:
                user.set_password(password)
            user.save()
            if role == "jobseeker":
                CandidateProfile.objects.get_or_create(user=user, defaults={
                    "bio": "Fictional software development practice profile.",
                    "skills": ["Python", "Django", "React", "SQL"],
                    "projects_summary": "Educational demo project",
                    "show_contact": False,
                    "show_full_name": False,
                    "published": key == "sample-profile",
                    "published_at": timezone.now() if key == "sample-profile" else None,
                })
                # A clearly labelled, fictional sample assessment allows a
                # recruiter to explore quiz/interview without a real CV upload.
                if not user.resumes.exists():
                    sample = settings.BASE_DIR.parent / "samples" / "Demo_Candidate_Resume.pdf"
                    with sample.open("rb") as handle:
                        resume = Resume(
                            user=user, job_role="Software Developer", years_experience=0.0,
                            score=82.0, grade="B", feedback="Synthetic example assessment - not model output.",
                            detected_role="Software Developer", strengths=["Relevant programming skills"],
                            weaknesses=["Describe testing and measurable outcomes"],
                            analysis_data={"technical_skills_list": ["Python", "Django", "React", "SQL"],
                                           "grade": "B", "message": "Synthetic example assessment",
                                           "target_role": "Software Developer", "detected_role": "Software Developer",
                                           "quiz_unlocked": True},
                        )
                        resume.file.save("fictional_resume.pdf", File(handle), save=False)
                        resume.save()
                if key == "sample-profile":
                    QuizSession.objects.get_or_create(user=user, defaults={
                        "job_role": "Software Developer", "score": 80, "passed": True,
                        "submitted_at": timezone.now(),
                    })
                    InterviewSession.objects.get_or_create(user=user, defaults={
                        "job_role": "Software Developer", "years_experience": 0.0,
                        "score": 78.0, "passed": True, "submitted_at": timezone.now(),
                        "analysis_data": {"decision": "pass", "full_report_text": "Synthetic example report, not actual model output."},
                    })
        self.stdout.write(self.style.SUCCESS("Synthetic accounts prepared. No real accounts or personal data were imported."))
