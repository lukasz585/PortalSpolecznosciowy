import uuid
from django.db import models
from django.conf import settings
from django.db.models import Q
from znajomi.models import Zaproszenie
from konta.uprawnienia import widoczni_uzytkownicy, administrator
from grupy.models import Grupa
class PostQuerySet(models.QuerySet):
    def widoczne_dla(self,user):
        if administrator(user): return self.all()
        znajomi=Zaproszenie.objects.filter(status=Zaproszenie.Status.AKCEPTOWANE)
        return self.filter(autor__in=widoczni_uzytkownicy(user)).filter(Q(grupa__isnull=True)|Q(grupa__in=Grupa.objects.widoczne_dla(user))).filter(Q(autor=user)|Q(widocznosc='PUBLIC')|Q(widocznosc='FRIENDS',autor__in=znajomi.filter(nadawca=user).values('odbiorca'))|Q(widocznosc='FRIENDS',autor__in=znajomi.filter(odbiorca=user).values('nadawca')))
    def edytowalne_przez(self,user): return self.widoczne_dla(user).filter(autor=user)
class Post(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    autor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    tresc=models.TextField(max_length=5000)
    zdjecie=models.ImageField(upload_to='posty/',blank=True)
    widocznosc=models.CharField(max_length=10,choices=[('PUBLIC','Publiczny'),('FRIENDS','Znajomi'),('PRIVATE','Tylko ja')],default='PUBLIC')
    grupa=models.ForeignKey(Grupa,null=True,blank=True,on_delete=models.CASCADE)
    dodano=models.DateTimeField(auto_now_add=True)
    objects=PostQuerySet.as_manager()
    class Meta: ordering=['-dodano','id']
class Komentarz(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name='komentarze')
    autor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    tresc=models.TextField(max_length=2000)
    dodano=models.DateTimeField(auto_now_add=True)
class Polubienie(models.Model):
    post=models.ForeignKey(Post,on_delete=models.CASCADE,related_name='polubienia')
    autor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['post','autor'],name='unikalne_polubienie')]
