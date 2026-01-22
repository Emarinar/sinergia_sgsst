from django.urls import path
from . import views

app_name = "companies"

urlpatterns = [
    path("", views.company_list, name="list"),
    path("crear/", views.company_create, name="create"),
]
