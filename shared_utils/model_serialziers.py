from rest_framework import serializers

from shared_utils.models import ClassicLoggerModel


class LogsListSerializer(serializers.ModelSerializer):

	class Meta:
		model = ClassicLoggerModel
		fields = [
		]

	def to_representation(self, instance):
		if self.context['parcel_count'] == 1:
			return str(instance.date_modified) + ': ' + instance.log_message
		return str(instance.date_modified) + ': ' +instance.parcel_number + ' - ' + instance.log_message

