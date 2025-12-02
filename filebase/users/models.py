from datetime import datetime
from django.conf import settings
from django.db import models
from django.utils import timezone
from django.dispatch import receiver
import os

def file_path_generator(instance, filename):
    return f'uploads/{instance.owner.id}/{instance.upload_at.strftime("%Y%m%d%H%M%S%f")}'

# Create your models here.
class UserUploadedFile(models.Model):
    virtual_path = models.CharField(max_length=255, null=False, blank=False, unique=True)
    physical_file = models.FileField(upload_to=file_path_generator, null=False, blank=False)
    upload_at = models.DateTimeField(null=False, blank=False, default=timezone.now)
    size = models.BigIntegerField(null=False, blank=False)
    type = models.CharField(max_length=64, null=False, blank=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f'virtual_path: { self.virtual_path }, physical_file: { self.physical_file }, upload_at: { self.upload_at }, size: { self.size }, type: { self.type }, owner: { self.owner }'

@receiver(models.signals.post_delete, sender=UserUploadedFile)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    if instance.physical_file:
        if os.path.isfile(instance.physical_file.path):
            os.remove(instance.physical_file.path)