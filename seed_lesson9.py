

"""
seed_lesson9.py
Run directly: python seed_lesson9.py

Complete seed for Lesson 9:
فصل نهم - کمک‌های اولیه
آشنایی با کپسول اکسیژن و نحوه کار با آن (Oxygen Cylinder and How to Use It) — data/9.docx
Covers the whole of 9.docx with deduplicated images.
Images are numbered in order of first appearance in the document: img(1) .. img(3).
"""
import os
import hashlib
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
DOCX_PATH = Path(settings.BASE_DIR) / "data" / "9.docx"

LESSON_NUMBER = 9          # change if this lesson sits at another position
IMG_FOLDER = "lesson9"
QID = "l9"                 # prefix for quiz option ids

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
        "title": "آشنایی با کپسول اکسیژن و نحوه کار با آن",
        "title_en": "Oxygen Cylinder and How to Use It",
        "estimated_minutes": 30,
        "is_locked": True,  # unlocks after the previous lesson quiz
    },
)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()
QuizOption.objects.filter(id__startswith=f"{QID}_").delete()


# ── 3. Extract unique images from data/9.docx ───────────────────────────────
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
print(f"🖼  Extracted {len(img_urls)} unique images from 9.docx")


def img(i):
    return img_urls[i - 1] if len(img_urls) >= i else ""


def T(title, body):
    return {"step_type": "text", "title": title, "body": body, "media_url": ""}


def I(title, n, body=""):
    return {"step_type": "image", "title": title, "body": body, "media_url": img(n)}


