# api/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api import views as api_views

router = DefaultRouter()

router.register(r'farmers', api_views.FarmerViewSet)
router.register(r'expenses', api_views.ExpenseViewSet)
router.register(r'incomes', api_views.IncomeViewSet)
router.register(r'assets', api_views.AssetViewSet)
router.register(r'liabilities', api_views.LiabilityViewSet)
router.register(r'warehouse', api_views.WarehouseViewSet)
router.register(r'buyers', api_views.BuyersViewSet)
router.register(r'sales_orders', api_views.SaleslogisticsViewSet)
router.register(r'shipments', api_views.ShipmentViewSet)
router.register(r'supervisors', api_views.SupervisorViewSet)
router.register(r'products', api_views.ProductsViewSet)
router.register(r'tasks', api_views.TasksViewSet)
router.register(r'rcn_orders', api_views.RcncalculatorViewSet)
router.register(r'user_profiles', api_views.UserprofileViewSet)
router.register(r'processors', api_views.ProcessorViewSet)
router.register(r'allocations', api_views.AllocationViewSet)
router.register(r'reports', api_views.ReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('login/', api_views.AuthView.as_view(), name='api-login'),
    path('logout/', api_views.LogoutView.as_view(), name='api-logout'),
]