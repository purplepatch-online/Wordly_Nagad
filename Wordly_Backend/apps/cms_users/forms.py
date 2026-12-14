from crispy_forms.bootstrap import StrictButton
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Button, Submit
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User, Group
from django.forms import ModelForm

from apps.cms_users.models import Profile
from tabular_permissions.widgets import TabularPermissionsWidget

from apps.cms.models import Company
from django.contrib.auth.models import Permission

class CustomUserCreationForm(forms.ModelForm):
    username = forms.CharField(required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(required=True)
    company = forms.ModelChoiceField(queryset=Company.objects.all(), required=False,widget=forms.Select)
    roles = forms.ModelChoiceField(queryset=Group.objects.all(), required=False, widget=forms.Select)
    msisdn = forms.IntegerField(required=True)
    designation = forms.CharField(required=True)


    class Meta:
        model = User
        fields = ('username', 'email', 'password','msisdn', 'designation', 'roles', 'company')

    def __init__(self, *args, **kwargs):
        request = kwargs.pop("request")
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)
        self.fields['roles'].queryset = Group.objects.all()
        self.helper = FormHelper(self)
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'

        if hasattr(request.user, 'profile') and request.user.profile.company:
            self.fields['company'].initial = request.user.profile.company.id
            self.fields['roles'].initial = 2
            self.fields['roles'].label=False
            self.fields['company'].label=False
            self.fields['company'].widget.attrs['style']='display:none'
            self.fields['roles'].widget.attrs['style']='display:none'

        self.helper.layout = Layout(
            'username',
            'email',
            'msisdn',
            'designation',
            'password',
            'roles',
            'company',
            Submit('submit','Create User', css_class='btn-default'),

        )

    def save(self, commit=True):
        user = super(CustomUserCreationForm, self).save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            roles = self.cleaned_data.get('roles')
            if roles:
                user.groups.set([roles])
                # Check if a profile already exists for this user
                if not Profile.objects.filter(user=user).exists():
                    # Create the Profile instance only if it doesn't exist
                    Profile.objects.create(
                        user=user,
                        msisdn=self.cleaned_data['msisdn'],
                        designation=self.cleaned_data['designation'],
                        company=self.cleaned_data['company']
                    )
        return user



class CustomUserUpdateForm(forms.ModelForm):
    username = forms.CharField(required=True)
    email = forms.EmailField(required=True)
    company = forms.ModelChoiceField(queryset=Company.objects.all(), required=False, widget=forms.Select)
    roles = forms.ModelMultipleChoiceField(queryset=Group.objects.all(), required=False, widget=forms.Select)
    msisdn = forms.IntegerField(required=True)
    designation = forms.CharField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'msisdn', 'designation', 'roles', 'company')

    def __init__(self, *args, **kwargs):
        super(CustomUserUpdateForm, self).__init__(*args, **kwargs)
        self.fields['roles'].queryset = Group.objects.all()
        self.helper = FormHelper(self)
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'

        self.helper.layout = Layout(
            'username',
            'email',
            'msisdn',
            'designation',
            'roles',
            'company',
            Submit('submit', 'Update User', css_class='btn-default'),
        )

    def save(self, commit=True):
        user = super(CustomUserUpdateForm, self).save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            roles = self.cleaned_data.get('roles')
            if roles:
                user.groups.set(roles)
            profile, created = Profile.objects.get_or_create(user=user)
            # Update the Profile instance
            profile.msisdn = self.cleaned_data['msisdn']
            profile.designation = self.cleaned_data['designation']
            profile.company = self.cleaned_data['company']
            profile.save()
        return user



class PermissionForm(forms.ModelForm):
    class Meta:
        model = Permission
        fields = ('name', 'content_type', 'codename')

    def __init__(self, *args, **kwargs):
        super(PermissionForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper(self)
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-lg-2'
        self.helper.field_class = 'col-lg-8'

        self.helper.layout = Layout(
            'name',
            'content_type',
            'codename',
            Submit('submit', 'Save Permission', css_class='btn-default'),
        )


# class RoleForm(forms.ModelForm):
#     class Meta:
#         model = Group
#         fields = ['name']
#
#     def __init__(self, *args, **kwargs):
#         super(RoleForm, self).__init__(*args, **kwargs)
#         self.helper = FormHelper(self)
#         self.helper.form_class = 'form-horizontal'
#         self.helper.label_class = 'col-lg-2'
#         self.helper.field_class = 'col-lg-8'
#
#         self.helper.layout = Layout(
#             'name',
#
#             Submit('submit', 'Add', css_class='btn-default'),
#         )


# class GroupForm(ModelForm):
#     class Meta:
#         model = Group
#         fields = '__all__'
#
#     def init(self, *args, **kwargs):
#         self.request = kwargs.pop("request")
#         user = self.request.user
#         super(GroupForm, self).init(*args, **kwargs)
#         if self.initial:
#             pass
#         permission = Permission.objects.all()
#         self.fields['permissions'].widget = TabularPermissionsWidget(verbose_name='perm', is_stacked=False,permission=permission)



class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request")
        super(GroupForm, self).__init__(*args, **kwargs)
        self.fields['permissions'].widget = TabularPermissionsWidget(
            verbose_name='perm',
            is_stacked=False
        )

class UserEditForm(ModelForm):
    class Meta:
        model = User
        fields = '__all__'