# ── 4. MicroSteps (all of 9.docx) ───────────────────────────────────────────
STEPS = [
    # ── Objectives & Outline ──
    T("اهداف آموزشی و فهرست عناوین", """فصل نهم – کمک‌های اولیه
آشنایی با کپسول اکسیژن و نحوه کار با آن

اهداف آموزشی:
در پایان جلسه فراگیر بتواند:
۱. هدف از اکسیژن‌درمانی را بیان نماید.
۲. قسمت‌های مختلف دستگاه اکسیژن را توضیح دهد.
۳. انواع روش‌های دادن اکسیژن را توضیح دهد.
۴. نحوه کار با دستگاه اکسیژن را اجرا کند.
۵. احتیاطات در استفاده از اکسیژن را اجرا کند.

فهرست عناوین:
• هدف از اکسیژن‌درمانی
• قسمت‌های مختلف دستگاه اکسیژن
• انواع روش‌های دادن اکسیژن
• نحوه کار با دستگاه اکسیژن
• احتیاطات استاندارد در استفاده از اکسیژن
• اکسیژن"""),

    # ── What is Oxygen ──
    T("اکسیژن چیست؟", """اکسیژن چیست؟
اکسیژن گازی است بی‌رنگ، بی‌بو، بی‌طعم و قابل اشتعال. اکسیژن ۲۰٪ هوای معمول محیط را تشکیل می‌دهد. دیده نمی‌شود اما قابل احساس است؛ مثلاً وقتی در محیطی که اکسیژن کم است قرار می‌گیریم ابتدا دچار استرس می‌شویم و احساس تنگی نفس می‌کنیم.

• آیا گاز دیگری نمی‌تواند نیاز ما را تامین کند؟
• دلیل نیاز به اکسیژن چیست؟
• چه افرادی به اکسیژن نیاز دارند؟"""),

    # ── Need & Goal of Oxygen Therapy ──
    T("دلایل نیاز به اکسیژن و هدف از اکسیژن‌درمانی", """بدن ما به اکسیژن نیاز دارد و سلول‌های بدن خیلی سریع به کمبود اکسیژن واکنش نشان می‌دهند. بعضی اوقات به دلیل یک سری عوامل، نیاز به اکسیژن بیشتر می‌شود. این عوامل شامل عوامل فیزیولوژیک و عوامل تکاملی می‌باشند:

۱. عوامل فیزیولوژیک:
• کاهش ظرفیت اکسیژن: مثل کم‌خونی یا مسمومیت به دنبال استنشاق گاز سمی
• کاهش غلظت اکسیژن: مثل وقتی که راه هوایی دچار انسداد می‌شود، جسم خارجی وارد می‌شود، کسانی که در قله و ارتفاعات زندگی می‌کنند، شوک و کم‌آبی شدید
• افزایش متابولیسم بدن: مثلاً در تب، بارداری و اختلال عملکرد قلب

۲. عوامل تکاملی:
مانند عواملی که سیر تکاملی دارند (مثل کودکان و سالمندان) یا سبک زندگی (ورزش، سیگار کشیدن، استرس شغلی و محیطی که در آن کار می‌کنند).

هدف از رساندن اکسیژن به این افراد:
• کاهش بار تنفسی وارد شده به ریه و قلب
• کم کردن فشار میوکارد و عضله قلب
• جبران کمبود اکسیژن"""),

    # ── Oxygen Device & Components ──
    T("دستگاه اکسیژن و اجزای آن", """دستگاه اکسیژن:
وسیله‌ای است برای رساندن اکسیژن به شخص دچار کمبود اکسیژن.

اجزای دستگاه:
• مخزنی استوانه‌ای شکل و حاوی اکسیژن (کپسول)
• مانومتر شامل:
  - فشارسنج: نشان‌دهنده فشار درون کپسول است.
  - شیر تنظیم‌کننده خودکار: فشار گاز درون کپسول را قبل از رسیدن به مانومتر کاهش می‌دهد.
  - جریان سنج (فلومتر): مقدار اکسیژن مصرف شده را بر حسب لیتر در دقیقه نشان می‌دهد.
  - پیچ کنترل: میزان اکسیژن را با توجه به جریان سنج می‌توان تنظیم کرد (روی چه عددی باشد).
  - شیشه محتوی آب مقطر: برای مرطوب کردن اکسیژن به کار می‌رود.

نکته مهم: اگر اکسیژن خشک استفاده شود، ریه و مجاری هوایی دچار مشکل می‌شوند."""),
    I("اجزای مانومتر و رگلاتور اکسیژن", 1),

    # ── Oxygen Delivery Methods ──
    T("انواع روش‌های دادن اکسیژن", """انواع روش‌های دادن اکسیژن:
• سیستم‌هایی که جریان زیاد را می‌رسانند (مانند ماسک ونچوری): بیشتر در مراکز درمانگاهی و بیمارستان استفاده می‌شوند.
• سیستم‌هایی که جریان کم اکسیژن را می‌رسانند: کاربرد آن‌ها در خانه بهداشت بیشتر است.

سیستم‌های با جریان کم (در حجم جاری طبیعی و الگوی تنفسی منظم):
۱. استفاده از سوند بینی (کانول بینی)
۲. استفاده از ماسک (با یا بدون کیسه ذخیره) — این سیستم‌ها از ۲۰ تا ۸۰ درصد اکسیژن به بیمار می‌رسانند.

• کاربرد کدام بیشتر است؟
• رطوبت کدام بیشتر است؟"""),

    T("سوند بینی (کانول بینی)", """۱. سوند بینی (کانول بینی):
سوند بینی ۲۴ تا ۴۴ درصد اکسیژن به بیمار می‌رساند و جریان اکسیژن را بالاتر از ۶ لیتر نمی‌توان تنظیم کرد. در این روش جریان اکسیژن بر اساس میزان تنفس بیمار و شدت بیماری تا ۶ لیتر متغیر است.

مزایا:
• استفاده از آن راحت است.
• حین فعالیت نیازی به قطع اکسیژن نیست.

معایب:
• موجب تحریک و خشکی مسیر بینی و آزردگی مخاط بینی می‌شود.
• جریان اکسیژن را بالاتر از ۶ لیتر نمی‌توان تنظیم کرد.
• در طولانی‌مدت کاربرد ندارد.
• میزان زیادی اکسیژن در این روش هدر می‌رود."""),
    I("نحوه قرارگیری سوند (کانول) بینی", 2),

    T("ماسک اکسیژن و ماسک ونچوری", """۲. ماسک بینی (ماسک ساده):
۴۰ تا ۶۰ درصد اکسیژن به بیمار می‌رساند و جریان اکسیژن ۶ تا ۱۰ لیتر در دقیقه بر حسب نیاز و شرایط بیماری فرد تنظیم می‌شود.

مزایا:
• برای افرادی که از دهان تنفس می‌کنند مناسب است.
• تجویز اکسیژن با این روش مؤثرتر است.
• برای دادن اکسیژن با غلظت بیشتر، استفاده از ماسک مناسب‌تر است.

معایب:
• عدم تحمل به‌خصوص در افرادی که تنگی نفس خیلی شدید دارند و سوختگی صورت دارند.
• هنگام فعالیت باید ماسک اکسیژن برداشته شود."""),
    I("ماسک ونچوری", 3),

    # ── Precautions ──
    T("احتیاطات در استفاده از کپسول اکسیژن", """احتیاطات در استفاده از کپسول اکسیژن:
• خودداری از روشن کردن شعله در اتاق؛ دور از نور خورشید و حرارت باشد به دلیل میزان اشتعال بالا.
• قرار دادن علامت «خطر احتراق» و «سیگار ممنوع» در اتاق.
• چک کردن وسایل الکتریکی در اتاق.
• اجتناب از پوشیدن لباس‌هایی که الکتریسیته را نگه می‌دارند.
• استفاده از ابزار مناسب جهت کار با کپسول.
• تعبیه مناسب کپسول در اتاق.

جابجایی و محل قرارگیری:
• نحوه جابجایی کپسول با استفاده از چرخ مخصوص انجام می‌شود.
• محل قرار گرفتن کپسول بالای تخت معاینه باشد و دقت شود که همیشه پر باشد."""),

    # ── Conclusion & Exercises ──
    T("نتیجه‌گیری", """نتیجه‌گیری:
در این جلسه با موارد زیر آشنا شدید:
• قسمت‌های مختلف دستگاه اکسیژن
• اهداف اکسیژن‌درمانی
• نحوه کار با دستگاه اکسیژن
• انواع روش‌های دادن اکسیژن
• احتیاطات در استفاده از اکسیژن"""),

    T("تمرین نظری و عملی", """تمرین نظری و عملی:
۱. مزایا و معایب انتقال اکسیژن از طریق ماسک و کانول بینی را بیان نمایید.
۲. نحوه کار با کپسول اکسیژن را نشان دهید."""),
]

