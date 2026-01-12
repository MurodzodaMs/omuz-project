from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework import status, generics
from .models import Course, Lesson
from .serializer import *
from .permissions import *

# class CourseAPIView(ModelViewSet):
#     queryset = Course.objects.filter(is_active=True)
#     serializer_class = CourseSerializer
#     permission_classes =  AllowAny


class CourseListCreateAPIView(APIView):
    permission_classes = [IsMentorOrReadOnly]

    def get(self, request):
        queryset = Course.objects.filter(is_active=True)
        serializer = CourseSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class CourseDetailAPIView(APIView):
    permission_classes = [IsMentorOrIsAuthenticate, IsAuthenticated]

    def get(self, request, pk):
        queryset = Course.objects.filter(id=pk, is_active=True).first()
        if queryset:
            serializer = CourseDetailSerializer(queryset)
            if request.user.role == 'student':
                user = request.user
                course = Course.objects.filter(id=pk).first()
                lessons = course.lessons.count()
                student = UserCourse.objects.filter(
                    user=user, course=course).first()
                if student:
                    left = lessons-student.count
                    if left > 0 and student.count == 0:
                        statusss = 'Start'
                    elif left > 0:
                        statusss = 'In process'
                    elif left == 0:
                        statusss = "finish"

                    return Response({
                        'data': {
                            'done': student.count,
                            'left': left,
                            'status': statusss
                        },
                        "course": serializer.data
                    },
                        status=status.HTTP_200_OK
                    )
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"error": 'wrong course id'}, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, pk):
        queryset = Course.objects.filter(id=pk, is_active=True).first()
        serializer = CourseSerializer(queryset, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        queryset = Course.objects.filter(id=pk, is_active=True).first()
        serializer = CourseSerializer(
            queryset, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        queryset = Course.objects.filter(id=pk, is_active=True).first()
        queryset.is_active = True  # type: ignore
        queryset.save()  # type: ignore
        return Response({'success': 'course was deleted'}, status=status.HTTP_204_NO_CONTENT)

    # data = request.data
    # data['course'] = Course.objects.


@api_view(['POST'])
@permission_classes([IsMentor])
def lesson_create_api_view(request, course_pk):
    if request.method == "POST":
        course = Course.objects.filter(id=course_pk).first()
        if not course:
            return Response(
                {"error": 'not found course'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = LessonSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(course=course)
            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LessonDetailAPIView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsStarted]

    def get(self, request, course_pk, pk):
        queryset = Lesson.objects.filter(id=pk).first()
        serializer = LessonSerializer(queryset)
        if request.user.role == "student":
            user = request.user
            course = Course.objects.filter(id=course_pk).first()
            lesson = Lesson.objects.filter(id=pk, course__id=course_pk).first()
            if not lesson:
                return Response({"error": "Lesson not found in this course"}, status=status.HTTP_404_NOT_FOUND)

            student = UserCourse.objects.filter(
                user=user, course=course).first()

            if student:
                lessondone = LessonDone.objects.filter(
                    student_course=student,
                    lesson=lesson
                ).first()
                if not lessondone:
                    LessonDone.objects.create(
                        student_course=student, lesson=lesson)
                    a = student.count  # type: ignore
                    student.count = (a+1)  # type: ignore
                    student.save()  # type: ignore

        return Response(serializer.data, status=status.HTTP_200_OK)

    @csrf_exempt
    def patch(self, request, course_pk, pk):
        course = Course.objects.filter(id=course_pk).first()
        lesson = Lesson.objects.filter(id=pk).first()
        serializer = LessonSerializer(lesson, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save(course=course)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, course_pk, pk):
        course = Course.objects.filter(id=course_pk).first()
        lesson = Lesson.objects.filter(id=pk).first()
        serializer = LessonSerializer(lesson, data=request.data)
        if serializer.is_valid():
            serializer.save(course=course)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, course_pk, pk):
        lesson = Lesson.objects.filter(id=pk).first()
        if lesson:
            lesson.delete()
            return Response({"success": 'lesson was deleted successfully'}, status=status.HTTP_204_NO_CONTENT)
        return Response({"error": 'error with lesson id'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def lesson_start_api_view(request, course_pk):
    user = request.user
    course = Course.objects.filter(id=course_pk).first()
    if not user or not course:
        return Response(
            {"error": "not found user or course"},
            status=status.HTTP_400_BAD_REQUEST
        )
    a  = UserCourse.objects.filter(user=user, course=course).first()
    if a:
        return Response(
            {"error": 'we already started this course'}, 
            status=status.HTTP_200_OK
        )
    UserCourse.objects.create(user=user, course=course)
    return Response(
        {"success": "course was started"},
        status=status.HTTP_200_OK
    )
