from django.contrib.postgres.fields import ArrayField
from django.db import models
from shared_utils import models as shared_models

DEPARTMENTS = [
	('LAND_REGISTRATION', 'LAND_REGISTRATION'),
	('VALUATION', 'VALUATION'),
	('LAND_ADMINISTRATION', 'LAND_ADMINISTRATION'),
	('SURVEY', 'SURVEY'),
	('PHYSICAL_PLANNING', 'PHYSICAL_PLANNING')
]

BOUNDARY_TYPES = [
	("FIXED", "FIXED"),
	("GENERAL", "GENERAL"),
	("ANY", "ANY")
]

PARCEL_STATUS = [
	("ACTIVE", "ACTIVE"),
	("REVOKED", "REVOKED"),
	("TEMPORARILY_REVOKED", "TEMPORARILY_REVOKED"),
	("INACTIVE", "INACTIVE"),
	("INVALID", "INVALID")  # if status not required
]

BOOLEAN_TEXTS = [
	("YES", "YES"),
	("NO", "NO"),
	("INVALID", "INVALID")
]

NATURE_OF_TITLES = [
	("FREEHOLD", "FREEHOLD"),
	("LEASEHOLD", "LEASEHOLD"),
	("LONG_TERM_LEASE", "LONG_TERM_LEASE"),
	("SECTIONAL_PROPERTY", "SECTIONAL_PROPERTY"),
	("ANY", "ANY")
]

ENCUMBRANCES = [
	("CHARGE", "CHARGE"),
	("LONG_TERM_LEASE", "LONG_TERM_LEASE"),
	("SHORT_TERM_LEASE", "SHORT_TERM_LEASE"),
	("ANY", "ANY")
]

INHIBITIONS = [
	("INHIBITION_ORDER", "INHIBITION_ORDER"),
	("COURT_ORDER", "COURT_ORDER"),
	("ANY", "ANY")
]

class ProcessDetails(shared_models.BaseModel):
	process_name = models.CharField(null=False, max_length=250, blank=False)
	department = models.CharField(choices=DEPARTMENTS, null=False, blank=False, max_length=250)
	linkage_process_name = models.CharField(null=True, max_length=250, blank=True)

	# other details
	main_request_model_name = models.CharField(null=True, blank=True, max_length=255)


class ProcessParcelConditions(shared_models.BaseModel):
	process = models.ForeignKey(ProcessDetails, related_name='parcel_conditions', on_delete=models.CASCADE, blank=True, null=True)


class ParcelConditionsSurvey(shared_models.BaseModel):
	parcel_condition = models.OneToOneField(ProcessParcelConditions, related_name='survey', on_delete=models.CASCADE, blank=True, null=True)
	# parcel conditions
	should_exist = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="YES")
	should_have_status = models.CharField(default="ACTIVE", max_length=200, choices=PARCEL_STATUS)
	should_have_boundary_type = models.CharField(default="FIXED", choices=BOUNDARY_TYPES, max_length=100)
	should_have_children = models.CharField(default="NO", choices=BOOLEAN_TEXTS, max_length=100)
	should_have_active_children = models.CharField(choices=BOOLEAN_TEXTS, default="INVALID", null=True, max_length=100)


class ParcelConditionsRegistration(shared_models.BaseModel):
	parcel_condition = models.OneToOneField(ProcessParcelConditions, related_name='registration', on_delete=models.CASCADE, blank=True, null=True)

	# property conditions
	should_exist = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="YES")
	should_have_status = models.CharField(default="ACTIVE", max_length=200, choices=PARCEL_STATUS)

	# register
	should_have_active_register = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="YES")
	should_have_register_nature_of_title = models.CharField(choices=NATURE_OF_TITLES, max_length=100, default="ANY")
	should_have_active_ownership = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="YES")

	# encumbrances
	can_have_encumbrances = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="NO")
	allowed_encumbrances = ArrayField(base_field=models.CharField(choices=ENCUMBRANCES, max_length=100), null=True, blank=True)  # if yes

	# inhibitions, orders and courts
	can_have_inhibitions = models.CharField(choices=BOOLEAN_TEXTS, max_length=200, default="NO")
	allowed_inhibitions = ArrayField(base_field=models.CharField(choices=INHIBITIONS, max_length=100), null=True, blank=True)  # if yes





