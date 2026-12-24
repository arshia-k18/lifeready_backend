
"""
seed_lesson17.py
Run directly: python seed_lesson17.py

Complete seed for Lesson 17:
فصل هفدهم - کمک‌های اولیه
آشنایی با تریاژ — data/17.docx
Covers the whole of 17.docx with deduplicated images and a context-scaled quiz.
"""
import os
import hashlib
import math
import django
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lifeready.settings")
django.setup()

from django.conf import settings
from docx import Document
from apps.content_app.models import Course, Part
from apps.lesson_app.models import Lesson, MicroStep, QuizQuestion, QuizOption

BASE_URL = "http://127.0.0.1:8000"
MEDIA_ROOT = Path(settings.MEDIA_ROOT)
MEDIA_URL = settings.MEDIA_URL
DOCX_PATH = Path(settings.BASE_DIR) / "data" / "17.docx"

LESSON_NUMBER = 17         # change if this lesson sits at another position
IMG_FOLDER = "lesson17"
QID = "l17"                # prefix for quiz option ids

# ── 1. Course & Part ────────────────────────────────────────────────────────
course = Course.objects.filter(title__icontains="کمک").first()
if course is None:
    course = Course.objects.create(
        title="کمک‌های اولیه", is_locked=False, approval_status="published"
    )
else:
    if getattr(course, "approval_status", None) != "published":
        course.approval_status = "published"
        course.save()

part = course.parts.order_by("number").first()
if part is None:
    part = Part.objects.create(course=course, number=1, title="Part 1", is_locked=False)

# ── 2. Create/update Lesson ─────────────────────────────────────────────────
lesson, _ = Lesson.objects.update_or_create(
    part=part,
    number=LESSON_NUMBER,
    defaults={
        "title": "آشنایی با تریاژ",
        "title_en": "Pre-Hospital Triage, Color Coding and Scene Prioritization",
        "estimated_minutes": 45,
        "is_locked": True,  # unlocks after the previous lesson quiz
    },
)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()
QuizOption.objects.filter(id__startswith=f"{QID}_").delete()


# ── 3. Extract unique images from data/17.docx ──────────────────────────────
def extract_images(docx_path: Path, out_dir: Path):
    """Walk the whole body in document order (paragraphs, tables, text boxes),
    save each unique image once, and return URLs in order of first appearance."""
    urls = []
    if not docx_path.exists():
        print(f"⚠️  {docx_path} not found — images will be skipped.")
        return urls

    doc = Document(docx_path)
    seen = set()
    counter = 0
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
    R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
    R_ID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

    def save_blob(blob, ext):
        nonlocal counter
        h = hashlib.sha256(blob).hexdigest()
        if h in seen:
            return None
        seen.add(h)
        ext = ext or ".png"
        if not ext.startswith("."):
            ext = "." + ext
        counter += 1
        fname = f"{counter:03d}{ext}"
        (out_dir / fname).write_bytes(blob)
        return f"{BASE_URL}{MEDIA_URL}lesson_images/{IMG_FOLDER}/{fname}"

    for el in doc.element.body.iter():
        r_id = None
        if el.tag == A:
            r_id = el.get(R_EMBED)
        elif el.tag.endswith("}imagedata"):
            r_id = el.get(R_ID)
        if r_id and r_id in doc.part.related_parts:
            part_obj = doc.part.related_parts[r_id]
            url = save_blob(part_obj.blob, part_obj.partname.ext)
            if url:
                urls.append(url)
    return urls


img_dir = MEDIA_ROOT / "lesson_images" / IMG_FOLDER
if img_dir.exists():
    for f in img_dir.iterdir():
        if f.is_file():
            f.unlink()
img_dir.mkdir(parents=True, exist_ok=True)

img_urls = extract_images(DOCX_PATH, img_dir)
print(f"🖼  Extracted {len(img_urls)} unique images from 17.docx")


def img(i):
    return img_urls[i - 1] if len(img_urls) >= i else ""


def T(title, body):
    return {"step_type": "text", "title": title, "body": body, "media_url": ""}


def I(title, n, body=""):
    return {"step_type": "image", "title": title, "body": body, "media_url": img(n)}


