from .base import *

dev = False
live = False

try:
    from .locale import *
except ImportError:
    try:
        from .dev import *
    except ImportError:
        live = True

if live:
    from .production import *
