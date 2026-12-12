
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        USER = 'USER', 'Użytkownik'
        MODERATOR = 'MODERATOR', 'Moderator'
        ADMIN = 'ADMIN', 'Administrator'

    class Privacy(models.TextChoices):
        PUBLIC = 'PUBLIC', 'Profil publiczny'
        FRIENDS = 'FRIENDS', 'Tylko znajomi'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    email = models.EmailField(unique=True)

    rola = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER
    )

    zablokowany = models.BooleanField(default=False)

    blokada_do = models.DateTimeField(null=True, blank=True)

    @property
    def czy_zablokowany(self):
        from django.utils import timezone
        return self.zablokowany or (self.blokada_do is not None and self.blokada_do > timezone.now())

    # Dodatkowe informacje o profilu
    avatar = models.ImageField(
        upload_to='avatary/',
        blank=True,
        null=True
    )

    opis = models.TextField(
        max_length=500,
        blank=True
    )

    miasto = models.CharField(
        max_length=100,
        blank=True
    )

    data_urodzenia = models.DateField(
        blank=True,
        null=True
    )

    prywatnosc = models.CharField(
        max_length=10,
        choices=Privacy.choices,
        default=Privacy.PUBLIC
    )

    def __str__(self):
        return self.username
