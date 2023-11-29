import requests
from django.shortcuts import render
from django.utils.deprecation import MiddlewareMixin
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from parcel_history.create_serializers import CreateParcelHistoryPageSerializer
from parcel_history.model_serializers import ParcelHistorySerializer
from parcel_history.models import ParcelHistoryModel


# Create your views here.

class ParcelHistoryPageView(APIView):
	permission_classes = (AllowAny,)

	def post(self, request):
		"""request is received with process name"""
		serializer = CreateParcelHistoryPageSerializer(
			data=request.data
		)
		if serializer.is_valid():
			serializer.save()
		else:
			print(serializer.errors)
			return Response(status=400)
		return Response(status=201)

	def get(self, request):
		"""get parcel history using parcel number"""
		if request.query_params.get('parcel_number', None) in ['', None]:
			return Response(status=400)

		parcel_history = ParcelHistoryModel.objects.filter(
			parcel__parcel_number=request.query_params.get('parcel_number')
		).first()
		if not parcel_history:
			return Response(status=204)

		return Response(ParcelHistorySerializer(
			instance=parcel_history,
			many=False
		).data, status=200)


	def process_response(self, request, response):
		pass
