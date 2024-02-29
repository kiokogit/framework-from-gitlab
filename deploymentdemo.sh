#!/bin/bash
NAME="LinkagesService"
DJANGODIR=/home/geotest/projects/linkagesservice
SOCKFILE=/home/geotest/projects/linkagesservice/venv/run/gunicorn.sock
ACCESSURL=192.168.214.91:5607
ERRORFILE=/home/geotest/projects/linkagesservice/logs/gunicorn.log
LOGFILE=/home/geotest/projects/linkagesservice/logs/gunicornaccess.log
TIMEOUT=5000
USER=geotest
GROUP=geotest
NUM_WORKERS=3
DJANGO_SETTINGS_MODULE=app.settings.dev
DJANGO_WSGI_MODULE=app.wsgi
echo "Starting $NAME as $whoami"

cd $DJANGODIR
source /home/geotest/projects/linkagesservice/venv/bin/activate
export DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE
export PYTHONPATH=$DJANGODIR:$PYTHONPATH

RUNDIR=$(dirname $SOCKFILE)
test -d "$RUNDIR" || mkdir -p "$RUNDIR"
exec gunicorn ${DJANGO_WSGI_MODULE}:application \
  --name $NAME \
  --workers $NUM_WORKERS \
  --timeout $TIMEOUT \
  --user=$USER --group=$GROUP \
  -b  $ACCESSURL \
  --log-level=debug