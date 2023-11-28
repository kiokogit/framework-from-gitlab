from rest_framework import serializers

from parcel_history import models
from parcel_history.models import ParcelHistoryModel
from shared_utils.models import ParcelInstanceModel


class CreateParcelHistoryPageSerializer(serializers.Serializer):
	process_name = serializers.CharField()
	department = serializers.CharField()

	def validate(self, attrs):
		return attrs

	def create(self, validated_data):
		# create parcel if does not exist
		created, parcel = ParcelInstanceModel.objects.get_or_create(parcel_number=validated_data['parcel_number'])
		created, parcel_history_instance = ParcelHistoryModel.objects.get_or_create(parcel=parcel)

		models.HistoryPageModel.objects.create(
			history_instance=parcel_history_instance,
			**validated_data
		)


