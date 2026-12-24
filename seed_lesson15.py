"""
seed_lesson15.py
Run directly: python seed_lesson15.py

Complete seed for Lesson 15:
فصل پانزدهم - کمک‌های اولیه
آشنایی با نحوه انتقال مصدومین به مراکز درمانی پس از انجام خدمات اولیه پزشکی — data/15.docx
Covers the whole of 15.docx including all 5 unique images (image1..image4, image7)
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
DOCX_PATH = Path(settings.BASE_DIR) / "data" / "15.docx"

LESSON_NUMBER = 15         # change if this lesson sits at another position
IMG_FOLDER = "lesson15"
QID = "l15"                # prefix for quiz option ids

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
        "title": "آشنایی با نحوه انتقال مصدومین به مراکز درمانی پس از انجام خدمات اولیه پزشکی",
        "title_en": "Patient Transport, Extrication, Log-Roll and Stretcher Handling",
        "estimated_minutes": 50,
        "is_locked": True,  # unlocks after the previous lesson quiz
    },
)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()
QuizOption.objects.filter(id__startswith=f"{QID}_").delete()


# ── 3. Extract unique images from data/15.docx ──────────────────────────────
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
print(f"🖼  Extracted {len(img_urls)} unique images from 15.docx")


def img(i):
    return img_urls[i - 1] if len(img_urls) >= i else ""


def T(title, body):
    return {"step_type": "text", "title": title, "body": body, "media_url": ""}


def I(title, n, body=""):
    return {"step_type": "image", "title": title, "body": body, "media_url": img(n)}


# ── 4. MicroSteps (all of 15.docx, including all 5 unique images) ──────────
STEPS = [
    T("اهداف آموزشی، فهرست مطالب، مقدمه و اصول انتقال مصدوم", """فصل پانزدهم – کمک‌های اولیه
آشنایی با نحوه انتقال مصدومین به مراکز درمانی پس از انجام خدمات اولیه پزشکی

اهداف آموزشی و فهرست مطالب:
مقدمه، اهمیت و انواع روش‌های انتقال، روش‌ها و نکات حمل، انتقال به برانکارد، حمل برانکارد (کلی، پله، سطح شیب‌دار) و جلوگیری از آسیب به امدادگر.

مقدمه و اهمیت انتقال:
انتقال صحیح لازمه رسیدگی کامل، نیاز به درمان ویژه و عامل مهمی در تعیین مرگ یا زندگی مجدد است؛ فرصت تصمیم‌گیری و اهمیت زمان (در عرض چند ثانیه) حیاتی است. جابجایی نادرست می‌تواند به آسیب ستون فقرات، قطع نخاع، ناتوانی مادام‌العمر یا مرگ منجر شود.

اصول انتقال:
• انتقال به روش مناسب با حفظ راحتی و ایمنی مصدوم و پرهیز از بی‌دقتی
• عدم انتقال مصدوم بدون ارزیابی ABC
• اجتناب از انتقال غیرضروری و انجام انتقال نهایی توسط تیم ماهر اورژانس با تجهیزات مناسب."""),

    T("انواع انتقال: اورژانسی، فوری و غیرفوری", """اساس تقسیم‌بندی: وضعیت مصدوم (وضعیت عمومی، بدحالی، نیازها، تهدید حیات)، تعدد مصدومین و شرایط محیطی (عوامل خطر، آب‌وهوا، مسیر).

۱. انتقال اورژانسی (خطر فوری در صحنه یا تهدید حیات):
عوامل محیطی ناامن (آتش‌سوزی، انفجار، مواد محترقه، زلزله، سیل، تشعشع اتمی، گازهای سمی، برق، ترافیک کنترل‌نشده، آوار، حمله)، نیاز به مراقبت پیشرفته/CPR طولانی یا تهویه تنفسی، یا تعدد مصدومین. روش‌ها: کشیدن زیر بغل-ساعد، کشیدن پیراهن، کشیدن با پتو.

۲. انتقال فوری:
عدم تهدید مستقیم جان امدادگر ولی وخامت/تهدید حیات مصدوم (تنفس غیرموثر، شوک، اختلال هوشیاری، تصادفات موتوری با احتمال شکستگی/خونریزی) یا عوامل تشدیدکننده (گرما/سرما).

۳. انتقال غیرفوری (امن‌ترین روش):
عدم تهدید حیات، فرصت کافی برای برنامه‌ریزی و استفاده از بهترین تجهیزات."""),
    I("انتقال اورژانسی با پتو", 1),

    T("نکات ایمنی و ارگونومی در حمل مصدوم", """• توجه به توانایی فیزیکی و پرهیز از جابجایی سخت و سنگین
