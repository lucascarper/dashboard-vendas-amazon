from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render

from .models import Sale


def dashboard(request):
    total_orders = Sale.objects.values("order_id").distinct().count()
    total_revenue = Sale.objects.aggregate(total=Sum("amount"))["total"] or 0
    cancelled_orders = Sale.objects.filter(status="Cancelled").count()
    cancel_rate = (cancelled_orders / total_orders * 100) if total_orders else 0

    avg_ticket = (
        Sale.objects.values("order_id")
        .annotate(order_total=Sum("amount"))
        .aggregate(avg=Avg("order_total"))["avg"]
        or 0
    )

    revenue_by_month_qs = (
        Sale.objects.annotate(month=TruncMonth("date"))
        .values("month")
        .annotate(revenue=Sum("amount"))
        .order_by("month")
    )
    revenue_by_month = [
        {"label": row["month"].strftime("%b/%Y"), "revenue": float(row["revenue"] or 0)}
        for row in revenue_by_month_qs
    ]

    top_categories_qs = (
        Sale.objects.values("category")
        .annotate(revenue=Sum("amount"))
        .order_by("-revenue")[:8]
    )
    top_categories = [
        {"label": row["category"], "revenue": float(row["revenue"] or 0)}
        for row in top_categories_qs
    ]

    top_states_qs = (
        Sale.objects.exclude(ship_state__isnull=True)
        .values("ship_state")
        .annotate(revenue=Sum("amount"))
        .order_by("-revenue")[:10]
    )
    top_states = [
        {"label": row["ship_state"], "revenue": float(row["revenue"] or 0)}
        for row in top_states_qs
    ]

    status_breakdown_qs = (
        Sale.objects.values("status").annotate(count=Count("id")).order_by("-count")
    )
    status_breakdown = [
        {"label": row["status"], "count": row["count"]} for row in status_breakdown_qs
    ]

    context = {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "avg_ticket": avg_ticket,
        "cancel_rate": cancel_rate,
        "revenue_by_month": revenue_by_month,
        "top_categories": top_categories,
        "top_states": top_states,
        "status_breakdown": status_breakdown,
    }
    return render(request, "motor/dashboard.html", context)
