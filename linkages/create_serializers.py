from rest_framework import serializers
from linkages.models import LinkageApplicationModel
from shared_utils.models import ParcelInstanceModel


def require_keys(dict_obj: dict, keys: list):
    for key in keys:
        try:
            if bool(dict_obj[key]):
                continue
        except:
            return False, f'{key} is required'
    return True, 'Success'


class CreateUpdateProcessLinkage(serializers.Serializer):
    request_id = serializers.CharField()
    application_status = serializers.CharField(required=False)
    data = serializers.DictField()
    action_data = serializers.DictField()

    
    def validate(self, attrs):
        self.linkage_instance = LinkageApplicationModel.objects.filter(
            request_id=attrs['request_id']
        ).first()
        if not self.linkage_instance:
            clear, info = require_keys(attrs['data'], [
                'reference_number',
                'department',
                'process_name',
                'parcel_numbers'
            ])
            if not clear:
                raise serializers.ValidationError(info)
    
        attrs.update(**attrs['data'])
        return attrs
        
    def create(self, validated_data):
        if not self.linkage_instance:
            action_name = "Created"
            self.linkage_instance = LinkageApplicationModel.objects.create(
                request_id=validated_data['request_id'],
                reference_number=validated_data['reference_number'],
                department=validated_data['department'],
                process_name=validated_data['process_name'],
                data=validated_data['data']
            )
            for parcel in validated_data['parcel_numbers']:
                parcel_instance = ParcelInstanceModel.objects.filter(parcel_number=parcel).first()
                if not parcel_instance:
                    parcel_instance = ParcelInstanceModel.objects.create(
                        parcel_number=parcel,
                        county="UNKNOWN", #get county
                        registry="N/A" # get registry
                    )
                self.linkage_instance.parcels.create(
                    parcel=parcel_instance
                )
        else:
            self.linkage_instance.application_status = validated_data['application_status']
            action_name = "Updated" if self.linkage_instance.application_status == "ONGOING" else self.linkage_instance.application_status

        self.linkage_instance.process_updates.create(
            description=action_name,
            actor_id=self.context['user_details']['user'],
            actor_user_details=self.context['user_details'],
            data=validated_data['action_data']
        )
        
        return True, 'Successfully updated'
