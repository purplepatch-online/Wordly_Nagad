from django.db import models
from django.contrib.auth.models import User

RULES_STATUS = (
    ('active','Active'),
    ('inactive','Inactive')
)

EVENT_TYPE = (
    ('daily','Daily'),
    ('tournament','Tournament'),
    ('category','Category'),
    ('test','Test')
)
# RULES_STATUS = (
#     (0,'Active'),
#     (1,'Inactive')
# )
COMPANY_STATUS = (
    ('active','Active'),
    ('inactive','Inactive')
)



APPROVE_STATUS = (
    ('pending', 'Pending'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected')
)

CATEGORY_STATUS = (
    ('yes', 'YES'),
    ('no', 'NO')
)


QUIZ_TYPES = (
    ('single_choice', 'Single Choice'),
    ('multiple_choice', 'Multiple Choice'),
)

THEMES = (
    ('#000000', 'Dark'),
    ('#FFFFFF', 'Light'),
    ('#FFDAB9', 'Pastel'),
    ('#808080', 'Modern'),
)


COLOR_PALETTES = (
    ('linear-gradient(to top, rgb(255, 240, 0) 0%, rgb(0, 128, 0) 100%)', 'Green'),
    ('linear-gradient(to top, rgb(109, 213, 237) 0%, rgb(33, 147, 176) 100%)', 'Blue'),
    ('linear-gradient(to top, rgb(221, 204, 244) 0%, rgb(103, 88, 137) 100%)', 'Lavender'),
    ('linear-gradient(to top, rgb(254, 180, 123) 0%, rgb(255, 126, 95) 100%)', 'Red'),
    ('linear-gradient(to top, rgb(106, 68, 157) 0%, rgb(11, 1, 33) 100%)', 'Purple'),
)

LANGUAGES = (
    ('bangla', 'Bangla'),
    ('english', 'English'),
    ('both', 'Both'),
)
LEADERBOARD_DURATIONS = (
    ('weekly', 'Weekly'),
    ('fortnightly', 'Fortnightly'),
    ('monthly', 'Monthly'),
)

class Company(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=200, null=True, blank=True, unique=True)
    msisdn = models.IntegerField(default=None, unique=True)
    companyStatus = models.CharField(choices=COMPANY_STATUS, max_length=200, default='active')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    def __str__(self):
        return self.name


class Weightage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    complexity_level = models.IntegerField(null=True, default=1, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    def __str__(self):
        return str(self.complexity_level) if self.complexity_level is not None else ""

class Category(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    def __str__(self):
        return self.name

class Subcategory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default=None, null=True, blank=True)
    name = models.CharField(max_length=200, null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    def __str__(self):
        return self.name

class Questions(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, default=None, null=True, blank=True)
    weightage = models.JSONField(default=list, null=True, blank=True)
    question = models.CharField(max_length=400, default=None)
    options_nub = models.IntegerField(null=True, default=None, blank=True)
    option1 = models.CharField(max_length=200, default=None)
    option2 = models.CharField(max_length=200, default=None)
    option3 = models.CharField(max_length=200, null=True, blank=True)
    option4 = models.CharField(max_length=200, null=True, blank=True)
    ans = models.CharField(max_length=200, default=None)
    time_allocated = models.IntegerField(default=0)
    status = models.CharField(choices=APPROVE_STATUS, max_length=200, default='approved')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    class Meta:
        unique_together = ('company', 'question', 'status')
        indexes = [
            models.Index(fields=['company_id', 'category_id', 'status']),
        ]

    def __str__(self):
        return self.question


class Rules(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None, null=True, blank=True)
    category = models.JSONField(default=list, null=True, blank=True)
    is_event = models.BooleanField(default=True)
    weightage = models.JSONField(default=list, null=True, blank=True)
    event_type = models.CharField(choices=EVENT_TYPE, max_length=200, default='test')
    events = models.CharField(max_length=200, null=True) #quizname
    round = models.IntegerField(default=None, blank=True, null=True)
    question_set = models.CharField(max_length=2000, null=True)
    passing_score = models.IntegerField(default=0)
    allocated_time = models.IntegerField(default=0)
    banner_url = models.CharField(max_length=9000, null=True)
    status = models.CharField(choices=RULES_STATUS,max_length=200, default='active')
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)
    type = models.CharField(max_length=20, choices=QUIZ_TYPES, default="Single Choice")
    colorPalette = models.CharField(max_length=100, choices=COLOR_PALETTES, default='COLOR_PALETTES')
    logo = models.ImageField(upload_to='quiz_logos/', blank=True, null=True)
    theme = models.CharField(max_length=100, choices=THEMES, default="THEMES")
    language = models.CharField(max_length=50, choices=LANGUAGES, default="English")
    sdate = models.DateField(default='2024-01-01')
    edate = models.DateField(default='2024-01-01')
    leaderboardDuration = models.CharField(max_length=50, choices=LEADERBOARD_DURATIONS, default='Weekly')
    termsConditions = models.TextField(default='tc')
    winningPrize = models.BooleanField(default=False)
    prize1 = models.CharField(max_length=255, blank=True, null=True)
    prize2 = models.CharField(max_length=255, blank=True, null=True)
    prize3 = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.status


class ERulesDetails(models.Model):
    rules = models.OneToOneField(Rules, on_delete=models.CASCADE, related_name='ERulesDetails')
    quiz_name = models.CharField(max_length=255, null=True, blank=True)
    theme = models.CharField(max_length=255, null=True, blank=True)
    logo = models.ImageField(upload_to='images/', null=True, blank=True, default='https://ms.quizard.live/static/logo/demoLogo.png')
    logo_position = models.CharField(max_length=50, null=True, blank=True)
    language = models.CharField(max_length=100, null=True, blank=True)
    type = models.CharField(max_length=100, null=True, blank=True)
    tcText = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, auto_now_add=False, blank=True, null=True)

    def __str__(self):
        return self.quiz_name or 'Rules Details'


