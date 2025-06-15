from datetime import timedelta, datetime

import requests
from django.conf import settings

from ardhi_framework.formatters import refine_user
from ardhi_framework.dispatch import MakeExternalCall

CACHE_EXP = timedelta(minutes=10)
CACHE = {'exp': datetime.now() + CACHE_EXP, 'user_ids': {}}

ACL_BASE_URL = settings.SERVICE_URLS['ACL_BASE_URL']
INVOICE_URL = settings.SERVICE_URLS['PAYMENT_SERVICE_URL']
NOTIFICATIONS_URL = settings.SERVICE_URLS['SHARED_SERVER_URL']
SHARED_SERVER_URL = settings.SERVICE_URLS['SHARED_SERVER_URL']
REGISTRATION_SERVICE = settings.SERVICE_URLS['REGISTRATION_SERVICE']


def check_authenticated(headers):
    url = ACL_BASE_URL + 'auth/' + 'status'
    return MakeExternalCall(method='GET', params={}, headers=headers, url=url).make_api_call()

def get_user_profile(user_id, headers):
    url = ACL_BASE_URL + 'accounts/userminiprofiledetails'
    params = {'userid': user_id}
    return MakeExternalCall(method='GET', params=params, headers=headers, url=url).make_api_call()

def get_document_details(doc_id, headers):
    url = SHARED_SERVER_URL + 'file-upload/document-detail'
    params = {'doc_id': doc_id}
    return MakeExternalCall(method='GET', params=params, headers=headers, url=url).make_api_call()

def registration_property_details(headers, property_number):
    url = settings.SERVICE_URLS['REGISTER_SERVICE'] + 'registration-generic/property-details/get_property_details'
    params = {'property_number': property_number}
    return MakeExternalCall(method='GET', params=params, headers=headers, url=url).make_api_call()

def survey_details(headers, parcel_number):
    url = settings.SERVICE_URLS['CADASTRE_SERVICE_URL'] + 'routing/property/status'
    params = { 'property_number': parcel_number }
    return MakeExternalCall(method='GET', params=params, headers=headers, url=url).make_api_call()

def get_parcel_invoices_status(parcel_number, invoice_status=None, page_size=5, headers=None, multiple_status=None):
    url = INVOICE_URL + 'invoicing'
    params = {
        'parcel_number': parcel_number,
        'invoice_status': invoice_status,
        'page_size': page_size,
        'multiple_status': multiple_status
    }
    return MakeExternalCall(method='GET', params=params, headers=headers, url=url).make_api_call()


def send_notification(message, user_id, process, task_id, notification_type, headers):
    url = settings.SERVICE_URLS['SHARED_SERVER_URL'] + 'notifications_system/add_notification'

    json = {
        'message': message,
        'user_id': user_id,
        'process': process,
        'task_id': task_id,
        'notification_type': notification_type
    }
    return MakeExternalCall(method='POST', data=json, headers=self.headers, url=url).make_api_call()

def send_bulk_notification(data, headers):

    url = settings.SERVICE_URLS['SHARED_SERVER_URL'] + 'notifications_system/add_bulk_notification'
    return MakeExternalCall(method='POST', data=data, headers=headers, url=url).make_api_call()


def get_users_by_role(role_name, headers, county_unit=None):
    url = ACL_BASE_URL + 'accounts/users-with-role'
    data = {'role_name': role_name, 'county_unit': county_unit}
    return MakeExternalCall(method='POST', data=data, headers=headers, url=url).make_api_call()


teams_url = ACL_BASE_URL + 'staff-teams/'

def get_users_by_team(team_name, role, county_unit, headers):
    url = teams_url + 'users-reg'
    payload = {"team_name": team_name, "role_name": role, "county_unit": county_unit}
    return MakeExternalCall(method='POST', data=payload, headers=headers, url=url).make_api_call()


def generate_serial_number(data, headers):
    url = settings.SERVICE_URLS['SERIAL_SERVICE'] + "serial-manager/generate-serial-number"
    return MakeExternalCall(method='POST', data=data, headers=headers, url=url).make_api_call()


def get_invoice_amount(transaction_code, headers):
    url = settings.SERVICE_URLS['PAYMENT_SERVICE_URL'] + 'fee-schedule/fetch-transaction-details'
    return MakeExternalCall(method='GET', params={'transaction_code': transaction_code}, headers=headers,
                            url=url).make_api_call()

def create_invoice(
        invoice_list, headers, department_code, process_code, nature_of_transaction_code, expiry_date,
        allow_partial_payment, payment_channel, exempt_from_auto_calculation, application_reference_number,
        parcel_number, amount=None, date_due=None, payment_payload=None
):
    if payment_payload is None:
        payment_payload = {}
    url = settings.SERVICE_URLS['PAYMENT_SERVICE_URL'] + 'invoicing/create-invoice'
    data = {
        'exempt_from_auto_calculation': exempt_from_auto_calculation,
        'invoice_items': invoice_list,
        'parcel_number': parcel_number,
        'expiry_date': expiry_date,
        'allow_partial_payment': allow_partial_payment,
        'department_code': department_code,
        'process_code': process_code,
        'nature_of_transaction_code': nature_of_transaction_code,
        'payment_channel': payment_channel,
        'application_reference_number': application_reference_number,
        'date_due': date_due,
        'amount': amount,
        'payment_payload': payment_payload
    }
    
    return MakeExternalCall(method='POST', data=data, headers=headers, url=url).make_api_call()


def get_invoice_details(reference_number, headers):
    url = settings.SERVICE_URLS['PAYMENT_SERVICE_URL'] + 'invoicing/invoice-details'
    return MakeExternalCall(method='GET', params={'reference_num': reference_number}, headers=headers,
                            url=url).make_api_call()



