from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect
from django import forms
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from konta.models import User
from konta.uprawnienia import pobierz_dozwolony,odmow_dostepu,widoczni_uzytkownicy,audyt
from posty.models import Post,Komentarz
from .models import Zgloszenie,Dzialanie
class PowodForm(forms.Form):
    powod=forms.CharField(max_length=1000,widget=forms.Textarea)
def moderator(request):
    if request.user.rola not in ('ADMIN','MODERATOR') and not request.user.is_superuser: odmow_dostepu(request)
@login_required
def zglos(request,rodzaj,pk):
    dane={}
    if rodzaj=='post':
        p=pobierz_dozwolony(request,Post.objects.widoczne_dla(request.user),pk);autor=p.autor;dane['post']=p
    elif rodzaj=='komentarz':
        k=pobierz_dozwolony(request,Komentarz.objects.filter(post__in=Post.objects.widoczne_dla(request.user),autor__in=widoczni_uzytkownicy(request.user)),pk);autor=k.autor;dane['komentarz']=k
    elif rodzaj=='user': autor=pobierz_dozwolony(request,widoczni_uzytkownicy(request.user),pk)
    else: odmow_dostepu(request,pk)
    form=PowodForm(request.POST if request.method=='POST' else None)
    if form.is_valid():
        Zgloszenie.objects.create(zglaszajacy=request.user,autor=autor,rodzaj=rodzaj,powod=form.cleaned_data['powod'],**dane);return redirect('strona_glowna')
    return render(request,'formularz.html',{'form':form,'tytul':'Zgłoś treść'})
@login_required
def panel(request):
    moderator(request)
    return render(request,'moderacja/panel.html',{'zgloszenia':Zgloszenie.objects.all().order_by('-dodano'),'historia':Dzialanie.objects.select_related('moderator').order_by('-dodano')})
@login_required
@transaction.atomic
def szczegoly(request,pk):
    moderator(request)
    z=pobierz_dozwolony(request,Zgloszenie.objects.select_for_update(),pk)
    if request.method=='POST':
        akcja=request.POST.get('akcja')
        if z.status!='NOWE' or akcja not in ('usun','odrzuc','blokuj'): odmow_dostepu(request,pk)
        if akcja=='usun':
            if z.post_id: z.post.delete()
            elif z.komentarz_id: z.komentarz.delete()
            else: odmow_dostepu(request,pk)
        if akcja=='blokuj':
            if z.autor.rola!='USER' or z.autor.is_superuser or z.autor_id==request.user.pk: odmow_dostepu(request,pk)
            z.autor.blokada_do=timezone.now()+timedelta(days=7);z.autor.save(update_fields=['blokada_do']);audyt(request,'blokada_czasowa',z.autor_id)
        Zgloszenie.objects.filter(pk=z.pk).update(status=akcja);Dzialanie.objects.create(zgloszenie=z,moderator=request.user,akcja=akcja);audyt(request,akcja,pk);return redirect('moderacja')
    return render(request,'moderacja/szczegoly.html',{'z':z})
@login_required
def role(request):
    if request.user.rola!='ADMIN' and not request.user.is_superuser: odmow_dostepu(request)
    return render(request,'moderacja/role.html',{'osoby':User.objects.exclude(pk=request.user.pk).exclude(is_superuser=True)})
@login_required
@require_POST
def zmien_role(request,pk):
    if request.user.rola!='ADMIN' and not request.user.is_superuser: odmow_dostepu(request,pk)
    u=pobierz_dozwolony(request,User.objects.exclude(pk=request.user.pk).exclude(is_superuser=True),pk)
    rola=request.POST.get('rola')
    if rola not in User.Role.values: odmow_dostepu(request,pk)
    u.rola=rola;u.save(update_fields=['rola']);audyt(request,'zmiana_roli',pk);return redirect('role')

@login_required
@require_POST
def blokada_konta(request,pk):
    from konta.uprawnienia import administrator
    if not administrator(request.user): odmow_dostepu(request,pk)
    u=pobierz_dozwolony(request,User.objects.exclude(pk=request.user.pk).exclude(is_superuser=True),pk)
    akcja=request.POST.get('akcja')
    if akcja not in ('blokuj','odblokuj'): odmow_dostepu(request,pk)
    u.zablokowany=akcja=='blokuj'
    if not u.zablokowany: u.blokada_do=None
    u.save(update_fields=['zablokowany','blokada_do'])
    audyt(request,akcja+'_konto',pk)
    return redirect('role')
