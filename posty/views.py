from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import render,redirect
from django.http import FileResponse
from django.core.paginator import Paginator
from konta.uprawnienia import pobierz_dozwolony,odmow_dostepu,widoczni_uzytkownicy,administrator,audyt
from grupy.models import Grupa,Czlonkostwo
from .models import Post,Polubienie
from .forms import PostForm,KomentarzForm
@login_required
def feed(request):
    page=Paginator(Post.objects.widoczne_dla(request.user).filter(grupa__isnull=True).select_related('autor'),10).get_page(request.GET.get('page'))
    return render(request,'posty/feed.html',{'page':page})
@login_required
def szczegoly(request,pk):
    post=pobierz_dozwolony(request,Post.objects.widoczne_dla(request.user),pk)
    return render(request,'posty/szczegoly.html',{'post':post,'komentarze':post.komentarze.filter(autor__in=widoczni_uzytkownicy(request.user)).select_related('autor'),'form':KomentarzForm()})
@login_required
def dodaj(request,grupa_pk=None):
    grupa=None
    if grupa_pk:
        grupa=pobierz_dozwolony(request,Grupa.objects.widoczne_dla(request.user),grupa_pk)
        if grupa.zalozyciel_id!=request.user.pk and not grupa.czlonkostwa.filter(user=request.user,zaakceptowane=True).exists(): odmow_dostepu(request,grupa_pk)
    form=PostForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None)
    if form.is_valid():
        post=form.save(commit=False);post.autor=request.user;post.grupa=grupa;post.save();return redirect('post',pk=post.pk)
    return render(request,'formularz.html',{'form':form,'tytul':'Nowy post'})
@login_required
def edytuj(request,pk):
    post=pobierz_dozwolony(request,Post.objects.edytowalne_przez(request.user),pk)
    form=PostForm(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,instance=post)
    if form.is_valid(): form.save();return redirect('post',pk=pk)
    return render(request,'formularz.html',{'form':form,'tytul':'Edycja posta'})
@login_required
def usun(request,pk):
    from django.db.models import Q
    qs=Post.objects.all() if administrator(request.user) else Post.objects.widoczne_dla(request.user).filter(Q(autor=request.user)|Q(grupa__zalozyciel=request.user))
    post=pobierz_dozwolony(request,qs,pk)
    if request.method=='POST':
        audyt(request,'usun_post',pk);post.delete();return redirect('feed')
    return render(request,'potwierdz.html',{'tytul':'Usunąć post?'})
@login_required
@require_POST
def komentuj(request,pk):
    post=pobierz_dozwolony(request,Post.objects.widoczne_dla(request.user),pk)
    form=KomentarzForm(request.POST)
    if form.is_valid():
        k=form.save(commit=False);k.post=post;k.autor=request.user;k.save()
    return redirect('post',pk=pk)
@login_required
@require_POST
def polub(request,pk):
    post=pobierz_dozwolony(request,Post.objects.widoczne_dla(request.user),pk)
    obj,created=Polubienie.objects.get_or_create(post=post,autor=request.user)
    if not created: obj.delete()
    return redirect('post',pk=pk)
@login_required
def zdjecie(request,pk):
    post=pobierz_dozwolony(request,Post.objects.widoczne_dla(request.user),pk)
    if not post.zdjecie: odmow_dostepu(request,pk)
    try: return FileResponse(post.zdjecie.open('rb'))
    except (OSError,ValueError): odmow_dostepu(request,pk)
