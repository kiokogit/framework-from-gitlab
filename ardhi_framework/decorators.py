from rest_framework.decorators import action
from ardhi_framework.permissions.base_permissions import AuthenticatedUserPermission, StaffPermission, PublicUserPermission, PublicProfessionalPermission


def custom_view_action(
        methods=('get', 'post', 'put'),
        detail=False,
        url_path=None,
        url_name=None,
        permission_classes=(AuthenticatedUserPermission,),
        **kwargs
):
    def decorator(func):
        decorated = action(
            methods=list(methods),
            detail=detail,
            url_path=url_path,
            url_name=url_name,
            permission_classes=permission_classes,
            **kwargs
        )(func)
        return decorated

    return decorator


def return_decorator(
        methods=('get', 'post', 'put'),
        detail=False,
        url_path=None,
        url_name=None,
        permission_classes=(AuthenticatedUserPermission,),  # Using your provided AuthenticatedUserPermission
        **kwargs):
    return custom_view_action(
        methods=list(methods),
        detail=detail,
        url_path=url_path,
        url_name=url_name,
        permission_classes=permission_classes,
        **kwargs)


# Modified officer_action_view
def officer_action_view(
        actor_roles=None,
        methods=('get', 'post', 'put'),
        detail=False,
        url_path=None,
        url_name=None,
        **kwargs):
    """
    Decorator for officer actions.
    Sets 'required_action_roles' on the action method for StaffPermission to use.
    Ensures StaffPermission is used for this action.
    """

    def decorator_for_func(func):
        # Attach the actor_roles to the function object itself.
        # StaffPermission will look for this attribute.
        setattr(func, 'required_action_roles', actor_roles)

        # Explicitly use StaffPermission for this action.
        # Other permission classes could be added if needed, e.g., by merging with kwargs.
        current_permission_classes = [StaffPermission, ]

        # Proceed with the existing decoration chain, passing our specific permission_classes.
        return return_decorator(
            methods=list(methods),
            detail=detail,
            url_path=url_path,
            url_name=url_name,
            permission_classes=current_permission_classes,
            **kwargs
        )(func)

    return decorator_for_func


def public_action_view(
        methods=('get', 'post', 'put'),
        detail=False,
        url_path=None,
        url_name=None,
        **kwargs):
    """
    Action view for public users
    """

    def decorator_for_func(func):
        # Attach the actor_roles to the function object itself.
        # StaffPermission will look for this attribute.

        current_permission_classes = [PublicUserPermission, ]

        # Proceed with the existing decoration chain, passing our specific permission_classes.
        return return_decorator(
            methods=list(methods),
            detail=detail,
            url_path=url_path,
            url_name=url_name,
            permission_classes=current_permission_classes,
            **kwargs
        )(func)

    return decorator_for_func


def professional_action_view(
        actor_roles=None,
        methods=('get', 'post', 'put'),
        detail=False,
        url_path=None,
        url_name=None,
        **kwargs):
    """Action decorator for professional users"""

    def decorator_for_func(func):
        # Attach the actor_roles to the function object itself.
        # StaffPermission will look for this attribute.
        setattr(func, 'required_action_roles', actor_roles)
        current_permission_classes = [PublicProfessionalPermission, ]

        # Proceed with the existing decoration chain, passing our specific permission_classes.
        return return_decorator(
            methods=list(methods),
            detail=detail,
            url_path=url_path,
            url_name=url_name,
            permission_classes=current_permission_classes,
            **kwargs
        )(func)

    return decorator_for_func


def snitch_action(func):
    """
    Decorator to report all actions taken on a parcel, or report
    requires func.parcel_number from the func/class
    """
    parcel_number = func.parcel_number


def states(func):
    """
    Validates and updates states of an application
    Accepts:
    current_node - for validation of permission for action
    next_node - try to automate this. If given, update. If not, maintain the state, pass action
    """


