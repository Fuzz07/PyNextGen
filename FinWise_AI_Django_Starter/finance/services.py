from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone
from .models import Transaction

def monthly_summary(user, month=None, year=None):
    today = timezone.localdate()
    month, year = month or today.month, year or today.year
    qs = Transaction.objects.filter(user=user, transaction_date__month=month, transaction_date__year=year)
    income = qs.filter(transaction_type="income").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    expenses = qs.filter(transaction_type="expense").aggregate(v=Sum("amount"))["v"] or Decimal("0")
    return {"income": income, "expenses": expenses, "balance": income-expenses, "month": month, "year": year}

def category_spending(user, month, year):
    return list(Transaction.objects.filter(
        user=user, transaction_type="expense",
        transaction_date__month=month, transaction_date__year=year
    ).values("category").annotate(total=Sum("amount")).order_by("-total"))
