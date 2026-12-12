import logging
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from .models import User
from znajomi.models import Blokada


def audyt(request, akcja, obiekt=None):
    logging.getLogger('bezpieczenstwo').info(
        'akcja=%s user=%s ip=%s obiekt=%s', akcja,
        request.user.pk, request.META.get('REMOTE_ADDR'), obiekt)


def odmow_dostepu(request, obiekt=None):
    audyt(request, 'odmowa', obiekt)
    raise PermissionDenied


def pobierz_dozwolony(request, queryset, pk):
    obiekt = queryset.filter(pk=pk).first()
    if obiekt is None:
        odmow_dostepu(request, pk)
    return obiekt


def administrator(user):
    return user.is_authenticated and (user.rola == User.Role.ADMIN or user.is_superuser)


def widoczni_uzytkownicy(user):
    from django.utils import timezone
    return User.objects.filter(zablokowany=False).filter(Q(blokada_do__isnull=True)|Q(blokada_do__lte=timezone.now())).exclude(
        pk__in=Blokada.objects.filter(blokujacy=user).values('zablokowany_id')
    ).exclude(pk__in=Blokada.objects.filter(zablokowany=user).values('blokujacy_id'))
