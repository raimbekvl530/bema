from django.shortcuts import render
from django.views.generic import TemplateView

def index(request):
    """Главная страница"""
    return render(request, 'main/index.html')

def about(request):
    """Страница 'О нас'"""
    return render(request, 'main/about.html')

def contact(request):
    """Страница 'Контакты'"""
    return render(request, 'main/contact.html')