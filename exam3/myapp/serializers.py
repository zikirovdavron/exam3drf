from rest_framework import serializers
from datetime import date
from .models import CustomUser, Project, Task

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "username", "password"]

    def validate_username(self, value):
        if len(value) < 3:
            raise serializers.ValidationError("Имя пользователя должно быть минимум 3 символа")
        return value


class TaskNestedSerializer(serializers.ModelSerializer):
    status_display = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ["id", "title", "description", "priority", "status", "status_display", "is_deleted", "created_at"]

    def get_status_display(self, obj):
        mapping = {
            'todo': 'В ожидании',
            'in_progress': 'В процессе',
            'done': 'Выполнено'
        }
        return mapping.get(obj.status, obj.status)


class TaskSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(read_only=True)
    status_display = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ["id", "title", "description", "priority", "status", "status_display", "is_deleted", "created_at", "project"]
        read_only_fields = ("is_deleted", "created_at", "project")

    def get_status_display(self, obj):
        mapping = {
            'todo': 'В ожидании',
            'in_progress': 'В процессе',
            'done': 'Выполнено'
        }
        return mapping.get(obj.status, obj.status)

    def validate_priority(self, value):
        if not (1 <= int(value) <= 5):
            raise serializers.ValidationError("priority must be between 1 and 5")
        return value

    def validate(self, data):
        title = data.get('title', None)
        project = self.instance.project if self.instance else self.context.get('project') if self.context.get('project') else None
        if title and project:
            qs = Task.objects.filter(project=project, title=title, is_deleted=False)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError({'title': 'Task title must be unique within the project'})
        return data

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep["title"] = instance.title.capitalize()
        rep["status_display"] = self.get_status_display(instance)
        return rep


class ProjectSerializer(serializers.ModelSerializer):
    owner = CustomUserSerializer(read_only=True)
    tasks = TaskNestedSerializer(many=True, read_only=True) 
    tasks_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = ["id", "title", "description", "owner", "updated_at", "is_deleted", "tasks_count", "tasks"]

    def get_tasks_count(self, obj):
        return obj.task_set.filter(is_deleted=False).count()

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep["title"] = instance.title.capitalize()
        return rep
