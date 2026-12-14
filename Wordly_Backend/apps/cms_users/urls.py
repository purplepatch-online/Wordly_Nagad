from django.urls import path
# from .views import UserCreateView, UserListView, PermissionCreateView, RoleListView,GroupCreateView, GroupUpdateView, UserUpdateView
from .views import *
from quiz_project.urls import router
router.register(r'userlists',UserViewSet)

urlpatterns = [
    path('user_create/', UserCreateView.as_view(), name='user_create'),
    path('user_list/', UserListView.as_view(), name='user_list'),
    path('user_update/<int:pk>/', UserUpdateView.as_view(), name='user_update'),
    path('user_delete/<int:pk>/', DeleteView.as_view(), name='user_delete'),
    path('permission_create/', PermissionCreateView.as_view(), name='permission_create'),

    path('role_list/', RoleListView.as_view(), name='role_list'),
    path('role_create/', GroupCreateView.as_view(), name='role_create'),
    path('role_update/<int:pk>/', GroupUpdateView.as_view(), name='role_update'),

    # path('role_list2/', RolesListView.as_view(), name='role_list2'),
]
