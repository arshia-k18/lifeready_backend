"""
seed_lesson6.py
Run directly: python seed_lesson6.py

Complete seed for Lesson 6:
آشنایی با شوک و انواع آن (Shock and Its Types)
Covers all 7 pages of data/6.docx with deduplicated images.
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
DOCX_PATH = Path(settings.BASE_DIR) / "data" / "6.docx"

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

# ── 2. Create/update Lesson 6 ───────────────────────────────────────────────
lesson, _ = Lesson.objects.update_or_create(
    part=part,
    number=6,
    defaults={
        "title": "آشنایی با شوک و انواع آن",
        "title_en": "Introduction to Shock and Its Types",
        "estimated_minutes": 15,
        "is_locked": True,  # unlocks after Lesson 5 quiz
    },
)
lesson.micro_steps.all().delete()
lesson.quiz_questions.all().delete()


# ── 3. Extract unique images from data/6.docx ───────────────────────────────
def extract_images(docx_path: Path, out_dir: Path):
    urls = []
    if not docx_path.exists():
        print(f"⚠️  {docx_path} not found — images will be skipped.")
        return urls

    doc = Document(docx_path)
    seen = set()
    counter = 0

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
        return f"{BASE_URL}{MEDIA_URL}lesson_images/lesson6/{fname}"

    for p in doc.paragraphs:
        for run in p.runs:
            for blip in run._element.findall(
                ".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
            ):
                r_id = blip.get(
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
                )
                if r_id and r_id in doc.part.related_parts:
                    part_obj = doc.part.related_parts[r_id]
                    url = save_blob(part_obj.blob, part_obj.partname.ext)
                    if url:
                        urls.append(url)

            for imagedata in run._element.findall(
                ".//{urn:schemas-microsoft-com:vml}imagedata"
            ):
                r_id = imagedata.get(
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
                )
                if r_id and r_id in doc.part.related_parts:
                    part_obj = doc.part.related_parts[r_id]
                    url = save_blob(part_obj.blob, part_obj.partname.ext)
                    if url:
                        urls.append(url)

    return urls


img_dir = MEDIA_ROOT / "lesson_images" / "lesson6"
if img_dir.exists():
    for f in img_dir.iterdir():
        if f.is_file():
            f.unlink()
img_dir.mkdir(parents=True, exist_ok=True)

img_urls = extract_images(DOCX_PATH, img_dir)
print(f"🖼  Extracted {len(img_urls)} unique images from 6.docx")


def img(i):
    return img_urls[i - 1] if len(img_urls) >= i else ""


# ── 4. MicroSteps (all 7 pages of 6.docx) ───────────────────────────────────
STEPS = [
    # Page 1: Objectives
    {"step_type": "text", "title": "اهداف آموزشی",
     "body": """اهداف آموزشی:

پس از پایان جلسه، فراگیر بتواند:
۱. انواع شوک را بر اساس علت به‌وجودآورنده لیست نماید.
۲. اقدامات اولیه‌ای که در برخورد با مصدوم دچار شوک باید انجام گیرد را توضیح دهد.""",
     "media_url": ""},

    # Page 2: Definition of shock + body compensation
    {"step_type": "text", "title": "تعریف شوک و واکنش‌های جبرانی بدن",
     "body": """تعریف شوک:
به اختلال دستگاه گردش خون که با کاهش خون‌رسانی کافی به سلول‌های بدن را شوک گویند. شوک می‌تواند در نتیجه هر گونه آسیب یا بیماری شدید (مثل حمله قلبی یا خونریزی شدید) که جریان خون به بدن را کاهش می‌دهد، ایجاد گردد. همچنین شوک می‌تواند به دنبال از دست رفتن آب بدن در سوختگی، اسهال و استفراغ شدید رخ دهد. اگر شوک سریعاً درمان نشود، اعضای حیاتی مثل مغز و قلب ممکن است دچار نارسایی شوند.

نکته: عدم خون‌رسانی کافی، عامل آغازکننده شوک به حساب می‌آید.

بدن با واکنش‌های زیر شوک را جبران می‌کند:
۱. وقتی حجم خون کافی نباشد، عروق منقبض و تنگ می‌شوند؛ بدین صورت کاهش حجم خون جبران می‌گردد.
۲. برون‌ده قلبی افزایش می‌یابد و تعداد ضربان قلب نیز افزایش پیدا می‌کند.
۳. غدد فوق کلیوی شروع به ترشح آدرنالین می‌کنند و قلب و سیستم گردش خون با شلاق سمپاتیک سریع‌تر به کار می‌پردازد (تند شدن نبض).
۴. بدن شروع به تنفس تندتر می‌کند تا گازهای زائد دفع شوند (تند شدن تعداد تنفس).""",
     "media_url": ""},

    # Page 2: General signs of shock
    {"step_type": "text", "title": "علائم و نشانه‌های عمومی شوک",
     "body": """علائم و نشانه‌های عمومی شوک:
