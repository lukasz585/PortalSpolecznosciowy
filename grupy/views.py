from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect
from django.forms import modelform_factory
from konta.uprawnienia import pobierz_dozwolony,widoczni_uzytkownicy,administrator,audyt,odmow_dostepu
from .models import Grupa,Czlonkostwo
from posty.models import Post
@login_required
def lista(request):
    grupy=Grupa.objects.all() if administrator(request.user) else Grupa.objects.filter(zalozyciel__in=widoczni_uzytkownicy(request.user))
    q=request.GET.get("q", "").strip()[:100]
    if q: grupy=grupy.filter(nazwa__icontains=q)
    return render(request,'grupy/lista.html',{'grupy':grupy})
@login_required
def dodaj(request):
    Form=modelform_factory(Grupa,fields=['nazwa','opis','prywatna'])
    form=Form(request.POST if request.method=='POST' else None)
    if form.is_valid():
        g=form.save(commit=False);g.zalozyciel=request.user;g.save();return redirect('grupa',pk=g.pk)
    return render(request,'formularz.html',{'form':form,'tytul':'Nowa grupa'})
@login_required
def szczegoly(request,pk):
    g=pobierz_dozwolony(request,Grupa.objects.widoczne_dla(request.user),pk)
    wlasciciel=g.zalozyciel_id==request.user.pk or administrator(request.user)
    czlonek=wlasciciel or g.czlonkostwa.filter(user=request.user,zaakceptowane=True).exists()
    return render(request,'grupy/szczegoly.html',{'grupa':g,'posty':Post.objects.widoczne_dla(request.user).filter(grupa=g),'czlonek':czlonek,'wlasciciel':wlasciciel,'czlonkostwa':g.czlonkostwa.filter(user__in=widoczni_uzytkownicy(request.user)) if wlasciciel else []})
@login_required
@require_POST
def dolacz(request,pk):
    g=pobierz_dozwolony(request,Grupa.objects.filter(zalozyciel__in=widoczni_uzytkownicy(request.user)),pk)
    if g.zalozyciel_id!=request.user.pk: Czlonkostwo.objects.get_or_create(grupa=g,user=request.user,defaults={'zaakceptowane':not g.prywatna})
    return redirect('grupy')
@login_required
@require_POST
def decyzja(request,pk,czlonek_pk,akcja):
    g=pobierz_dozwolony(request,Grupa.objects.edytowalne_przez(request.user),pk)
    c=pobierz_dozwolony(request,g.czlonkostwa.all(),czlonek_pk)
    if akcja=='akceptuj': c.zaakceptowane=True;c.save(update_fields=['zaakceptowane'])
    elif akcja=='usun': c.delete()
    else: odmow_dostepu(request,pk)
    audyt(request,'czlonkostwo_'+akcja,czlonek_pk)
    return redirect('grupa',pk=pk)

@login_required
def edytuj(request,pk):
    g=pobierz_dozwolony(request,Grupa.objects.edytowalne_przez(request.user),pk)
    Form=modelform_factory(Grupa,fields=['nazwa','opis','prywatna'])
    form=Form(request.POST if request.method=='POST' else None,instance=g)
    if form.is_valid():
        form.save();audyt(request,'edycja_grupy',pk);return redirect('grupa',pk=pk)
    return render(request,'formularz.html',{'form':form,'tytul':'Edycja grupy'})

@login_required
def usun(request,pk):
    g=pobierz_dozwolony(request,Grupa.objects.edytowalne_przez(request.user),pk)
    if request.method=='POST':
        audyt(request,'usun_grupe',pk);g.delete();return redirect('grupy')
    return render(request,'potwierdz.html',{'tytul':'Usunąć grupę wraz z postami?'})
