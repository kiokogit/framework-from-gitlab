#!/bin/bash
NAME="LinkagesService"
DJANGODIR=$LANDTRANSFERSERVICEDIRECTORY
SOCKFILE=$DJANGODIR/venv/run/gunicorn.sock
ACCESSURL=$LINKAGESSERICE
ERRORFILE=$$LINKAGESSERICEDIRECTORYLOG/gunicorn_linkages_service.log
LOGFILE=$$LINKAGESSERICEDIRECTORYLOG/gunicornaccess_linkages_service.log
TIMEOUT=5000
USER=$USER
GROUP=$USER
NUM_WORKERS=3
DJANGO_SETTINGS_MODULE=app.settings
DJANGO_WSGI_MODULE=app.wsgi
echo "Starting $NAME as $(whoami)"

cd $DJANGODIR
source $DJANGODIR/venv/bin/activate
export DJANGO_SETTINGS_MODULE=$DJANGO_SETTINGS_MODULE
export PYTHONPATH=$DJANGODIR:$PYTHONPATH

RUNDIR=$(dirname $SOCKFILE)
test -d $RUNDIR || mkdir -p $RUNDIR
exec gunicorn ${DJANGO_WSGI_MODULE}:application \
  --name $NAME \
  --workers $NUM_WORKERS \
  --timeout $TIMEOUT \
  --user=$USER --group=$GROUP \
  -b $ACCESSURL \
  --log-level=debug
