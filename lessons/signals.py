from django.dispatch import receiver
from django.db.models.signals import pre_save
from .models import Course, Lesson


@receiver(pre_save, sender=Lesson)
def add_course_to_lesson(sender, instance, **kwargs):
    course = kwargs.get('course')
    instance.course = course
    instance.save()

# @receiver(pre_save, sender=Course)
# def add_author_to_course(sender, instance, **kwargs):
#     print(instance)
#     print()
#     author = instance.request.user
    
#     instance.course = course
#     instance.save()