# ── 4. MicroSteps (all of 17.docx) ──────────────────────────────────────────
STEPS = [
    T("اهداف آموزشی، فهرست عناوین و تعریف تریاژ", """فصل هفدهم – کمک‌های اولیه
آشنایی با تریاژ

اهداف آموزشی:
تعریف تریاژ، هدف از انجام تریاژ، اصول تریاژ پیش‌بیمارستانی، ارزیابی اولیه مصدوم، انواع تریاژ و اجرای تریاژ در صحنه حادثه.

تعریف و هدف:
تریاژ از واژه فرانسوی Trier به معنای دسته‌بندی گرفته شده است و به معنای اولویت‌بندی بیماران و مصدومین بر اساس سرعت نیاز به رسیدگی است. هدف اصلی: «بهترین کار برای بیشترین افراد در کمترین زمان» (To do the best for the most with the least)."""),
    I("نمودار تصویری تریاژ", 1),

    T("اصول تریاژ پیش‌بیمارستانی و سه اصل کلیدی", """• ارائه بهترین خدمات به بیشترین مصدومین در سریع‌ترین زمان ممکن
• اجرا توسط فرد باتجربه از کارکنان بهداشتی-درمانی، به‌صورت سریع، پویا و ایمن
• تخصیص دقیق برچسب/روبان یا چسب رنگی تریاژ (قرمز، زرد، سبز، آبی، سیاه) به محض ورود به محل حادثه
• کاربرد در حوادثی که تعداد مصدومین بیش از توان نیروهای امدادی است.

سه اصل مهم تریاژ:
۱. سرعت (Speed)  ۲. دقت (Accuracy)  ۳. سازماندهی (Organization)."""),

    T("دسته‌بندی و کدهای رنگی تریاژ", """۱. گروه فوری (قرمز): ضایعات مخاطره‌آمیز؛ بدون درمان سریع در کمتر از ۱ تا ۲ ساعت جان خود را از دست می‌دهند یا دچار آسیب شدید می‌شوند (مثلاً خونریزی خارجی شدید قابل کنترل، مشکلات تنفسی قابل اصلاح).
۲. گروه تأخیری (زرد): جراحات شدید نیازمند مداخله، ولی بدون درمان نیز بیش از ۱ ساعت دوام می‌آورند (مثلاً شکستگی ساده استخوان‌های بزرگ، پارگی متوسط بدون خونریزی).
۳. گروه سرپایی (سبز): ضایعات خفیف بدون خطر جانی یا عارضه دائمی؛ قادر به رساندن خود به مرکز درمانی (آسیب خفیف بافت نرم، شکستگی کوچک/بسته، سوختگی خفیف غیرمجرای هوایی، اختلالات عصبی یا روانی).
۴. گروه انتظار (آبی): در صورت نبود امکانات ظرف ۱ ساعت می‌میرند و پیش‌بینی می‌شود حتی با رسیدن به بیمارستان اقدامات مؤثر نباشد (آسیب شدید نخاعی، سوختگی بیش از ۴۰٪، شوک خونریزی شدید، ایست قلبی غیرتروماتیک).
۵. متوفیان (سیاه): افراد فوت‌شده؛ انتقال از صحنه و آخرین اولویت کاری."""),

    T("اجرای تریاژ در صحنه حادثه و تصاویر مستند", """• خروج قطار از ریل و آتش‌سوزی: امدادگران آموزش‌دیده، دهیار/شورا و بهورزان در حال کمک‌رسانی به مصدومین متعدد.
• نصب روبان زرد (گروه تأخیری) روی دست مصدوم و ثبت اطلاعات.
• سقوط هواپیما: اولویت‌بندی، دسته‌بندی و قرار دادن افقی مصدومین.
• تصادف: شرح‌حال‌گیری، تریاژ، دسته‌بندی فوقانی/تحتانی و استفاده از کلار گردن در آسیب نخاعی."""),
    I("صحنه خروج قطار از ریل و آتش‌سوزی", 2),
    I("نصب روبان زرد تریاژ روی دست مصدوم", 3),
    I("اولویت‌بندی مصدومین در صحنه سقوط هواپیما", 4),
    I("تریاژ و استفاده از کلار گردن در صحنه تصادف", 5),
]

for idx_step, s in enumerate(STEPS, start=1):
    MicroStep.objects.create(
        lesson=lesson,
        index=idx_step,
        step_type=s["step_type"],
        content={"title": s.get("title", ""), "body": s.get("body", "")},
        media_url=s.get("media_url", ""),
    )


# ── 5. Context-scaled Quiz (not a fixed 10) ────────────────────────────────
def recommended_quiz_count(steps, min_q=5, max_q=15):
    text_steps = [s for s in steps if s.get("step_type") == "text"]
    total_chars = sum(len(s.get("body", "")) for s in text_steps)
    return max(min_q, min(max_q, max(math.ceil(len(text_steps) * 1.25), math.ceil(total_chars / 650))))


