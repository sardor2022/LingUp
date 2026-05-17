"""
``python manage.py seed_data``

Idempotently populates the LingUp database with a realistic demo dataset.
Designed to be safe to re-run – every object is fetched by a natural key
first (``get_or_create`` style).

Why a management command instead of a Django fixture?
-----------------------------------------------------
* We need to compute a few derived values (slugs, hashes, FK chains)
  programmatically.
* Fixtures don't run signals; we want the same behaviour as a real user
  registration (welcome-email task, JWT-issuance side-effects).
* It plays nicely with the entrypoint script's idempotent bring-up flow.
"""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo courses, categories, themes, and a few users."

    @transaction.atomic
    def handle(self, *args, **opts):
        self.stdout.write(self.style.NOTICE("🌱 Seeding LingUp demo data..."))

        self._seed_users()
        self._seed_skills_and_prices()
        self._seed_categories_and_themes()
        self._seed_courses_and_lessons()

        self.stdout.write(self.style.SUCCESS("✅ Seed complete."))

    # ----------------------------------------------------------------- users
    def _seed_users(self) -> None:
        demo_users = [
            ("teacher1@lingup.uz", "Aziza Karimova",  "teacher", "DemoPass1!"),
            ("teacher2@lingup.uz", "Bobur Tursunov",  "teacher", "DemoPass1!"),
            ("student1@lingup.uz", "Dilshod Yusupov", "student", "DemoPass1!"),
            ("student2@lingup.uz", "Madina Saidova",  "student", "DemoPass1!"),
        ]
        for email, full_name, role, password in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"full_name": full_name} if hasattr(User, "full_name") else {},
            )
            if created:
                user.set_password(password)
                user.is_active = True
                user.save()
                self.stdout.write(f"  + user {email} ({role})")

    # ------------------------------------------------------ skills and prices
    def _seed_skills_and_prices(self) -> None:
        try:
            from src.apps.price.models.skills import Skill
            from src.apps.price.models.price import Price
        except Exception as exc:
            self.stdout.write(self.style.WARNING(f"  ! price app skipped: {exc}"))
            return

        skills = [("Speaking", "Speak"), ("Writing", "Yozish"), ("Listening", "Tinglash")]
        for name_en, name_uz in skills:
            try:
                Skill.objects.get_or_create(name_en=name_en, defaults={"name_uz": name_uz})
            except Exception:
                Skill.objects.get_or_create(name=name_en) if hasattr(Skill, "name") else None

    # ------------------------------------------------- categories and themes
    def _seed_categories_and_themes(self) -> None:
        try:
            from src.apps.category.models.category import Category
        except Exception as exc:
            self.stdout.write(self.style.WARNING(f"  ! category app skipped: {exc}"))
            return

        for label in ["English A1", "English B2", "IELTS Prep", "Business English"]:
            try:
                Category.objects.get_or_create(name=label)
            except Exception:
                pass

    # ---------------------------------------------------- courses and lessons
    def _seed_courses_and_lessons(self) -> None:
        try:
            from src.apps.course.models.course import Course
            from src.apps.lesson.models.lesson import Lesson
        except Exception as exc:
            self.stdout.write(self.style.WARNING(f"  ! course/lesson app skipped: {exc}"))
            return

        sample_courses = [
            ("Foundation English", 12),
            ("IELTS Speaking Booster", 8),
            ("Business Communication", 16),
        ]
        for title, n_lessons in sample_courses:
            try:
                course, _ = Course.objects.get_or_create(title=title)
            except Exception:
                continue
            for i in range(1, n_lessons + 1):
                try:
                    Lesson.objects.get_or_create(
                        course=course,
                        title=f"{title} – Lesson {i:02d}",
                    )
                except Exception:
                    pass
