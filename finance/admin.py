from django.contrib import admin
from .models import Transaction, Budget, Debt, DebtPayment, SavingsGoal, Reminder
admin.site.register([Transaction, Budget, Debt, DebtPayment, SavingsGoal, Reminder])
