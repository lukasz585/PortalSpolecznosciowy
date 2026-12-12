from django.db.models import Q
from .models import Blokada, Zaproszenie


def czy_istnieje_blokada(user1, user2):
    return Blokada.objects.filter(
        Q(blokujacy=user1, zablokowany=user2) |
        Q(blokujacy=user2, zablokowany=user1)
    ).exists()


def czy_sa_znajomymi(user1, user2):
    return Zaproszenie.objects.filter(
        Q(nadawca=user1, odbiorca=user2) |
        Q(nadawca=user2, odbiorca=user1),
        status=Zaproszenie.Status.AKCEPTOWANE
    ).exists()