from rest_framework import permissions
from rest_framework.generics import get_object_or_404
from kanban_app.models import Task


class IsBoardMemberForTaskComments(permissions.BasePermission):
    """For comment list/create: the task must exist and the user must be a board member."""

    def has_permission(self, request, view):
        if view.action not in ('list', 'create'):
            return True
        task_id = view.kwargs.get("task_id")
        task = get_object_or_404(Task, id=task_id)
        user = request.user
        return task.board.owner == user or user in task.board.members.all()

class IsBoardOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS or request.method == 'PATCH':
            return obj.owner == request.user or request.user in obj.members.all()
        return obj.owner == request.user


class IsTaskOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.board.owner == request.user or request.user in obj.board.members.all()


class IsCommentOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method == 'DELETE':
            return obj.author == request.user
        return obj.task.board.owner == request.user or request.user in obj.task.board.members.all()