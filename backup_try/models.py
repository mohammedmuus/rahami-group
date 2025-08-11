from django.db import models

class NustomBackupTrigger(models.Model):
    name = models.CharField(max_length=100, default="⬇ Download SQLite Backup", editable=False)

    class Meta:
        managed = True
        verbose_name = "⬇ Download SQLite Backup"
        verbose_name_plural = "⬇ Download SQLite Backup"

    def __str__(self):
        return self.name