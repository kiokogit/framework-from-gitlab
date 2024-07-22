from django.db import models
from shared_utils import models as shared_models
# Create your models here.


class LinkageApplicationModel(shared_models.BaseModel):
	reference_number = models.CharField(max_length=255, blank=True, null=True)
	request_id = models.CharField(max_length=255, blank=True, null=True)
	process_name = models.CharField(max_length=255, blank=True, null=True)
	department = models.CharField(max_length=255, blank=True, null=True)

	application_status = models.CharField(max_length=255, default="ONGOING")
	data = models.JSONField(blank=True, null=True, help_text='For: process subnames, etc')


	# def save(self, instance):
	# 	"""Trigger Other actions, including actor actions, and parcel activity"""
	# 	return super.save()


class LinkageParcelsModel(shared_models.BaseModel):
	parcel = models.ForeignKey(shared_models.ParcelInstanceModel, related_name='linked_applications', on_delete=models.DO_NOTHING, blank=True, null=True)
	linkage = models.ForeignKey(LinkageApplicationModel, related_name='parcels', on_delete=models.DO_NOTHING, blank=True, null=True)


class LinkageProcessEffectsModel(shared_models.BaseModel):
	linked_process = models.ForeignKey(LinkageApplicationModel, related_name='process_updates', on_delete=models.DO_NOTHING, blank=True, null=True)
	description = models.CharField(max_length=255, blank=True, null=True, help_text='Approval, creation, etc')
	actor_id = models.CharField(max_length=255, blank=True, null=True)
	actor_static_details = models.JSONField(blank=True, null=True)
	data = models.JSONField(blank=True, null=True, help_text='eg: land value, stamp duty amount, entries revoked')

