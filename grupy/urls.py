from django.urls import path
from . import views
from posty.views import dodaj
urlpatterns=[path("<uuid:pk>/edycja/",views.edytuj,name="grupa_edytuj"),path("<uuid:pk>/usun/",views.usun,name="grupa_usun"),path('',views.lista,name='grupy'),path('dodaj/',views.dodaj,name='grupa_dodaj'),path('<uuid:pk>/',views.szczegoly,name='grupa'),path('<uuid:pk>/dolacz/',views.dolacz,name='grupa_dolacz'),path('<uuid:pk>/czlonek/<uuid:czlonek_pk>/<str:akcja>/',views.decyzja,name='grupa_decyzja'),path('<uuid:grupa_pk>/post/',dodaj,name='grupa_post')]
