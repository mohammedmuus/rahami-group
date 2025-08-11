
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rahamigroup.user_profile')
application = get_wsgi_application()
