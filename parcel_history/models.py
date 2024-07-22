from django.contrib.postgres.fields import ArrayField
from django.db import models

from shared_utils.models import ParcelInstanceModel


class ParcelActivityLogs(models.Model):
	parcel = models.ForeignKey(ParcelInstanceModel, related_name='activity_logs', on_delete=models.DO_NOTHING, blank=True, null=True)
	"""IP address, user-id, in the format of 'irn_data:uuid/advocate/12.213.21.21/Monday12th/ingestion', req_data:{} """
	data = models.JSONField()
    
