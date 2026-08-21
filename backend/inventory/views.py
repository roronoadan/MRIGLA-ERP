from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from .models import StockMovement
from .serializers import StockMovementSerializer

# We use GenericViewSet with only Create and List/Retrieve mixins. 
# We explicitly do NOT include Update or Destroy mixins to preserve the audit trail.
class StockMovementViewSet(mixins.CreateModelMixin,
                           mixins.RetrieveModelMixin,
                           mixins.ListModelMixin,
                           viewsets.GenericViewSet):
    queryset = StockMovement.objects.all().order_by('-created_at')
    serializer_class = StockMovementSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        product_id = self.request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        return queryset
