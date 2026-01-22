# apps/accounts/views.py
from django.contrib.auth.views import LoginView
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        return '/accounts/dashboard/'


@login_required
def dashboard(request):
    user = request.user
    # Aquí luego pondremos widgets: evaluaciones, tareas pendientes, etc.
    return render(request, 'accounts/dashboard.html', {'user': user})
