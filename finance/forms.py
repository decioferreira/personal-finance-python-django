from django import forms

from finance.models import Category, SpendingEntry


class CategoryForm(forms.ModelForm):
    """Category form scoped to a single user.

    The user is passed in explicitly (rather than exposed as a form
    field) since it must always be the logged-in user, never a value
    supplied by the client. Uniqueness-per-user is validated here so
    the form can show a friendly error instead of the view hitting the
    database's UniqueConstraint and raising IntegrityError.
    """

    class Meta:
        model = Category
        fields = ['name']

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_name(self):
        name = self.cleaned_data['name']
        if Category.objects.filter(user=self.user, name=name).exists():
            raise forms.ValidationError('You already have a category with this name.')
        return name

    def save(self, commit=True):
        category = super().save(commit=False)
        category.user = self.user
        if commit:
            category.save()
        return category


class SpendingEntryForm(forms.ModelForm):
    """Spending entry form scoped to a single user.

    Like CategoryForm, the user is passed in explicitly rather than
    exposed as a field. The category field's queryset is restricted to
    the user's own categories, which also makes Django reject a
    category id belonging to another user as an invalid choice - the
    ownership check doubles as the form validation.
    """

    class Meta:
        model = SpendingEntry
        fields = ['date', 'amount', 'description', 'category']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, user, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(user=user)

    def save(self, commit=True):
        entry = super().save(commit=False)
        entry.user = self.user
        if commit:
            entry.save()
        return entry
