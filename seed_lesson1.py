"""
seed_lesson1.py
Run directly: python seed_lesson1.py
"""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lifeready.settings")
django.setup()

from apps.content_app.models import Course, Part
from apps.lesson_app.models import Lesson, MicroStep, QuizQuestion, QuizOption

# ── 1. Find or create the course ────────────────────────────────────────────
course = Course.objects.filter(title__icontains="کمک").first()
if course is None:
    print("Available courses in DB:", list(Course.objects.values_list("id", "title")))
    course = Course.objects.order_by("id").first()
    if course is None:
        course = Course.objects.create(
            title="کمک‌های اولیه",
            is_locked=False,
            approval_status="published",
        )
        print(f"Created course: {course.title}")
    else:
        print(f"Using existing course: {course.title} (id={course.id})")
else:
    print(f"Found course: {course.title} (id={course.id})")

# Ensure course is published so Flutter can see it
if hasattr(course, "approval_status") and course.approval_status != "published":
    course.approval_status = "published"
    course.save()

part = course.parts.order_by("number").first()
if part is None:
    part = Part.objects.create(
        course=course, number=1, title="Part 1", is_locked=False
    )
    print("Created Part 1")

# ── 2. Create or update Lesson 1 ────────────────────────────────────────────
lesson, _ = Lesson.objects.update_or_create(
    part=part,
    number=1,
    defaults={
        "title": "اصول، اهداف و مهارت‌های کلیدی در کمک‌های اولیه",
        "title_en": "Principles, Goals & Key Skills of First Aid",
        "estimated_minutes": 10,
        "is_locked": False,
    },
)

# Clear previous steps & quiz for this lesson (safe to re-run)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()

