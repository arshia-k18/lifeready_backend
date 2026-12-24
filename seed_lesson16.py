

"""
seed_lesson16.py
Run directly: python seed_lesson16.py

Complete seed for Lesson 16:
فصل شانزدهم - کمک‌های اولیه
آشنایی با مسائل حقوقی و اخلاقی در مواجهه با مصدومین — data/16.docx
Covers the whole of 16.docx with deduplicated image extraction (safe when 0 images)
and a context-scaled quiz.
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
DOCX_PATH = Path(settings.BASE_DIR) / "data" / "16.docx"

LESSON_NUMBER = 16         # change if this lesson sits at another position
IMG_FOLDER = "lesson16"
QID = "l16"                # prefix for quiz option ids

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
        "title": "آشنایی با مسائل حقوقی و اخلاقی در مواجهه با مصدومین",
        "title_en": "Legal and Ethical Issues in First Aid and Casualty Care",
        "estimated_minutes": 45,
        "is_locked": True,  # unlocks after the previous lesson quiz
    },
)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()
QuizOption.objects.filter(id__startswith=f"{QID}_").delete()


# ── 3. Extract unique images from data/16.docx ──────────────────────────────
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
print(f"🖼  Extracted {len(img_urls)} unique images from 16.docx")


def img(i):
    return img_urls[i - 1] if len(img_urls) >= i else ""


def T(title, body):
    return {"step_type": "text", "title": title, "body": body, "media_url": ""}


def I(title, n, body=""):
    url = img(n)
    return {"step_type": "image", "title": title, "body": body, "media_url": url}


# ── 4. MicroSteps (all of 16.docx) ──────────────────────────────────────────
STEPS = [
    T("اهداف آموزشی، فهرست مطالب و علم اخلاق", """فصل شانزدهم – کمک‌های اولیه
آشنایی با مسائل حقوقی و اخلاقی در مواجهه با مصدومین

اهداف آموزشی و فهرست مطالب:
تعریف اخلاق، اخلاق پزشکی و اخلاق حرفه‌ای، اهمیت و مبانی آن، خصوصیات افراد در حرف پزشکی، کد اخلاقی، مسئولیت‌های اخلاقی، محدوده عمل و وظایف قانونی، قوانین جاری و آیین‌نامه، مفهوم حقوقی مسئولیت، حقوق بیماران و منشور حقوق بیمار.

علم اخلاق:
موضوع کمک‌های اولیه حیات بیماران و نجات جان انسان‌هاست؛ بنابراین وجود اصول و قوانین اخلاقی و حقوقی هم از بیماران در برابر آسیب‌های احتمالی محافظت می‌کند و هم امدادگران را در پناه قانون قرار می‌دهد."""),

    T("اخلاق پزشکی، اخلاق حرفه‌ای، اهمیت و مبانی آن", """• اخلاق پزشکی: شاخه‌ای از علم اخلاق و پزشکی در طبابت روزمره و تحقیقات پزشکی.
• اخلاق حرفه‌ای: تعهد اخلاقی و وجدان کاری نسبت به کار، وظیفه و مسئولیت.
• اهمیت در علوم پزشکی: رضایت بیشتر بیماران، جلب همکاری بهتر و ایجاد رابطه پایدار.
• مبانی اخلاق حرفه‌ای:
  ۱. عدم ضرر به بیماران (جلوگیری از آسیب و ضرر)
  ۲. منفعت بیماران
  ۳. احترام به حق انتخاب بیمار (خودمختاری در انتخاب درمان و پزشک)
  ۴. عدالت اجتماعی (رفتار عادلانه با همه بیماران)."""),

    T("شرح وظایف و مسئولیت‌ها در برابر مصدومین", """شرح وظایف:
تریاژ، معاینه و ارزیابی، کمک در کنترل حادثه و ایجاد محیط مناسب، کنترل علائم حیاتی (فشار خون، نبض، تنفس)، انجام کمک‌های اولیه، پانسمان و بانداژ زخم‌ها، آتل‌بندی، احیای قلبی (حفظ بیمار در وضعیت یافته‌شده در صورت لزوم) و رعایت موازین آموزش‌دیده.

