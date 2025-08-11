
from .models import UserProfile

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.models import User
from tasks.models import Task
from datetime import timedelta
from django.utils import timezone

from user_profile.models import UserProfile
# Main Landing Redirect View
def home_redirect(request):
    return render(request, "landing.html")


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
import json

@csrf_exempt  # for dev; for production use CSRF token
def contact_email(request):
    if request.method == "POST":
        data = json.loads(request.body)
        name = data.get("name", "")
        email = data.get("email", "")
        company = data.get("company", "")
        message = data.get("message", "")

        # Construct email body
        email_body = (
            f"Name: {name}\n"
            f"Email: {email}\n"
            f"Company: {company}\n\n"
            f"Message:\n{message}"
        )

        send_mail(
            subject=f"Contact Form Submission from {name}",
            message=email_body,
            from_email=None,  # will use DEFAULT_FROM_EMAIL (support@rahamiagri.co.tz)
            recipient_list=["info@rahamiagri.co.tz"],  # ✅ company email
            fail_silently=False,
        )

        return JsonResponse({"success": True, "message": "Message sent successfully!"})

    return JsonResponse({"success": False, "message": "Invalid request"}, status=400)

# Auth Views





def group_dashboard_redirect(user):
    try:
        profile = user.userprofile
        group = profile.group

        # Redirect logic based on group
        if group == "admin" or user.is_superuser:
            return redirect("dashboard")
        elif group == "finance":
            return redirect("finance:finance_dashboard")
        elif group == "sales":
            return redirect("sales_logistics:sales")
        elif group == "warehouse":
            return redirect("warehouse:ware_house")
        elif group == "data_entry":
            return redirect("finance:finance_dashboard")  # default for data entry
        else:
            return redirect("dashboard")  # fallback
    except UserProfile.DoesNotExist:
        return redirect("dashboard")


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user:
            if user.email.endswith("@rahamiagri.co.tz") or user.is_superuser:
                login(request, user)
                return group_dashboard_redirect(user)
            else:
                messages.error(request, "Access restricted to Rahami Agro users.")
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'auth/login.html')


def forgot_password_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        role = request.POST.get('role')

        user = User.objects.filter(username=username, email=email).first()

        if user:
            # Create a support task for password reset
            Task.objects.create(
                title=f"Password Reset Request for {user.username}",
                description=f"A password reset has been requested by user with role/department '{role}'.",
                assigned_by=user,  # Using this to track who made the request
                assigned_to_module='Support',
                due_date=timezone.now().date() + timedelta(days=1),
                status='assigned'
            )

            return render(request, 'auth/forgot_password.html', {'success': True})

        else:
            messages.error(request, "Invalid username or email. Please try again.")

    return render(request, 'auth/forgot_password.html')


def reset_password_view(request, token):
    return render(request, "auth/reset_password.html", {"token": token})