# ── 3. MicroSteps (text) ────────────────────────────────────────────────────
STEPS = [
    """کمک‌های اولیه چیست؟

به اقداماتی اولیه گفته می‌شود که بلافاصله پس از بروز حادثه و پیش از رسیدن به مرکز درمانی برای مصدوم انجام می‌گیرد. این اقدامات سبب کاهش چشمگیر مرگ‌ومیر، پیشگیری از عوارض، تخفیف بیماری و جلوگیری از آسیب‌های بعدی مصدوم می‌شود.""",

    """اهداف کمک‌های اولیه:

• نجات و زنده نگه داشتن شخص مصدوم یا بیمار
• جلوگیری از شدت یافتن عارضه یا بیماری
• کمک به بهبود حال بیمار تا رسیدن به مرکز درمانی یا رسیدن پزشک
• کاهش و تسکین درد""",

    """ضرورت و اهمیت دانش کمک‌های اولیه:

• حوادث، علت اصلی مرگ در افراد ۱ تا ۳۸ سال است.
• زمان، نقش کلیدی در نجات فرد دارد.

اهمیت فراگیری کمک‌های اولیه:
الف) کمک کردن به دیگران
ب) خودیاری
ج) آمادگی برای مقابله با صدمات و حوادث""",

    """امدادگر کیست؟

به هر فرد دوره‌دیده، داوطلب یا مأموری که اقدام به ارائه کمک‌های مورد نیاز می‌کند، «امدادگر» گفته می‌شود. او به‌عنوان یک فرد کمک‌دهنده می‌تواند وظایف متعددی را در صحنه آسیب بر عهده گیرد.

خصوصیات یک امدادگر:
• خوش‌رویی
• توانایی رهبری
• قضاوت مناسب
• وجدان شخصیتی
• پایداری و توانایی سازگاری""",

    """مسئولیت‌های امدادگر:

نقش امدادگر، نجات جان مصدوم از مرگ یا جلوگیری از تشدید صدمه است. این وظیفه با در نظر داشتن موارد زیر حاصل می‌شود:
• درک موقعیت
• برخورد مناسب با مصدوم
• معاینه و ارزیابی مصدوم
• به‌کار بردن روش‌های درمانی مناسب و کافی، بدون اتلاف وقت
• انتقال مصدوم به بیمارستان یا درمانگاه بدون اتلاف وقت

آنچه امدادگر باید بداند:
• آنچه نباید انجام دهد
• چگونه بدون برنامه‌ریزی قبلی اقدام کند
• چگونه از کیف احیا استفاده کند
• چگونه به سایر ارائه‌دهندگان خدمات کمک کند
• نباید کاری کند که باعث آسیب بیشتر بیمار گردد""",

    """اقداماتی که در موارد پرخطر باید انجام داد:
۱. برخورد سریع همراه با آرامش
۲. بررسی دقیق وضعیت سانحه و اولویت‌بندی کارها
۳. رعایت موارد ایمنی
۴. کمک خواستن از دیگران (مثلاً برای جلوگیری از خونریزی)
۵. تعیین اولویت‌های درمانی:
   الف) بررسی تنفس
   ب) خونریزی
   ج) بیهوشی
۶. معاینه: مصدوم را کمتر حرکت دهید. معاینه را از سر آغاز کنید:
   • بررسی پوست از نظر رنگ‌پریدگی، کبودی و تعریق
   • بررسی چشم‌ها، دهان و بینی از نظر خونریزی و کبودی
   • بررسی ستون فقرات گردنی و پشتی از نظر ضربه و تغییر شکل
   • حرکات قفسه سینه، تعداد و عمق تنفس
   • بررسی اندام‌ها از نظر احتمال شکستگی، کبودی و خونریزی
۷. تشخیص صحیح (چگونگی وقوع حادثه، وضع مجروح، نشانه‌ها و سطح هوشیاری)
۸. درمان و مراقبت
۹. انتقال مصدوم و گزارش وضعیت او

تجهیزات جعبه کمک‌های اولیه:
• چراغ‌قوه، دستکش، ماسک
• تجهیزات احیا (مجموعه راه هوایی، دستگاه احیا، دستگاه مکش)
• تجهیزات بانداز و پانسمان
• تجهیزات بی‌حرکت کردن بیمار
• تجهیزات متفرقه (کیسه یخ، قیچی، پتو، لباس محافظ و...)""",

    """نکاتی که پس از انجام اقدامات باید ثبت شود:
• شرایط اولیه بیمار در مراجعه به خانه بهداشت یا محل حادثه
• تشریح بیماری، آسیب‌ها و علائم مورد مشاهده
• علائم حیاتی هنگام مراجعه یا در محل حادثه
• درمان و کمک‌های اولیه ارائه‌شده
• ارسال نمونه لازم با توجه به نوع مشکل

نتیجه‌گیری:
در این جلسه با تعریف کمک‌های اولیه، سه هدف عمده، اهمیت آن، مسئولیت و نقش امدادگر، خصوصیات یک کمک‌کننده، نحوه برخورد با مصدوم و اهمیت مکتوب‌سازی و نکات ضروری در ارجاع بیمار آشنا شدیم.

تمرین عملی:
ضمن طراحی یک صحنه حادثه، بیان کنید چه اقداماتی را برای مصدوم یا مصدومین انجام داده‌اید.

تکنیک‌های اصلی در کمک‌های اولیه:
امدادگر ماهر با تأمین نیازهای حیاتی مصدوم می‌تواند جان او را نجات دهد. این نیازها عبارت‌اند از:
الف) باز بودن راه تنفس
ب) تنفس به اندازه کافی
ج) گردش خون مناسب
د) وضعیت بهبودبخش""",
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
        "text": "کمک‌های اولیه به چه اقداماتی گفته می‌شود؟",
        "options": [
            ("l1_q1_a", "اقداماتی که پزشک در بیمارستان انجام می‌دهد", False),
            ("l1_q1_b", "اقدامات اولیه بلافاصله پس از حادثه و پیش از رسیدن به مرکز درمانی", True),
            ("l1_q1_c", "داروهایی که برای پیشگیری از بیماری‌ها استفاده می‌شود", False),
        ],
    },
    {
        "index": 2,
        "text": "کدام مورد از اهداف کمک‌های اولیه است؟",
        "options": [
            ("l1_q2_a", "نجات و زنده نگه داشتن مصدوم", True),
            ("l1_q2_b", "تشخیص قطعی بیماری بدون آموزش", False),
            ("l1_q2_c", "جایگزینی کامل پزشک", False),
        ],
    },
    {
        "index": 3,
        "text": "کدام گزینه از خصوصیات یک امدادگر است؟",
        "options": [
            ("l1_q3_a", "خوش‌رویی و توانایی رهبری", True),
            ("l1_q3_b", "بی‌توجهی به مصدوم", False),
            ("l1_q3_c", "عجله در انجام کارها", False),
        ],
    },
    {
        "index": 4,
        "text": "اولویت‌های درمانی در موارد پرخطر به ترتیب کدام است؟",
        "options": [
            ("l1_q4_a", "بیماری، خونریزی، تنفس", False),
            ("l1_q4_b", "بررسی تنفس، خونریزی، بیهوشی", True),
            ("l1_q4_c", "خونریزی، تنفس، بیهوشی", False),
        ],
    },
    {
        "index": 5,
        "text": "پس از انجام اقدامات کمک‌های اولیه، کدام مورد باید ثبت شود؟",
        "options": [
            ("l1_q5_a", "فقط نام مصدوم", False),
            ("l1_q5_b", "شرایط اولیه بیمار، علائم حیاتی، و درمان‌های ارائه‌شده", True),
            ("l1_q5_c", "هیچ‌چیز نیاز به ثبت ندارد", False),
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
lesson.estimated_minutes = 10
lesson.save()
part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson 1 saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")