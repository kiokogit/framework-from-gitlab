from django.db import models

from shared_utils.models import ParcelInstanceModel


class ParcelFailedValidationActions(models.Model):
	parcel = models.ForeignKey(ParcelInstanceModel, related_name='logs', on_delete=models.DO_NOTHING, blank=True, null=True)    
	logged_in_user = models.CharField(max_length=255, null=True, blank=True)
	configs_used = models.JSONField(null=True, blank=True)
	status = models.CharField(choices=[("PASS", "PASS"), ("FAIL", "FAIL")], max_length=100)
	result_message = models.TextField(blank=True, null=True)

"""CREATE FLAGGING HERE"""
    
