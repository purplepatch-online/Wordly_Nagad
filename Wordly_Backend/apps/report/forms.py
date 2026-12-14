from crispy_forms.bootstrap import PrependedText
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Div, Submit, Button, HTML
from django import forms
from .models import FollowupLog, Winner
import requests


class FollowupLogForm(forms.ModelForm):
    class Meta:
        model = FollowupLog
        fields = ['winner', 'isPrizeGiven', 'prizeDetails', 'prizeGivenDate', 'message', 'status']


class WinnerForm(forms.ModelForm):
    # prizeGivenDate = forms.DateField()

    class Meta:
        model = Winner
        fields = ['id','status', 'prizeDetails', 'prizeGivenDate', 'prizeAmount']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'tag_form'

        print(self.data)

        self.helper.layout = Layout(
            Row(
                Column('status', css_class='form-group col-md-12 mb-0'),
                # Column('id', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('prizeDetails', css_class='form-group prize_given col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('prizeAmount', css_class='form-group prize_given col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('prizeGivenDate', css_class='form-group prize_given col-md-12 mb-0'),
                css_class='form-row'
            ),
            # Row(
            #     Column('message', css_class='form-group prize_given col-md-12 mb-0'),
            #     css_class='form-row'
            # ),

            Div(
                HTML('<div id="div_id_message" class="mb-3"> <label for="id_message" class="form-label">Message</label> <textarea name="message" cols="40" rows="10" class="textarea form-control" id="id_message"></textarea> <sider-quick-compose-btn data-gpts-theme="light"></sider-quick-compose-btn></div>'),
            ),


            Div(

                Submit('submit', 'Save', css_class='btn btn-block submit_button custom-placeholder'),

                css_class='d-flex justify-content-between'
            )

        )


class UserInfoForm(forms.Form):
    user_id = forms.IntegerField(label='User ID')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Submit'))