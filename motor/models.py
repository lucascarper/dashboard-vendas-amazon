from django.db import models


class Sale(models.Model):
    """Um item de pedido do relatório de vendas da Amazon.

    Uma linha do CSV = um item dentro de um pedido, por isso order_id
    não é único (um pedido pode ter vários itens/SKUs).
    """

    order_id = models.CharField(max_length=32, db_index=True)
    date = models.DateField(db_index=True)
    status = models.CharField(max_length=64, db_index=True)
    fulfilment = models.CharField(max_length=32)
    sales_channel = models.CharField(max_length=32)
    ship_service_level = models.CharField(max_length=32)

    style = models.CharField(max_length=64)
    sku = models.CharField(max_length=64, db_index=True)
    category = models.CharField(max_length=64, db_index=True)
    size = models.CharField(max_length=16)
    asin = models.CharField(max_length=32)

    courier_status = models.CharField(max_length=32, null=True, blank=True)
    qty = models.PositiveIntegerField(default=0)
    currency = models.CharField(max_length=8, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    ship_city = models.CharField(max_length=128, null=True, blank=True)
    ship_state = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    ship_postal_code = models.CharField(max_length=16, null=True, blank=True)
    ship_country = models.CharField(max_length=8, null=True, blank=True)

    b2b = models.BooleanField(default=False)
    fulfilled_by = models.CharField(max_length=32, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["date", "category"]),
            models.Index(fields=["date", "status"]),
        ]

    def __str__(self):
        return f"{self.order_id} - {self.sku}"
