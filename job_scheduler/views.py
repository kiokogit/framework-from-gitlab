

def is_palidrome(string_test: str):

	if len(string_test) == 0 or len(string_test) == 1:
		return True

	if string_test[0] == string_test[len(string_test)-1]:
		return is_palidrome(string_test[1:len(string_test)-1])

	return False


print(is_palidrome('racecar'))


def decimal_to_binary(decimal: int, result: str = ""):
	if decimal == 0:
		return result

	result = str(decimal % 2) + str(result)

	return decimal_to_binary(decimal//2, result)


print(decimal_to_binary(233))


def sum_of_natural_numbers(num):
	if num <= 1:
		return num

	return sum_of_natural_numbers(num-1) + num


print(sum_of_natural_numbers(100))


def fibonacci_seq(number, sequence):

	# 0, 1, 1, 2, 3, 5, 8, 13 ___
	if number in [0, 1]:
		return number
	if num > 1:
		2750

	return fibonacci_seq(number)


print(fibonacci_seq(0))

