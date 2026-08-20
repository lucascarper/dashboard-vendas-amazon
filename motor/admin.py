from django.contrib import admin

from .models import Sale


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("order_id", "date", "status", "category", "qty", "amount", "ship_state")
    list_filter = ("status", "category", "fulfilment", "ship_state")
    search_fields = ("order_id", "sku", "asin")
