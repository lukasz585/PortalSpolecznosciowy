
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.db import models

from konta.models import User
from konta.uprawnienia import pobierz_dozwolony, widoczni_uzytkownicy, audyt
from .models import Zaproszenie, Blokada
from django.core.exceptions import PermissionDenied
from .uprawnienia import czy_istnieje_blokada



@login_required
@require_POST
def wyslij_zaproszenie(request, pk):
    odbiorca = pobierz_dozwolony(request, widoczni_uzytkownicy(request.user), pk)

    if odbiorca.pk == request.user.pk:
        messages.error(request, "Nie możesz zaprosić samego siebie.")
        return redirect('profil', pk=odbiorca.pk)

    if odbiorca.zablokowany or request.user.zablokowany:
        return HttpResponseForbidden(
            "Ta operacja nie jest dostępna."
        )

    if czy_istnieje_blokada(request.user, odbiorca):
        raise PermissionDenied

    # Sprawdzamy, czy którakolwiek ze stron nie ma już
    # oczekującego zaproszenia w tym kierunku lub odwrotnie.
    istnieje_zaproszenie = Zaproszenie.objects.filter(
        status=Zaproszenie.Status.OCZEKUJE
    ).filter(
        models.Q(nadawca=request.user, odbiorca=odbiorca)
        | models.Q(nadawca=odbiorca, odbiorca=request.user)
    ).exists()

    if istnieje_zaproszenie:
        messages.warning(
            request,
            "Między tymi użytkownikami istnieje już oczekujące zaproszenie."
        )
        return redirect('profil', pk=odbiorca.pk)

    # Sprawdzamy, czy użytkownicy nie są już znajomymi.
    if Zaproszenie.objects.filter(
        status=Zaproszenie.Status.AKCEPTOWANE
    ).filter(
        models.Q(nadawca=request.user, odbiorca=odbiorca)
        | models.Q(nadawca=odbiorca, odbiorca=request.user)
    ).exists():
        messages.info(request, "Jesteście już znajomymi.")
        return redirect('profil', pk=odbiorca.pk)

    try:
        with transaction.atomic():
            Zaproszenie.objects.update_or_create(
                nadawca=request.user, odbiorca=odbiorca,
                defaults={"status": Zaproszenie.Status.OCZEKUJE}
            )
    except IntegrityError:
        messages.warning(
            request,
            "Nie udało się wysłać zaproszenia. Spróbuj ponownie."
        )
        return redirect('profil', pk=odbiorca.pk)

    messages.success(request, "Zaproszenie zostało wysłane.")
    return redirect('profil', pk=odbiorca.pk)


@login_required
def otrzymane_zaproszenia(request):
    zaproszenia = Zaproszenie.objects.filter(
        odbiorca=request.user,
        status=Zaproszenie.Status.OCZEKUJE
    ).select_related('nadawca')

    return render(
        request,
        'znajomi/otrzymane_zaproszenia.html',
        {'zaproszenia': zaproszenia}
    )

@login_required
@require_POST
def zaakceptuj_zaproszenie(request, pk):
    zaproszenie = pobierz_dozwolony(request, Zaproszenie.objects.filter(odbiorca=request.user, status=Zaproszenie.Status.OCZEKUJE), pk)

    zaproszenie.status = Zaproszenie.Status.AKCEPTOWANE
    zaproszenie.save(update_fields=['status', 'data_aktualizacji'])

    messages.success(
        request,
        f"Użytkownik {zaproszenie.nadawca.username} został dodany do znajomych."
    )

    return redirect('otrzymane_zaproszenia')

@login_required
@require_POST
def odrzuc_zaproszenie(request, pk):
    zaproszenie = pobierz_dozwolony(request, Zaproszenie.objects.filter(odbiorca=request.user, status=Zaproszenie.Status.OCZEKUJE), pk)

    zaproszenie.status = Zaproszenie.Status.ODRZUCONE
    zaproszenie.save(update_fields=['status', 'data_aktualizacji'])

    messages.info(request, "Zaproszenie zostało odrzucone.")

    return redirect('otrzymane_zaproszenia')


@login_required
def lista_znajomych(request):
    from django.db.models import Q

    relacje = Zaproszenie.objects.filter(
        status=Zaproszenie.Status.AKCEPTOWANE
    ).filter(
        Q(nadawca=request.user) | Q(odbiorca=request.user)
    ).select_related('nadawca', 'odbiorca')

    return render(request, 'znajomi/lista_znajomych.html', {
        'relacje': relacje
    })


@login_required
@require_POST
def usun_znajomego(request, pk):
    from django.db.models import Q

    relacja = pobierz_dozwolony(
        request, Zaproszenie.objects.filter(
            status=Zaproszenie.Status.AKCEPTOWANE
        ).filter(
            Q(nadawca=request.user) | Q(odbiorca=request.user)
        ),
        pk=pk
    )

    relacja.delete()
    messages.success(request, "Znajomy został usunięty.")

    return redirect('lista_znajomych')

@login_required
@require_POST
def zablokuj_uzytkownika(request, pk):
    uzytkownik = pobierz_dozwolony(request, widoczni_uzytkownicy(request.user), pk)

    if uzytkownik == request.user:
        messages.error(request, "Nie możesz zablokować samego siebie.")
        return redirect('strona_glowna')

    Blokada.objects.get_or_create(
        blokujacy=request.user,
        zablokowany=uzytkownik
    )

    audyt(request, "blokada", pk)

    # Usuwamy znajomość lub oczekujące zaproszenia
    Zaproszenie.objects.filter(
        models.Q(nadawca=request.user, odbiorca=uzytkownik) |
        models.Q(nadawca=uzytkownik, odbiorca=request.user)
    ).delete()

    messages.success(
        request,
        f"Użytkownik {uzytkownik.username} został zablokowany."
    )

    return redirect('lista_uzytkownikow')


@login_required
@require_POST
def odblokuj_uzytkownika(request, pk):
    blokada = pobierz_dozwolony(request, Blokada.objects.filter(blokujacy=request.user), pk)

    nazwa = blokada.zablokowany.username
    blokada.delete()
    audyt(request, "odblokowanie", pk)

    messages.success(
        request,
        f"Użytkownik {nazwa} został odblokowany."
    )

    return redirect('zablokowani_uzytkownicy')


@login_required
def zablokowani_uzytkownicy(request):
    blokady = Blokada.objects.filter(
        blokujacy=request.user
    ).select_related('zablokowany')

    return render(
        request,
        'znajomi/zablokowani_uzytkownicy.html',
        {'blokady': blokady}
    )