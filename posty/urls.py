from django.urls import path
from . import views
urlpatterns=[path('',views.feed,name='feed'),path('dodaj/',views.dodaj,name='post_dodaj'),path('<uuid:pk>/',views.szczegoly,name='post'),path('<uuid:pk>/edycja/',views.edytuj,name='post_edytuj'),path('<uuid:pk>/usun/',views.usun,name='post_usun'),path('<uuid:pk>/komentarz/',views.komentuj,name='post_komentuj'),path('<uuid:pk>/polub/',views.polub,name='post_polub'),path('<uuid:pk>/zdjecie/',views.zdjecie,name='post_zdjecie')]
