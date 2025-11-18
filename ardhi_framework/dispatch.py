import logging

import requests

server_error = 'A server error occurred processing your request. Contact support.'
request_error = 'Server did not understand your request. Contact support.'


class MakeExternalCall:
	def __init__(self, method, url, headers, params=None, data=None, server_error_500=server_error):
		self.method = method
		self.params = params
		self.data = data
		self.server_error_500 = server_error_500
		self.url = url
		self.headers = headers
	
	def _return_response_tuple(self, res) -> tuple:
		if res.status_code < 400:
			return True, res.json()
		elif res.status_code == 400:
			return False, res.json()['details']
		else:
			logging.error(res.text)
			return self._return_default_error_response()
	
	def _run_request_exception(self, func):
		try:
			res = func()
		except requests.exceptions.RequestException as e:
			logging.error(e)
			return self._return_default_error_response()
		return self._return_response_tuple(res)
	
	def _return_default_error_response(self):
		return False, self.server_error_500
	
	@staticmethod
	def _return_request_error():
		return False, request_error
	
	def _get_request(self):
		try:
			res = requests.get(url=self.url, params=self.params, headers=self.headers)
		except requests.exceptions.RequestException as e:
			return self._return_request_error()
		return self._return_response_tuple(res)
	
	def _post_request(self):
		try:
			res = requests.post(url=self.url, json=self.data, headers=self.headers)
		except requests.exceptions.RequestException as e:
			logging.error(e)
			return self._return_request_error()
		return self._return_response_tuple(res)
	
	def make_api_call(self):
		if self.method.upper() == 'GET':
			return self._get_request()
		if self.method.upper() == 'POST':
			return self._post_request()
		else:
			return False, "The server did not understand your request."
