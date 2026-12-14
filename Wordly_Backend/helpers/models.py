from django.db import models
from django.forms import ModelMultipleChoiceField


# Create your models here.

class ModelMultipleChoiceField(ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        return obj.name

class ModelMultipleChoiceField2(ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        return obj.complexity_level
