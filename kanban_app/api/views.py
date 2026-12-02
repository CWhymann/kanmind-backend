from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from kanban_app.models import Board, Comment, Task

from .permissions import IsBoardOwner, IsCommentOwner, IsTaskOwner
from .serializers import (
    BoardSerializer,
    BoardDetailSerializer,
    BoardUpdateSerializer,
    CommentSerializer,
    TaskSerializer,
    TaskUpdateSerializer,
)


class BoardViewSet(viewsets.ModelViewSet):
    """ViewSet for managing boards."""

    permission_classes = [permissions.IsAuthenticated, IsBoardOwner]

    def get_queryset(self):
        """Return boards based on action."""
        user = self.request.user
        if self.action == 'list':
            return Board.objects.filter(
                Q(owner=user) | Q(members=user)
            ).distinct()
        return Board.objects.all()

    def get_serializer_class(self):
        """Return the appropriate serializer based on the action."""
        if self.action == 'retrieve':
            return BoardDetailSerializer
        if self.action in ['update', 'partial_update']:
            return BoardUpdateSerializer
        return BoardSerializer

    def perform_create(self, serializer):
        """Set the owner to the current user upon creation."""
        serializer.save(owner=self.request.user)


class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for managing tasks."""

    permission_classes = [permissions.IsAuthenticated, IsTaskOwner]

    def get_queryset(self):
        """Return tasks based on action."""
        user = self.request.user
        if self.action == 'list':
            return Task.objects.filter(
                Q(board__owner=user) | Q(board__members=user)
            ).distinct()
        return Task.objects.all()

    def get_serializer_class(self):
        """Return the appropriate serializer based on the action."""
        if self.action in ['update', 'partial_update']:
            return TaskUpdateSerializer
        return TaskSerializer

    def perform_create(self, serializer):
        """Check board permissions and existence upon creation."""
        board_id = self.request.data.get('board')
        board = get_object_or_404(Board, id=board_id)
        user = self.request.user
        if board.owner != user and user not in board.members.all():
            raise PermissionDenied("You are not a member of this board.")
        serializer.save(board=board)

    @action(detail=False, methods=["get"], url_path="assigned-to-me")
    def assigned_to_me(self, request):
        """Return tasks assigned to the authenticated user."""
        tasks = Task.objects.filter(assigned_to=request.user)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="reviewing")
    def reviewing(self, request):
        """Return tasks where the authenticated user is the reviewer."""
        tasks = Task.objects.filter(reviewer=request.user)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing comments."""

    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated, IsCommentOwner]

    def get_queryset(self):
        """Return comments based on action."""
        task_id = self.kwargs.get("task_id")
        if self.action == 'list':
            user = self.request.user
            return Comment.objects.filter(
                Q(task_id=task_id) & (Q(task__board__owner=user) | Q(task__board__members=user))
            ).distinct()
        return Comment.objects.filter(task_id=task_id)

    def perform_create(self, serializer):
        """Set the author and task upon creation, enforcing board membership."""
        task_id = self.kwargs.get("task_id")
        task = get_object_or_404(Task, id=task_id)
        user = self.request.user
        if task.board.owner != user and user not in task.board.members.all():
            raise PermissionDenied("You are not a member of this board.")
        serializer.save(author=self.request.user, task=task)