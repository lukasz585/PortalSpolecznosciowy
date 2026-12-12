
from django.urls import path
from . import views

urlpatterns = [
    path(
        'zaproszenie/wyslij/<uuid:pk>/',
        views.wyslij_zaproszenie,
        name='wyslij_zaproszenie'
    ),
    path(
        'zaproszenia/',
        views.otrzymane_zaproszenia,
        name='otrzymane_zaproszenia'
    ),
    path(
        'zaproszenie/zaakceptuj/<uuid:pk>/',
        views.zaakceptuj_zaproszenie,
        name='zaakceptuj_zaproszenie'
    ),
    path(
        'zaproszenie/odrzuc/<uuid:pk>/',
        views.odrzuc_zaproszenie,
        name='odrzuc_zaproszenie'
    ),
    path(
    'lista/',
    views.lista_znajomych,
    name='lista_znajomych'
    ),
    path(
        'usun/<uuid:pk>/',
        views.usun_znajomego,
        name='usun_znajomego'
    ),
    path(
        'zablokuj/<uuid:pk>/', 
        views.zablokuj_uzytkownika, 
        name='zablokuj_uzytkownika'),
    path(
        'odblokuj/<uuid:pk>/', 
        views.odblokuj_uzytkownika, 
        name='odblokuj_uzytkownika'),
    path(
        'zablokowani/', 
        views.zablokowani_uzytkownicy, 
        name='zablokowani_uzytkownicy'),
]