QUIZ = [
    {"index": 1, "text": "واژه «تریاژ» از چه ریشه‌ای گرفته شده و هدف اصلی آن طبق متن چیست؟",
     "options": [
         (f"{QID}_q1_a", "فرانسوی (Trier) به معنای دسته‌بندی؛ هدف: بهترین کار برای بیشترین افراد در کمترین زمان", True),
         (f"{QID}_q1_b", "لاتین به معنای بیهوشی؛ هدف: درمان کامل یک مصدوم پیش از بقیه", False),
         (f"{QID}_q1_c", "یونانی به معنای پانسمان؛ هدف: انتقال فوری متوفیان", False),
         (f"{QID}_q1_d", "عربی به معنای ثبت آمار؛ هدف: تأخیر در ارزیابی اولیه", False)]},

    {"index": 2, "text": "سه اصل مهم تریاژ که در متن ذکر شده‌اند کدام‌اند؟",
     "options": [
         (f"{QID}_q2_a", "سرعت (Speed)، دقت (Accuracy) و سازماندهی (Organization)", True),
         (f"{QID}_q2_b", "آهستگی، تخمین و انزوا", False),
         (f"{QID}_q2_c", "تجهیزات گران‌قیمت، بستری طولانی و جراحی", False),
         (f"{QID}_q2_d", "حذف برچسب، عدم ثبت و انتقال تصادفی", False)]},

    {"index": 3, "text": "کدام گروه رنگی شامل مصدومان اورژانسی است که بدون اقدام سریع در کمتر از ۱ تا ۲ ساعت جان خود را از دست می‌دهند؟",
     "options": [
         (f"{QID}_q3_a", "گروه فوری (قرمز)", True),
         (f"{QID}_q3_b", "گروه سرپایی (سبز)", False),
         (f"{QID}_q3_c", "متوفیان (سیاه)", False),
         (f"{QID}_q3_d", "گروه تأخیری (زرد)", False)]},

    {"index": 4, "text": "تفاوت «گروه تأخیری (زرد)» و «گروه سرپایی (سبز)» در چیست؟",
     "options": [
         (f"{QID}_q4_a", "زرد جراحات شدید نیازمند مداخله دارد (بیش از ۱ ساعت دوام می‌آورد)؛ سبز ضایعات خفیف دارد و فرد می‌تواند خود را به مرکز برساند", True),
         (f"{QID}_q4_b", "سبز سوختگی بیش از ۴۰٪ دارد و زرد افراد فوت‌شده است", False),
         (f"{QID}_q4_c", "زرد نیاز به هیچ مداخله‌ای ندارد و سبز در اولویت قرمز است", False),
         (f"{QID}_q4_d", "هیچ تفاوتی میان رنگ زرد و سبز وجود ندارد", False)]},

    {"index": 5, "text": "کدام مورد در متن جزو نمونه‌های «گروه انتظار (آبی)» ذکر شده است؟",
     "options": [
         (f"{QID}_q5_a", "صدمات شدید نخاعی، سوختگی بیش از ۴۰٪، شوک خونریزی شدید و ایست قلبی غیرتروماتیک", True),
         (f"{QID}_q5_b", "خراش سطحی بدون خونریزی", False),
         (f"{QID}_q5_c", "دررفتگی خفیف کتف بدون خطر تنفسی", False),
         (f"{QID}_q5_d", "پارگی متوسط بدون خونریزی", False)]},

    {"index": 6, "text": "در تریاژ صحنه حادثه، جایگاه «متوفیان (سیاه)» چیست؟",
     "options": [
         (f"{QID}_q6_a", "دور کردن از صحنه و قرار گرفتن در آخرین اولویت کاری", True),
         (f"{QID}_q6_b", "اولویت اول احیا پیش از گروه قرمز", False),
         (f"{QID}_q6_c", "دریافت روبان زرد و اعزام فوری", False),
         (f"{QID}_q6_d", "ثبت در گروه سرپایی (سبز)", False)]},
]

target_q = recommended_quiz_count(STEPS)
print(f"📝 Recommended quiz count for 17.docx: {target_q} | Authored questions: {len(QUIZ)}")

for q in QUIZ:
    qq = QuizQuestion.objects.create(
        lesson=lesson,
        index=q["index"],
        text=q["text"],
        points=1,
    )
    for oid, ot, ic in q["options"]:
        QuizOption.objects.update_or_create(
            id=oid,
            defaults={"quiz_question": qq, "text": ot, "is_correct": ic},
        )

# ── 6. Update cached counts ─────────────────────────────────────────────────
lesson.micro_step_count = len(STEPS)
lesson.estimated_minutes = 45
lesson.save()

part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson {LESSON_NUMBER} saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")
print(f"   Images extracted: {len(img_urls)}")
print(f"   Locked: {lesson.is_locked}")
