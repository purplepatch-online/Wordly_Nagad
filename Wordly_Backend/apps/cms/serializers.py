from django.contrib.auth.models import User
from rest_framework import serializers

from apps.cms.models import Questions, Rules, Category, Weightage, ERulesDetails, Company, COLOR_PALETTES
from drf_extra_fields.fields import Base64ImageField


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        exclude = ('is_staff', 'is_superuser', 'is_active', 'groups', 'user_permissions', 'last_login')

    # def update(self, instance, validated_data):
    #     instance.set_password(validated_data['password'])
    #     # print(validated_data['password'])
    #     # instance.userprofile.otp = None
    #     # instance.userprofile.save()
    #     instance.save()
    #
    #     return instance


class QuestionSerializer(serializers.ModelSerializer):
    # created_at=serializers.DateTimeField(format="%Y-%m-%d %H:%M:%S")
    class Meta:
        model = Questions
        fields = "__all__"


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class WeightageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Weightage
        fields = "__all__"


class ERulesDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = ERulesDetails
        fields = "__all__"

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        # Ensure that logo defaults to the default URL if it is None
        if instance.logo is None or instance.logo == '':
            representation['logo'] = 'https://ms.quizard.live/static/logo/demoLogo.png'
        return representation


class RuleSerializer(serializers.ModelSerializer):
    erules_details = ERulesDetailsSerializer(source='ERulesDetails', read_only=True)

    class Meta:
        model = Rules
        fields = [
            'id', 'category', 'is_event', 'weightage', 'event_type', 'events',
            'round', 'question_set', 'passing_score', 'allocated_time',
            'banner_url', 'status', 'created_at', 'updated_at',
            'company', 'user', 'erules_details'
        ]


class QuizRulesSerializer(serializers.ModelSerializer):
    logo = Base64ImageField()
    colorPaletteName = serializers.SerializerMethodField()
    category_names = serializers.SerializerMethodField()
    # weightage_complexity = serializers.SerializerMethodField()

    class Meta:
        model = Rules
        fields = '__all__'

    def create(self, validated_data):
        default_user_id = 43441
        default_company_id = 19

        user = User.objects.get(id=default_user_id)
        company = Company.objects.get(id=default_company_id)

        validated_data['user'] = user
        validated_data['company'] = company

        return super().create(validated_data)

    def get_colorPaletteName(self, obj):
        color_palette_dict = dict(COLOR_PALETTES)
        return color_palette_dict.get(obj.colorPalette, None)

    def get_category_names(self, obj):
        # if isinstance(obj.category, list):  # Check if category is a list of IDs
        #     category_ids = obj.category  # `obj.category` is already a list of IDs
        #     categories = Category.objects.filter(id__in=category_ids).values_list('name', flat=True)
        #     return list(categories)
        # else:
        #     # If `obj.category` is a queryset, use .all() to fetch the names
        #     return list(obj.category.all().values_list('name', flat=True)) if obj.category.exists() else []
        return Category.objects.filter(id__in=obj.category).values_list('name', flat=True)





