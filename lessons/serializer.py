from rest_framework import serializers
from .models import Course, Lesson
from accounts.serializers import RegisterSerializer


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'title', 'created_at', 'video', 'file']
        read_only_fields = ['created_at']


class CourseSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'created_at', 'author']
        read_only_fields = ['created_at', 'author']


class CourseDetailSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()
    lessons = LessonSerializer(read_only=True, many=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'created_at', 'author', 'lessons']
        read_only_fields = ['created_at', 'author']
