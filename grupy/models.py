import uuid
from django.db import models
from django.conf import settings
from django.db.models import Q
from konta.uprawnienia import widoczni_uzytkownicy, administrator
class GrupaQuerySet(models.QuerySet):
    def widoczne_dla(self,user):
        if administrator(user): return self.all()
        return self.filter(zalozyciel__in=widoczni_uzytkownicy(user)).filter(Q(prywatna=False)|Q(zalozyciel=user)|Q(czlonkostwa__user=user,czlonkostwa__zaakceptowane=True)).distinct()
    def edytowalne_przez(self,user):
        return self.all() if administrator(user) else self.filter(zalozyciel=user)
class Grupa(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    nazwa=models.CharField(max_length=100)
    opis=models.TextField(blank=True,max_length=1000)
    prywatna=models.BooleanField(default=False)
    zalozyciel=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    objects=GrupaQuerySet.as_manager()
    def __str__(self): return self.nazwa
class Czlonkostwo(models.Model):
    id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False)
    grupa=models.ForeignKey(Grupa,on_delete=models.CASCADE,related_name='czlonkostwa')
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    zaakceptowane=models.BooleanField(default=False)
    class Meta:
        constraints=[models.UniqueConstraint(fields=['grupa','user'],name='unikalne_czlonkostwo')]
