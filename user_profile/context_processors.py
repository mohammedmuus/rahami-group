from django.contrib.auth.models import User

def user_group_context(request):
    if request.user.is_authenticated:
        try:
            return {"user_group": request.user.userprofile.group}
        except User.userprofile.RelatedObjectDoesNotExist:
            return {"user_group": None}
    return {"user_group": None}