"""
Define all exceptions here, for the project, that are common and can be defined
"""
from ardhi_framework.response import ArdhiResponse
from ardhi_framework.definitions.exceptions import *
from rest_framework.views import exception_handler


def get_log_model():
	"""Lazy load the DataChangesAndSuspectedActivity model"""
	global _log_model
	if _log_model is None:
		try:
			# Replace 'ardhi_framework' with your actual app name if different
			_log_model = apps.get_model('ardhi_framework', 'DataChangesAndSuspectedActivity')
		except LookupError:
			# Model not found, you might want to handle this differently
			logger.error("DataChangesAndSuspectedActivity model not found")
			return None
	return _log_model


# Custom exception handler for DRF
def custom_exception_handler(exc, context):
    """
    Custom exception handler that handles ArdhiException properly
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    # Handle ArdhiException specifically
    if isinstance(exc, ArdhiException):
        return exc.to_response()
    
    return response


class ArdhiException(Exception):
    """Base exception for microservices errors"""
    default_status_code = 400
    default_message = "An error occurred while processing your request. Try again later."
    
    def __init__(self, message=None, status_code=None):
        self.message = message or self.default_message
        self.status_code = status_code or self.default_status_code
        super().__init__(self.message)
    
    def log_activity(self, data, description, activity_type='FAILED_EVENTS', source='USER'):
        """Helper method to log activity with error handling"""
        try:
            log_model = get_log_model()
            if log_model:
                log_model.objects.create(
                    data=data,
                    description=description,
                    activity_type=activity_type,
                    source=source
                )
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")
    
    def to_response(self):
        """Convert exception to Django JsonResponse"""
        self.log_activity(
            data={"details": f"Error {self.status_code}. {self.message} That's all we know.", "timestamp": datetime.now().isoformat()},
            description=f'Error while executing a request',
        )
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