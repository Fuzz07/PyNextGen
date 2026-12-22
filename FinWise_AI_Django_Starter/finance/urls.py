from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="finance/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("transactions/", views.transactions, name="transactions"),
    path("transactions/<int:pk>/delete/", views.transaction_delete, name="transaction_delete"),
    path("budgets/", views.budgets, name="budgets"),
    path("debts/", views.debts, name="debts"),
    path("debts/<int:pk>/payment/", views.debt_payment, name="debt_payment"),
    path("savings/", views.savings, name="savings"),
    path("reminders/", views.reminders, name="reminders"),
    path("ai/", views.ai_assistant, name="ai_assistant"),
    path("reports/", views.reports, name="reports"),
    path("reports/export.csv", views.export_csv, name="export_csv"),
]
