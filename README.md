# Diamant Land Registration Service Documentation

## Introduction
Diamant is a project commissioned by the ``Joint National and Resource Mapping `` across the country for provision of upto date and secure geospatial data.
The main duties was to map out the services carried out in the Ministry of Land and Physical Planning.

This documentation contains a series of steps in configuring and deploment Diamant's ```Linkages Service``` hence pivoting access to other crucial services by the Land Information System (LIMS).


## Installation
1.  GIT 
    
    Clone the repository first
    ```
    $ git clone http://192.168.214.14/middleware/linkages-service.git
    ```
    
2.  DOTENV  & ENVIRONMENT VARIABLES
    - Creating the file
    ```
    $ cd land-registration-service

    $ touch .env
    ```
    - Exporting Environment variables:
        - `TRANSFERPROTOCOL`: The underlying protocol for communication ie. for secure protocols (with SSL) use  `https` otherwise use `http`
        - `ACL_SERVICE`: This is service url for the ACL.Includes the IP Address and Port if any eg .`0.0.0.0:5600`
        - `SHARED_SERVICE`: This is service url for the Shared Service.Includes the IP Address and Port if any eg .`0.0.0.0:5603`
        - `WORKFLOW_SERVICE`: This is service url for the Workflow Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5601`
        - `LAND_ADMIN_SERVICE`: This is service url for the Land Admin Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5601`
        - `REGISTRATION_SERVICE`: This is service url for the Land Registration Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5601`
        - `PHYSICAL_PLANNING_SERVICE`: This is service url for the Physical Planning Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5604`
        - `SURVEY_SERVICE`: This is service url for the Survey Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5602`
        - `VALUATION_SERVICE`: This is service url for the Valuation Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5605`
        - `PAYMENT_SERVICE`: This is service url for the Payment Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5603`
        - `PARCEL_SERVICE`: This is service url for the Parcel Service Engine.Includes the IP Address and Port if any eg .`0.0.0.0:5602`


        - `APIVERSION`: This is the api version used eg. `/api/v1/`

        - `DATABASE_NAME`: The Application's Database Name eg .`geoproject_ke`
        - `DATABASE_USERNAME`: The Application's Database Username eg .`postgres`
        - `DATABASE_PASSWORD`: The Application's Database Password eg .`postgres_local`
        - `DATABASE_PORT`: The Application's Database Port eg .`5432`
        - `DATABASE_SCHEMA`: The Application's Database Schema eg .`acl_schema`
        - `NGINX_SERVER_NAME`: This is the Domain Name or the IP Address of the host system ie. the access url eg .`192.x.x.x`
        - `DEBUG_MODE`: This is the Application Debug Mode either  `True or False`

    - Sample .env 
        ```
        TRANSFERPROTOCOL=
        APPLICATION_ALLOWED_HOSTS=
        ACL_SERVICE=
        WORKFLOW_SERVICE=
        SHARED_SERVICE=
        VALUATION_SERVICE=
        PARCEL_SERVICE=
        PAYMENT_SERVICE=
        LAND_ADMIN_SERVICE=
        APIVERSION=
        APIV2=
        DATABASE_NAME=
        DATABASE_USERNAME=
        DATABASE_PASSWORD=
        DATABASE_SCHEMA=
        DATABASE_HOST=
        DATABASE_PORT=
        DEBUG_MODE=
        NGINX_SERVER_NAME=
        CACHE_SYSTEM=
        DJANGO_LOGLEVEL=
        REDIS_HOST=
        REDIS_PORT=
        ```

4. NGINX CONFIGURATION 
    
    The application's nginx file location is config/nginx.conf
    
    Main change here is the listen directive in the config, where you can change this to your desired port.
    ```
    ...

        listen 5607;
    ...
    ```
5. DOCKER CONFIGURATION
    
    - Dockerfile
        - Contains the commands to assemble the image.
    
    - Docker Compose

        - Contains the .yml files for defining the applications / containers.

        - `docker-compose.yml` - Contains the config file for serving the application.
            The config contains two images ie. the application and the webserver.
        - `docker-compose.initial.yml` - Contains the config file for the initial application deployment ie. applying initial migrations for a new instance as well as commands to restore the application's template.
        - `docker-compose.migrations.yml` - Contains the config file to apply new migrations.
    - Deploying & Building the Application 

        The steps are : Building and Serve the Application
        - Deploy the swarm
        ```
        $ docker swarm init
        ```
        Building the application - Builds a new image. 
        ```
        $ docker build -t land_registration_service_image .
        ```
        or 
        Building the application - Skipping the image build process.
        ```
        $ docker build -t land_registration_service_image . 
        ```
        - Running the Application 1st Time Deployment
        
        ```
        $ docker stack deploy -c docker-compose.yml land_registration_service_application
        ```
        - Updating the Application
        ```
        $  docker service update --force land_registration_service_application_reg_app_gateway
        ```
        

## OTHER MANAGEMENT COMMANDS
- Dumping Essential Data for application initialization.
    ```
    $ python manage.py dumpdata --natural-foreign  --exclude admin.logentry --exclude sessions.session --indent 4 > initial_data/app.json
    ```
