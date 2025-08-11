# api/views.py
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.authtoken.models import Token
from rest_framework import status
from django.contrib.auth import authenticate
from django.contrib.auth.models import Group

# Models
from farmers_traceability.models import Farmer
from finance.models import Expense, Liability, Asset, Income
from warehouse.models import Warehouse
from buyers.models import Buyer
from sales_logistics.models import Order, Shipment
from processor_allocation.models import Allocation, Supervisor, EnhancedAllocation
from products.models import Product
from tasks.models import Task
from rcn.models import RCNOrder
from user_profile.models import UserProfile, Module
from processors.models import Processor
from reports.models import ReportLog

# Serializers
from .serializers import (
    FarmerSerializer,
    WarehouseSerializer,
    BuyersSerializer,
    SaleslogisticsSerializer,
    SupervisorSerializer,  # Updated from ProcessorallocationSerializer
    ProductsSerializer,
    TasksSerializer,
    RcncalculatorSerializer,
    UserprofileSerializer,
    ProcessorSerializer,
    AllocationSerializer,
    EnhancedAllocationSerializer,
    ReportSerializer,
    OrderSerializer,
    ShipmentSerializer,
    AssetSerializer,
    LiabilitySerializer,
    ExpenseSerializer,
    IncomeSerializer,
    ModuleSerializer
)
# Permissions
class IsInGroup(BasePermission):
    def __init__(self, group_names):
        self.group_names = group_names

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            (request.user.groups.filter(name__in=self.group_names).exists() or request.user.is_superuser)
        )

# ViewSets
class FarmerViewSet(ModelViewSet):
    queryset = Farmer.objects.all()
    serializer_class = FarmerSerializer
    permission_classes = [IsAuthenticated, IsInGroup(['admin', 'finance', 'data_entry', 'sales', 'warehouse'])]

# Finance API ViewSets
class ExpenseViewSet(ModelViewSet):
    queryset = Expense.objects.all().order_by("-date")
    serializer_class = ExpenseSerializer

class IncomeViewSet(ModelViewSet):
    queryset = Income.objects.all().order_by("-date")
    serializer_class = IncomeSerializer

class AssetViewSet(ModelViewSet):
    queryset = Asset.objects.all().order_by("-purchase_date")
    serializer_class = AssetSerializer

class LiabilityViewSet(ModelViewSet):
    queryset = Liability.objects.all().order_by("-due_date")
    serializer_class = LiabilitySerializer

class WarehouseViewSet(ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer

class BuyersViewSet(ModelViewSet):
    queryset = Buyer.objects.all()
    serializer_class = BuyersSerializer

class SaleslogisticsViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = SaleslogisticsSerializer

class ShipmentViewSet(ModelViewSet):
    queryset = Shipment.objects.all()
    serializer_class = SaleslogisticsSerializer

class SupervisorViewSet(ModelViewSet):
    queryset = Supervisor.objects.all()
    serializer_class =  SupervisorSerializer

class EnhancedAllocationViewSet(ModelViewSet):
    queryset = EnhancedAllocation.objects.all()
    serializer_class = EnhancedAllocationSerializer

class ProductsViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductsSerializer

class TasksViewSet(ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TasksSerializer
    permission_classes = [IsAuthenticated, IsInGroup(['admin', 'finance'])]

class RcncalculatorViewSet(ModelViewSet):
    queryset = RCNOrder.objects.all()
    serializer_class = RcncalculatorSerializer

class UserprofileViewSet(ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserprofileSerializer

class ProcessorViewSet(ModelViewSet):
    queryset = Processor.objects.all()
    serializer_class = ProcessorSerializer
    permission_classes = [IsAuthenticated, IsInGroup(['admin', 'finance', 'data_entry', 'sales', 'warehouse'])]

class AllocationViewSet(ModelViewSet):
    queryset = Allocation.objects.all()
    serializer_class = AllocationSerializer
    permission_classes = [IsAuthenticated, IsInGroup(['admin', 'finance', 'data_entry', 'sales', 'warehouse'])]

class ReportViewSet(ModelViewSet):
    queryset = ReportLog.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated, IsInGroup(['admin', 'finance', 'data_entry', 'sales', 'warehouse'])]

# Auth Views
class AuthView(APIView):
    authentication_classes = []  # disable default auth
    permission_classes = []  # allow unauthenticated

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        # ✅ Remove request from authenticate
        user = authenticate(username=username, password=password)
        if user and user.is_active:
            token, _ = Token.objects.get_or_create(user=user)
            groups = list(user.groups.values_list('name', flat=True))
            return Response({
                'token': token.key,
                'username': user.username,
                'role': groups[0] if groups else 'none'
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request.user.auth_token.delete()
        return Response({'success': 'Logged out successfully'}, status=status.HTTP_200_OK)