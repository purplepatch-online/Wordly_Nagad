from django.db import models

from apps.cms.models import Company

LEVEL_CHOICES = [
    (3, '3-letter'),
    (4, '4-letter'),
    (5, '5-letter'),
    (6, '6-letter'),
]

CATEGORY_CHOICES = [
    (1, 'EN'),
    (2, 'BN'),
]
STATUS = (
    ('active','Active'),
    ('inactive','Inactive')
)
class Word(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, default=None, null=True, blank=True)
    text = models.CharField(max_length=6)
    level = models.IntegerField(choices=LEVEL_CHOICES)
    category = models.CharField(max_length=2, choices=CATEGORY_CHOICES)
    status = models.CharField(choices=STATUS,max_length=8, default='active')

    def save(self, *args, **kwargs):
        self.text = self.text.upper()
        self.level = len(self.text)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.text} ({self.get_level_display()}, {self.get_category_display()},{self.get_status_display()})"
