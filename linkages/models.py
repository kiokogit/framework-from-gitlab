from django.contrib.postgres.fields import JSONField
from django.db import models
from shared_utils import models as shared_models
# Create your models here.


class LinkageApplicationModel(shared_models.BaseModel):
	reference_number = models.CharField(max_length=255, blank=True, null=True)
	process_id = models.CharField(max_length=255, blank=True, null=True)
	process_name = models.CharField(max_length=255, blank=True, null=True)
	department = models.CharField(max_length=255, blank=True, null=True)

	linkage_status = models.CharField(max_length=255, blank=True, null=True)


class LinkageParcelsModel(shared_models.BaseModel):
	parcel = models.ForeignKey(shared_models.ParcelInstanceModel, related_name='linkage_applications', on_delete=models.DO_NOTHING, blank=True, null=True)
	linkage = models.ForeignKey(LinkageApplicationModel, related_name='linkage_parcels', on_delete=models.DO_NOTHING, blank=True, null=True)


class LinkageProcessActorsModel(shared_models.BaseModel):
	linked_process = models.ForeignKey(LinkageApplicationModel, related_name='linkage_process_actors', on_delete=models.DO_NOTHING, blank=True, null=True)
	actor_id = models.CharField(max_length=255, blank=True, null=True)
	actor_role = models.CharField(max_length=255, blank=True, null=True)
	date_acted = models.DateTimeField(blank=True, null=True)
	is_active = models.BooleanField(default=True, help_text='Changes if actor role has been reassigned to another user,'
	                                                        'and creates a new actor')


class LinkageProcessEffectsModel(shared_models.BaseModel):
	linked_process = models.ForeignKey(LinkageApplicationModel, related_name='process_effects', on_delete=models.DO_NOTHING, blank=True, null=True)
	description = models.TextField(blank=True, null=True, help_text='what the process does to the parcel. eg: issues '
	                                                                'new certificate, subdivides land')
	relevant_json_data = JSONField(blank=True, null=True, help_text='eg: land value, stamp duty amount, subdivided '
	                                                                'children, title re-issued')

