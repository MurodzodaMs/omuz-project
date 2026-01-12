from rest_framework.permissions import BasePermission
from .models import *

class IsMentorOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method == 'GET':
            return True
        elif not request.user.is_authenticated:
            return False
        elif request.user.role in ['mentor', 'admin']:
            return True
    

class IsMentorOrIsAuthenticate(BasePermission):
    def has_permission(self, request, view): 
        if request.method == "GET":
            return True
        elif not request.user.is_authenticated:
            return False
        return (request.user.role in ['mentor', 'admin'])

class IsMentor(BasePermission):
    def has_permission(self, request, view):
        if request.user.is_authenticated:
            return (request.user.role in ['mentor', 'admin'])
    
class IsStarted(BasePermission):
    def has_permission(self, request, view):
        if request.user.role in ['mentor', 'admin']:
            return True
        elif request.method == "GET":
            # lesson_id = request.kwargs['pk']
            # lesson = Lesson.objects.filter(id=lesson_id).first()
            course_id = view.kwargs['course_pk']
            course = Course.objects.filter(id=course_id).first()
            student = UserCourse.objects.filter(
                user=request.user, 
                course=course
            ).first()
            if student:
                return True
        else:
            return False
        