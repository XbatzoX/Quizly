from rest_framework.permissions import BasePermission

class IsQuizOwner(BasePermission):
    """Allows access only to the owner of the requested quiz."""

    message = "Access denied - quiz does not belong to the user."

    def has_object_permission(self, request, view, obj):
        """Checks whether the requesting user is the owner of the quiz object."""
        return obj.user == request.user