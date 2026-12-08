from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from .models import Application, ApplicationPeriod


def home(request):
    return render(request, "home.html")


@login_required
def applicant_dashboard(request):
    # Staff accounts use the staff portal, even if they enter this URL directly.
    if request.user.role != request.user.Role.APPLICANT:
        return redirect("admin:index")

    now = timezone.now()
    current_period = (
        ApplicationPeriod.objects.filter(
            status=ApplicationPeriod.Status.OPEN,
            opens_at__lte=now,
            closes_at__gte=now,
        )
        .order_by("closes_at")
        .first()
    )
    applications = Application.objects.filter(applicant=request.user).select_related(
        "period", "nakuru_school", "external_school"
    )
    current_application = (
        applications.filter(period=current_period).first() if current_period else None
    )

    return render(
        request,
        "applications/dashboard.html",
        {
            "applications": applications,
            "current_period": current_period,
            "current_application": current_application,
        },
    )