• بی‌قراری و از دست رفتن هوشیاری
• اضطراب
• تهوع و استفراغ
• تشنگی مفرط
• افت فشار خون

علامت دیررس:
• تنفس تند، کم‌عمق و با زحمت
• پوست سرد و مرطوب و رنگ‌پریده
• ضعف عمومی
• نبض تند و ضعیف""",
     "media_url": ""},

    # Page 2 image: Cardiogenic shock diagram
    {"step_type": "image", "title": "دیاگرام شوک کاردیوژنیک (قلبی)",
     "body": "Poor myocardial contractility, high venous pressure, sympathetic overactivity leads to vasoconstriction to maintain BP.",
     "media_url": img(1)},

    # Page 3 image: heart pain / chest pain
    {"step_type": "image", "title": "درد قفسه سینه در شوک قلبی",
     "body": "مناطق درد قفسه سینه و فرد دچار حمله قلبی.",
     "media_url": img(2)},

    # Page 3: Classification + Cardiogenic shock
    {"step_type": "text", "title": "تقسیم‌بندی انواع شوک و شوک قلبی (کاردیوژنیک)",
     "body": """تقسیم‌بندی انواع شوک:
۱. شوک قلبی (کاردیوژنیک)
۲. شوک ناشی از کاهش حجم خون (هیپوولمیک)
۳. شوک توزیعی (وازوژنیک)

شوک قلبی:
به شوک ناشی از اختلال کار قلب (قدرت انقباضی قلب) گویند. به دنبال آسیب عضله قلب، عمل انقباضی قلب با مشکل روبه‌رو شده و برون‌ده قلب کاهش می‌یابد و فشار خون نیز کم می‌شود. یک حالت دیگر که ممکن است روی دهد، عبارت است از بروز یک مانع در مسیر خون مانند تنگی دریچه آئورت.

علل:
۱. کرونری
۲. غیرکرونری

۹۰ درصد بیماران دارای شوک قلبی می‌میرند.

علائم:
• دیس‌ریتمی
• تنگی نفس
• تاکیکاردی
• ادم اندام تحتانی""",
     "media_url": ""},

    # Page 3: Hypovolemic shock
    {"step_type": "text", "title": "شوک ناشی از کاهش حجم خون (هیپوولمیک)",
     "body": """شوک ناشی از کاهش حجم خون (هیپوولمیک):
در این نوع شوک، به دلیل خارج شدن خون از بدن، میزان اکسیژن‌رسانی به بافت‌ها کاهش پیدا می‌کند و بدن دچار کمبود اکسیژن و شوک می‌شود. با مشاهده هیپوتانسیون و تاکیکاردی و عدم وجود علائم نارسایی قلب (مانند هپاتومگالی، رال، ادم، اتساع وریدهای ژوگولر یا گالوپ) می‌توان شوک هیپوولمیک را از سایر علل شوک افتراق داد.
شایع‌ترین نوع شوک است.

علائم شوک هیپوولمیک:
• افت فشار خون سیستولیک زیر ۸۰ میلی‌متر جیوه
• کاهش نبض‌های محیطی
• سیانوز محیطی
• سردی اندام‌ها
• اولیگوری و دهیدراتاسیون
• کاهش سطح هوشیاری""",
     "media_url": ""},

    # Page 4 image: burns/legs (hypovolemic shock)
    {"step_type": "image", "title": "سوختگی شدید و کاهش حجم مایعات بدن",
     "body": "نمونه‌ای از از دست رفتن آب بدن در سوختگی شدید (شوک هیپوولمیک).",
     "media_url": img(3)},

    # Page 4: Actions for hypovolemic shock
    {"step_type": "text", "title": "اقدامات در شوک هیپوولمیک",
     "body": """اقدامات:
• دادن مایعات مناسب
• اکسیژن درمانی
• بالا نگه داشتن پاهای مصدوم
• جلوگیری از آسپیراسیون
• انتقال سریع مصدوم
• اگر بیمار دچار خونریزی شده، باید فوراً برای قطع خونریزی تلاش کرد.""",
     "media_url": ""},

    # Page 4: Distributive (vasogenic) shock
    {"step_type": "text", "title": "شوک توزیعی (وازوژنیک)",
     "body": """شوک توزیعی (وازوژنیک):
در این نوع شوک، جریان خون بافت‌های بدن طبیعی بوده، ولی به دلیل ترشح واسطه‌های شیمیایی، حجم خون در گردش به نظر کم می‌رسد (ناشی از تغییرات قطر عروق).

شامل انواع زیر است:
• شوک عصبی
• شوک روانی
• شوک عفونی
• شوک آنافیلاکتیک

