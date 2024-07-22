from rest_framework import routers
from linkages.views import LinkagesGeneralView


app_name='linkages'


router = routers.DefaultRouter(trailing_slash=False)

router.register(r'linkages', LinkagesGeneralView, basename='linkages_views' )

urlpatterns = router.urls