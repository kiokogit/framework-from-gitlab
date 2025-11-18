from rest_framework.exceptions import ErrorDetail
from rest_framework.utils.serializer_helpers import ReturnDict
from copy import deepcopy


def refine_user(user_details):
	if not user_details:
		return False
	if user_details.get('is_refined', False):
		return user_details
	if user_details['usertype'] not in ['PUBLICUSER', 'STAFF', 'PROFESSIONAL', 'COMPANY']:
		return False
	names = ''
	if user_details.get('firstname') not in ['', None]:
		names += user_details['firstname'] + ' '
	else:
		names = user_details.get('name')
	if user_details.get('middlename') not in ['', None]:
		names += user_details['middlename'] + ' '
	if user_details.get('lastname') not in ['', None]:
		names += user_details['lastname']
	
	res = {
		"user_type": user_details['usertype'],
		"id": user_details['user_id'],
		"names": names,
		"krapin": user_details.get('krapin'),
		"nationality": user_details.get('nationality'),
		"phone_number": user_details['phonenum'],
		"account_number": user_details['account_number'],
		"email": user_details['email'],
		"is_refined": True
	}
	
	if user_details['usertype'] in ['PUBLICUSER', 'PROFESSIONAL']:
		res["registration_number"] = user_details['id_num']
		res['identification_type'] = user_details['identification_type']
	
	elif user_details['usertype'] in ['STAFF']:
		res["registration_number"] = user_details['employeenum']
		res['identification_type'] = "Employee ID"
	
	else:
		res["registration_number"] = user_details['registration_number']
		res['identification_type'] = "Business Registration Certificate"
	
	return res


def format_error(errors):
	if type(errors) == str:
		return errors
	elif (type(errors) == ReturnDict) or (type(errors) == dict):
		return get_error_message_from_dict(dict(errors))
	return get_error_message_from_dict(errors)


def get_error_message_from_dict(error):
	if type(error) == str:
		return error
	finished_processed_errors = []
	list_of_string_objects = [error]
	count = 0
	processing = True
	while processing:
		for index, i in enumerate(list_of_string_objects):
			if type(i) == str:
				finished_processed_errors.append(list_of_string_objects.pop(index))
				continue
			if type(i) == dict:
				list_of_string_objects.append(recursive_dict_error(i))
				list_of_string_objects.pop(index)
			elif type(i) == list:
				list_of_string_objects.append(recursive_list_error(i))
				list_of_string_objects.pop(index)
			else:
				list_of_string_objects.append(str(i))
				list_of_string_objects.pop(index)
			del i
		count += 1
		if count > 20:
			processing = False
	final_error = ''.join(finished_processed_errors)
	return final_error


def recursive_dict_error(error):
	copy_of_error = deepcopy(error)
	if isinstance(error, dict):
		stored_keys = tuple(copy_of_error.keys())
		string_list_objects = []
		value_ = None
		for i in stored_keys:
			if type(copy_of_error[i]) == list:
				copy_of_error[i] = list(filter(None, copy_of_error[i]))
				for indiv in copy_of_error[i]:
					if type(indiv) == ErrorDetail:
						if i == 'non_field_errors':
							value_ = str(indiv)
						else:
							value_ = str(i).capitalize().replace("_", " ") + " : " + str(indiv)
					else:
						if i == 'non_field_errors':
							value_ = recursive_dict_error(indiv)
						else:
							value_ = {i: recursive_dict_error(indiv)}
			elif type(copy_of_error[i]) == dict:
				value_ = {i: recursive_dict_error(copy_of_error[i])}
			elif type(copy_of_error[i]) == str:
				value_ = str(i).capitalize().replace("_", " ") + " : " + str(copy_of_error[i])
			elif copy_of_error[i] is None:
				pass
			else:
				raise Exception(type(copy_of_error[i]))
		string_list_objects.append(value_)
		return string_list_objects
	return error


def recursive_list_error(error):
	if type(error) == list:
		return error[0]
	return error


def mask_private_data(val: str) -> str:
	if not val:
		return ''
	
	val = str(val)
	length = len(val)
	
	if length <= 2:
		return val[0] + '*' * (length - 1)
	elif length <= 4:
		return val[0] + '*' * (length - 2) + val[-1]
	else:
		reveal_percent = 0.2 if length > 10 else 0.3
		prefix_len = max(1, int(length * reveal_percent))
		suffix_len = max(1, int(length * reveal_percent))
		masked_len = length - (prefix_len + suffix_len)
		
		prefix = val[:prefix_len]
		suffix = val[-suffix_len:]
		masked = '*' * masked_len
		
		return prefix + masked + suffix
