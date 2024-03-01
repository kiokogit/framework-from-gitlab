from dotenv import load_dotenv
import logging

from .base import *

load_dotenv()
if os.environ.get('DEBUG_MODE') == 'True':
    DEBUG = True
elif os.environ.get('DEBUG_MODE') == 'False':
    DEBUG = False

SECRET_KEY = os.environ.get("SECRET_KEY")

ALLOWED_HOSTS = os.environ.get("APPLICATION_ALLOWED_HOSTS").split(",")

INSTALLED_APPS += [
    'corsheaders'
]

MIDDLEWARE += [
    'corsheaders.middleware.CorsMiddleware',
    'cid.middleware.CidMiddleware',
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': os.getenv('DATABASE_NAME'),
        'USER': os.environ.get('DATABASE_USERNAME'),
        'PASSWORD': os.environ.get('DATABASE_PASSWORD'),
        'CONN_MAX_AGE': 1000,
        'OPTIONS': {
            'options': '-c search_path={}'.format(os.environ.get('DATABASE_SCHEMA'))
        },
        'HOST': str(os.environ.get('DATABASE_HOST')),
        'PORT': int(os.environ.get('DATABASE_PORT')),
        'TEST': {
            'ENGINE': 'django.db.backends.postgresql_psycopg2',
            'NAME': os.environ.get('DATABASE_NAME'),
            'USER': os.environ.get('DATABASE_USERNAME'),
            'PASSWORD': os.environ.get('DATABASE_PASSWORD'),
            'OPTIONS': {
                'options': '-c search_path={}'.format(os.environ.get('DATABASE_SCHEMA'))
            },

        },
    },
    'land_registration_db': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': os.getenv('LAND_REG_DATABASE'),
        'USER': os.environ.get('LAND_REG_USERNAME'),
        'PASSWORD': os.environ.get('LAND_REG_PASSWORD'),
        'CONN_MAX_AGE': 1000,
        'OPTIONS': {
            'options': '-c search_path={}'.format(os.environ.get('LAND_REG_SCHEMA'))
        },
        'HOST': str(os.environ.get('LAND_REG_HOST')),
        'PORT': int(os.environ.get('LAND_REG_PORT')),
    },
    'survey_service_db': {
        'ENGINE': 'django.db.backends.postgresql_psycopg2',
        'NAME': os.getenv('SURVEY_DATABASE'),
        'USER': os.environ.get('SURVEY_USERNAME'),
        'PASSWORD': os.environ.get('SURVEY_PASSWORD'),
        'CONN_MAX_AGE': 1000,
        'OPTIONS': {
            'options': '-c search_path={}'.format(os.environ.get('SURVEY_SCHEMA'))
        },
        'HOST': str(os.environ.get('SURVEY_HOST')),
        'PORT': int(os.environ.get('SURVEY_PORT')),
    },
}

SERVICE_URLS = {
    'LAND_ADMIN_URL': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('LAND_ADMIN_SERVICE') +
                      os.environ.get('APIVERSION'),

    'ACL_BASE_URL': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('ACL_SERVICE') + os.environ.get
    ('APIVERSION'),

    'ENGINE_BASE_URL': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('WORKFLOW_SERVICE') + os.environ.get
    ('APIVERSION'),

    'SHARED_SERVER_URL': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('SHARED_SERVICE') + os.environ.get
    ('APIVERSION'),

    'PAYMENT_SERVICE_URL': (os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('PAYMENT_SERVICE') +
                            os.environ.get('APIVERSION')),

    'PARCEL_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get('PARCEL_SERVICE') + os.environ.get
    ('APIV2'),

    'VALUATION_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'VALUATION_SERVICE') + os.environ.get('APIVERSION'),
    'SERIAL_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'SERIAL_SERVICE') + os.environ.get('APIVERSION'),
    'DISPATCH': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'DISPATCH') + os.environ.get('APIVERSION'),
    'REGISTRATION_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'REGISTRATION_SERVICE') + os.environ.get('APIVERSION'),
    'TICKETING_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'TICKETING_SERVICE') + os.environ.get('APIVERSION'),
    'PHYSICAL_PLANNING_URL': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get
    ('PHYSICAL_PLANNING_SERVICE') + os.environ.get('APIVERSION'),
    'STAMP_DUTY_SERVICE': os.environ.get('TRANSFERPROTOCOL') + '://' + os.environ.get(
        'STAMP_DUTY_SERVICE') + os.environ.get('APIVERSION'),

}

