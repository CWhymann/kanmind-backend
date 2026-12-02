from rest_framework import permissions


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