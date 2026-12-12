from django.urls import path
from . import views
urlpatterns=[path('',views.lista,name='wiadomosci'),path('nowa/<uuid:pk>/',views.rozpocznij,name='rozmowa_nowa'),path('<uuid:pk>/',views.rozmowa,name='rozmowa')]
