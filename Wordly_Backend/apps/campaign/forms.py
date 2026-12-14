from django.forms import ModelForm
from django.contrib.auth.forms import AuthenticationForm


from django import forms
from apps.campaign.models import Adnetwork, Campaign
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field



class CampaignForm(forms.ModelForm):
    name = forms.CharField(required=True)
    service = forms.EmailField(required=True)
    vendor = forms.ModelChoiceField(queryset=Adnetwork.objects.all(), required=False, widget=forms.Select(attrs={'class': 'form-control'}))
    campaign_type = forms.CharField(required=True)
    status = forms.CharField(required=True)
    payout = forms.CharField(required=True)
    url = forms.CharField(required=True)
    passback_url = forms.URLField(required=False, widget=forms.URLInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Campaign
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'service': forms.TextInput(attrs={'class': 'form-control'}),
            'campaign_type': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
            'payout': forms.TextInput(attrs={'class': 'form-control'}),
            'url': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(CampaignForm, self).__init__(*args, **kwargs)
        self.fields['vendor'].empty_label = 'Select Vendor'
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('service', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('vendor', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('campaign_type', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('status', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('payout', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('url', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('passback_url', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))


class AdnetworkForm(forms.ModelForm):
    name = forms.CharField(required=True)
    description = forms.CharField(required=False)

    class Meta:
        model = Adnetwork
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(AdnetworkForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('description', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),

            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))
