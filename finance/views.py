from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView

from finance.forms import CategoryForm
from finance.models import Category


class RegisterView(CreateView):
    """Self-registration using Django's built-in UserCreationForm.

    Logs the new user in immediately on success rather than sending them
    back to the login form to re-enter credentials they just typed.
    """

    form_class = UserCreationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('category-list')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class CategoryListView(LoginRequiredMixin, ListView):
    context_object_name = 'categories'
    template_name = 'finance/category_list.html'

    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)


class CategoryCreateView(LoginRequiredMixin, CreateView):
    form_class = CategoryForm
    template_name = 'finance/category_form.html'
    success_url = reverse_lazy('category-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
