from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Item
from .serializers import ItemSerializer, UserSerializer
from .permissions import IsOwnerOrReadOnly
import logging

logger = logging.getLogger('items')

class ItemListCreateView(generics.ListCreateAPIView):
    serializer_class = ItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = Item.objects.all()
        
        # Filtros opcionales
        category = self.request.query_params.get('category', None)
        available = self.request.query_params.get('available', None)
        search = self.request.query_params.get('search', None)
        
        if category:
            queryset = queryset.filter(category=category)
        if available is not None:
            queryset = queryset.filter(is_available=available.lower() == 'true')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
        logger.info(f"Item creado por usuario: {self.request.user.username}")

class ItemDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    
    def perform_update(self, serializer):
        serializer.save()
        logger.info(f"Item {self.get_object().id} actualizado por usuario: {self.request.user.username}")
    
    def perform_destroy(self, instance):
        instance_id = instance.id
        instance.delete()
        logger.info(f"Item {instance_id} eliminado por usuario: {self.request.user.username}")

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def create_user(request):
    """
    Endpoint para crear nuevos usuarios
    """
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = User.objects.create_user(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password'],
            email=serializer.validated_data.get('email', '')
        )
        logger.info(f"Usuario creado: {user.username}")
        return Response({
            'message': 'Usuario creado exitosamente',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'error': {
            'code': status.HTTP_400_BAD_REQUEST,
            'message': 'Error en la creación del usuario',
            'details': serializer.errors
        }
    }, status=status.HTTP_400_BAD_REQUEST)