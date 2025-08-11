from django.contrib import admin
from django.http import FileResponse, HttpResponse
from django.urls import path
from django.template.response import TemplateResponse
from django.conf import settings
from .models import NustomBackupTrigger
import datetime
import shutil
import os

@admin.register(NustomBackupTrigger)
class BackupAdmin(admin.ModelAdmin):
    change_list_template = "admin/backup_try/download_backup.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('backup-now/', self.admin_site.admin_view(self.backup_now), name="backup-now"),
        ]
        return custom_urls + urls

    def backup_now(self, request):
        if request.method == "POST":
            db_path = settings.DATABASES['default']['NAME']
            date = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
            backup_dir = os.path.join(settings.BASE_DIR, 'backups')
            os.makedirs(backup_dir, exist_ok=True)
            backup_path = os.path.join(backup_dir, f"sqlite_backup_{date}.sqlite3")

            shutil.copy(db_path, backup_path)

            return FileResponse(
                open(backup_path, 'rb'),
                as_attachment=True,
                filename=f"sqlite_backup_{date}.sqlite3"
            )

        return HttpResponse("Invalid request", status=400)