from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permiso personalizado para permitir solo a mi
    """
    
    def has_object_permission(self, request, view, obj):
        # Los permisos de lectura son permitidos para cualquier request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # permiso del item
        return obj.created_by == request.user