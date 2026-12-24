from django.contrib import admin
from apps.auth_app.models import School, User, ConsentRecord, Class
from apps.content_app.models import Course, Part
from apps.lesson_app.models import Lesson, MicroStep, QuizQuestion, QuizOption, LessonProgress, QuizAttempt
from apps.scenario_app.models import Scenario, ScenarioAction, DecisionRule, ScenarioAttempt
from apps.gamification_app.models import Badge, UserBadge, XPEvent, Streak, ProgressSnapshot
from apps.cms_app.models import CMSContent, ContentApproval
from apps.sync_app.models import DownloadTask, SyncRecord
from apps.notification_app.models import FCMToken, Notification

# Register all models
admin.site.register(School)
admin.site.register(User)
admin.site.register(ConsentRecord)
admin.site.register(Class)  # <--- Added because we created this in Step 1!
admin.site.register(Course)
admin.site.register(Part)
admin.site.register(Lesson)
admin.site.register(MicroStep)
admin.site.register(QuizQuestion)
admin.site.register(QuizOption)
admin.site.register(LessonProgress)
admin.site.register(QuizAttempt)
admin.site.register(Scenario)
admin.site.register(ScenarioAction)
admin.site.register(DecisionRule)
admin.site.register(ScenarioAttempt)
admin.site.register(Badge)
admin.site.register(UserBadge)
admin.site.register(XPEvent)
admin.site.register(Streak)
admin.site.register(ProgressSnapshot)
admin.site.register(CMSContent)
admin.site.register(ContentApproval)
admin.site.register(DownloadTask)
admin.site.register(SyncRecord)
admin.site.register(FCMToken)
admin.site.register(Notification)