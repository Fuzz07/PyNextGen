import json, os
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import RegisterForm, TransactionForm, BudgetForm, DebtForm, SavingsGoalForm, ReminderForm
from .models import Transaction, Budget, Debt, DebtPayment, SavingsGoal, Reminder
from .services import monthly_summary, category_spending

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "finance/landing.html")

def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "finance/register.html", {"form": form})

@login_required
def dashboard(request):
    today = timezone.localdate()
    summary = monthly_summary(request.user)
    recent = Transaction.objects.filter(user=request.user)[:7]
    categories = category_spending(request.user, today.month, today.year)
    total_spending = sum((x["total"] for x in categories), Decimal("0"))
    chart = [{"category": x["category"], "total": float(x["total"])} for x in categories]
    return render(request, "finance/dashboard.html", {
        "summary": summary, "recent": recent, "categories": json.dumps(chart),
        "total_spending": total_spending,
        "debts_total": Debt.objects.filter(user=request.user).aggregate(v=Sum("outstanding_balance"))["v"] or 0,
        "goals": SavingsGoal.objects.filter(user=request.user)[:4],
    })

@login_required
def transactions(request):
    form = TransactionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False); item.user = request.user; item.save()
        messages.success(request, "Transaction saved.")
        return redirect("transactions")
    items = Transaction.objects.filter(user=request.user)
    kind = request.GET.get("type")
    if kind in ("income", "expense"): items = items.filter(transaction_type=kind)
    return render(request, "finance/transactions.html", {"form": form, "items": items[:100]})

@login_required
def transaction_delete(request, pk):
    item = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        item.delete(); messages.success(request, "Transaction deleted.")
    return redirect("transactions")

@login_required
def budgets(request):
    form = BudgetForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save(commit=False); item.user = request.user
        item.save(); messages.success(request, "Budget saved."); return redirect("budgets")
    items = Budget.objects.filter(user=request.user)
    today = timezone.localdate()
    rows = []
    for b in items:
        spent = Transaction.objects.filter(user=request.user, transaction_type="expense",
            category=b.category, transaction_date__month=b.month, transaction_date__year=b.year
        ).aggregate(v=Sum("amount"))["v"] or Decimal("0")
        rows.append({"budget": b, "spent": spent, "percent": min(100, int(spent / b.monthly_limit * 100))})
    return render(request, "finance/budgets.html", {"form": form, "rows": rows})

@login_required
def debts(request):
    form = DebtForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.user = request.user; obj.save()
        messages.success(request, "Debt saved."); return redirect("debts")
    return render(request, "finance/debts.html", {"form": form, "items": Debt.objects.filter(user=request.user)})

@login_required
@require_POST
def debt_payment(request, pk):
    debt = get_object_or_404(Debt, pk=pk, user=request.user)
    try:
        amount = Decimal(request.POST.get("amount", "0"))
        if amount <= 0 or amount > debt.outstanding_balance: raise ValueError()
    except Exception:
        messages.error(request, "Enter a valid payment not exceeding the remaining debt.")
        return redirect("debts")
    DebtPayment.objects.create(debt=debt, amount=amount, payment_date=timezone.localdate())
    debt.outstanding_balance -= amount; debt.save()
    messages.success(request, "Debt payment recorded.")
    return redirect("debts")

@login_required
def savings(request):
    form = SavingsGoalForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.user = request.user; obj.save()
        messages.success(request, "Savings goal created."); return redirect("savings")
    return render(request, "finance/savings.html", {"form": form, "items": SavingsGoal.objects.filter(user=request.user)})

@login_required
def reminders(request):
    form = ReminderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False); obj.user = request.user; obj.save()
        messages.success(request, "Reminder created."); return redirect("reminders")
    return render(request, "finance/reminders.html", {"form": form, "items": Reminder.objects.filter(user=request.user).order_by("due_date")})

@login_required
def ai_assistant(request):
    answer = None
    if request.method == "POST":
        question = request.POST.get("question", "").strip()[:1000]
        if question:
            today = timezone.localdate()
            summary = monthly_summary(request.user)
            cats = category_spending(request.user, today.month, today.year)
            context = {
                "month_income": str(summary["income"]), "month_expenses": str(summary["expenses"]),
                "month_balance": str(summary["balance"]),
                "expense_categories": [{"category": x["category"], "amount": str(x["total"])} for x in cats],
            }
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=api_key)
                    response = client.chat.completions.create(
                        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                        messages=[
                            {"role": "system", "content": "You are FinWise AI, an educational budgeting assistant. Use only supplied figures, state assumptions, do not guarantee outcomes, and do not present yourself as a licensed financial adviser. Give practical, cautious suggestions."},
                            {"role": "user", "content": "My verified financial summary is " + json.dumps(context) + ". My question: " + question}
                        ], temperature=0.3
                    )
                    answer = response.choices[0].message.content
                except Exception:
                    answer = "The AI service is temporarily unavailable. Please check your API key and server logs."
            else:
                answer = "AI is not configured yet. Add OPENAI_API_KEY to your .env file. Your current monthly balance is ₱" + str(summary["balance"]) + "."
    return render(request, "finance/ai.html", {"answer": answer})

@login_required
def reports(request):
    today = timezone.localdate()
    summary = monthly_summary(request.user)
    cats = category_spending(request.user, today.month, today.year)
    return render(request, "finance/reports.html", {"summary": summary, "categories": cats})

@login_required
def export_csv(request):
    import csv
    from django.http import HttpResponse
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="finwise-transactions.csv"'
    writer = csv.writer(response)
    writer.writerow(["Date", "Type", "Category", "Description", "Amount"])
    for t in Transaction.objects.filter(user=request.user):
        writer.writerow([t.transaction_date, t.transaction_type, t.category, t.description, t.amount])
    return response
