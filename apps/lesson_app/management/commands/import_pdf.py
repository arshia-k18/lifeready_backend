import json
from pathlib import Path

import pymupdf
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.content_app.models import Course, Part
from apps.lesson_app.models import Lesson, MicroStep

MAX_CHARS_PER_STEP = 700   # split long text into several micro steps
MIN_IMAGE_PX = 60          # skip tiny icons/decorations

# The base URL your Flutter app uses to reach Django.
# If testing on an Android emulator, change this to http://10.0.2.2:8000
BASE_URL = "http://127.0.0.1:8000"


class Command(BaseCommand):
    help = "Import a PDF into Course > Part > Lesson > MicroStep"

    def add_arguments(self, parser):
        parser.add_argument("pdf")
        parser.add_argument("--course-title", required=True)
        parser.add_argument("--outline", help="JSON outline file (used instead of PDF bookmarks)")
        parser.add_argument("--part-level", type=int, default=1)
        parser.add_argument("--lesson-level", type=int, default=2)
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--replace", action="store_true",
                            help="Delete an existing course with the same title first")

    def handle(self, *args, **o):
        doc = pymupdf.open(o["pdf"])
        if o["outline"]:
            raw = json.load(open(o["outline"], encoding="utf-8"))
            toc = [[e["level"], e["title"], e["page"]] for e in raw]
        else:
            toc = doc.get_toc()
        if not toc:
            raise CommandError("No bookmarks found. Provide --outline outline.json")

        pl, ll = o["part_level"], o["lesson_level"]
        total_pages = len(doc)

        # Build lesson ranges: a lesson runs until the next entry at part/lesson level
        boundary = [i for i, t in enumerate(toc) if t[0] <= max(pl, ll)]
        plan = []  # (part_title, lesson_title, start_page, end_page) 1-based
        part_title = "Part 1"
        for n, i in enumerate(boundary):
            level, title, page = toc[i]
            if level == pl and pl != ll:
                part_title = title
                continue
            if level != ll:
                continue
            nxt = next((toc[j][2] for j in boundary[n + 1:]), total_pages + 1)
            end = max(page, nxt - 1)
            plan.append((part_title, title, page, end))

        self.stdout.write(f"{len(plan)} lessons found")
        for p, l, s, e in plan:
            self.stdout.write(f"  [{p}] {l}  (pages {s}-{e})")
        if o["dry_run"]:
            return

        if Course.objects.filter(title=o["course_title"]).exists():
            if not o["replace"]:
                raise CommandError("Course exists. Use --replace.")
            Course.objects.filter(title=o["course_title"]).delete()

        with transaction.atomic():
            course = Course.objects.create(title=o["course_title"], is_locked=False)
            parts, lesson_numbers = {}, {}
            for part_title, title, start, end in plan:
                if part_title not in parts:
                    parts[part_title] = Part.objects.create(
                        course=course, number=len(parts) + 1, title=part_title,
                        is_locked=(len(parts) > 0))
                    lesson_numbers[part_title] = 0
                part = parts[part_title]
                lesson_numbers[part_title] += 1
                lesson = Lesson.objects.create(
                    part=part, number=lesson_numbers[part_title], title=title,
                    is_locked=not (part.number == 1 and lesson_numbers[part_title] == 1))
                steps = self.build_steps(doc, lesson, start, end)
                for idx, (stype, content, media) in enumerate(steps, start=1):
                    MicroStep.objects.create(
                        lesson=lesson, index=idx, step_type=stype,
                        content=content, media_url=media)
                lesson.micro_step_count = len(steps)
                lesson.estimated_minutes = max(5, len(steps))
                lesson.save()
            for part in parts.values():
                part.lessons_count = part.lessons.count()
                part.save()
        self.stdout.write(self.style.SUCCESS("Import finished"))

    def build_steps(self, doc, lesson, start, end):
        steps, buf = [], ""
        img_dir = Path(settings.MEDIA_ROOT) / "lesson_images" / str(lesson.id)
        img_n = 0

        def flush():
            nonlocal buf
            if buf.strip():
                # Format it the way Flutter expects
                content = {"title": "", "body": buf.strip()}
                steps.append(("text", content, ""))
            buf = ""

        for pno in range(start - 1, end):
            page = doc[pno]
            blocks = sorted(page.get_text("dict")["blocks"], key=lambda b: (b["bbox"][1], b["bbox"][0]))
            
            for b in blocks:
                if b["type"] == 0:
                    raw_lines = []
                    for ln in b["lines"]:
                        line_text = "".join(s["text"] for s in ln["spans"])
                        # Fix backwards Persian text
                        raw_lines.append(line_text)
                    
                    text = "\n".join(raw_lines).strip()
                    if not text:
                        continue
                    if len(buf) + len(text) > MAX_CHARS_PER_STEP:
                        flush()
                    buf += text + "\n\n"
                    
                elif b["type"] == 1:
                    if b["width"] < MIN_IMAGE_PX or b["height"] < MIN_IMAGE_PX:
                        continue
                    flush()
                    img_dir.mkdir(parents=True, exist_ok=True)
                    img_n += 1
                    name = f"{img_n:03d}.{b['ext']}"
                    (img_dir / name).write_bytes(b["image"])
                    
                    # Make URL absolute for Flutter
                    url = f"{BASE_URL}{settings.MEDIA_URL}lesson_images/{lesson.id}/{name}"
                    steps.append(("image", {"title": "", "body": "", "page": pno + 1}, url))
                    
        flush()
        return steps