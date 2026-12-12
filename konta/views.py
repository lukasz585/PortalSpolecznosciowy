from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import RejestracjaForm, ProfilForm
from znajomi.models import Blokada
from django.http import Http404
from django.core.exceptions import PermissionDenied
from znajomi.uprawnienia import (
    czy_istnieje_blokada,
    czy_sa_znajomymi
)


def rejestracja(request):
    if request.user.is_authenticated:
        return redirect('strona_glowna')

    if request.method == 'POST':
        form = RejestracjaForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                "Konto zostało utworzone. Możesz się zalogować."
            )

            return redirect('logowanie')
    else:
        form = RejestracjaForm()

    return render(
        request,
        'konta/rejestracja.html',
        {'form': form}
    )


def logowanie(request):
    if request.user.is_authenticated:
        return redirect('strona_glowna')

    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()

            if user.czy_zablokowany:
                messages.error(
                    request,
                    "To konto jest zablokowane."
                )
                return render(
                    request,
                    'konta/logowanie.html',
                    {'form': form}
                )

            login(request, user)

            return redirect('strona_glowna')
    else:
        form = AuthenticationForm(request)

    return render(
        request,
        'konta/logowanie.html',
        {'form': form}
    )


@require_POST
@login_required
def wylogowanie(request):
    logout(request)

    messages.info(
        request,
        "Zostałeś wylogowany."
    )

    return redirect('logowanie')


@login_required
def strona_glowna(request):
    from posty.models import Post
    return render(request, 'konta/strona_glowna.html', {'posty': Post.objects.widoczne_dla(request.user).filter(grupa__isnull=True).select_related('autor')[:5]})



@login_required
def edycja_profilu(request):
    if request.method == 'POST':
        form = ProfilForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profil został zaktualizowany.")
            return redirect('strona_glowna')

    else:
        form = ProfilForm(instance=request.user)

    return render(request, 'konta/edycja_profilu.html', {
        'form': form
    })


from .models import User
from .uprawnienia import pobierz_dozwolony, widoczni_uzytkownicy


@login_required
def profil(request, pk):
    profil_user = pobierz_dozwolony(request, widoczni_uzytkownicy(request.user), pk)
    czy_wlasny = request.user == profil_user

    # Sprawdzenie znajomości
    czy_znajomy = czy_sa_znajomymi(
        request.user, profil_user
    )

    # Sprawdzenie prywatności profilu
    czy_pelny_dostep = (
        czy_wlasny
        or profil_user.prywatnosc == User.Privacy.PUBLIC
        or czy_znajomy
    )

    return render(request, 'konta/profil.html', {
        'profil_user': profil_user,
        'czy_wlasny': czy_wlasny,
        'czy_znajomy': czy_znajomy,
        'czy_pelny_dostep': czy_pelny_dostep,
        'czy_zablokowany': False,
        'blokada_id': None,
    })


@login_required
def lista_uzytkownikow(request):
    uzytkownicy = widoczni_uzytkownicy(request.user).exclude(pk=request.user.pk).order_by('username')

    q=request.GET.get('q','').strip()[:100]
    if q: uzytkownicy=uzytkownicy.filter(username__icontains=q)
    return render(request, 'konta/lista_uzytkownikow.html', {
        'uzytkownicy': uzytkownicy
    })


@login_required
def avatar(request, pk):
    from django.http import FileResponse
    from .uprawnienia import odmow_dostepu
    osoba = pobierz_dozwolony(request, widoczni_uzytkownicy(request.user), pk)
    if not osoba.avatar:
        odmow_dostepu(request, pk)
    try:
        return FileResponse(osoba.avatar.open('rb'))
    except (OSError, ValueError):
        odmow_dostepu(request, pk)
