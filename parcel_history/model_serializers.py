from rest_framework import serializers

from parcel_history.models import HistoryPageModel, ParcelHistoryModel


class ParcelHistoryPagesListSerializer(serializers.ModelSerializer):

	class Meta:
		model = HistoryPageModel
		exclude = ['history_instance']


class ParcelHistorySerializer(serializers.ModelSerializer):
	parcel_number = serializers.SerializerMethodField(read_only=True)
	history_pages = serializers.SerializerMethodField(read_only=True)

	class Meta:
		model = ParcelHistoryModel
		fields = ['parcel_number', 'history_pages']

	@staticmethod
	def get_parcel_number(obj):
		return obj.parcel.parcel_number

	@staticmethod
	def get_history_pages(obj):
		return ParcelHistoryPagesListSerializer(
			instance=obj.history_pages.all(),
			many=True
		).data or []

