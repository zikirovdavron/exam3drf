from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError
from .models import Project, Task

@receiver(pre_save, sender=Project)
def ensure_unique_project_per_user(sender, instance, **kwargs):
    if instance.owner and instance.title:
        qs = Project.objects.filter(owner=instance.owner, title=instance.title, is_deleted=False)
        if instance.pk:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise ValidationError("У этого пользователя уже есть проект с таким названием.")


@receiver(pre_save, sender=Task)
def ensure_unique_task_title_within_project(sender, instance, **kwargs):
    if instance.project and instance.title:
        qs = Task.objects.filter(project=instance.project, title=instance.title, is_deleted=False)
        if instance.pk:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise ValidationError("В этом проекте уже есть задача с таким названием.")


@receiver(post_save, sender=Project)
def soft_delete_tasks_on_project_deleted(sender, instance, created, **kwargs):
    if not created:
        if instance.is_deleted:
            Task.objects.filter(project=instance, is_deleted=False).update(is_deleted=True)
