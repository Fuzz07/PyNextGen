from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Transaction, Budget, Debt, SavingsGoal, Reminder

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ("transaction_type", "category", "amount", "description", "transaction_date")
        widgets = {"transaction_date": forms.DateInput(attrs={"type": "date"})}

class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ("category", "monthly_limit", "month", "year")

class DebtForm(forms.ModelForm):
    class Meta:
        model = Debt
        fields = ("creditor", "original_amount", "outstanding_balance", "interest_rate", "due_date")
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}

class SavingsGoalForm(forms.ModelForm):
    class Meta:
        model = SavingsGoal
        fields = ("name", "target_amount", "saved_amount", "target_date")
        widgets = {"target_date": forms.DateInput(attrs={"type": "date"})}

class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ("title", "due_date")
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"})}
