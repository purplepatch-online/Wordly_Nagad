from django.contrib.auth import authenticate, login, get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from rest_framework import viewsets
from rest_framework.response import Response

from .forms import CustomUserCreationForm, PermissionForm, GroupForm, UserEditForm, CustomUserUpdateForm
from django.urls import reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404

from .models import Profile
from django.contrib.auth.models import User, Group, Permission
from .serializers import UsersSerializer

from ..cms.decorators import AllowedUsersMixin
from apps.cms.models import Company

User = get_user_model()






class SuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser

class RoleListView(SuperuserRequiredMixin,ListView):
    model = Group
    template_name = 'cms_user/role_list.html'
    context_object_name = 'roles'

    def get_queryset(self):
        return Group.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context

class GroupCreateView(SuperuserRequiredMixin,CreateView):
    model = Group
    form_class = GroupForm
    template_name = 'cms_user/role_create.html'
    success_url = reverse_lazy('role_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

    def form_valid(self, form):
        return super().form_valid(form)


class GroupUpdateView(SuperuserRequiredMixin,UpdateView):
    model = Group
    form_class = GroupForm
    template_name = 'cms_user/role_update.html'
    success_url = reverse_lazy('role_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_perms = Permission.objects.filter(id__in=[121,122,123,124]).values('id', 'codename', 'content_type_id').order_by('codename')
        # all_perms = Permission.objects.filter(id__in=[121,122,123,124]).order_by('codename')

        print(all_perms)

        context['extra_perms'] = all_perms
        context['values'] = list(self.object.permissions.all().values_list('id',flat=True))
        print(context)
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UsersSerializer

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        return Response(serializer.data)

    def perform_update(self, serializer):
        serializer.save()

    def partial_update(self, request, *args, **kwargs):
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)


class UserListView(LoginRequiredMixin, AllowedUsersMixin,ListView):
    # allowed_roles = ['admin']
    model = User
    template_name = 'cms_user/user_list.html'
    context_object_name = 'users'

    def get_queryset(self):
        if self.request.user.is_superuser:
            return User.objects.exclude(email='').exclude(email__isnull=True)
        if self.request.user.groups.filter(name='admin').exists():
            if hasattr(self.request.user, 'profile') and self.request.user.profile.company:
                company = self.request.user.profile.company
                return User.objects.filter(profile__company=company).exclude(id=self.request.user.id).exclude(
                    email='').exclude(email__isnull=True)
        return User.objects.none()



class UserCreateView(LoginRequiredMixin, AllowedUsersMixin,CreateView):
    # allowed_roles = ['admin']
    model = User
    form_class = CustomUserCreationForm
    template_name = 'cms_user/user_create.html'
    success_url = reverse_lazy('user_list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['request']=self.request
        return kwargs

    def form_valid(self, form):
        user = form.save(commit=False)

        username = form.cleaned_data['username']
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        roles = form.cleaned_data['roles']

        user.email = email
        user.set_password(password)
        user.save()

        user.groups.set([roles])

        return super().form_valid(form)

        form.save(commit=True)
        return super().form_invalid(form)
    def form_invalid(self, form):
        print(form)
        return self.render_to_response(self.get_context_data(form=form))



class UserUpdateView(LoginRequiredMixin, AllowedUsersMixin, UpdateView):
    # allowed_roles = ['admin']
    model = User
    form_class = CustomUserUpdateForm
    template_name = 'cms_user/user_update.html'
    success_url = reverse_lazy('user_list')
    context_object_name = 'user'

    def get_object(self, queryset=None):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.object
        context['groups'] = Group.objects.all()
        context['companies'] = Company.objects.all()

        return context

class DeleteView(LoginRequiredMixin, AllowedUsersMixin, DeleteView):
    # allowed_roles = ['admin']
    model = User
    context_object_name = 'users'
    success_url = reverse_lazy('user_list')

class PermissionCreateView(CreateView):
    template_name = 'cms_user/permission_create.html'
    form_class = PermissionForm
    success_url = reverse_lazy('permission_list')

    def form_valid(self, form):
        return super().form_valid(form)
