from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.contrib.auth import login
from .models import Recipe, Category
from .forms import RecipeForm, SearchForm, RegisterForm
from django.db.models import Q

# ListView with search + pagination
class RecipeListView(ListView):
    model = Recipe
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'recipes'
    paginate_by = 10

    def get_queryset(self):
        qs = super().get_queryset().select_related('author','category')
        q = self.request.GET.get('q','').strip()
        cat = self.request.GET.get('category','').strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(ingredients__icontains=q) | Q(steps__icontains=q))
        if cat:
            qs = qs.filter(category__slug=cat)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['search_form'] = SearchForm(self.request.GET or None)
        ctx['categories'] = Category.objects.all()
        return ctx

class RecipeDetailView(DetailView):
    model = Recipe
    template_name = 'recipes/recipe_detail.html'
    context_object_name = 'recipe'

# Only allow logged-in users to create
class RecipeCreateView(LoginRequiredMixin, CreateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipes:recipe_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, "Recipe created successfully.")
        return super().form_valid(form)

# Only owner can update/delete
class OwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return obj.author == self.request.user

class RecipeUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = Recipe
    form_class = RecipeForm
    template_name = 'recipes/recipe_form.html'
    success_url = reverse_lazy('recipes:recipe_list')

    def form_valid(self, form):
        messages.success(self.request, "Recipe updated.")
        return super().form_valid(form)

class RecipeDeleteView(LoginRequiredMixin, OwnerRequiredMixin, DeleteView):
    model = Recipe
    template_name = 'recipes/recipe_confirm_delete.html'
    success_url = reverse_lazy('recipes:recipe_list')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Recipe deleted.")
        return super().delete(request, *args, **kwargs)

# Simple registration view
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created and logged in.")
            return redirect('recipes:recipe_list')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})
