from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import GestorForm
from .models import GestorInovacao


@login_required
def gestor_form(request, pk=None):
    gestor = get_object_or_404(GestorInovacao, pk=pk) if pk else None
    if request.method == "POST":
        form = GestorForm(request.POST, instance=gestor)
        if form.is_valid():
            form.save()
            messages.success(request, "Gestor de inovação salvo.")
            return redirect(f"{reverse('atores')}#gestores")
    else:
        inicial = {} if gestor else {"campus": request.GET.get("campus")}
        form = GestorForm(instance=gestor, initial=inicial)
    return render(
        request,
        "prospeccao/gestor_form.html",
        {"form": form, "gestor": gestor},
    )
