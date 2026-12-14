from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView, UpdateView,DeleteView
from rest_framework import viewsets, status
from rest_framework.response import Response

from apps.campaign.forms import CampaignForm, AdnetworkForm
from apps.campaign.models import *
from django.views.generic.list import ListView

from apps.campaign.serializers import AdnetworkSerializer, CampaignSerializer
from apps.cms.decorators import AllowedUsersMixin


# Create your views here.
class SuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser
class AdnetworkViewSet(viewsets.ModelViewSet):
    queryset = Adnetwork.objects.all()
    serializer_class = AdnetworkSerializer

class AdnetworkList(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin,ListView):
    # allowed_roles = ['admin']
    model = Adnetwork
    template_name = 'campaign/adnetwork_list.html'
    queryset = Adnetwork.objects.all()

class AdnetworkCreate(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, CreateView):
    # allowed_roles = ['admin']
    model = Adnetwork
    template_name = 'campaign/adnetwork_create.html'
    form_class = AdnetworkForm
    success_url = reverse_lazy('adnetwork_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['adnetworks'] = Adnetwork.objects.all()
        return context

class AdnetworkUpdate(LoginRequiredMixin, AllowedUsersMixin, UpdateView):
    # allowed_roles = ['admin']
    model = Adnetwork
    template_name = 'campaign/adnetwork_update.html'
    form_class = CampaignForm
    success_url = reverse_lazy('adnetwork_list')
    context_object_name = 'adnetwork'
    # slug_url_kwarg = 'id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        return context

class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer



class CampaignList(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin,ListView):
    # allowed_roles = ['admin']
    model = Campaign
    template_name = 'campaign/campaign_list.html'
    queryset = Campaign.objects.all().order_by('-id')


class CampaignCreate(LoginRequiredMixin, AllowedUsersMixin, SuperuserRequiredMixin, CreateView):
    # allowed_roles = ['admin']
    model = Campaign
    template_name = 'campaign/campaign_create.html'
    form_class = CampaignForm
    success_url = reverse_lazy('campaign_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['adnetworks'] = Adnetwork.objects.all()
        context['portals'] = Company.objects.filter(companyStatus='active')
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super(CampaignCreate, self).form_valid(form)

class CampaignUpdate(LoginRequiredMixin, AllowedUsersMixin, UpdateView):
    # allowed_roles = ['admin']
    model = Campaign
    template_name = 'campaign/campaign_update.html'
    form_class = CampaignForm
    success_url = reverse_lazy('campaign_list')
    context_object_name = 'campaign'
    # slug_url_kwarg = 'id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['adnetworks'] = Adnetwork.objects.all()

        return context


class CampaignDeleteView(DeleteView, LoginRequiredMixin, AllowedUsersMixin):
    # allowed_roles = ['admin', 'content writer']
    model = Campaign
    context_object_name = 'campaign'
    success_url = reverse_lazy('campaign_list')
