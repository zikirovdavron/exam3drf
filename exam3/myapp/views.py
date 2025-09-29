from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from .models import CustomUser, Project, Task
from .serializers import CustomUserSerializer, ProjectSerializer, TaskSerializer
from .pagination import DefaultPagination
from .filter import filter_project, filter_task


def get_authenticated_user(request):
    user_id = request.session.get("user_id")
    if user_id:
        return get_object_or_404(CustomUser, id=user_id)
    username = request.headers.get('X-Username') or request.data.get('username') or request.GET.get('username')
    password = request.headers.get('X-Password') or request.data.get('password') or request.GET.get('password')
    if username and password:
        try:
            return CustomUser.objects.get(username=username, password=password)
        except CustomUser.DoesNotExist:
            return None
    return None


@api_view(["POST"])
def register(request):
    serializer = CustomUserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
def login(request):
    username = request.data.get("username")
    password = request.data.get("password")
    try:
        user = CustomUser.objects.get(username=username, password=password)
        request.session["user_id"] = user.id
        return Response({"message": "Login successful"}, status=status.HTTP_200_OK)
    except CustomUser.DoesNotExist:
        return Response({"message": "Invalid username or password"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(["POST"])
def logout(request):
    request.session.flush()
    return Response({"message": "Logged out"}, status=status.HTTP_200_OK)


@api_view(["GET", "POST"])
def project_list_create(request):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == "GET":
        projects = Project.objects.filter(owner=user, is_deleted=False)
        projects = filter_project(projects, request.GET)
        paginator = DefaultPagination()
        pg_queryset = paginator.paginate_queryset(projects, request)
        serializer = ProjectSerializer(pg_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "POST":
        serializer = ProjectSerializer(data=request.data, context={'request': request})
        try:
            if serializer.is_valid():
                serializer.save(owner=user)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValidationError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def project_detail(request, pk):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    project = get_object_or_404(Project, id=pk)
    if project.owner != user:
        return Response({"message": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    if request.method == "GET":
        queryset = Project.objects.filter(id=pk, owner=user)
        queryset = filter_project(queryset, request.GET)
        paginator = DefaultPagination()
        pg_queryset = paginator.paginate_queryset(queryset, request)
        serializer = ProjectSerializer(pg_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "PUT":
        serializer = ProjectSerializer(project, data=request.data, partial=True, context={'request': request})
        try:
            if serializer.is_valid():
                serializer.save(owner=user)
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValidationError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        project.delete()
        return Response({"message": "Project soft-deleted"}, status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
def project_restore(request, pk):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    project = get_object_or_404(Project, pk=pk)
    if project.owner != user:
        return Response({"message": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    project.restore()
    return Response({"message": "Project restored"})


@api_view(["GET", "POST"])
def task_list_create(request, project_id):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    project = get_object_or_404(Project, id=project_id)
    if project.owner != user:
        return Response({"message": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    if request.method == "GET":
        tasks = Task.objects.filter(project=project, is_deleted=False)
        tasks = filter_task(tasks, request.GET)
        paginator = DefaultPagination()
        pg_queryset = paginator.paginate_queryset(tasks, request)
        serializer = TaskSerializer(pg_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "POST":
        serializer = TaskSerializer(data=request.data, context={'project': project})
        try:
            if serializer.is_valid():
                serializer.save(project=project)
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValidationError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
def task_detail(request, project_id, pk):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    project = get_object_or_404(Project, id=project_id)
    if project.owner != user:
        return Response({"message": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

    task = get_object_or_404(Task, id=pk, project=project)

    if request.method == "GET":
        queryset = Task.objects.filter(id=pk, project=project)
        queryset = filter_task(queryset, request.GET)
        paginator = DefaultPagination()
        pg_queryset = paginator.paginate_queryset(queryset, request)
        serializer = TaskSerializer(pg_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "PUT":
        serializer = TaskSerializer(task, data=request.data, partial=True, context={'project': project})
        try:
            if serializer.is_valid():
                serializer.save(project=project)
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValidationError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        task.delete()
        return Response({"message": "Task soft-deleted"}, status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
def task_restore(request, pk):
    user = get_authenticated_user(request)
    if not user:
        return Response({"message": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)
    task = get_object_or_404(Task, pk=pk)
    if task.project.owner != user:
        return Response({"message": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
    task.restore()
    return Response({"message": "Task restored"})
