from django.contrib import admin
from .models import *

admin.site.register(Lesson)
admin.site.register(Course)
admin.site.register(UserCourse)
admin.site.register(LessonDone)