#!/bin/bash
NAME="LinkagesService"
DJANGODIR=/home/Projects/linkagesservice
SOCKFILE=/home/Projects/linkagesservice/venv/run/gunicorn.sock
ACCESSURL=192.168.214.92:5714
ERRORFILE=/home/Projects/linkagesservice/logs/gunicorn.log
LOGFILE=/home/Projects/linkagesservice/logs/gunicornaccess.log
TIMEOUT=5000
USER=kevonesh
GROUP=kevonesh
NUM_WORKERS=3
DJANGO_SETTINGS_MODULE=app.settings.dev
DJANGO_WSGI_MODULE=app.wsgi
echo "Starting $NAME as $whoami"

cd $DJANGODIR
source /home/Projects/linkagesservice/venv/bin/activate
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