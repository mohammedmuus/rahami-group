
import os
from django.core.asgi import get_asgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rahamigroup.user_profile')
application = get_asgi_application()
