from django.db import models

from linkages.models import LinkageApplicationModel

# Create your models here.

class AssignedOfficers():
    process = models.ForeignKey(LinkageApplicationModel, related_name='officers', blank=True, null=True, on_delete=models.DO_NOTHING)
    actor_id = models.CharField(max_length=255, blank=True, null=True)
    actor_static_details = models.JSONField(blank=True, null=True)
    actor_role = models.CharField(max_length=255, blank=True, null=True)
    