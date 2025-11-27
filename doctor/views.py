from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from accounts.models import CustomUser
from django.contrib import messages
from django.db.models import Q
from django.contrib.auth.hashers import check_password
from .models import Appointment, AddedPatient



def is_doctor(user):
    return user.role == "doctor"


@login_required
@user_passes_test(is_doctor)
def doctor_dashboard(request):
    doctor = request.user

    total_appointments = Appointment.objects.filter(doctor=doctor).count()
    new_appointments = Appointment.objects.filter(doctor=doctor, status="pending").count()
    approved = Appointment.objects.filter(doctor=doctor, status="approved").count()
    cancelled = Appointment.objects.filter(doctor=doctor, status="cancelled").count()
    total_added_patients = AddedPatient.objects.filter(doctor=doctor).count()

    context = {
        "total_appointments": total_appointments,
        "new_appointments": new_appointments,
        "approved": approved,
        "cancelled": cancelled,
        "total_added_patients": total_added_patients,
    }
    return render(request, "doctor/doctor_dashboard.html", context)



@login_required
@user_passes_test(is_doctor)
def doctor_appointments(request):
    appointments = Appointment.objects.filter(doctor=request.user)
    return render(request, "doctor/doctor_appointments.html", {"appointments": appointments})


@login_required
@user_passes_test(is_doctor)
def approve_appointment(request, pk):
    app = get_object_or_404(Appointment, pk=pk, doctor=request.user)
    app.status = "approved"
    app.save()
    return redirect("doctor:doctor_appointments")


@login_required
@user_passes_test(is_doctor)
def cancel_appointment(request, pk):
    app = get_object_or_404(Appointment, pk=pk, doctor=request.user)
    app.status = "cancelled"
    app.save()
    return redirect("doctor:doctor_appointments")


@login_required
@user_passes_test(is_doctor)
def doctor_patients(request):
    patients = AddedPatient.objects.filter(doctor=request.user)
    return render(request, "doctor/doctor_patients.html", {"patients": patients})


@login_required
@user_passes_test(is_doctor)
def add_patient(request):
    if request.method == "POST":
        AddedPatient.objects.create(
            doctor=request.user,
            name=request.POST["name"],
            mobile=request.POST["mobile"],
            address=request.POST.get("address", ""),
            age=request.POST.get("age"),
            disease=request.POST.get("disease", "")
        )
        messages.success(request, "Patient added successfully!")
        return redirect("doctor:doctor_patients")

    return render(request, "doctor/add_patient.html")


@login_required
@user_passes_test(is_doctor)
def edit_patient(request, pk):
    patient = get_object_or_404(AddedPatient, pk=pk, doctor=request.user)

    if request.method == "POST":
        patient.name = request.POST["name"]
        patient.mobile = request.POST["mobile"]
        patient.address = request.POST["address"]
        patient.age = request.POST["age"]
        patient.disease = request.POST["disease"]
        patient.save()

        messages.success(request, "Patient updated successfully!")
        return redirect("doctor:doctor_patients")

    return render(request, "doctor/edit_patient.html", {"patient": patient})



@login_required
@user_passes_test(is_doctor)
def search_patient(request):
    query = request.GET.get("q", "")
    patients = AddedPatient.objects.filter(
        Q(name__icontains=query) | Q(mobile__icontains=query),
        doctor=request.user
    )
    return render(request, "doctor/search_patient.html", {"patients": patients, "query": query})



@login_required
@user_passes_test(is_doctor)
def search_appointment(request):
    query = request.GET.get("q", "")
    appointments = Appointment.objects.filter(
        Q(patient_name__icontains=query) | Q(patient_mobile__icontains=query),
        doctor=request.user
    )
    return render(request, "doctor/search_appointment.html", {"appointments": appointments, "query": query})


@login_required
@user_passes_test(is_doctor)
def report_appointments(request):
    apps = []
    if request.method == "POST":
        start = request.POST["start"]
        end = request.POST["end"]
        apps = Appointment.objects.filter(
            doctor=request.user,
            date__range=[start, end]
        )
    return render(request, "doctor/report_appointments.html", {"appointments": apps})


@login_required
@user_passes_test(is_doctor)
def report_patients(request):
    patients = []
    if request.method == "POST":
        start = request.POST["start"]
        end = request.POST["end"]
        patients = AddedPatient.objects.filter(
            doctor=request.user,
            created_at__date__range=[start, end]
        )
    return render(request, "doctor/report_patients.html", {"patients": patients})




@login_required
def doctor_profile(request):
    doctor = request.user

    if request.method == "POST":
        doctor.education = request.POST.get("education")
        doctor.experience = request.POST.get("experience")
        doctor.bio = request.POST.get("bio")
        doctor.fees = request.POST.get("fees")

        specialization_id = request.POST.get("specialization")
        if specialization_id:
            from accounts.models import Specialization
            doctor.specialization = Specialization.objects.get(id=specialization_id)

        if "profile_picture" in request.FILES:
            doctor.profile_picture = request.FILES["profile_picture"]

        doctor.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("doctor:doctor_profile")

    from accounts.models import Specialization
    specializations = Specialization.objects.all()

    return render(request, "doctor/doctor_profile.html", {
        "doctor": doctor,
        "specializations": specializations
    })


@login_required
@user_passes_test(is_doctor)
def doctor_change_password(request):
    if request.method == "POST":
        old = request.POST["old_password"]
        new = request.POST["new_password"]

        if not request.user.check_password(old):
            messages.error(request, "Old password is incorrect")
            return redirect("doctor:doctor_change_password")

        request.user.set_password(new)
        request.user.save()
        messages.success(request, "Password changed successfully!")
        return redirect("accounts:login")

    return render(request, "doctor/doctor_change_password.html")
