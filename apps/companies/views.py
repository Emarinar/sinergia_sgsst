from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Company
from .forms import CompanyForm


@login_required
def company_list(request):
    companies = Company.objects.all()
    return render(request, "companies/company_list.html", {"companies": companies})


@login_required
def company_create(request):
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("companies:list")
    else:
        form = CompanyForm()

    return render(request, "companies/company_create.html", {"form": form})