CORS_ORIGIN_ALLOW_ALL = True
CORS_ALLOW_CREDENTIALS = True


class RegisterChangesFilter(logging.Filter):
    def filter(self, record):
        # Check if the log record is related to register changes
        # Return True to include the log record or False to exclude it
        return record.name == 'register_changes_logger'


# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {
            'format': '[%(asctime)s] %(levelname)s [cid: %(cid)s] %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
        'verbose': {
            'format': '[%(asctime)s] %(levelname)s [cid: %(cid)s] [%(name)s.%(funcName)s:%(lineno)d] %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        },
        'register_changes': {
            'format': '[%(asctime)s] %(levelname)s [cid: %(cid)s] %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'}
    },
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
        'register_changes_filter': {
            '()': RegisterChangesFilter,
        },
        'correlation': {
            '()': 'cid.log.CidContextFilter'
        },
    },
    # 'handlers': {
    #     'console': {
    #         'level': 'DEBUG',
    #         'filters': ['require_debug_true', 'correlation'],
    #         'class': 'logging.StreamHandler',
    #         'formatter': 'simple'
    #     },
    #     'register_changes_handler': {
    #         'level': 'INFO',
    #         'class': 'logging.handlers.RotatingFileHandler',
    #         'filename': '/opt/logs/register_changes.txt',
    #         'backupCount': 10,
    #         'maxBytes': 1024 * 1024 * 10,
    #         'filters': ['register_changes_filter', 'correlation'],  # Apply the filter to this handler,
    #         'formatter': 'register_changes'
    #     },
    #     'production_logfile': {
    #         'level': 'ERROR',
    #         'filters': ['require_debug_false', 'correlation'],
    #         'class': 'logging.handlers.RotatingFileHandler',
    #         'filename': os.environ.get('PRODUCTION_LOG_FILE_PATH'),
    #         'formatter': 'verbose',
    #         'maxBytes': 1024 * 1024 * 10,  # 10 MB
    #         'backupCount': 3,
    #     },
    # },
    # 'root': {
    #     'level': 'WARNING',
    #     'handlers': ['console', 'production_logfile'],
    #     'filter': ['correlation'],
    #     'propagate': True,
    # },
    # 'loggers': {
    #     'register_changes_logger': {
    #         'handlers': ['register_changes_handler'],
    #         'level': 'INFO',
    #         'propagate': False,
    #     },
    # }
}

CID_GENERATE = True

REDIS_HOST = os.environ.get('REDIS_HOST')
REDIS_PORT = os.environ.get('REDIS_PORT')
DIGITIZATION_FILE_URL = os.environ.get('DIGITIZATION_FILE_URL')
DIGITIZATION_FILE_EXTENSION = os.environ.get('DIGITIZATION_FILE_EXTENSION')
TICKETING_DEPARTMENT = os.environ.get('TICKETING_DEPARTMENT')
EXCHANGE_RATE_API_KEY = os.environ.get('EXCHANGE_RATE_API_KEY')

CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'amqp://diamant:diamant@192.168.214.211:5672//')
# 'amqp://diamant:diamant@192.168.214.211:5672//'
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'rpc://')  # 'rpc://'
CELERY_TIMEZONE = 'Africa/Nairobi'
CELERY_TASK_TRACK_STARTED = True
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'
