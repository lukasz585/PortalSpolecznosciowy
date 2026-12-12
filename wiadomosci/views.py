from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect
from django.forms import modelform_factory
from konta.uprawnienia import pobierz_dozwolony,widoczni_uzytkownicy,odmow_dostepu
from .models import Rozmowa,Wiadomosc
@login_required
def lista(request):
    return render(request,'wiadomosci/lista.html',{'rozmowy':Rozmowa.objects.widoczne_dla(request.user).select_related('osoba1','osoba2'),'osoby':widoczni_uzytkownicy(request.user).exclude(pk=request.user.pk)})
@login_required
@require_POST
def rozpocznij(request,pk):
    osoba=pobierz_dozwolony(request,widoczni_uzytkownicy(request.user).exclude(pk=request.user.pk),pk)
    a,b=sorted([osoba.pk,request.user.pk]);r,_=Rozmowa.objects.get_or_create(osoba1_id=a,osoba2_id=b)
    return redirect('rozmowa',pk=r.pk)
@login_required
def rozmowa(request,pk):
    r=pobierz_dozwolony(request,Rozmowa.objects.widoczne_dla(request.user),pk)
    druga=r.osoba2 if r.osoba1_id==request.user.pk else r.osoba1
    mozna=widoczni_uzytkownicy(request.user).filter(pk=druga.pk).exists()
    Form=modelform_factory(Wiadomosc,fields=['tresc'])
    form=Form(request.POST if request.method=='POST' else None)
    if request.method=='POST':
        if not mozna: odmow_dostepu(request,pk)
        if form.is_valid():
            m=form.save(commit=False);m.rozmowa=r;m.nadawca=request.user;m.save();return redirect('rozmowa',pk=pk)
    return render(request,'wiadomosci/rozmowa.html',{'rozmowa':r,'druga':druga,'mozna':mozna,'form':form})
