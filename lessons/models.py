from django.db import models
from accounts.models import CustomUser


class Course(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    author = models.ForeignKey(
        CustomUser, 
        related_name='author', 
        on_delete=models.CASCADE
    )

    def __str__(self) -> str:
        return self.title
    


class Lesson(models.Model):
    title = models.CharField(max_length=100)
    order = models.IntegerField(default=1)
    course = models.ForeignKey(
        Course, 
        related_name='lessons', 
        on_delete=models.CASCADE
    )
    video = models.FileField(
        upload_to='lessons/videos/', 
        blank=True, 
        null=True
    )
    file = models.FileField(
        upload_to='lessons/files/', 
        blank=True, 
        null=True
    )
    created_at = models.DateTimeField(auto_now=True)


class UserCourse(models.Model):
    user = models.ForeignKey(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='user_courses'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='start_course'
    )
    count = models.IntegerField(default=0)
    created_at = models.DateField(auto_now_add=True)

    def __str__(self) -> str:
        return self.user.username
    
class LessonDone(models.Model):
    student_course = models.ForeignKey(
        UserCourse,
        related_name='lessons_done',
        on_delete=models.CASCADE
    )
    lesson = models.ForeignKey(
        Lesson,
        related_name='lesson',
        on_delete=models.CASCADE 
    )
