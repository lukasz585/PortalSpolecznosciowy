from django.contrib.auth import logout
from django.shortcuts import render
from django.utils.cache import add_never_cache_headers
from .uprawnienia import audyt


class BezpieczenstwoMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.user.czy_zablokowany:
            audyt(request, 'blokada_sesji')
            logout(request)
            response = render(request, '403.html', status=403)
        else:
            response = self.get_response(request)
        add_never_cache_headers(response)
        return response
