
from django.urls import resolve
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.apps import apps
from rest_framework.response import Response
from rest_framework.views import APIView

from shared_utils.middleware import current_request
from shared_utils.model_serialziers import LogsListSerializer
from shared_utils.models import ClassicLoggerModel


@receiver(post_save, sender=apps.get_model('parcel_history', 'ParcelHistoryModel'))
def handle_application_changes(sender, instance, created, **kwargs):

    if created:
        log_message = f'Parcel History File Opened'
    else:
        previous_instance = sender.objects.get(pk=instance.pk)

        log_message = f'Parcel updated. Previous State: {previous_instance.__dict__}, Current State: {instance.__dict__}, '

    ClassicLoggerModel.objects.create(parcel_number=instance.parcel.parcel_number, log_message=log_message)


@receiver(post_save, sender=apps.get_model('parcel_history', 'HistoryPageModel'))
def handle_application_changes(sender, instance, created, **kwargs):

    if created:
        log_message = f'History Updated. Department: {instance.department} Process: {instance.process_name} event name: {instance.event_name} '
    else:
        previous_instance = sender.objects.get(pk=instance.pk)

        log_message = f'Parcel updated, Previous State: {previous_instance.__dict__}, Current State: {instance.__dict__}, '

    ClassicLoggerModel.objects.create(parcel_number=instance.history_instance.parcel.parcel_number.upper(), log_message=log_message)


class FetchLogs(APIView):

    def get(self, request):
        if request.query_params.get('parcel_number', None) not in ['', None]:
            serializer = LogsListSerializer(
                ClassicLoggerModel.objects.filter(parcel_number=request.query_params.get('parcel_number').upper()),
                many=True,
                context={'parcel_count': 1}
            )
            data = {request.query_params.get('parcel_number').upper(): serializer.data}
        else:
            data = LogsListSerializer(ClassicLoggerModel.objects.all(), many=True, context={'parcel_count': 'many'}).data

        return Response(data)
