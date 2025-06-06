"""
Define all exceptions here, for the project, that are common and can be defined
"""
from rest_framework.exceptions import APIException
from ardhi_framework.response import ArdhiResponse
from ardhi_framework.definitions.exceptions import *


class ArdhiException(Exception):
    """Base exception for microservices errors"""
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_message = "An error occurred while processing your request. Try again later."
    
    def __init__(self, message=None, status_code=None):
        self.message = message or self.default_message
        self.status_code = status_code or self.default_status_code
        super().__init__(self.message)
    
    def to_response(self):
        """Convert exception to Django JsonResponse"""
        return ArdhiResponse(
            {'details':f"Error {self.status_code}. {self.message} That's all we know."},
            status=400  # 400 allows for easy catch by the frontend team
        )


class FraudDetectedError(ArdhiException):
    default_message = 'Action terminated prematurely'
    default_status_code = FRAUD_ACTIVITY_ERROR_CODE


class UnauthorizedActorError(ArdhiException):
    default_message = 'We are sorry, but you are not authorized to perform that action at this time or in this application.'
    default_status_code = UNAUTHORIZED_ACTOR_CODE


class MicroserviceCommunicationError(ArdhiException):
    """This is when a system error occurs in inter service call"""
    default_message = f'The server encountered a temporary error and could not complete your request. Please come back later.'
    default_status_code = INTER_SERVICES_CONNECTION_ERROR_CODE


class TimeoutError(ArdhiException):
    """This is when there is a timeout in any request"""
    default_message = "The server could not generate the expected response in time. Please come back later."
    default_status_code = TIMEOUT_SLOW_QUERY_ERROR_CODE


class DDOSProtectionError(ArdhiException):
    default_message = "We have detected unusual activity in your account. Please come back later."
    default_status_code = TOO_MANY_REQUESTS_ERROR_CODE