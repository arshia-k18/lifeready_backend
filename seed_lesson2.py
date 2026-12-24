"""
seed_lesson2.py
Run directly: python seed_lesson2.py

Seeds Lesson 2: آشنایی با علائم حیاتی و نحوه اندازه‌گیری آن‌ها
from 2.docx with structured MicroSteps and a 4-question quiz.
"""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lifeready.settings")
django.setup()

from apps.content_app.models import Course, Part
from apps.lesson_app.models import Lesson, MicroStep, QuizQuestion, QuizOption

# ── 1. Find or create Course & Part ─────────────────────────────────────────
course = Course.objects.filter(title__icontains="کمک").first()
if course is None:
    course = Course.objects.create(
        title="کمک‌های اولیه",
        is_locked=False,
        approval_status="published",
    )
    print(f"Created course: {course.title}")
else:
    print(f"Found course: {course.title} (id={course.id})")

if getattr(course, "approval_status", None) != "published":
    course.approval_status = "published"
    course.save()

part = course.parts.order_by("number").first()
if part is None:
    part = Part.objects.create(course=course, number=1, title="Part 1", is_locked=False)
    print("Created Part 1")

# ── 2. Create or update Lesson 2 ────────────────────────────────────────────
lesson, _ = Lesson.objects.update_or_create(
    part=part,
    number=2,
    defaults={
        "title": "آشنایی با علائم حیاتی و نحوه اندازه‌گیری آن‌ها",
        "title_en": "Introduction to Vital Signs and How to Measure Them",
        "estimated_minutes": 6,
        "is_locked": True,  # unlocks after Lesson 1 quiz
    },
)

# Clear previous steps & quiz (safe to re-run)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()

# ── 3. MicroSteps (text) ────────────────────────────────────────────────────
STEPS = [
    # Step 1
    """اهداف آموزشی:

پس از پایان جلسه، فراگیر بتواند:
۱. علائم حیاتی را بشناسد.
۲. علائم حیاتی را به‌درستی اندازه‌گیری کند.""",

    # Step 2
    """مقدمه:

علائم حیاتی یک گروه از علائم هستند که نشان‌دهنده وضعیت عملکرد حیاتی بدن می‌باشند. به عبارت دیگر، عملکرد بدن با این نشانه‌ها مشخص می‌شود.

اندازه‌گیری این مقادیر که برای کمک به ارزیابی سلامت عمومی یک فرد انجام می‌شود، سرنخ‌هایی را برای تشخیص بیماری‌های احتمالی ارائه می‌دهد و در بیماران ابزاری برای پایش سیر بیماری و پیشرفت درمان در جهت بهبودی است.

گرفتن علائم حیاتی قسمت مهمی از معاینات محسوب می‌شود.""",

    # Step 3
    """علائم حیاتی شامل:

• تنفس
• فشار خون
• نبض
• درجه حرارت

نکته:
در خانه بهداشت، بررسی علائم حیاتی شامل تنفس، فشار خون، نبض و درجه حرارت می‌باشد. برای ارزیابی این علائم، از تکنیک‌های مشاهده، سمع و لمس استفاده می‌شود.

کلیه مباحث این فصل در درس معاینات فیزیکی به تفصیل توضیح داده شده است.""",
]

for idx, body in enumerate(STEPS, start=1):
    MicroStep.objects.create(
        lesson=lesson,
        index=idx,
        step_type="text",
        content={"title": "", "body": body},
        media_url="",
    )

# ── 4. Quiz ─────────────────────────────────────────────────────────────────
QUIZ = [
    {
        "index": 1,
        "text": "علائم حیاتی نشان‌دهنده چه وضعیتی هستند؟",
        "options": [
            ("l2_q1_a", "وضعیت عملکرد حیاتی بدن", True),
            ("l2_q1_b", "فقط وضعیت استخوان‌ها", False),
            ("l2_q1_c", "میزان قند خون بیمار", False),
        ],
    },
    {
        "index": 2,
        "text": "کدام گزینه جزو چهار علامت حیاتی اصلی است؟",
        "options": [
            ("l2_q2_a", "قد و وزن", False),
            ("l2_q2_b", "تنفس، فشار خون، نبض و درجه حرارت", True),
            ("l2_q2_c", "بینایی و شنوایی", False),
        ],
    },
    {
        "index": 3,
        "text": "برای ارزیابی علائم حیاتی از کدام تکنیک‌ها استفاده می‌شود؟",
        "options": [
            ("l2_q3_a", "مشاهده، سمع و لمس", True),
            ("l2_q3_b", "فقط عکس‌برداری", False),
            ("l2_q3_c", "فقط آزمایش خون", False),
        ],
    },
    {
        "index": 4,
        "text": "اندازه‌گیری علائم حیاتی چه کمکی به ارزیابی سلامت فرد می‌کند؟",
        "options": [
            ("l2_q4_a", "هیچ کمکی نمی‌کند", False),
            ("l2_q4_b", "سرنخ‌هایی برای تشخیص بیماری‌های احتمالی و پایش سیر بیماری ارائه می‌دهد", True),
            ("l2_q4_c", "فقط برای تعیین قد و وزن استفاده می‌شود", False),
        ],
    },
]

for q in QUIZ:
    qq = QuizQuestion.objects.create(
        lesson=lesson,
        index=q["index"],
        text=q["text"],
        points=1,
    )
    for opt_id, opt_text, is_correct in q["options"]:
        QuizOption.objects.create(
            id=opt_id,
            quiz_question=qq,
            text=opt_text,
            is_correct=is_correct,
        )

# ── 5. Update cached counts ─────────────────────────────────────────────────
lesson.micro_step_count = len(STEPS)
lesson.estimated_minutes = 6
lesson.save()

part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson 2 saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")
print(f"   Locked: {lesson.is_locked}")