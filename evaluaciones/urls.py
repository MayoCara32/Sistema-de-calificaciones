from django.urls import path
from . import views

app_name = "evaluaciones"

urlpatterns = [
    path("", views.public_home, name="home"),
    path("gracias/", views.gracias, name="gracias"),

    # dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/export.csv", views.export_csv, name="export_csv"),
    path("dashboard/approve/<int:review_id>/", views.approve_review, name="approve_review"),
    path("dashboard/delete/<int:review_id>/", views.delete_review, name="delete_review"),
]


