from django.db import models

# Create your models here.


class BaseModel(models.Model):
	date_created = models.DateTimeField(auto_now_add=True)
	date_modified = models.DateTimeField(auto_now=True)
	date_deleted = models.DateTimeField(null=True, blank=True)
	is_deleted = models.BooleanField(default=False)


class ParcelInstanceModel(BaseModel):
	parcel_number = models.CharField(max_length=255, unique=True, blank=False, null=False, primary_key=True)


class ClassicLoggerModel(BaseModel):
	parcel_number = models.CharField(max_length=255, blank=True, null=True)
	log_message = models.TextField(blank=True, null=True)