شوک عصبی:
در اثر بروز مشکل در اندام‌های عصبی مانند مغز و نخاع رخ می‌دهد.

شوک روانی (نوروژنیک):
پاسخ بدن به یک واقعه بزرگ روانی یا احساسی است و مویرگ‌ها سه تا چهار برابر اندازه طبیعی خود می‌شوند.""",
     "media_url": ""},

    # Page 4 images: emotional shock
    {"step_type": "image", "title": "شوک روانی (نوروژنیک)",
     "body": "واکنش بدن به واقعه بزرگ روانی یا احساسی؛ گشاد شدن مویرگ‌ها.",
     "media_url": img(4)},
    {"step_type": "image", "title": "شوک روانی در افراد",
     "body": "نمونه‌های از پاسخ روانی شدید به حوادث.",
     "media_url": img(5)},
    {"step_type": "image", "title": "شوک روانی پس از حادثه",
     "body": "فرد دچار شوک روانی در محل حادثه.",
     "media_url": img(6)},

    # Page 4–5: Septic shock + table
    {"step_type": "text", "title": "شوک عفونی (سپتیک)",
     "body": """شوک عفونی (سپتیک):
در اثر ورود عفونت به خون در برخی بیماری‌ها و جراحت‌ها رخ می‌دهد. شایع‌ترین نوع شوک وازوژنیک است.
شایع‌ترین علت: ارگانیسم‌های گرم منفی
در کمک‌های اولیه پیش‌بیمارستانی کمتر با این نوع شوک برخورد می‌کنیم.

علائم شوک سپتیک:
• تب شدید
• لرز
• افزایش ضربان قلب
• تنگی نفس
• تشنج
• تعرق غیرعادی
• تغییر رنگ پوست
• سرگیجه
• کاهش دفع ادرار
• از دست دادن هوشیاری""",
     "media_url": ""},

    # Page 5: Anaphylactic shock + images
    {"step_type": "text", "title": "شوک حساسیتی (آنافیلاکتیک)",
     "body": """شوک حساسیتی (آنافیلاکتیک):
که در اثر ورود مواد حساسیت‌زا و سموم به بدن رخ می‌دهد؛ مانند شوک ناشی از ورود پنی‌سیلین در افراد حساس به این آنتی‌بیوتیک.

علائم شوک آنافیلاکتیک:
• پوستی
• تنفسی
• گردش خون""",
     "media_url": ""},

    {"step_type": "image", "title": "تورم لب در شوک آنافیلاکتیک",
     "body": "ادم لب و زبان از علائم حساسیتی شدید.",
     "media_url": img(7)},
    {"step_type": "image", "title": "تورم لب و صورت در آنافیلاکسی",
     "body": "نمونه دیگری از تورم لب در واکنش آلرژیک.",
     "media_url": img(8)},

    # Page 6: First aid in all types of shock
    {"step_type": "text", "title": "کمک‌های اولیه در انواع شوک",
     "body": """کمک‌های اولیه در انواع شوک:
بهترین درمان: پیشگیری

۱. آرام کردن مصدوم
۲. بررسی ABC هر ۵ دقیقه
۳. CPR در صورت نیاز
۴. بلند کردن پاها ۲۰ تا ۳۰ سانتی‌متر
۵. جلوگیری از دفع حرارت بدن مصدوم
۶. کنترل علائم حیاتی را هر ۵ دقیقه یک‌بار
۷. هرچه سریع‌تر به مصدوم اکسیژن برسانید
۸. در صورت وجود آسیب احتمالی در ناحیه ستون فقرات، مصدوم را بی‌حرکت نگه دارید
۹. انتقال به مرکز درمانی

اقدام اولیه در شوک حساسیتی:
• بررسی سابقه آلرژی و واکنش‌های قبلی به آنتی‌ژن‌ها
• شناخت عامل حساسیت‌زا
• چک کردن راه هوایی
• چک کردن نبض بیمار
• باز کردن راه هوایی در صورت نیاز

نکات مهم:
• اگر مصدوم درد قفسه سینه + سختی در تنفس دارد: قرار دادن وی در حالت نشسته و قرار دادن سر مصدوم به پهلو.
• در شوک‌های هیپوولمیک ناشی از خونریزی خارجی، با فشار مستقیم، بالا بردن عضو، یا فشار بر روی نقاط فشار می‌توان خونریزی را کنترل کرد.
• اگر مصدوم تشنه است، لب‌های او را با آب تر کنید ولی چیزی به او نخورانید.

