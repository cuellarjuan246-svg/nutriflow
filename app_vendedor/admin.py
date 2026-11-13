from django.contrib import admin

from .models import Vendedor


@admin.register(Vendedor)
class VendedorAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'get_full_name')
    search_fields = ('username', 'email', 'first_name')