• استفاده از قوی‌ترین عضلات بدن مانند ران و شانه (و بازو/شانه هنگام کشیدن)
• پرهیز از چرخش تند و ناگهانی، کشیدگی اندام و فشار به ستون فقرات
• نزدیک نگه داشتن مصدوم به بدن و حفظ شانه، لگن و پاها در یک امتداد
• صاف و مستقیم نگه داشتن ستون فقرات امدادگر، خم کردن زانو به جای کمر، فاصله مناسب پاها
• استفاده از برانکارد، تخته صاف، صندلی مخصوص پله‌ها، برانکارد چرخ‌دار برای مسافت‌های طولانی، نفرات بیشتر و انتقال آرام، ملایم و هماهنگ."""),

    T("قرار دادن مصدوم روی برانکارد و احتیاطات ستون فقرات", """قرار دادن روی برانکارد:
معمولاً ۵ نفر (۴ نفر برای بلند کردن و ۱ نفر برای آوردن برانکارد)؛ در شرایط خاص (نفرات کم یا فضای تنگ) ۲ یا ۳ نفر؛ تعیین یک نفر به عنوان مسئول و رهبر.

احتیاطات ستون فقرات:
نگه داشتن مصدوم در همان وضعیت، حفظ سر، گردن و قفسه سینه در یک راستا، پرهیز از حرکات غیرضروری سر و گردن، تماس با ۱۱۵ و درخواست آمبولانس، حفظ راه هوایی و تنفس، بستن گردن‌بند طبی (ثابت نگه داشتن سر با دست امدادگر) و استفاده از تکنیک کنده درختی."""),
    I("جابجایی مصدوم به برانکارد (تصویر ۱)", 2),
    I("جابجایی مصدوم به برانکارد (تصویر ۲)", 3),

    T("تکنیک کنده درختی (Log-Roll)", """آماده‌سازی:
بستن گردن‌بند طبی، بی‌حرکت کردن سر (یک نفر بالای سر با دو دست در همان حالت)، صاف کردن بازوها روی تنه و پاها در امتداد ستون فقرات (در صورت عدم شکستگی یا محدودیت)، راستا نگه داشتن سر، تنه و پا (وضعیت طبیعی/خنثی).

غلتاندن (توسط ۴ نفر با شمارش فرمانده):
• نفر اول: بالای سر، حمایت از سر و گردن
• نفر دوم: نشسته سمت راست، حمایت از تنه و لگن
• نفر سوم: نشسته سمت راست، حمایت از لگن و پاها
• نفر چهارم: نشسته سمت چپ، هدایت تکنیک، قرار دادن برانکارد موازی پشت مصدوم و برگرداندن هماهنگ به پشت روی برانکارد."""),
    I("مراحل تکنیک کنده درختی", 4),

    T("اصول حمل برانکارد، نتیجه‌گیری و پرسش‌ها", """اصول حمل برانکارد:
بی‌حرکت کردن مصدوم روی تخته یا برانکارد، پر کردن فضاهای خالی بین بیمار و تخته با بالشتک (حوله، ملحفه یا جسم نرم)، محافظت از سر با وسایل ثابت‌کننده یا پتوی لوله‌شده (یا حفظ با دست تا رسیدن به محل)، استفاده از کمربندهای شانه/تثبیت (یا باند معمولی در برانکارد ابتکاری/اولیه).

نتیجه‌گیری:
انتقال یک‌نفره، دونفره و سه‌نفره مقدور است؛ حمل برانکارد با روش لوزی و یک‌دستی انجام می‌شود؛ در بالا و پایین رفتن از پله‌ها همیشه سر باید در ارتفاع بالاتر باشد؛ و برای کاهش آسیب به امدادگر، بلند کردن با نیرو، گرفتن محکم و آمادگی جسمانی توصیه می‌شود.

