from django.contrib.auth.models import User
from django.forms import ModelForm, ClearableFileInput
from django.contrib.auth.forms import AuthenticationForm


from django import forms
from apps.cms.models import Questions, Rules, Company, Category, Weightage
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field

from helpers.models import ModelMultipleChoiceField, ModelMultipleChoiceField2
import json

# class QuestionForm(ModelForm):
#     class Meta:
#         model = Questions
#         fields = '__all__'

class QuestionForm(forms.ModelForm):
    category = forms.ModelChoiceField(queryset=Category.objects.all(),
                                      widget=forms.Select(attrs={'class': 'form-control'})),
    weightage = forms.ModelChoiceField(queryset=Weightage.objects.all(),
                                      widget=forms.Select(attrs={'class': 'form-control'}))

    class Meta:
        model = Questions
        fields = ['question', 'category', 'options_nub', 'option1', 'option2', 'option3', 'option4', 'ans', 'weightage','company', 'time_allocated', 'status']
        widgets = {
            'question': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'options_nub': forms.NumberInput(attrs={'class': 'form-control'}),
            'option1': forms.NumberInput(attrs={'class': 'form-control'}),
            'option2': forms.NumberInput(attrs={'class': 'form-control'}),
            'option3': forms.NumberInput(attrs={'class': 'form-control'}),
            'option4': forms.TextInput(attrs={'class': 'form-control'}),
            'ans': forms.TextInput(attrs={'class': 'form-control'}),
            'weightage': forms.TextInput(attrs={'class': 'form-control'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'time_allocated': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        # request = kwargs.pop("request")
        super(QuestionForm, self).__init__(*args, **kwargs)
        self.fields['category'].empty_label = 'Select Category'
        self.fields['weightage'].empty_label = 'Select Weightage'
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        # if request.user.profile.company:
        #     self.fields['company'].initial = request.user.profile.company.id
        self.helper.layout = Layout(
            Row(

                Column('question', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('category', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('options_nub', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('option1', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('option2', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('option3', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('option4', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('ans', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('weightage', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('time_allocated', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),

            Field('csrfmiddlewaretoken', type='hidden'),
            # Field('company'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))

class CategoryRuleForm(forms.ModelForm):
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False)
    weightage = forms.ModelChoiceField(queryset=Weightage.objects.all(), required=False)

    class Meta:
        model = Rules
        fields = ['event_type', 'events', 'category','weightage','round', 'question_set', 'allocated_time', 'passing_score', 'banner_url', 'status']
        widgets = {
            'event_type': forms.TextInput(attrs={'class': 'form-control'}),
            'events': forms.TextInput(attrs={'class': 'form-control'}),
            'round': forms.NumberInput(attrs={'class': 'form-control'}),
            'question_set': forms.NumberInput(attrs={'class': 'form-control'}),
            'allocated_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'passing_score': forms.NumberInput(attrs={'class': 'form-control'}),
            'banner_url': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(CategoryRuleForm, self).__init__(*args, **kwargs)
        self.fields['category'].widget.attrs.update({'class': 'form-control'})
        self.fields['weightage'].widget.attrs.update({'class': 'form-control'})
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id='cat_rule_form'
        self.helper.layout = Layout(
            Row(
                Column('event_type', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('events', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('category', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('weightage', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('round', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('question_set', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('allocated_time', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('passing_score', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('banner_url', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('status', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))

class RuleForm(forms.ModelForm):
    category = ModelMultipleChoiceField(queryset=Category.objects.all(), required=False)
    weightage = ModelMultipleChoiceField2(queryset=Weightage.objects.all(), required=False)
    class Meta:
        model = Rules
        fields = ['event_type', 'events', 'category','weightage','round', 'question_set', 'allocated_time', 'passing_score', 'banner_url', 'status']
        widgets = {
            'event_type': forms.TextInput(attrs={'class': 'form-control'}),
            'events': forms.TextInput(attrs={'class': 'form-control'}),
            'round': forms.NumberInput(attrs={'class': 'form-control'}),
            'question_set': forms.NumberInput(attrs={'class': 'form-control'}),
            'allocated_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'passing_score': forms.NumberInput(attrs={'class': 'form-control'}),
            'banner_url': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(RuleForm, self).__init__(*args, **kwargs)
        self.fields['category'].widget.attrs.update({'class': 'form-control'})
        self.fields['weightage'].widget.attrs.update({'class': 'form-control'})
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id='rule_form'
        self.helper.layout = Layout(
            Row(

                Column('event_type', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('events', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('category', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('weightage', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('round', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('question_set', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('allocated_time', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('passing_score', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('banner_url', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('status', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),

            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))


class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Username')
    password = forms.CharField(label='Password', widget=forms.PasswordInput)

    class Meta:
        model=User
        fields = ('username',  'password')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Login', css_class='login-btn'))
        # Define the layout using Crispy Forms' Layout class
        self.helper.layout = Layout(
            'username',
            'password',
            'submit'
        )


class RegistrationForm(ModelForm):
    username = forms.CharField(label='Username')
    email = forms.EmailField(label='Email')
    password = forms.CharField(label='Password', widget=forms.PasswordInput)

    class Meta:
        model=User
        fields = ('username','email', 'password')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'registration_form'
        self.helper.add_input(Submit('submit', 'Register', css_class='btn-primary'))
        # Define the layout using Crispy Forms' Layout class
        self.helper.layout = Layout(

            'username',
            'email',
            'password',
            'submit'
        )

    def save(self):
        data = self.cleaned_data
        user = User(username=data['username'], email=data['email'])
        user.set_password(data['password'])
        user.save()

        # return self.instance




class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['email', 'name', 'msisdn']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'msisdn': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(CompanyForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(

                Column('email', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('name', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),
            Row(
                Column('msisdn', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),

            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(CategoryForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(

            Row(
                Column('name', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),


            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))



class WeightageForm(forms.ModelForm):
    class Meta:
        model = Weightage
        fields = ['complexity_level']
        widgets = {
            'complexity_level': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(WeightageForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('complexity_level', css_class='form-group col-md-12 mb-0'),
                css_class='form-row'
            ),

            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))


#
# class QuizRuleForm(forms.ModelForm):
#     category = ModelMultipleChoiceField(queryset=Category.objects.all(), required=False)
#     weightage = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter weightage as JSON array'}), required=False)
#
#     class Meta:
#         model = Rules
#         exclude = ['user', 'company']
#         widgets = {
#             'event_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter event type'}),
#             'events': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter events'}),
#             'is_event': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
#             'round': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter round number'}),
#             'question_set': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Enter questions'}),
#             'passing_score': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter passing score'}),
#             'allocated_time': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter allocated time (seconds)'}),
#             'banner_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Enter banner URL'}),
#             'status': forms.Select(attrs={'class': 'form-control'}),
#         }
#
#     def clean_category(self):
#         category = self.cleaned_data.get('category')
#         if not category:
#             raise forms.ValidationError("Category cannot be empty.")
#         return category
#
#     def clean_weightage(self):
#         weightage = self.cleaned_data.get('weightage')
#         if weightage:
#             try:
#                 # Check if weightage is a valid JSON array
#                 weightage_data = json.loads(weightage)
#                 if not isinstance(weightage_data, list):
#                     raise forms.ValidationError("Weightage must be a JSON array.")
#             except json.JSONDecodeError:
#                 raise forms.ValidationError("Invalid JSON format for weightage.")
#         return weightage
#


class QuizRuleForm(forms.ModelForm):
    category = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=forms.SelectMultiple,
        required=False
    )
    weightage = ModelMultipleChoiceField2(queryset=Weightage.objects.all(), required=False)

    class Meta:
        model = Rules
        fields = [
            'event_type', 'events', 'category', 'weightage', 'round', 'question_set',
            'allocated_time', 'passing_score', 'banner_url', 'status', 'colorPalette',
            'logo', 'theme', 'language', 'sdate', 'edate', 'leaderboardDuration',
            'termsConditions', 'winningPrize', 'prize1', 'prize2', 'prize3'
        ]
        widgets = {
            'event_type': forms.TextInput(attrs={'class': 'form-control'}),
            'events': forms.TextInput(attrs={'class': 'form-control'}),
            'round': forms.NumberInput(attrs={'class': 'form-control'}),
            'question_set': forms.NumberInput(attrs={'class': 'form-control'}),
            'allocated_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'passing_score': forms.NumberInput(attrs={'class': 'form-control'}),
            'banner_url': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.TextInput(attrs={'class': 'form-control'}),
            'colorPalette': forms.Select(attrs={'class': 'form-control'}),
            'theme': forms.Select(attrs={'class': 'form-control'}),
            'language': forms.Select(attrs={'class': 'form-control'}),
            'sdate': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'edate': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'leaderboardDuration': forms.Select(attrs={'class': 'form-control'}),
            'termsConditions': forms.Textarea(attrs={'class': 'form-control'}),
            'winningPrize': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'prize1': forms.TextInput(attrs={'class': 'form-control'}),
            'prize2': forms.TextInput(attrs={'class': 'form-control'}),
            'prize3': forms.TextInput(attrs={'class': 'form-control'}),
            'logo': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super(QuizRuleForm, self).__init__(*args, **kwargs)
        self.fields['category'].widget.attrs.update({'class': 'form-control'})
        self.fields['weightage'].widget.attrs.update({'class': 'form-control'})

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'rule_form'
        self.helper.layout = Layout(
            Row(Column('event_type', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('events', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('category', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('weightage', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('round', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('question_set', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('allocated_time', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('passing_score', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('banner_url', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('status', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('colorPalette', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('logo', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('theme', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('language', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('sdate', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('edate', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('leaderboardDuration', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('termsConditions', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('winningPrize', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('prize1', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('prize2', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Row(Column('prize3', css_class='form-group col-md-12 mb-0'), css_class='form-row'),
            Field('csrfmiddlewaretoken', type='hidden'),
        )
        self.helper.add_input(Submit('submit', 'Submit', css_class='btn btn-primary'))

