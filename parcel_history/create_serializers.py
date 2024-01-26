from rest_framework import serializers

from parcel_history import models
from parcel_history.models import ParcelHistoryModel
from shared_utils.models import ParcelInstanceModel


class CreateParcelHistoryPageSerializer(serializers.Serializer):
	process_name = serializers.CharField(allow_blank=True, allow_null=True, required=False)
	department = serializers.CharField(allow_blank=True, allow_null=True)
	parcel_status_before_action = serializers.DictField(allow_empty=True, allow_null=True)
	parcel_status_after_action = serializers.DictField(allow_empty=True, allow_null=True)
	parcel_expected_changes_level = serializers.CharField(allow_blank=True, allow_null=True)
	parcel_number = serializers.CharField(allow_blank=True, allow_null=True)
	process_reference_number = serializers.CharField(allow_blank=True, allow_null=True, required=False)
	event_name = serializers.CharField(allow_blank=True, allow_null=True)
	actor = serializers.CharField(allow_blank=True, allow_null=True, required=False)
	actor_roles = serializers.ListField(allow_empty=True, allow_null=True, required=False)

	def validate(self, attrs):
		# get actor
		return attrs

	def create(self, validated_data):
		# create parcel if does not exist
		parcel_number = validated_data.pop('parcel_number')
		parcel, created = ParcelInstanceModel.objects.get_or_create(parcel_number=parcel_number)
		parcel_history_instance, created = ParcelHistoryModel.objects.get_or_create(parcel=parcel)

		models.HistoryPageModel.objects.create(
			history_instance=parcel_history_instance,
			**validated_data
		)
		return validated_data


