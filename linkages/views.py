from rest_framework.viewsets import GenericViewSet
from rest_framework.response import Response
from rest_framework.decorators import action

from linkages.create_serializers import CreateUpdateProcessLinkage
from shared_utils.utils import decode_jwt_user_details



class LinkagesGeneralView(GenericViewSet):
    def return_headers(self):
        headers = {
            'Authorization': self.request.headers.get('Authorization'),
            'JWTAUTH': self.request.headers.get('JWTAUTH')
        }
        
        return headers
    
    @action(methods=['POST'], detail=False, url_path="create_update_linkage")
    def create_update_linkages(self, request):
        
        self.serializer_class = CreateUpdateProcessLinkage
        serializer = self.serializer_class(
            data=self.request.data,
            context={'user_details': decode_jwt_user_details(self.return_headers())}
        )
        if serializer.is_valid():
            serializer.save()
        else:
            print(serializer.errors)
            return Response({'details': serializer.errors})
        
        return Response({'details': 'Safely updated'})
    
