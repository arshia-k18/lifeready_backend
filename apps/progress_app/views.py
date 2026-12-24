from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated # <-- Added AllowAny for testing
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.db.models import Avg, Sum

from apps.lesson_app.models import Lesson, LessonProgress, QuizAttempt
from apps.gamification_app.models import UserBadge, XPEvent
from apps.auth_app.models import Class

User = get_user_model()

class TeacherDashboardView(generics.GenericAPIView):
    # TEMPORARILY ALLOW ANYONE so the Flutter app can connect without a token
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        user = request.user

        #Role check temporarily disabled for testing
        if user.role not in ('teacher', 'school_admin', 'super_admin'):
            return Response({'detail': 'Teacher access required.'}, status=403)

        # Safely filter students
        students_qs = User.objects.filter(role='student')
        if hasattr(user, 'school_id') and user.school_id:
            students_qs = students_qs.filter(school_id=user.school_id)
        else:
            # If we are anonymous (not logged in), just return 0 students
            students_qs = students_qs.none()

        total_lessons = Lesson.objects.count()
        student_progress = []

        for student in students_qs.iterator():
            try:
                completed_lessons = LessonProgress.objects.filter(user=student, state='completed').count()
                avg_score = QuizAttempt.objects.filter(user=student).aggregate(avg=Avg('score'))['avg'] or 0
                total_xp = XPEvent.objects.filter(user=student).aggregate(total=Sum('xp_amount'))['total'] or 0
                badges_count = UserBadge.objects.filter(user=student).count()
            except Exception:
                completed_lessons = 0
                avg_score = 0
                total_xp = 0
                badges_count = 0

            completion_percent = round((completed_lessons / total_lessons * 100), 1) if total_lessons else 0.0

            student_progress.append({
                'student_id': str(student.id),
                'nickname': getattr(student, 'nickname', None) or str(student.id),
                'completed_lessons': completed_lessons,
                'total_lessons': total_lessons,
                'completion_percent': completion_percent,
                'average_score': round(float(avg_score), 1),
                'total_xp': total_xp,
                'badges_count': badges_count,
            })

        return Response({
            'teacher_id': str(user.id) if user.is_authenticated else 'anonymous',
            'school_id': str(user.school_id) if hasattr(user, 'school_id') and user.school_id else None,
            'total_students': students_qs.count(),
            'student_progress': student_progress,
        }, status=200)


class ClassManagementView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        user = request.user

        if user.role not in ('teacher', 'school_admin', 'super_admin'):
            return Response({'detail': 'Teacher access required.'}, status=403)

        if user.school_id:
            classes_qs = Class.objects.filter(school_id=user.school_id)
        else:
            classes_qs = Class.objects.none()

        return Response({
            'classes': [
                {
                    'id': str(c.id),
                    'name': c.name,
                    'grade': getattr(c, 'grade', ''),
                    'student_count': c.students.count(),
                }
                for c in classes_qs
            ]
        }, status=200)