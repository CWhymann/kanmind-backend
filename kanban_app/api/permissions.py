from rest_framework import permissions


class IsBoardOwner(permissions.BasePermission):
    """Allow access only to the owner of the board."""

    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsTaskOwner(permissions.BasePermission):
    """Allow access only to the owner of the board the task belongs to."""

    def has_object_permission(self, request, view, obj):
        return obj.board.owner == request.user


class IsCommentOwner(permissions.BasePermission):
    """Allow access only to the owner of the board the comment belongs to."""

    def has_object_permission(self, request, view, obj):
        return obj.task.board.owner == request.user