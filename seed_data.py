"""
seed_data.py: seeds one 10-page CPR lesson (text + media together on every page).

CORS / Flutter Web
------------------
Chrome blocks images from third-party hosts (Unsplash, Giphy, Wikimedia...) in
Flutter Web because those hosts don't send Access-Control-Allow-Origin. So this
script does NOT use external URLs. It generates the images and GIFs itself
(with Pillow), saves them in your Django MEDIA_ROOT, and stores URLs that point
at YOUR backend. Your backend then controls the CORS headers.

One-time setup:
  1) pip install pillow django-cors-headers
  2) settings.py
        INSTALLED_APPS += ["corsheaders"]
        MIDDLEWARE = ["corsheaders.middleware.CorsMiddleware", ...]   # as high as possible
        CORS_ALLOW_ALL_ORIGINS = True        # fine for dev; restrict in production
        MEDIA_URL = "/media/"
        MEDIA_ROOT = BASE_DIR / "media"
  3) urls.py (dev only)
        from django.conf import settings
        from django.conf.urls.static import static
        urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
  4) Optional: SEED_BASE_URL=http://10.0.2.2:8000 python seed_data.py
     (use the host your Flutter app actually reaches; default http://127.0.0.1:8000)
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 800, 450
BASE_URL = os.environ.get("SEED_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
MEDIA_SUBDIR = "lessons/cpr"

# ----------------------------------------------------------------- drawing --
RED, DARK, WHITE = (214, 48, 49), (45, 52, 54), (255, 255, 255)
SKIN, BLUE, GREEN, YELLOW = (250, 205, 160), (9, 132, 227), (0, 184, 148), (253, 203, 110)


def _font(size):
    for name in ("DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _canvas(bg, step, title):
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 70], fill=DARK)
    d.text((24, 16), f"{step}  |  {title}", font=_font(30), fill=WHITE)
    return img, d


def _heart(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s, cx, cy], fill=fill)
    d.ellipse([cx, cy - s, cx + s, cy], fill=fill)
    d.polygon([(cx - s, cy - s * 0.35), (cx + s, cy - s * 0.35), (cx, cy + s)], fill=fill)


def _person_lying(d, x, y, length=420, color=BLUE):
    """Side view of a person lying flat: head on the left, body to the right."""
    d.ellipse([x, y - 30, x + 60, y + 30], fill=SKIN)
    d.rounded_rectangle([x + 55, y - 28, x + length, y + 28], 18, fill=color)
    d.rounded_rectangle([x + length - 20, y - 20, x + length + 90, y + 20], 12, fill=DARK)


def _hands(d, cx, y):
    d.rounded_rectangle([cx - 60, y - 30, cx + 60, y + 10], 14, fill=SKIN, outline=DARK, width=3)
    d.rounded_rectangle([cx - 45, y - 60, cx + 45, y - 28], 12, fill=SKIN, outline=DARK, width=3)
    d.line([cx, y - 160, cx, y - 66], fill=DARK, width=8)  # straight arms


def _arrow_down(d, x, y0, y1, color=RED):
    d.line([x, y0, x, y1], fill=color, width=8)
    d.polygon([(x - 18, y1 - 6), (x + 18, y1 - 6), (x, y1 + 20)], fill=color)


def art_welcome():
    img, d = _canvas((255, 234, 167), "Step 1", "Why CPR matters")
    _heart(d, 400, 230, 110, RED)
    d.rectangle([385, 160, 415, 250], fill=WHITE)
    d.rectangle([355, 190, 445, 220], fill=WHITE)
    d.text((250, 370), "Every minute counts", font=_font(40), fill=DARK)
    return img


def art_scene():
    img, d = _canvas((223, 249, 251), "Step 2", "Check the scene")
    d.polygon([(400, 100), (560, 360), (240, 360)], fill=YELLOW, outline=DARK)
    d.text((385, 205), "!", font=_font(110), fill=DARK)
    d.text((170, 385), "Traffic, fire, wires, water: stay safe", font=_font(30), fill=DARK)
    return img


def art_responsive():
    img, d = _canvas((232, 218, 239), "Step 3", "Check responsiveness")
    _person_lying(d, 150, 300)
    d.rounded_rectangle([210, 150, 290, 190], 14, fill=SKIN, outline=DARK, width=3)
    _arrow_down(d, 250, 195, 260, GREEN)
    d.text((340, 130), '"Are you OK?"', font=_font(44), fill=DARK)
    d.text((340, 190), "Tap shoulders firmly", font=_font(30), fill=DARK)
    return img


def art_call():
    img, d = _canvas((255, 205, 210), "Step 4", "Call for help")
    d.rounded_rectangle([300, 95, 500, 415], 30, fill=DARK)
    d.rounded_rectangle([315, 125, 485, 385], 12, fill=WHITE)
    d.text((335, 170), "115", font=_font(60), fill=RED)
    d.text((335, 245), "112", font=_font(46), fill=DARK)
    d.text((335, 305), "911", font=_font(46), fill=DARK)
    d.text((540, 200), "Put it on\nspeaker", font=_font(32), fill=DARK)
    return img


def art_position():
    img, d = _canvas((200, 247, 197), "Step 5", "Hand position")
    _person_lying(d, 120, 360, 460)
    d.ellipse([360, 330, 400, 370], outline=RED, width=5)
    d.text((340, 395), "centre of chest", font=_font(26), fill=RED)
    _hands(d, 380, 330)
    d.text((520, 120), "Heel of one hand,\nother hand on top", font=_font(30), fill=DARK)
    return img


def gif_compressions():
    frames = []
    n = 10
    for i in range(n):
        down = (math.sin(2 * math.pi * i / n) + 1) / 2  # 0 (up) .. 1 (down)
        img, d = _canvas((255, 234, 167), "Step 6", "Chest compressions")
        _person_lying(d, 120, 380, 460)
        _hands(d, 380, 330 + int(30 * down))
        _arrow_down(d, 600, 150, 230, RED)
        d.text((520, 260), "5-6 cm deep", font=_font(30), fill=DARK)
        d.text((520, 300), "100-120 / min", font=_font(30), fill=DARK)
        frames.append(img)
    return frames, 54  # 10 frames x 54 ms is about 540 ms per push, roughly 110/min


def gif_breaths():
    frames = []
    n = 12
    for i in range(n):
        rise = (math.sin(2 * math.pi * i / n) + 1) / 2
        img, d = _canvas((223, 249, 251), "Step 7", "Rescue breaths")
        _person_lying(d, 120, 360, 460)
        r = 30 + int(14 * rise)
        d.ellipse([380 - r, 330 - r // 2, 380 + r, 330 + r // 2], outline=GREEN, width=6)
        d.text((520, 150), "Tilt head back,\nlift chin,\npinch nose", font=_font(30), fill=DARK)
        d.text((520, 290), "1 second each,\nchest should rise", font=_font(28), fill=BLUE)
        frames.append(img)
    return frames, 120


def art_aed():
    img, d = _canvas((255, 234, 167), "Step 8", "Use an AED")
    d.rounded_rectangle([250, 120, 550, 380], 24, fill=GREEN, outline=DARK, width=4)
    _heart(d, 400, 260, 55, WHITE)
    d.text((345, 140), "AED", font=_font(46), fill=WHITE)
    d.text((140, 395), "Turn on, follow the voice, stick the pads on", font=_font(28), fill=DARK)
    return img


def art_children():
    img, d = _canvas((232, 218, 239), "Step 9", "Children and infants")
    d.ellipse([200, 170, 280, 250], fill=SKIN)
    d.rounded_rectangle([190, 255, 290, 390], 18, fill=BLUE)
    d.ellipse([450, 270, 500, 320], fill=SKIN)
    d.rounded_rectangle([440, 325, 510, 390], 14, fill=RED)
    d.text((140, 100), "Child: 1 or 2 hands", font=_font(28), fill=DARK)
    d.text((420, 210), "Infant:\n2 fingers", font=_font(28), fill=DARK)
    d.text((560, 300), "Push 1/3\nof chest depth", font=_font(26), fill=DARK)
    return img


def art_recovery():
    img, d = _canvas((200, 247, 197), "Step 10", "Recovery position")
    d.ellipse([140, 250, 220, 330], fill=SKIN)
    d.rounded_rectangle([210, 260, 520, 340], 30, fill=BLUE)
    d.line([300, 340, 360, 395], fill=DARK, width=18)
    d.line([430, 340, 520, 380], fill=DARK, width=18)
    d.line([520, 380, 600, 330], fill=DARK, width=18)
    d.text((190, 120), "On the side, head tilted,\nairway open", font=_font(36), fill=DARK)
    return img


STATIC_ART = {
    "step_01.png": art_welcome, "step_02.png": art_scene, "step_03.png": art_responsive,
    "step_04.png": art_call, "step_05.png": art_position, "step_08.png": art_aed,
    "step_09.png": art_children, "step_10.png": art_recovery,
}
GIF_ART = {"step_06.gif": gif_compressions, "step_07.gif": gif_breaths}


def generate_media(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name, fn in STATIC_ART.items():
        fn().save(os.path.join(out_dir, name))
    for name, fn in GIF_ART.items():
        frames, ms = fn()
        frames[0].save(os.path.join(out_dir, name), save_all=True,
                       append_images=frames[1:], duration=ms, loop=0, optimize=False)


# ------------------------------------------------------------------ content --
# Each page = title + body text + media, shown together in ONE micro step.
PAGES = [
    ("step_01.png", "Why CPR matters",
     "Welcome! When the heart stops, blood stops reaching the brain. Brain damage can begin within minutes. "
     "CPR keeps blood moving until professionals arrive. You do not need to be a doctor: acting is always better than waiting."),
    ("step_02.png", "Check the scene is safe",
     "Before you touch anyone, look around. Is there traffic, fire, smoke, broken glass, exposed wires or water? "
     "If it is unsafe, do not become a second victim. Make the area safe, or call for help and wait."),
    ("step_03.png", "Check responsiveness",
     "Kneel beside the person. Tap their shoulders firmly and shout: \"Are you OK?\" "
     "Look at the chest for up to 10 seconds. If they do not respond and are not breathing normally (or only gasping), start CPR."),
    ("step_04.png", "Call for help",
     "Call your emergency number right away (for example 115 in Iran, 112 in Europe, 911 in the US) or ask someone nearby to call. "
     "Put the phone on speaker so the dispatcher can guide you, and ask someone to bring an AED if one is available."),
    ("step_05.png", "Hand position",
     "Place the person on their back on a firm, flat surface. Put the heel of one hand on the centre of the chest, "
     "on the lower half of the breastbone. Put the other hand on top and interlock your fingers."),
    ("step_06.gif", "Chest compressions",
     "Lock your elbows and keep your shoulders directly above your hands. Push hard and fast: about 5-6 cm deep, "
     "100 to 120 compressions per minute. Let the chest fully rise between pushes. Watch the animation for the rhythm."),
    ("step_07.gif", "Rescue breaths",
     "If you are trained and willing: tilt the head back, lift the chin, pinch the nose and give 2 breaths of about 1 second each. "
     "The chest should visibly rise. Then go straight back to 30 compressions. If untrained, continue compressions only."),
    ("step_08.png", "Use an AED",
     "An AED (automated external defibrillator) can restart a heart in a shockable rhythm. Turn it on, attach the pads as shown "
     "on the pictures and follow the voice instructions. Nobody should touch the person while it analyses or shocks."),
    ("step_09.png", "Children and infants",
     "For a child, use one or two hands. For an infant, use two fingers in the centre of the chest. "
     "Push about one third of the chest depth, at the same fast rhythm. Rescue breaths matter more in children, so give them if you can."),
    ("step_10.png", "Keep going and recovery position",
     "Continue until the person starts breathing normally, an AED or professionals take over, or you are too exhausted to continue. "
     "If they start breathing normally but stay unconscious, roll them onto their side (recovery position) and keep watching them."),
]

QUIZ = [
    ("What is the first thing you should do before performing CPR?",
     ["Check if the scene is safe", "Start chest compressions immediately", "Give them water"], 0),
    ("Where do you place your hands for chest compressions?",
     ["On the stomach", "Centre of the chest, lower half of the breastbone", "On the neck"], 1),
    ("What is the recommended compression rate for an adult?",
     ["40-60 per minute", "60-80 per minute", "100-120 per minute"], 2),
    ("What is the usual ratio of compressions to rescue breaths?",
     ["30 compressions : 2 breaths", "5 compressions : 1 breath", "10 compressions : 10 breaths"], 0),
    ("What should you do when an AED arrives?",
     ["Ignore it and keep waiting", "Turn it on and follow its voice instructions", "Only use it on children"], 1),
]


# --------------------------------------------------------------------- seed --
def seed():
    import django
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lifeready.settings")
    django.setup()

    from django.conf import settings
    from django.contrib.auth import get_user_model
    from apps.content_app.models import Course, Part
    from apps.lesson_app.models import Lesson, MicroStep, QuizQuestion, QuizOption

    User = get_user_model()

    media_root = str(getattr(settings, "MEDIA_ROOT", "") or os.path.join(settings.BASE_DIR, "media"))
    media_url = getattr(settings, "MEDIA_URL", "/media/") or "/media/"
    out_dir = os.path.join(media_root, *MEDIA_SUBDIR.split("/"))

    print("Generating images and GIFs into:", out_dir)
    generate_media(out_dir)

    def url(name):
        return f"{BASE_URL}{media_url.rstrip('/')}/{MEDIA_SUBDIR}/{name}"

    print("Cleaning up old data...")
    Lesson.objects.all().delete()
    Part.objects.all().delete()

    print("Creating new data...")
    course, _ = Course.objects.get_or_create(
        title="Basic Course", defaults={"approval_status": "published"}
    )
    part = Part.objects.create(course=course, number=1, title="Part 1: First Aid Basics", is_locked=False)
    lesson = Lesson.objects.create(
        part=part, number=1,
        title="Lesson 1: CPR & Rescue", title_en="Lesson 1: CPR & Rescue",
        estimated_minutes=10, micro_step_count=len(PAGES), is_locked=False,
    )

    for i, (media, title, body) in enumerate(PAGES, start=1):
        MicroStep.objects.create(
            lesson=lesson, index=i, step_type="image",  # image/GIF + text in the same page
            media_url=url(media),
            content={"title": title, "body": body},
        )

    for qi, (text, options, correct) in enumerate(QUIZ, start=1):
        q = QuizQuestion.objects.create(lesson=lesson, index=qi, text=text, points=1)
        for oi, opt in enumerate(options):
            QuizOption.objects.create(
                id=f"q{qi}_opt_{'abc'[oi]}",  # unique per question
                quiz_question=q, text=opt, is_correct=(oi == correct),
            )

    if not User.objects.exists():
        User.objects.create_user(username="testuser", password="testpassword")

    print(f"\nSuccess! Created: {lesson.title} ({len(PAGES)} pages, {len(QUIZ)} quiz questions)")
    print(f"Example media URL: {url('step_06.gif')}")
    print("Make sure django-cors-headers is enabled, then restart Flutter.")


if __name__ == "__main__":
    seed()
