import random
import string
import jwt
from django.conf import settings
from rest_framework.pagination import PageNumberPagination
from threading import Timer
from ardhi_framework.interservice import send_notification, send_bulk_notification


class StandardResultsSetPagination(PageNumberPagination):
	page_size = 20
	page_size_query_param = 'page_size'
	max_page_size = 20


def random_string_generator(size=10, chars=string.ascii_uppercase + string.digits):
	return ''.join(random.choice(chars) for _ in range(size))


def unique_reference_number_generator(model, process_prefix, department='LAS'):
	reference_number = department + '/' + process_prefix + '/' + random_string_generator()
	
	Klass = model
	
	qs_exists = Klass.objects.filter(reference_number=reference_number).exists()
	if qs_exists:
		return unique_reference_number_generator(model, process_prefix=process_prefix)
	return reference_number


def decode_jwt(jwt_code):
	response = jwt.decode(jwt_code, settings.SECRET_KEY, algorithms='HS256', options={"verify_signature": False, "verify_exp": False})
	return response


def check_common_member_sets(list_a, list_b):
	set_a = set(list_a)
	set_b = set(list_b)
	return bool(set_a.intersection(set_b))


class Notification:
	
	def __init__(self, message, user_id, process, task_id, notification_type, headers, list_of_uuids=None):
		self.message = message
		self.user_id = user_id
		self.process = process
		self.headers = headers
		self.task_id = task_id
		self.notification_type = notification_type
		self.list_of_uuids = list_of_uuids
	
	def send_notification(self):
		return send_notification(self.message, self.user_id, self.process, self.task_id, self.notification_type, self.headers)
	
	def send_bulk_notification(self):
		data = [
			{
				"message": self.message,
				"user_id": str(i),
				"process": self.process_name,
				"notification_type": self.notification_type,
				"task_id": str(self.process_id)
			}
			for i in self.list_of_user_id
		]
		return send_bulk_notification(data, self.headers)


class SendNotification:
	def __init__(self, headers, process_id, process_name, notification_type="SYSTEM"):
		self.headers = headers
		self.process_name = process_name
		self.process_id = process_id
		self.notification_type = notification_type
	
	def send_single_notification(self, user_id, _message):
		notification_class = Notification(
			message=_message,
			user_id=str(user_id),
			process=self.process_name,
			task_id=str(self.process_id),
			notification_type=self.notification_type,
			headers=self.headers
		)
		Timer(1, notification_class.send_notification).start()
	
	def send_bulk_(self, list_of_user_id: list, _message: str):
		notification_class = Notification(
			message=_message,
			user_id=None,
			process=self.process_name,
			task_id=str(self.process_id),
			notification_type=self.notification_type,
			headers=self.headers,
			list_of_uuids=list_of_user_id
		)
		Timer(1, notification_class.send_bulk_notification).start()


class AssignReassign:
	"""This class reassigns users, randomly or by given measure"""
	pass



