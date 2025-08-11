from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('', include('main.urls')),
    path('processors/', include(('processors.urls', 'processors'), namespace='processors')),
    path('dashboard/', include('dashboard.urls')),
    path('processor_allocation/', include(('processor_allocation.urls', 'process_allocation'), namespace='process_allocation')),
    path('finance/', include(('finance.urls', 'finance'), namespace='finance')),
    path("buyers/", include(("buyers.urls", "buyers"), namespace="buyers")),
    path('sales_logistics/', include(('sales_logistics.urls', 'sales_logistics'), namespace='sales_logistics')),
    path("farmers/", include(("farmers_traceability.urls", "farmers"), namespace="farmers")),
    path("warehouse/", include(("warehouse.urls", "warehouse"), namespace="warehouse")),
    path("reports/", include(("reports.urls", "reports"), namespace="reports")),
    path("tasks/", include(("tasks.urls", "tasks"), namespace="tasks")),
    path("user_profile/", include(("user_profile.urls", "user_profile"), namespace="user_profile")),

    path("products/", include(("products.urls", "products"), namespace="products")),
    path("rcn/", include(("rcn.urls", "rcn"), namespace="rcn")),
    path('frm/', include('frm.urls', namespace='frm')),
    ]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(
        '/lovable-uploads/',
        document_root=settings.BASE_DIR / "static/landing_page/lovable-uploads"
    )