پرسش نظری و عملی:
اهمیت انتقال، انواع روش‌ها، روش‌ها و نکات حمل، انتقال به برانکارد (روی مانکن)، حمل برانکارد (کلی، پله، سطح شیب‌دار روی مانکن) و پیشگیری از آسیب به امدادگر."""),
    I("تثبیت و حمل مصدوم روی برانکارد", 5),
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
def recommended_quiz_count(steps, min_q=5, max_q=16):
    text_steps = [s for s in steps if s.get("step_type") == "text"]
    total_chars = sum(len(s.get("body", "")) for s in text_steps)
    return max(min_q, min(max_q, max(math.ceil(len(text_steps) * 1.15), math.ceil(total_chars / 650))))


QUIZ = [
    {"index": 1, "text": "پیامد احتمالی جابجایی یا انتقال نادرست مصدوم با آسیب ستون فقرات طبق متن چیست؟",
     "options": [
         (f"{QID}_q1_a", "قطع نخاع، ناتوانی مادام‌العمر یا مرگ", True),
         (f"{QID}_q1_b", "کاهش دائمی نیاز به ارزیابی ABC", False),
         (f"{QID}_q1_c", "افزایش خودبه‌خودی پایداری مهره‌ها", False),
         (f"{QID}_q1_d", "حذف نیاز به تیم اورژانس", False)]},

    {"index": 2, "text": "تقسیم‌بندی انواع انتقال مصدوم بر چه اساسی انجام می‌شود؟",
     "options": [
         (f"{QID}_q2_a", "وضعیت مصدوم، تعدد مصدومین و شرایط محیطی", True),
         (f"{QID}_q2_b", "فقط رنگ برانکارد و طول مسیر", False),
         (f"{QID}_q2_c", "تعداد پله‌های ساختمان به‌تنهایی", False),
         (f"{QID}_q2_d", "سن امدادگر بدون توجه به صحنه", False)]},

    {"index": 3, "text": "کدام روش جزو نمونه‌های «انتقال اورژانسی» در متن ذکر شده است؟",
     "options": [
         (f"{QID}_q3_a", "کشیدن زیر بغل-ساعد، کشیدن پیراهن و کشیدن با کمک پتو", True),
         (f"{QID}_q3_b", "انتقال با آمبولانس مجهز پس از برنامه‌ریزی طولانی", False),
         (f"{QID}_q3_c", "حمل با برانکارد چرخ‌دار در مسیر هموار بدون خطر", False),
         (f"{QID}_q3_d", "انتظار برای بهبود کامل در محل ناامن", False)]},

    {"index": 4, "text": "تفاوت اصلی «انتقال فوری» و «انتقال غیرفوری» در چیست؟",
     "options": [
         (f"{QID}_q4_a", "در انتقال فوری جان امدادگر تهدید مستقیم نمی‌شود ولی وخامت/تهدید حیات مصدوم وجود دارد؛ در غیرفوری تهدید حیات نیست و فرصت برنامه‌ریزی هست", True),
         (f"{QID}_q4_b", "انتقال فوری همیشه خطرناک‌ترین و کندترین روش است", False),
         (f"{QID}_q4_c", "انتقال غیرفوری مخصوص صحنه‌های آتش‌سوزی و انفجار است", False),
         (f"{QID}_q4_d", "در انتقال فوری نیازی به توجه به شوک یا تنفس نیست", False)]},

    {"index": 5, "text": "در اصول ارگونومی حمل مصدوم، کدام نکته برای جلوگیری از آسیب به امدادگر صحیح است؟",
     "options": [
         (f"{QID}_q5_a", "خم کردن زانوها به جای کمر، صاف نگه داشتن ستون فقرات و پرهیز از چرخش تند", True),
         (f"{QID}_q5_b", "دور نگه داشتن مصدوم از بدن و چرخش سریع لگن", False),
         (f"{QID}_q5_c", "تکیه بر عضلات کمر به جای ران و شانه", False),
         (f"{QID}_q5_d", "حمل انفرادی مصدوم سنگین بدون هماهنگی", False)]},

    {"index": 6, "text": "در قرار دادن مصدوم روی برانکارد، ترکیب معمول نفرات و نقش مسئول/رهبر چگونه است؟",
     "options": [
         (f"{QID}_q6_a", "معمولاً ۵ نفر (۴ نفر بلندکننده و ۱ نفر آورنده برانکارد) با تعیین یک مسئول؛ در شرایط خاص ۲ یا ۳ نفر", True),
         (f"{QID}_q6_b", "همیشه دقیقاً ۱ نفر بدون هماهنگی", False),
         (f"{QID}_q6_c", "حداقل ۱۰ نفر در همه فضاهای تنگ", False),
         (f"{QID}_q6_d", "بدون نیاز به فرمانده یا شمارش", False)]},

    {"index": 7, "text": "در «تکنیک کنده درختی» با ۴ نفر، نقش نفر اول و نفر چهارم به ترتیب چیست؟",
     "options": [
         (f"{QID}_q7_a", "نفر اول حمایت از سر و گردن؛ نفر چهارم هدایت تکنیک و قرار دادن برانکارد پشت مصدوم", True),
         (f"{QID}_q7_b", "نفر اول حمل پاها؛ نفر چهارم ترک صحنه", False),
         (f"{QID}_q7_c", "نفر اول باز کردن گردن‌بند طبی؛ نفر چهارم خم کردن ستون فقرات", False),
         (f"{QID}_q7_d", "هر دو نفر فقط لگن را می‌چرخانند", False)]},

    {"index": 8, "text": "در جمع‌بندی درس، هنگام بالا و پایین رفتن از پله‌ها با برانکارد و حمل آن چه نکاتی آمده است؟",
     "options": [
         (f"{QID}_q8_a", "سر همیشه در ارتفاع بالاتر باشد و حمل برانکارد با روش لوزی و یک‌دستی انجام شود", True),
         (f"{QID}_q8_b", "پاها همیشه بالاتر از سر باشد و بدون تثبیت حرکت کند", False),
         (f"{QID}_q8_c", "فضاهای خالی بین بیمار و تخته باز بماند", False),
         (f"{QID}_q8_d", "فقط حمل سه‌نفره مجاز است", False)]},
]

target_q = recommended_quiz_count(STEPS)
print(f"📝 Recommended quiz count for 15.docx: {target_q} | Authored questions: {len(QUIZ)}")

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
lesson.estimated_minutes = 50
lesson.save()

part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson {LESSON_NUMBER} saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")
print(f"   Images extracted: {len(img_urls)}")
print(f"   Locked: {lesson.is_locked}")
