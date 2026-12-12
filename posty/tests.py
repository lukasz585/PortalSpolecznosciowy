from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from konta.models import User
from grupy.models import Grupa,Czlonkostwo
from wiadomosci.models import Rozmowa,Wiadomosc
from .models import Post,Komentarz,Polubienie
from znajomi.models import Zaproszenie,Blokada
import uuid
class DostepTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a=User.objects.create_user(username='a',email='a@example.com')
        cls.b=User.objects.create_user(username='b',email='b@example.com')
        cls.c=User.objects.create_user(username='c',email='c@example.com',rola='MODERATOR')
        cls.p=Post.objects.create(autor=cls.b,tresc='TAJNA_TRESC',widocznosc='PRIVATE')
        cls.f=Post.objects.create(autor=cls.b,tresc='TAJNA_TRESC',widocznosc='FRIENDS')
        cls.pub=Post.objects.create(autor=cls.b,tresc='publiczna')
        cls.g=Grupa.objects.create(nazwa='Grupa',prywatna=True,zalozyciel=cls.b)
        cls.gp=Post.objects.create(autor=cls.b,tresc='TAJNA_TRESC',grupa=cls.g)
        a,b=sorted([cls.b.pk,cls.c.pk]);cls.r=Rozmowa.objects.create(osoba1_id=a,osoba2_id=b)
        Wiadomosc.objects.create(rozmowa=cls.r,nadawca=cls.b,tresc='TAJNA_TRESC')
    def setUp(self): self.client.force_login(self.a)
    def odmowa(self,r):
        self.assertContains(r,'Ta treść nie jest przeznaczona dla Ciebie.',status_code=403);self.assertNotContains(r,'TAJNA_TRESC',status_code=403)
    def test_prywatny(self): self.odmowa(self.client.get(reverse('post',args=[self.p.pk])))
    def test_znajomi(self): self.odmowa(self.client.get(reverse('post',args=[self.f.pk])))
    def test_zdjecie(self): self.odmowa(self.client.get(reverse('post_zdjecie',args=[self.p.pk])))
    def test_edycja_get(self): self.odmowa(self.client.get(reverse('post_edytuj',args=[self.pub.pk])))
    def test_edycja_post(self): self.odmowa(self.client.post(reverse('post_edytuj',args=[self.pub.pk]),{'tresc':'zmiana'}));self.pub.refresh_from_db();self.assertEqual(self.pub.tresc,'publiczna')
    def test_usun(self): self.odmowa(self.client.post(reverse('post_usun',args=[self.pub.pk])));self.assertTrue(Post.objects.filter(pk=self.pub.pk).exists())
    def test_rozmowa(self): self.odmowa(self.client.get(reverse('rozmowa',args=[self.r.pk])))
    def test_grupa_post(self): self.odmowa(self.client.get(reverse('post',args=[self.gp.pk])))
    def test_grupa(self): self.odmowa(self.client.get(reverse('grupa',args=[self.g.pk])))
    def test_autor(self): self.client.post(reverse('post_dodaj'),{'tresc':'nowy','widocznosc':'PUBLIC','autor':self.b.pk});self.assertTrue(Post.objects.filter(tresc='nowy',autor=self.a).exists())
    def test_komentarz(self): self.odmowa(self.client.post(reverse('post_komentuj',args=[self.p.pk]),{'tresc':'x'}));self.assertFalse(Komentarz.objects.exists())
    def test_polubienie(self): self.odmowa(self.client.post(reverse('post_polub',args=[self.p.pk])));self.assertFalse(Polubienie.objects.exists())
    def test_losowy(self): self.assertEqual(self.client.get(reverse('post',args=[uuid.uuid4()])).content,self.client.get(reverse('post',args=[self.p.pk])).content)
    def test_publiczny(self): self.assertContains(self.client.get(reverse('post',args=[self.pub.pk])),'publiczna')
    def test_feed(self): self.assertNotContains(self.client.get(reverse('feed')),'TAJNA_TRESC')
    def test_znajomy(self): Zaproszenie.objects.create(nadawca=self.a,odbiorca=self.b,status='AKCEPTOWANE');self.assertContains(self.client.get(reverse('post',args=[self.f.pk])),'TAJNA_TRESC')
    def test_czlonek(self): Czlonkostwo.objects.create(grupa=self.g,user=self.a,zaakceptowane=True);self.assertContains(self.client.get(reverse('post',args=[self.gp.pk])),'TAJNA_TRESC')
    def test_prosba(self): self.client.post(reverse('grupa_dolacz',args=[self.g.pk]));self.assertFalse(Czlonkostwo.objects.get(grupa=self.g,user=self.a).zaakceptowane)
    def test_blokada(self): Blokada.objects.create(blokujacy=self.b,zablokowany=self.a);self.odmowa(self.client.post(reverse('rozmowa_nowa',args=[self.b.pk])))
    def test_moderator(self): self.client.force_login(self.c);self.odmowa(self.client.get(reverse('post',args=[self.p.pk])))
    def test_admin_rozmowa(self): self.a.rola='ADMIN';self.a.save();self.odmowa(self.client.get(reverse('rozmowa',args=[self.r.pk])))
    def test_strony(self):
        for n in ['strona_glowna','grupy','wiadomosci','post_dodaj','grupa_dodaj']:
            self.assertEqual(self.client.get(reverse(n)).status_code,200)
    def test_cache(self): self.assertIn('no-store',self.client.get(reverse('feed'))['Cache-Control'])
    def test_panel(self): self.odmowa(self.client.get(reverse('moderacja')))
    def test_role_panel(self): self.odmowa(self.client.get(reverse('role')))
    def test_rejestracja(self):
        self.client.logout();self.client.post(reverse('rejestracja'),{'username':'nowy','email':'nowy@example.com','password1':'TrudneHaslo!432','password2':'TrudneHaslo!432','rola':'ADMIN','is_staff':'on'});u=User.objects.get(username='nowy');self.assertEqual(u.rola,'USER');self.assertFalse(u.is_staff)
    def test_zgloszenie(self):
        from moderacja.models import Zgloszenie
        self.client.post(reverse('zglos',args=['post',self.pub.pk]),{'powod':'test'});z=Zgloszenie.objects.get();self.client.force_login(self.c);self.assertContains(self.client.get(reverse('zgloszenie',args=[z.pk])),'publiczna');self.client.post(reverse('zgloszenie',args=[z.pk]),{'akcja':'usun'});self.assertFalse(Post.objects.filter(pk=self.pub.pk).exists())
    def test_moderator_rozmowa(self):
        self.a.rola='MODERATOR';self.a.save();self.odmowa(self.client.get(reverse('rozmowa',args=[self.r.pk])))
    def test_wlasna_rola(self):
        self.a.rola='ADMIN';self.a.save();self.odmowa(self.client.post(reverse('zmien_role',args=[self.a.pk]),{'rola':'USER'}))
    def test_rozmowa_wysylanie(self):
        self.client.force_login(self.b);self.assertContains(self.client.get(reverse('rozmowa',args=[self.r.pk])),'TAJNA_TRESC');self.client.post(reverse('rozmowa',args=[self.r.pk]),{'tresc':'odpowiedz','nadawca':self.c.pk});self.assertTrue(Wiadomosc.objects.filter(nadawca=self.b,tresc='odpowiedz').exists())
    def test_zdjecie_realne(self):
        from PIL import Image
        from io import BytesIO
        from tempfile import TemporaryDirectory
        from django.test import override_settings
        with TemporaryDirectory() as d, override_settings(MEDIA_ROOT=d):
            b=BytesIO();Image.new('RGB',(2,2)).save(b,format='PNG');self.p.zdjecie.save('test.png',SimpleUploadedFile('test.png',b.getvalue(),content_type='image/png'));self.odmowa(self.client.get(reverse('post_zdjecie',args=[self.p.pk])));self.client.force_login(self.b);r=self.client.get(reverse('post_zdjecie',args=[self.p.pk]));self.assertEqual(r.status_code,200);self.assertEqual(b''.join(r.streaming_content),b.getvalue());r.close()
    def test_admin_post(self):
        self.a.rola='ADMIN';self.a.save();self.assertContains(self.client.get(reverse('post',args=[self.p.pk])),'TAJNA_TRESC')
    def test_admin_grupa(self):
        self.a.rola='ADMIN';self.a.save();self.assertEqual(self.client.post(reverse('grupa_edytuj',args=[self.g.pk]),{'nazwa':'Nowa','prywatna':'on'}).status_code,302);self.g.refresh_from_db();self.assertEqual(self.g.nazwa,'Nowa')
    def test_obca_grupa_edycja(self):
        self.odmowa(self.client.get(reverse('grupa_edytuj',args=[self.g.pk])));self.odmowa(self.client.post(reverse('grupa_edytuj',args=[self.g.pk]),{'nazwa':'atak'}));self.g.refresh_from_db();self.assertEqual(self.g.nazwa,'Grupa')
    def test_obca_grupa_usun(self):
        self.odmowa(self.client.post(reverse('grupa_usun',args=[self.g.pk])));self.assertTrue(Grupa.objects.filter(pk=self.g.pk).exists())
    def test_admin_usun_post(self):
        self.a.rola='ADMIN';self.a.save();self.assertEqual(self.client.post(reverse('post_usun',args=[self.p.pk])).status_code,302);self.assertFalse(Post.objects.filter(pk=self.p.pk).exists())
    def test_szukaj_blokada(self):
        Blokada.objects.create(blokujacy=self.b,zablokowany=self.a);self.assertNotContains(self.client.get(reverse('lista_uzytkownikow'),{'q':'b'}),'b@example.com');self.assertNotContains(self.client.get(reverse('lista_uzytkownikow'),{'q':'b'}),str(self.b.pk))
    def test_blokada_admin(self):
        url=reverse('blokada_konta',args=[self.b.pk]);self.odmowa(self.client.post(url,{'akcja':'blokuj'}));self.a.rola='ADMIN';self.a.save();self.assertEqual(self.client.post(url,{'akcja':'blokuj'}).status_code,302);self.b.refresh_from_db();self.assertTrue(self.b.czy_zablokowany);self.client.force_login(self.b);self.odmowa(self.client.get(reverse('feed')))
