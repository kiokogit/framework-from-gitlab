from django.shortcuts import render

# Create your views here.

from django.forms import ModelForm
from validate_transaction import models

class ProcessForm(ModelForm):

	class Meta:
		model = models.ProcessDetails
		fields = ["process_name", "linkage_process_name", "department"]


class ProcessParcelConditionsForm(ModelForm):

	class Meta:
		model = models.ProcessParcelConditions
		fields = ["process"]


class SurveyConditionsForm(ModelForm):

	class Meta:
		model = models.ParcelConditionsSurvey
		fields = ["parcel_condition", "should_have_status", "should_have_children", "should_have_active_children", "should_exist", "should_have_boundary_type"]


class RegistrationConditionsForm(ModelForm):

	class Meta:
		model = models.ParcelConditionsRegistration
		fields = [
			"should_exist",
			"should_have_status",
			"parcel_condition",
			"should_have_active_register",
			"should_have_register_nature_of_title",
			"should_have_active_ownership",
			"can_have_encumbrances",
			"allowed_encumbrances",
			"can_have_inhibitions",
			"allowed_inhibitions"
		]

