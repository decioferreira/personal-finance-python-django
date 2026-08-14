from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from finance.forms import CategoryForm, SpendingEntryForm
from finance.models import Category, SpendingEntry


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


class UserOwnedQuerysetMixin(LoginRequiredMixin):
    """Scopes get_object()/get_queryset() to the logged-in user's own rows.

    Used by every SpendingEntry detail/update/delete view so that another
    user's entry is simply not found (404) rather than merely hidden by
    the UI - ownership is enforced in the query itself, not in a template
    or a manual permission check.
    """

    model = SpendingEntry

    def get_queryset(self):
        return SpendingEntry.objects.filter(user=self.request.user)


class SpendingEntryListView(LoginRequiredMixin, ListView):
    model = SpendingEntry
    context_object_name = 'spending_entries'
    template_name = 'finance/spendingentry_list.html'

    def get_queryset(self):
        return SpendingEntry.objects.filter(user=self.request.user)


class SpendingEntryCreateView(LoginRequiredMixin, CreateView):
    form_class = SpendingEntryForm
    template_name = 'finance/spendingentry_form.html'
    success_url = reverse_lazy('spending-entry-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class SpendingEntryUpdateView(UserOwnedQuerysetMixin, UpdateView):
    form_class = SpendingEntryForm
    template_name = 'finance/spendingentry_form.html'
    success_url = reverse_lazy('spending-entry-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class SpendingEntryDeleteView(UserOwnedQuerysetMixin, DeleteView):
    template_name = 'finance/spendingentry_confirm_delete.html'
    success_url = reverse_lazy('spending-entry-list')