شرح مسئولیت‌ها:
• رعایت سرّ حرفه‌ای و اخلاق پزشکی (عدم افشای اسرار و تشخیص بیمار)
• ایجاد اطمینان خاطر نسبی در بیمار
• حسن خلق، همکاری و احترام به بیمار و خانواده
• همکاری با سازمان‌های مرتبط (آتش‌نشانی، نیروی انتظامی و...)."""),

    T("قوانین جاری کشور و مجازات خودداری از کمک", """مراجع قانونی: قانون تشکیل وزارت بهداشت و آموزش پزشکی و قانون تشکیل سازمان نظام پزشکی (تایید نظام پزشکی و تصویب وزیر بهداشت).

قوانین و مواد ذکرشده:
• قانون مجازات خودداری از کمک به مصدومین و رفع مخاطرات جانی (مصوب ۱۳۵۴/۳/۵): امتناع از کمک یا اطلاع‌رسانی در صورت نبود خطر برای خود، حبس جنحه‌ای تا ۱ سال یا جزای نقدی تا ۵۰ هزار ریال؛ برای صاحبان حرفه مرتبط: حبس جنحه‌ای ۳ ماه تا ۲ سال یا جزای نقدی ۱۰ تا ۱۰۰ هزار ریال (ارقام مربوط به سال ۵۴)؛ و برای مکلفان قانونی/وظیفه‌ای: حبس جنحه‌ای ۶ ماه تا ۳ سال.
• آیین‌نامه انتظامی رسیدگی به تخلفات صنفی و حرفه‌ای (مصوب ۳۰ تیر ۱۳۷۸ هیئت وزیران).
• ماده ۱۰۶ قانون تعزیرات و ماده ۳۶۸ مجازات اسلامی."""),

    T("آیین‌نامه اجرایی فوریت‌های پزشکی (مصوب ۱۳۶۴/۱۰/۱۵)", """• ماده ۱ (تعریف فوریت‌های پزشکی): اعمالی که در صورت عدم اقدام عاجل باعث خطر جانی، نقص عضو یا عارضه صعب‌العلاج و جبران‌ناپذیر می‌شوند.
• ماده ۲ (موارد فوریت‌های پزشکی / اورژانس): مسمومیت‌ها، سوختگی‌ها، زایمان، حوادث و سوانح وسایط نقلیه، سکته مغزی و قلبی، خونریزی و شوک، اغما، اختلالات تنفسی شدید و خفگی‌ها، تشنجات، بیماری‌های عفونی خطرناک (مانند مننژیت)، بیماری‌های نوزادان نیازمند تعویض خون و سایر موارد."""),

    T("منشور حقوق بیمار و پرسش‌های نظری و عملی", """موارد منشور حقوق بیمار:
• درمان و مراقبت مطلوب با احترام کامل بدون توجه به عوامل نژادی، فرهنگی و مذهبی
• شناسایی محل بستری، پزشک، پرستار و گروه معالج
• اطلاع از مراحل تشخیص، درمان و سیر بیماری
• کسب اطلاعات ضروری درباره عوارض یا روش‌های جایگزین قبل از درمان
• خاتمه درمان با تمایل شخصی و رضایت‌نامه (به شرط عدم تهدید سلامت جامعه)
• حفظ حریم شخصی و محرمانگی پرونده پزشکی، معاینات و مشاوره‌ها
• رازداری اعضای تیم معالج
• دسترسی به گروه معالج در بستری، انتقال و پس از ترخیص
• اطلاع از فعالیت‌های آموزشی/پژوهشی با رضایت شخصی
• اطلاع از مهارت گروه معالج، تعرفه‌ها و پوشش بیمه پیش از اعزام.

