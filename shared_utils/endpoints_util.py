from datetime import timedelta, datetime

import requests
from django.conf import settings

CACHE_EXP = timedelta(minutes=10)
CACHE = {'exp': datetime.now() + CACHE_EXP, 'user_ids': {}}

ACL_BASE_URL = settings.SERVICE_URLS['ACL_BASE_URL']
INVOICE_URL = settings.SERVICE_URLS['PAYMENT_SERVICE_URL']
NOTIFICATIONS_URL = settings.SERVICE_URLS['SHARED_SERVER_URL']
SHARED_SERVER_URL = settings.SERVICE_URLS['SHARED_SERVER_URL']

REGISTRATION_SERVICE = settings.SERVICE_URLS['REGISTRATION_SERVICE']


def get_user_by_id_number_or_reg_number(user_number, headers):
    try:
        url = ACL_BASE_URL + 'accounts/filter-user-by-idnumber'
        response = requests.get(url=url, params={'id_number': user_number}, headers=headers)
        if response.status_code == 400:
            raise ValueError('Try company')
    except:
        try:
            url = ACL_BASE_URL + 'accounts/filter-user-by-company'
            response = requests.get(url=url, params={'registration_number': user_number}, headers=headers)
        except:
            return False
    if response.status_code != 200:
        return False
    return response.json()
        

def registration_property_details(headers, property_number):
    url = settings.SERVICE_URLS['REGISTRATION_SERVICE'] + 'registration-generic/property-details/get_property_details'
    response = requests.get(
        url=url,
        params={
            'property_number': property_number
        },
        headers=headers
    )
    if response.status_code == 200:
        return True, response.json()
    else:
        try:
            return False, response.json()
        except:
            return False, {"details": f"There was an error getting property details for this {property_number}. Please try again later"}


def survey_details(headers, parcel_number):
    url = settings.SERVICE_URLS['PARCEL_SERVICE'] + 'shared-service/property-router-survey'
    response = requests.get(
        url=url,
        params={
            'property_number': parcel_number
        },
        headers=headers
    )
    if response.status_code == 200:
        return response.json()
    else:
        return False

def get_land_admin_ingestion_parcels(parcels, headers):
    url = settings.SERVICE_URLS['LAND_ADMIN_URL'] + 'lease-process/generic-staff/get-lease-status'

    try:
        response = requests.post(
            url=url,
            json={"parcels": parcels, "block_numbers": []},
            headers=headers
        )
    except requests.exceptions.RequestException as e:
        return False

    if response.status_code == 200:
        return response.json()
    else:
        return False

def get_parcel_invoices_status(parcel_number, invoice_status=None, page_size=5, headers=None, multiple_status=None):
    url = INVOICE_URL + 'invoicing'
    params = {
        'parcel_number': parcel_number,
        'invoice_status': invoice_status,
        'page_size': page_size,
        'multiple_status': multiple_status
    }
    try:
        invoice_response = requests.get(url=url, params=params, headers=headers)
    except requests.exceptions.RequestException as e:
        return False
    if invoice_response.status_code == 200:
        return invoice_response.json()
    else:
        return False
