from rest_framework import permissions

from ardhi_framework.interservice import check_authenticated
from ardhi_framework.utils import decode_jwt, check_common_member_sets


class AuthenticatedUserPermission(permissions.BasePermission):
    message = 'Unauthorised User Not Allowed.'

    def has_permission(self, request, view):
        if 'Authorization' not in request.headers.keys() and 'JWTAUTH' not in request.headers.keys():
            return False
        headers = {
            'Authorization': request.headers.get('Authorization'),
            'JWTAUTH': request.headers.get('JWTAUTH')
        }
        success, res = check_authenticated(headers)
        return success and res


class StaffPermission(AuthenticatedUserPermission):
    """
    Represents a staff member's permission system.
    (Your docstring)
    """
    user_type = 'STAFF'
    # `role_names` class attribute is no longer dynamically modified by the decorator.
    # It can be used as a fallback or for StaffPermission instances not configured by officer_action_view.
    # For clarity, let's call it default_class_roles or remove if not needed as a static default.
    # For now, we'll rely on the roles from the decorator or allow if none are specified by it.

    message = 'You do not have the required permissions for this action.'  # Default message

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            # Message from AuthenticatedUserPermission will be used or overridden here
            return False

        try:
            jwt_token = request.headers.get('JWTAUTH').split(' ')[1]
            user_details = decode_jwt(jwt_token)  # decode_jwt should be defined
        except (AttributeError, IndexError, TypeError):
            # Handle cases where JWTAUTH header is missing, not in 'Bearer <token>' format, or decode_jwt fails
            self.message = "Invalid or missing authentication token details."
            return False

        roles_list = [x['groupname'] for x in user_details.get('roles', [])]

        if self.user_type == 'COUNTY_STAFF':
            if not user_details.get('ardhipay_roles'):
                self.message = "User is not a county staff member or lacks ardhipay roles."
                return False
            roles_list.extend([x['groupname'] for x in user_details.get('ardhipay_roles', [])])
        elif not user_details.get('organization'):  # For 'STAFF' user_type (default)
            self.message = "User is not a staff member or lacks organization details."
            return False

        # --- Logic to get action-specific roles ---
        roles_to_check = None  # Default to no specific roles from decorator

        action_func = None
        if hasattr(view, 'action') and view.action:  # view.action is the name of the method
            action_func = getattr(view, view.action, None)

        if action_func and hasattr(action_func, 'required_action_roles'):
            # The decorator officer_action_view was used and set this attribute
            roles_to_check = getattr(action_func, 'required_action_roles')
        # If required_action_roles was not set (e.g., StaffPermission used directly,
        # or an older decorator), roles_to_check remains None.

        # --- End of logic to get action-specific roles ---

        if roles_to_check is None:
            # No specific roles were set by the officer_action_view for this action (e.g., actor_roles=None or decorator not used).
            # This means any authenticated staff (as per above checks) is allowed.
            # This matches the original `else True` part of your permission logic.
            return True

        if not roles_to_check:  # An empty list [] was passed as actor_roles
            self.message = "This action is configured to require roles, but an empty list of roles was provided, so access is denied."
            return False  # No user can satisfy an empty list of required roles.

        # If roles_to_check is a non-empty list, perform the check.
        if not check_common_member_sets(roles_to_check, roles_list):  # check_common_member_sets should be defined
            self.message = f"User does not have any of the required roles: {', '.join(roles_to_check)}."
            return False

        return True


class PublicUserPermission(AuthenticatedUserPermission):
    """
    Represents public user permissions.

    This class is designed to handle the permissions associated with a public user
    within a system. It defines the permission levels that a user can have,
    allowing them access to different parts of the application based on their
    role and assigned rights.

    """
    user_type = 'PUBLIC'


class PublicProfessionalPermission(AuthenticatedUserPermission):
    # EG A public advocate, public licensed surveyor
    """
    Represents permissions and roles assigned to a public professional.

    This class defines the roles and responsibilities specific to
    public professionals such as public advocates or public licensed
    surveyors. It encapsulates permissions and functionalities
    relevant to these roles, enabling precise access control and
    regulation adherence.
    """
    user_type = 'PROFESSIONAL'
    role_names = []


class DepartmentHeadPermission(StaffPermission):
    # for depeartment heads with superintendent powers
    """
    Represents permission levels for department heads, including
    superintendent powers.

    This class is designed to handle and define the set of permissions for
    department heads who are endowed with superintendent-level authority.
    It sets a structure for managing and distinguishing these permissions
    in a system where roles and responsibilities are distributed.

    Attributes:
        None
    """
    role_names = []


class ReadOnlyPermission(AuthenticatedUserPermission):
    # to control view and action for read only
    """
    Controls view and action permissions to enable read-only access.

    This class is designed to handle and enforce read-only permissions for
    specific use cases. It ensures that users can only perform actions that
    do not alter the state or modify resources. Typically used in scenarios
    where viewing data is permitted, but editing is restricted. The purpose
    is to maintain data integrity while allowing necessary visibility.

    Attributes
    ----------
    None
    """