پرسش‌های نظری و عملی:
تعریف اخلاق، اخلاق پزشکی و اخلاق حرفه‌ای، ۵ ویژگی افراد در حرف پزشکی، کد اخلاقی، مسئولیت‌های اخلاقی، محدوده عمل، وظایف و مسئولیت‌ها، قوانین و آیین‌نامه، مفهوم حقوقی مسئولیت، حقوق بیماران و منشور حقوق بیمار."""),
]

# Append any embedded images if 16.docx contains any in the future
for idx_img, _ in enumerate(img_urls, start=1):
    STEPS.append(I(f"تصویر پیوست فصل شانزدهم ({idx_img})", idx_img))

STEPS = [s for s in STEPS if not (s["step_type"] == "image" and not s["media_url"])]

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
    return max(min_q, min(max_q, max(math.ceil(len(text_steps) * 1.1), math.ceil(total_chars / 650))))


QUIZ = [
    {"index": 1, "text": "کدام گزینه از مبانی اخلاق حرفه‌ای در علوم پزشکی طبق متن است؟",
     "options": [
         (f"{QID}_q1_a", "عدم ضرر به بیماران، منفعت بیماران، احترام به حق انتخاب و عدالت اجتماعی", True),
         (f"{QID}_q1_b", "اولویت دادن به سود مالی بر ایمنی بیمار", False),
         (f"{QID}_q1_c", "انتشار پرونده بالینی در شبکه‌های عمومی", False),
         (f"{QID}_q1_d", "حذف رضایت آگاهانه در همه شرایط", False)]},

    {"index": 2, "text": "در شرح مسئولیت‌ها در برابر مصدومین، «رعایت سرّ حرفه‌ای» به چه معناست؟",
     "options": [
         (f"{QID}_q2_a", "حفظ اسرار بیمار و خودداری از فاش کردن مشکلات و تشخیص او به دیگران", True),
         (f"{QID}_q2_b", "عدم همکاری با آتش‌نشانی و نیروی انتظامی", False),
         (f"{QID}_q2_c", "عدم ارائه هرگونه توضیح به خانواده بیمار", False),
         (f"{QID}_q2_d", "ثبت نکردن علائم حیاتی", False)]},

    {"index": 3, "text": "محدوده مجازات حبس جنحه‌ای در قانون مجازات خودداری از کمک برای افرادی که بر حسب وظیفه یا قانون مکلف به کمک‌اند چیست؟",
     "options": [
         (f"{QID}_q3_a", "از شش ماه تا سه سال", True),
         (f"{QID}_q3_b", "فقط یک روز تا یک هفته", False),
         (f"{QID}_q3_c", "بدون مجازات قانونی", False),
         (f"{QID}_q3_d", "فقط جریمه نقدی ۵۰ ریال", False)]},

    {"index": 4, "text": "طبق ماده ۱ آیین‌نامه اجرایی قانون مجازات خودداری از کمک (مصوب ۱۳۶۴/۱۰/۱۵)، فوریت‌های پزشکی کدام‌اند؟",
     "options": [
         (f"{QID}_q4_a", "اعمالی که در صورت عدم اقدام عاجل باعث خطر جانی، نقص عضو یا عارضه جبران‌ناپذیر می‌شوند", True),
         (f"{QID}_q4_b", "تنها مراجعات غیرفوری سرپایی برای تمدید نسخه", False),
         (f"{QID}_q4_c", "مواردی که نیازی به ارجاع درمانی ندارند", False),
         (f"{QID}_q4_d", "صرفاً معاینات دوره‌ای سالانه", False)]},

    {"index": 5, "text": "در منشور حقوق بیمار، خاتمه درمان با تمایل شخصی و رضایت‌نامه منوط به چیست؟",
     "options": [
         (f"{QID}_q5_a", "عدم تهدید سلامتی سایر افراد جامعه", True),
         (f"{QID}_q5_b", "پرداخت نکردن تعرفه و بیمه", False),
         (f"{QID}_q5_c", "عدم اطلاع از عوارض احتمالی", False),
         (f"{QID}_q5_d", "خروج بدون ثبت در پرونده", False)]},

    {"index": 6, "text": "پیش از اعزام بیمار به مرکز درمانی مقصد، منشور حقوق بیمار چه حقی را برای او قائل است؟",
     "options": [
         (f"{QID}_q6_a", "اطلاع از مهارت گروه معالج، میزان تعرفه‌ها و پوشش بیمه‌های خدمات", True),
         (f"{QID}_q6_b", "محرومیت از شناسایی پزشک و پرستار", False),
         (f"{QID}_q6_c", "شرکت اجباری در پژوهش بدون رضایت", False),
         (f"{QID}_q6_d", "دسترسی آزاد عموم به پرونده پزشکی", False)]},
]

target_q = recommended_quiz_count(STEPS)
print(f"📝 Recommended quiz count for 16.docx: {target_q} | Authored questions: {len(QUIZ)}")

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
