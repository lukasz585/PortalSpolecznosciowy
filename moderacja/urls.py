from django.urls import path
from . import views
urlpatterns=[path("role/<uuid:pk>/blokada/",views.blokada_konta,name="blokada_konta"),path('',views.panel,name='moderacja'),path('role/',views.role,name='role'),path('role/<uuid:pk>/',views.zmien_role,name='zmien_role'),path('zglos/<str:rodzaj>/<uuid:pk>/',views.zglos,name='zglos'),path('<uuid:pk>/',views.szczegoly,name='zgloszenie')]
