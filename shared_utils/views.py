
from django.urls import resolve
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.apps import apps
from rest_framework.response import Response
from rest_framework.views import APIView

from parcel_history.models import HistoryLoggerModel
from shared_utils.model_serialziers import LogsListSerializer


@receiver(post_save, sender=apps.get_model('parcel_history', 'ParcelHistoryModel'))
def handle_application_changes(sender, instance, created, **kwargs):

    if created:
        log_message = f'Parcel History File Opened'
    else:
        previous_instance = sender.objects.get(pk=instance.pk)

        log_message = f'Parcel updated. Previous State: {previous_instance.__dict__}, Current State: {instance.__dict__}, '

    HistoryLoggerModel.objects.create(parcel_number=instance.parcel.parcel_number, log_message=log_message)


@receiver(post_save, sender=apps.get_model('parcel_history', 'HistoryPageModel'))
def handle_application_changes(sender, instance, created, **kwargs):

    if created:
        log_message = f'{instance.department} - {instance.process_name} - {instance.event_name}'
    else:
        previous_instance = sender.objects.get(pk=instance.pk)

        log_message = f'Parcel updated, Previous State: {previous_instance.__dict__}, Current State: {instance.__dict__},'

    HistoryLoggerModel.objects.create(
        event_logged=instance,
        parcel_number=instance.history_instance.parcel.parcel_number.upper(),
        log_message=log_message
    )


class FetchLogs(APIView):

    def get(self, request):
        query_set = HistoryLoggerModel.objects.all()
        parcel_number = request.query_params.get('parcel_number', None)
        department = request.query_params.get('department', None)
        from_date = request.query_params.get('from', None)
        to_date = request.query_params.get('to', None)
        event_search = request.query_params.get('event', None)

        if department:
            query_set = query_set.filter(event_logged__department=department)
        if from_date:
            query_set = query_set.filter(date_created__gte=from_date)
        if to_date:
            query_set = query_set.filter(date_created__lte=to_date)
        if event_search:
            query_set = query_set.filter(event_logged__event_name__icontains=event_search)
        if parcel_number:
            query_set = query_set.filter(parcel_number=parcel_number.upper())
        data = LogsListSerializer(query_set, many=True, context={'parcel_count': 'many'}).data

        return Response(data)
