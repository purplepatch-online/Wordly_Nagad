from import_export import resources
from .models import Questions

class QuestionResource(resources.ModelResource):
    class Meta:
        model = Questions
        import_id_fields = '__all__'
        skip_unchanged = True
        use_bulk = True