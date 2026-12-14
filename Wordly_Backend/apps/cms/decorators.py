from django.http import HttpResponse
from django.shortcuts import redirect
from .views import *

# class UnauthenticatedUserRedirect(View):
#     def __init__(self, view_func, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         self.view_func = view_func
#
#     def dispatch(self, request, *args, **kwargs):
#         if request.user.is_authenticated:
#             return redirect('questions')
#         else:
#             return self.view_func(request, *args, **kwargs)
class AllowedUsersMixin:
    allowed_roles = ['admin']

    def dispatch(self, request, *args, **kwargs):
        group = None
        if request.user.groups.exists():
            group = request.user.groups.all()[0].name

        # if group in self.allowed_roles:
        #     return super().dispatch(request, *args, **kwargs)
        # else:
        #     return HttpResponse('You are not authorized')
        return super().dispatch(request, *args, **kwargs)
