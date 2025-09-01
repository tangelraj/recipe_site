from django import forms
from .models import Recipe
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

class RecipeForm(forms.ModelForm):
    class Meta:
        model = Recipe
        fields = ['title', 'ingredients', 'steps', 'image', 'category']

class SearchForm(forms.Form):
    q = forms.CharField(max_length=200, required=False, label='Search')

class RegisterForm(UserCreationForm):
    class Meta:
        model = get_user_model()
        fields = ("username", "email")
