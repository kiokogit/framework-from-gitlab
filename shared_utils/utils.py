from django.conf import settings
import jwt


def decode_jwt_user_details(headers):
    jwt_auth_user = headers.get('JWTAUTH').split(' ')[1]
    response = jwt.decode(jwt_auth_user, settings.SECRET_KEY, algorithms='HS256', options={"verify_signature": False})
    return response
