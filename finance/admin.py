from django.contrib import admin

from finance.models import Category, MonthlyIncome, SpendingEntry


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'created_at')
    list_filter = ('user',)
    search_fields = ('name',)


@admin.register(SpendingEntry)
class SpendingEntryAdmin(admin.ModelAdmin):
    list_display = ('description', 'amount', 'date', 'category', 'user')
    list_filter = ('user', 'category', 'date')
    search_fields = ('description',)
    date_hierarchy = 'date'


@admin.register(MonthlyIncome)
class MonthlyIncomeAdmin(admin.ModelAdmin):
    list_display = ('month', 'amount', 'user')
    list_filter = ('user',)
    date_hierarchy = 'month'
