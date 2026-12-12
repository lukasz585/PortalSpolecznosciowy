
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q, F


class Zaproszenie(models.Model):

    class Status(models.TextChoices):
        OCZEKUJE = 'OCZEKUJE', 'Oczekuje'
        AKCEPTOWANE = 'AKCEPTOWANE', 'Zaakceptowane'
        ODRZUCONE = 'ODRZUCONE', 'Odrzucone'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    nadawca = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='wyslane_zaproszenia'
    )

    odbiorca = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='otrzymane_zaproszenia'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OCZEKUJE
    )

    data_utworzenia = models.DateTimeField(auto_now_add=True)

    data_aktualizacji = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['nadawca', 'odbiorca'],
                name='unikalne_zaproszenie_uzytkownikow'
            ),
            models.CheckConstraint(
                condition=~Q(nadawca=F('odbiorca')),
                name='uzytkownik_nie_moze_zaprosic_siebie'
            ),
        ]

        ordering = ['-data_utworzenia']

    def __str__(self):
        return f'{self.nadawca} -> {self.odbiorca} ({self.status})'

class Blokada(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    blokujacy = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='zablokowani_uzytkownicy'
    )

    zablokowany = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='zablokowany_przez'
    )

    data_utworzenia = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['blokujacy', 'zablokowany'],
                name='unikalna_blokada_uzytkownika'
            ),
            models.CheckConstraint(
                condition=~Q(blokujacy=F('zablokowany')),
                name='uzytkownik_nie_moze_zablokowac_siebie'
            )
        ]

    def __str__(self):
        return f'{self.blokujacy} blokuje {self.zablokowany}'