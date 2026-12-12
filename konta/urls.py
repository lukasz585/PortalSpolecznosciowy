from django.urls import path
from . import views

urlpatterns = [
    path("avatar/<uuid:pk>/", views.avatar, name="avatar"),
    path('rejestracja/', views.rejestracja, name='rejestracja'),
    path('logowanie/', views.logowanie, name='logowanie'),
    path('wylogowanie/', views.wylogowanie, name='wylogowanie'),
    path('profil/edycja/', views.edycja_profilu, name='edycja_profilu'),
    path('profil/<uuid:pk>/', views.profil, name='profil'),
    path('', views.strona_glowna, name='strona_glowna'),
    path('uzytkownicy/', views.lista_uzytkownikow, name='lista_uzytkownikow'),
]