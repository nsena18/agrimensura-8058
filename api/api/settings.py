import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


SECRET_KEY = 'klcyvu4opz%^3$z3yf+0@a2a%o6ivuw8%n&t$i_kx2=n8d))jz'

DEBUG = True


# HOST_IP = 'sistemas.agrimensuragarcia.com.ar'
HOST_IP = '51.79.52.196:8002'
SITE_URL = 'http://51.79.52.196:8002'

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

ALLOWED_HOSTS = [
    "127.0.0.1",
    "sistemas.agrimensuragarcia.com.ar",
    "www.sistemas.agrimensuragarcia.com.ar",
    "66.97.46.221",
    "192.168.10.24",
    "51.79.52.196",
    "localhost"
]
CORS_ALLOWED_ORIGINS = [
    "http://127.0.0.1:8080",      # Panel development (opcional, bueno para pruebas)
    "http://127.0.0.1:8081",      # Panel cliente development (opcional, bueno para pruebas)
    "http://51.79.52.196:8058",  # Frontend de este ambiente
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_crontab',
    'corsheaders',
    'rest_framework',
    'rest_framework.authtoken',
    'paradigma',
    'users',
    'main',
    'config',
    'Mipanel',
    'Comitentes',
    'Geograficas',
    'Expedientes',
    'Mails',
    'CuentasCorrientes',
    'renderPDF',
    'Visaciones',
]


REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.TokenAuthentication',
    )
}

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR,os.path.join(BASE_DIR,'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
            'libraries':{
                'my_templatetag': 'renderPDF.my_templatetag',
            }
        },
    },
]

WSGI_APPLICATION = 'api.wsgi.application'


DATABASES = {
    # 'default': {
    #     'ENGINE': 'django.db.backends.sqlite3',
    #     'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
    # }

    #DB EN POSTGRESQL
    'default': {
             'ENGINE': 'django.db.backends.postgresql_psycopg2',
       'NAME': 'agrimensura_8058',
       'USER': 'postgres',
       'PASSWORD': '4Gr1M3nsur4.2025',
       'HOST': '127.0.0.1',
       'PORT': '5432',
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'es-es'

TIME_ZONE = 'America/Argentina/Buenos_Aires'

USE_I18N = True

USE_L10N = True

USE_TZ = False


STATIC_URL = '/static/'

STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

STATICFILES_DIRS = (
    os.path.join(BASE_DIR, 'static'),
)

CORS_ORIGIN_ALLOW_ALL = True

CORS_ALLOW_HEADERS = (
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
)

CRONJOBS = [
    # ('05 03 * * *', 'Mipanel.controllers.controller_eventoscalendar.SendMailAvisoEvento'),
    ('39 02 * * *', 'Visaciones.controllers.controller_visacionesencomienda.sendEmailVisacionEstimadoVencida'),
    ('0 0  * * *', 'Visaciones.controllers.controller_visacionesencomienda.testEmailConTLS'),
    ('0 0  * * *', 'Visaciones.controllers.controller_visacionesencomienda.SendEmailVisacionPorCaducar')
]

"Importar configuraciones locales si están presentes (para entornos de desarrollo)"
try:
    from .local_settings import *
except ImportError:
    pass
