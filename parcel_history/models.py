from django.db import models
from shared_utils import models as shared_models
# Create your models here.


class ParcelHistoryModel(shared_models.BaseModel):
	parcel = models.OneToOneField(shared_models.ParcelInstanceModel, related_name='history_instances', on_delete=models.DO_NOTHING)


class HistoryPageModel(shared_models.BaseModel):
	history_instance = models.ForeignKey(ParcelHistoryModel, related_name='history_pages', on_delete=models.DO_NOTHING)
	department = models.CharField(max_length=255, blank=True, null=True)

	parcel_status_before_action = models.CharField(max_length=255, blank=True, null=True)
	parcel_status_after_action = models.CharField(max_length=255, blank=True, null=True)

	process_name = models.CharField(max_length=255, blank=True, null=True)
	event_name = models.CharField(max_length=255, blank=True, null=True)
	actor = models.CharField(max_length=255, blank=True, null=True)


class HistoryPageDocuments(shared_models.BaseModel):
	history_page = models.ForeignKey(HistoryPageModel, related_name='page_documents', on_delete=models.DO_NOTHING)
	document_id = models.CharField(max_length=255, blank=True, null=True)
	document_name = models.CharField(max_length=255, blank=True, null=True)



