from django.urls import path
from .views import *

urlpatterns = [
    path('', CourseListCreateAPIView.as_view()),
    path('<int:pk>/', CourseDetailAPIView.as_view()),
    path('<int:course_pk>/lesson', lesson_create_api_view),
    path('<int:course_pk>/start', lesson_start_api_view),
    path('<int:course_pk>/<int:pk>', LessonDetailAPIView.as_view()),
]