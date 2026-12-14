from django.shortcuts import render
from apps.word.models import Word
from rest_framework import viewsets, status
from apps.word.serializers import WordSerializer
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView, DeleteView


# Create your views here.
class WordViewSet(viewsets.ModelViewSet):
    queryset = Word.objects.all()
    serializer_class = WordSerializer



class WordListView(ListView):
    model = Word
    template_name = 'word/word_list.html'
    context_object_name = 'words'
    queryset = Word.objects.all()