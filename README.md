# Ardhi Framework
Ardhi Framework is a framework built for those who want rigid land systems on top of Django. 

### Main features:
- Rigid security framework and libraries that control requests and responses
- Data screening and masking of sensitive information per the role of the user
- Secured land records through hashed models and secured fields
- Cryptography on trial
- Full logging of indelible records for land transactions
- Land files and secured parcel history records
- All user activity, preconfigured and without ability to override

## Requirements
- Django (version>=4.0)
- Django Rest Framework (version >= 2.1)
- Python (version >= 3.9)

These versions are <strong>highly</strong> regulated from the framework itself. And you will rarely need to install them seperately.
If you have your django project already initialized, confirm the compatible Ardhi version to use before installation.

## Installation
Install using ```pip``` to install all required packages.
```shell
pip install ardhi-framework
```
Add ```'ardhi_framework'``` to your ```INSTALLED_APPS``` setting.

```shell
INSTALLED_APPS = [
...
'ardhi_framework',
]
```

## Quickstart
Check out tutorial to easily start off with our framework


## Advantages of Using Ardhi Framework

Ardhi Framework extends your Django and Django REST Framework (DRF) projects with a range of powerful, real-world features, enhancing development speed, team productivity, and system integrity:

### Centralized Custom Decorators

- **Global Enforcement**  
  Apply decorators from `ardhi_framework.decorators` across all your views, ensuring uniform access control, logging, and validation logic with a single source of truth.
- **Cleaner Code**  
  Eliminate repetitive patterns by handling concerns like role checks and context-setting elegantly.

### Compatible and Interoperable

- **DRF-style Project Structure**  
  Built for any Django project, Ardhi Framework slips directly into your existing DRF app structure, respecting best practices and your existing code.
- **Version-Resilient**  
  Works out-of-the-box with Django >=4.0 and DRF >=2.1.

### Custom Request and Response Structures

- **Consistent API**  
  Use `ardhi_framework.response.ArdhiResponse` for predictable, validated outputs across your APIs.
- **Adaptive Data Masking**  
  Built-in support for role-based field filtering and sensitive data scrubbing in every response.

### Universal Custom Logger Integration

- **Plug-and-Play Logging**  
  Loggers added with `ardhi_framework.loggers.register_logger` are automatically used by the framework for any tracked event—no boilerplate or invasive setup required.
- **Comprehensive Auditability**  
  All transactions, modifications, and user actions are logged and available for review.
