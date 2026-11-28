from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.http import require_POST

from .models import Doctor, Patient, Appointment


# ---------- Access control ----------

def staff_required(view):
    """
    Only logged-in staff may open the view.
    Everyone else is sent to the About page, so the public is never
    pointed at the login address.
    """
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            return redirect('about')
        return view(request, *args, **kwargs)
    return wrapper


# ---------- Public pages (anyone can open these) ----------

def About(request):
    return render(request, 'about.html')


def Contact(request):
    return render(request, 'contact.html')


# ---------- Authentication ----------

def Login(request):
    # Already logged in as staff? Go straight to the dashboard.
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('home')

    error = ""
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('uname'),
            password=request.POST.get('pwd'),
        )
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('home')
        error = "yes"

    return render(request, 'login.html', {'error': error})


def Logout_admin(request):
    logout(request)
    return redirect('about')


# ---------- Dashboard (staff only) ----------

@staff_required
def Index(request):
    context = {
        'doctor_count': Doctor.objects.count(),
        'patient_count': Patient.objects.count(),
        'appointment_count': Appointment.objects.count(),
    }
    return render(request, 'index.html', context)


# ---------- Doctors (staff only) ----------

@staff_required
def View_Doctor(request):
    doc = Doctor.objects.all()
    return render(request, 'view_Doctor.html', {'doc': doc})


@staff_required
def Add_Doctor(request):
    error = ""
    if request.method == 'POST':
        try:
            Doctor.objects.create(
                name=request.POST.get('name'),
                mobile=request.POST.get('contact'),
                special=request.POST.get('special'),
            )
            error = "no"
        except Exception as e:
            print("Add_Doctor error:", e)
            error = "yes"

    return render(request, 'add_doctor.html', {'error': error})


@staff_required
def Edit_Doctor(request, pid):
    doctor = get_object_or_404(Doctor, id=pid)
    if request.method == 'POST':
        try:
            doctor.name = request.POST.get('name')
            doctor.mobile = request.POST.get('mobile')
            doctor.special = request.POST.get('special')
            doctor.save()
            messages.success(request, f"{doctor.name} was updated successfully.")
        except Exception as e:
            print("Edit_Doctor error:", e)
            messages.error(request, "Could not save the changes. Please check the details and try again.")
    return redirect('view_doctor')


@staff_required
@require_POST
def Delete_Doctor(request, pid):
    doctor = get_object_or_404(Doctor, id=pid)
    name = doctor.name
    doctor.delete()
    messages.success(request, f"{name} was deleted.")
    return redirect('view_doctor')

# ---------- Patients (staff only) ----------

@staff_required
def View_Patient(request):
    pat = Patient.objects.all()
    return render(request, 'view_patient.html', {'pat': pat})


@staff_required
def Add_Patient(request):
    error = ""
    if request.method == 'POST':
        try:
            Patient.objects.create(
                name=request.POST.get('name'),
                gender=request.POST.get('gender'),
                mobile=request.POST.get('mobile') or None,
                address=request.POST.get('address'),
                description=request.POST.get('description', ''),
            )
            error = "no"
        except Exception as e:
            print("Add_Patient error:", e)
            error = "yes"

    return render(request, 'add_patient.html', {'error': error})


@staff_required
def Edit_Patient(request, pid):
    patient = get_object_or_404(Patient, id=pid)
    if request.method == 'POST':
        try:
            patient.name = request.POST.get('name')
            patient.gender = request.POST.get('gender')
            patient.mobile = request.POST.get('mobile') or None
            patient.address = request.POST.get('address')
            patient.description = request.POST.get('description', '')
            patient.save()
            messages.success(request, f"{patient.name} was updated successfully.")
        except Exception as e:
            print("Edit_Patient error:", e)
            messages.error(request, "Could not save the changes. Please check the details and try again.")
    return redirect('view_patient')


@staff_required
@require_POST
def Delete_Patient(request, pid):
    patient = get_object_or_404(Patient, id=pid)
    name = patient.name
    patient.delete()
    messages.success(request, f"{name} was deleted.")
    return redirect('view_patient')

# ---------- Appointments (staff only) ----------

# ---------- Appointments (staff only) ----------

@staff_required
def View_Appointment(request):
    context = {
        'appoint': Appointment.objects.select_related('doctor', 'patient').all(),
        'doctor': Doctor.objects.all(),     # for the edit modal's dropdown
        'patient': Patient.objects.all(),   # for the edit modal's dropdown
    }
    return render(request, 'view_appointment.html', context)


@staff_required
def Add_Appointment(request):
    error = ""
    if request.method == 'POST':
        try:
            doctor = Doctor.objects.get(id=request.POST.get('doctor'))
            patient = Patient.objects.get(id=request.POST.get('patient'))
            Appointment.objects.create(
                doctor=doctor,
                patient=patient,
                date=request.POST.get('date'),
                time=request.POST.get('time'),
            )
            error = "no"
        except Exception as e:
            print("Add_Appointment error:", e)
            error = "yes"

    context = {
        'doctor': Doctor.objects.all(),
        'patient': Patient.objects.all(),
        'error': error,
    }
    return render(request, 'add_appointment.html', context)


@staff_required
def Edit_Appointment(request, pid):
    appointment = get_object_or_404(Appointment, id=pid)
    if request.method == 'POST':
        try:
            appointment.doctor = Doctor.objects.get(id=request.POST.get('doctor'))
            appointment.patient = Patient.objects.get(id=request.POST.get('patient'))
            appointment.date = request.POST.get('date')
            appointment.time = request.POST.get('time')
            appointment.save()
            messages.success(request, "Appointment updated successfully.")
        except Exception as e:
            print("Edit_Appointment error:", e)
            messages.error(request, "Could not save the changes. Please check the details and try again.")
    return redirect('view_appointment')


@staff_required
@require_POST
def Delete_Appointment(request, pid):
    appointment = get_object_or_404(Appointment, id=pid)
    appointment.delete()
    messages.success(request, "The appointment was deleted.")
    return redirect('view_appointment')