for idx_step, s in enumerate(STEPS, start=1):
    MicroStep.objects.create(
        lesson=lesson,
        index=idx_step,
        step_type=s["step_type"],
        content={"title": s.get("title", ""), "body": s.get("body", "")},
        media_url=s.get("media_url", ""),
    )

# ── 5. Quiz (hard, randomized correct answers) ──────────────────────────────
QUIZ = [
    {"index": 1, "text": "کدام‌یک از موارد زیر جزو عوامل «تکاملی» افزایش نیاز بدن به اکسیژن محسوب می‌شود؟",
     "options": [
         ("{QID}_q1_a", "کم‌خونی و مسمومیت با گاز سمی", False),
         ("{QID}_q1_b", "کودکان، سالمندان، سیگار کشیدن و استرس شغلی", True),
         ("{QID}_q1_c", "تب، بارداری و اختلال عملکرد قلب", False),
         ("{QID}_q1_d", "زندگی در ارتفاعات، شوک و کم‌آبی شدید", False)]},

    {"index": 2, "text": "وظیفه «شیر تنظیم‌کننده خودکار» در مانومتر دستگاه اکسیژن چیست؟",
     "options": [
         ("{QID}_q2_a", "نشان دادن مقدار اکسیژن مصرفی بر حسب لیتر در دقیقه", False),
         ("{QID}_q2_b", "مرطوب کردن گاز اکسیژن قبل از رسیدن به بیمار", False),
         ("{QID}_q2_c", "کاهش فشار گاز درون کپسول قبل از رسیدن به مانومتر", True),
         ("{QID}_q2_d", "تنظیم درصد خلوص اکسیژن بین ۲۴ تا ۴۴ درصد", False)]},

    {"index": 3, "text": "کدام گزینه درباره مقایسه «سوند بینی» و «ماسک ساده» صحیح است؟",
     "options": [
         ("{QID}_q3_a", "سوند بینی حداکثر ۶ لیتر در دقیقه تنظیم می‌شود و برای افرادی که از دهان تنفس می‌کنند مناسب‌تر است", False),
         ("{QID}_q3_b", "ماسک ساده ۴۰ تا ۶۰ درصد اکسیژن با جریان ۶ تا ۱۰ لیتر می‌رساند، اما در سوختگی صورت ممکن است تحمل نشود", True),
         ("{QID}_q3_c", "سوند بینی برای استفاده طولانی‌مدت بدون هدررفت اکسیژن بهترین گزینه است", False),
         ("{QID}_q3_d", "ماسک ساده هنگام فعالیت نیازی به برداشتن ندارد، ولی سوند بینی باید برداشته شود", False)]},

    {"index": 4, "text": "در صورت استفاده از اکسیژن خشک (بدون شیشه آب مقطر) چه عارضه‌ای رخ می‌دهد؟",
     "options": [
         ("{QID}_q4_a", "کاهش فشار درون کپسول به صورت ناگهانی", False),
         ("{QID}_q4_b", "افزایش اشتعال‌پذیری هوای اتاق", False),
         ("{QID}_q4_c", "ایجاد مشکل در ریه و مجاری هوایی بیمار", True),
         ("{QID}_q4_d", "از کار افتادن جریان سنج (فلومتر)", False)]},

    {"index": 5, "text": "کدام‌یک از گزینه‌های زیر نشان‌دهنده «ماسک ونچوری» است؟",
     "options": [
         ("{QID}_q5_a", "سیستم با جریان کم که کاربرد اصلی آن در خانه بهداشت است", False),
         ("{QID}_q5_b", "سیستم با جریان زیاد که بیشتر در مراکز درمانگاهی و بیمارستان استفاده می‌شود", True),
         ("{QID}_q5_c", "نوعی سوند بینی که جریان آن از ۶ لیتر بیشتر نمی‌شود", False),
         ("{QID}_q5_d", "وسیله‌ای برای اندازه‌گیری فشار درون کپسول اکسیژن", False)]},

    {"index": 6, "text": "کدام یک از موارد زیر از اهداف اصلی اکسیژن‌درمانی به شمار می‌رود؟",
     "options": [
         ("{QID}_q6_a", "افزایش متابولیسم بدن و دمای پوست", False),
         ("{QID}_q6_b", "کاهش فشار خون در افراد دچار شوک کم‌آبی", False),
         ("{QID}_q6_c", "کاهش بار تنفسی ریه و قلب و کم کردن فشار میوکارد", True),
         ("{QID}_q6_d", "جایگزین کردن کامل گازهای دیگر در هوای محیط", False)]},

    {"index": 7, "text": "در کدام حالت زیر ظرفیت اکسیژن خون دچار کاهش (یکی از عوامل فیزیولوژیک نیاز به اکسیژن) می‌شود؟",
     "options": [
         ("{QID}_q7_a", "کم‌خونی یا مسمومیت به دنبال استنشاق گاز سمی", True),
         ("{QID}_q7_b", "انسداد راه هوایی یا ورود جسم خارجی", False),
         ("{QID}_q7_c", "تب و بارداری", False),
         ("{QID}_q7_d", "ورزش و استرس شغلی", False)]},

    {"index": 8, "text": "درباره سوند (کانول) بینی، کدام عبارت نادرست است؟",
     "options": [
         ("{QID}_q8_a", "۲۴ تا ۴۴ درصد اکسیژن به بیمار می‌رساند", False),
         ("{QID}_q8_b", "حین فعالیت نیازی به قطع اکسیژن نیست", False),
         ("{QID}_q8_c", "میزان زیادی اکسیژن در این روش هدر می‌رود", False),
         ("{QID}_q8_d", "جریان اکسیژن در آن معمولاً بین ۶ تا ۱۰ لیتر در دقیقه تنظیم می‌شود", True)]},

    {"index": 9, "text": "کدام‌یک از احتیاطات ایمنی در اتاق دارای کپسول اکسیژن صحیح نیست؟",
     "options": [
         ("{QID}_q9_a", "پوشیدن لباس‌های الیاف مصنوعی که الکتریسیته را نگه می‌دارند مجاز است", True),
         ("{QID}_q9_b", "قرار دادن علامت «خطر احتراق» و «سیگار ممنوع» در اتاق الزامی است", False),
         ("{QID}_q9_c", "کپسول باید با چرخ مخصوص جابجا شود", False),
         ("{QID}_q9_d", "کپسول باید بالای تخت معاینه قرار گیرد و همیشه پر باشد", False)]},

    {"index": 10, "text": "کدام جزء دستگاه اکسیژن، مقدار اکسیژن مصرفی را بر حسب «لیتر در دقیقه» نشان می‌دهد؟",
     "options": [
         ("{QID}_q10_a", "فشارسنج", False),
         ("{QID}_q10_b", "شیر تنظیم‌کننده خودکار", False),
         ("{QID}_q10_c", "شیشه آب مقطر", False),
         ("{QID}_q10_d", "جریان سنج (فلومتر)", True)]},

    {"index": 11, "text": "اکسیژن چند درصد از هوای معمول محیط را تشکیل می‌دهد و دارای چه ویژگی‌هایی است؟",
     "options": [
         ("{QID}_q11_a", "۴۰٪؛ بی‌رنگ، دارای بوی تند و غیرقابل اشتعال", False),
         ("{QID}_q11_b", "۲۰٪؛ بی‌رنگ، بی‌بو، بی‌طعم و قابل اشتعال", True),
         ("{QID}_q11_c", "۲۰٪؛ بی‌رنگ، بی‌بو و غیرقابل اشتعال", False),
         ("{QID}_q11_d", "۶۰٪؛ بی‌طعم، بی‌بو و قابل احساس با چشم", False)]},

    {"index": 12, "text": "زندگی در ارتفاعات و انسداد راه هوایی در کدام زیرگروه از عوامل نیاز به اکسیژن قرار می‌گیرند؟",
     "options": [
         ("{QID}_q12_a", "عوامل تکاملی", False),
         ("{QID}_q12_b", "عوامل فیزیولوژیک – افزایش متابولیسم بدن", False),
         ("{QID}_q12_c", "عوامل فیزیولوژیک – کاهش غلظت اکسیژن", True),
         ("{QID}_q12_d", "عوامل فیزیولوژیک – کاهش ظرفیت اکسیژن", False)]},
]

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
lesson.estimated_minutes = 30
lesson.save()

part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson {LESSON_NUMBER} saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")
print(f"   Images extracted: {len(img_urls)}")
print(f"   Locked: {lesson.is_locked}")
