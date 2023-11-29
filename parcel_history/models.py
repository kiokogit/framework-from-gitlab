from django.contrib.postgres.fields import ArrayField
from django.db import models
from shared_utils import models as shared_models
# Create your models here.


class ParcelHistoryModel(shared_models.BaseModel):
	parcel = models.OneToOneField(shared_models.ParcelInstanceModel, related_name='parcel_history', on_delete=models.DO_NOTHING)


class HistoryPageModel(shared_models.BaseModel):
	"""The logging of any activity performed on the parcel"""
	history_instance = models.ForeignKey(ParcelHistoryModel, related_name='history_pages', on_delete=models.DO_NOTHING, blank=True, null=True)
	'''store status as: Survey status, reg status, land admin status JSON'''
	parcel_status_before_action = models.JSONField(blank=True, null=True)
	parcel_status_after_action = models.JSONField(blank=True, null=True)
	'''file history to be departmental'''
	department = models.CharField(max_length=255, blank=True, null=True)
	process_name = models.CharField(max_length=255, blank=True, null=True)
	process_reference_number = models.CharField(max_length=255, blank=True, null=True)
	'''approval of application or valuation or application creation etc with actor ID'''
	event_name = models.CharField(max_length=255, blank=True, null=True)
	actor = models.CharField(max_length=255, blank=True, null=True)
	actor_roles = ArrayField(base_field=models.CharField(max_length=255, blank=False, null=False), blank=True, null=True)
	'''
	Parcel changes level: low if parcel status, validity, or use of parcel or ownership, remains the same. Only valuation or search events here
	, medium if parcel details as nature of title, ownership, changes, - Most Land Reg processes
	 high if parcel survey details change - including boundaries, area, - Most survey processes
	  critical if parcel validity, status changes, or parcel deleted  - Data changes
	  '''
	parcel_expected_changes_level = models.CharField(choices=[("LOW", "LOW"), ("MEDIUM", "MEDIUM"), ("HIGH", "HIGH"), ("CRITICAL", "CRITICAL")], max_length=255, blank=True, null=True)
	parcel_resultant_changes_level = models.CharField(choices=[("LOW", "LOW"), ("MEDIUM", "MEDIUM"), ("HIGH", "HIGH"), ("CRITICAL", "CRITICAL")], max_length=255, blank=True, null=True)
	parcel_changes = models.JSONField(blank=True, null=True)
	'''create pages relationships'''
	related_to_page = models.ForeignKey('self', related_name='parent_page', on_delete=models.DO_NOTHING, blank=True, null=True)


class HistoryPageDocuments(shared_models.BaseModel):
	"""for application documents, valuation certificates, new titles"""
	history_page = models.ForeignKey(HistoryPageModel, related_name='page_documents', on_delete=models.DO_NOTHING)
	document_id = models.CharField(max_length=255, blank=True, null=True)
	document_name = models.CharField(max_length=255, blank=True, null=True)



