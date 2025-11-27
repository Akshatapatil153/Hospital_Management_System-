from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from accounts.models import CustomUser
from doctor.models import Appointment
from django.utils import timezone


def is_patient(user):
    return user.role == "patient"


@login_required
@user_passes_test(is_patient)
def patient_dashboard(request):

    total = Appointment.objects.filter(patient=request.user).count()
    approved = Appointment.objects.filter(patient=request.user, status="approved").count()
    cancelled = Appointment.objects.filter(patient=request.user, status="cancelled").count()
    upcoming = Appointment.objects.filter(
        patient=request.user,
        date__gte=timezone.now().date()
    ).count()

    context = {
        "total": total,
        "approved": approved,
        "cancelled": cancelled,
        "upcoming": upcoming,
    }

    return render(request, "patient/patient_dashboard.html", context)


@login_required
@user_passes_test(is_patient)
def book_appointment(request):

    doctors = CustomUser.objects.filter(role="doctor")

    if request.method == "POST":
        doctor_id = request.POST["doctor"]
        doctor = CustomUser.objects.get(id=doctor_id)

        Appointment.objects.create(
            doctor=doctor,
            patient=request.user,
            patient_name=request.user.first_name if request.user.first_name else request.user.email,
            patient_mobile=request.POST["mobile"],
            date=request.POST["date"],
            time=request.POST["time"],
            symptoms=request.POST["symptoms"],
        )

        messages.success(request, "Appointment booked successfully!")
        return redirect("patient:appointment_history")

    return render(request, "patient/book_appointment.html", {"doctors": doctors})



@login_required
@user_passes_test(is_patient)
def appointment_history(request):
    appointments = Appointment.objects.filter(patient=request.user)
    return render(request, "patient/appointment_history.html", {"appointments": appointments})


@login_required
@user_passes_test(is_patient)
def patient_profile(request):

    if request.method == "POST":
        request.user.first_name = request.POST["name"]
        request.user.email = request.POST["email"]
        request.user.save()

        messages.success(request, "Profile updated successfully.")
        return redirect("patient:patient_profile")

    return render(request, "patient/patient_profile.html")


@login_required
@user_passes_test(is_patient)
def patient_change_password(request):

    if request.method == "POST":
        old = request.POST["old_password"]
        new = request.POST["new_password"]

        if not request.user.check_password(old):
            messages.error(request, "Old password incorrect!")
            return redirect("patient:patient_change_password")

        request.user.set_password(new)
        request.user.save()

        messages.success(request, "Password changed successfully. Please login again.")
        return redirect("accounts:login")

    return render(request, "patient/patient_change_password.html")