به دو دلیل نباید به بیمار از راه دهان چیزی خورانده شود:
۱. بیمار در شوک، تهوع دارد و با خوردن و نوشیدن استفراغ می‌کند.
۲. احتمال دارد بیمار به جراحی نیاز پیدا کند و معده بیمار باید خالی باشد.""",
     "media_url": ""},

    # Page 6 image: legs elevated
    {"step_type": "image", "title": "بالا نگه داشتن پاهای مصدوم",
     "body": "قرار دادن پاها روی بالش یا پتو به ارتفاع ۲۰ تا ۳۰ سانتی‌متر.",
     "media_url": img(9)},

    # Page 7: Summary & questions
    {"step_type": "text", "title": "خلاصه مطالب و نتیجه‌گیری",
     "body": """خلاصه مطالب و نتیجه‌گیری:
با انواع شوک و اقدامات اولیه در شوک آشنا شدیم.

پرسش:
نوع شوک را در بیماران زیر مشخص نمایید:
۱. بیماری با ادم اندام تحتانی، ورید برجسته گردن، تاکیکاردی، درد قفسه سینه
۲. بیماری با افت فشار خون، پوست سرد و مرطوب، رنگ‌پریدگی، تب، تغییرات سطح هوشیاری
۳. بیماری با سیانوز لب‌ها، خارش، کهیر، تنفس دشوار، تورم گلو""",
     "media_url": ""},
]

for idx_step, s in enumerate(STEPS, start=1):
    MicroStep.objects.create(
        lesson=lesson,
        index=idx_step,
        step_type=s["step_type"],
        content={"title": s.get("title", ""), "body": s.get("body", "")},
        media_url=s.get("media_url", ""),
    )

# ── 5. Quiz ─────────────────────────────────────────────────────────────────
QUIZ = [
    {"index": 1, "text": "شوک چیست؟",
     "options": [
         ("l6_q1_a", "اختلال دستگاه گردش خون با کاهش خون‌رسانی کافی به سلول‌های بدن", True),
         ("l6_q1_b", "افزایش فشار خون شریانی", False),
         ("l6_q1_c", "التهاب پوستی", False)]},
    {"index": 2, "text": "کدام نوع شوک شایع‌ترین نوع شوک است؟",
     "options": [
         ("l6_q2_a", "شوک هیپوولمیک (کاهش حجم خون)", True),
         ("l6_q2_b", "شوک قلبی", False),
         ("l6_q2_c", "شوک عصبی", False)]},
    {"index": 3, "text": "کدام گزینه از علائم شوک سپتیک است؟",
     "options": [
         ("l6_q3_a", "تب شدید، لرز، افزایش ضربان قلب", True),
         ("l6_q3_b", "افت قند خون", False),
         ("l6_q3_c", "افزایش اشتها", False)]},
    {"index": 4, "text": "در شوک آنافیلاکتیک کدام علائم شایع است؟",
     "options": [
         ("l6_q4_a", "علائم پوستی، تنفسی و گردش خون", True),
         ("l6_q4_b", "فقط درد استخوان", False),
         ("l6_q4_c", "افزایش وزن", False)]},
    {"index": 5, "text": "در کمک‌های اولیه شوک، پاهای مصدوم چقدر بالا نگه داشته می‌شود؟",
     "options": [
         ("l6_q5_a", "۲۰ تا ۳۰ سانتی‌متر", True),
         ("l6_q5_b", "۱۰۰ سانتی‌متر", False),
         ("l6_q5_c", "بالا نگه نداشتن", False)]},
    {"index": 6, "text": "چرا نباید به مصدوم دچار شوک از راه دهان آب یا غذا داد؟",
     "options": [
         ("l6_q6_a", "به دلیل تهوع و استفراغ و احتمال نیاز به جراحی", True),
         ("l6_q6_b", "چون آب ممنوع است", False),
         ("l6_q6_c", "چون باعث افت قند می‌شود", False)]},
    {"index": 7, "text": "در شوک حساسیتی، اولین اقدام کدام است؟",
     "options": [
         ("l6_q7_a", "بررسی سابقه آلرژی، شناخت عامل و چک کردن راه هوایی و نبض", True),
         ("l6_q7_b", "دادن آب", False),
         ("l6_q7_c", "رها کردن مصدوم", False)]},
]

for q in QUIZ:
    qq = QuizQuestion.objects.create(
        lesson=lesson,
        index=q["index"],
        text=q["text"],
        points=1,
    )
    for oid, ot, ic in q["options"]:
        QuizOption.objects.create(
            id=oid, quiz_question=qq, text=ot, is_correct=ic
        )

# ── 6. Update cached counts ─────────────────────────────────────────────────
lesson.micro_step_count = len(STEPS)
lesson.estimated_minutes = 15
lesson.save()

part.lessons_count = part.lessons.count()
part.save()

print(f"✅ Lesson 6 saved: {lesson.title} (id={lesson.id})")
print(f"   MicroSteps: {lesson.micro_steps.count()}")
print(f"   QuizQuestions: {lesson.quiz_questions.count()}")
print(f"   Images extracted: {len(img_urls)}")
print(f"   Locked: {lesson.is_locked}")