from django import forms
from .models import ParticipantDetail



class ParticipantDetailForm(forms.ModelForm):
    class Meta:
        model = ParticipantDetail
        fields = ['name',  'avatar_img']
