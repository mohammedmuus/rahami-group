# user_profile/views.py
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from .models import UserProfile
from .forms import UserCreationForm, UserProfileForm, ChangePasswordForm
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.hashers import make_password



def is_superuser(user):
    return user.is_superuser or user.email.endswith("@rahamiagri.co.tz")


@login_required
@user_passes_test(is_superuser)
def user_list(request):
    users = User.objects.select_related("userprofile").all().order_by("username")
    return render(request, "user_list.html", {"users": users})


@login_required
@user_passes_test(is_superuser)
def create_user(request):
    if request.method == "POST":
        user_form = UserCreationForm(request.POST)
        profile_form = UserProfileForm(request.POST)
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data["password"])
            user.save()

            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            profile_form.save_m2m()

            messages.success(request, "User created successfully.")
            return redirect("user_profile:user_list")
    else:
        user_form = UserCreationForm()
        profile_form = UserProfileForm()

    return render(
        request,
        "user_form.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "form_title": "Create User"
        }
    )


@login_required
@user_passes_test(is_superuser)
def edit_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    profile, _ = UserProfile.objects.get_or_create(user=user)

    if request.method == "POST":
        user_form = UserCreationForm(request.POST, instance=user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "User updated successfully.")
            return redirect("user_profile:user_list")
    else:
        user_form = UserCreationForm(instance=user)
        profile_form = UserProfileForm(instance=profile)

    return render(
        request,
        "user_form.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "form_title": "Edit User"
        }
    )


@login_required
@user_passes_test(is_superuser)
def delete_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if user.username != "root":
        user.delete()
        messages.success(request, "User deleted.")
    return redirect("user_profile:user_list")


@login_required
@user_passes_test(is_superuser)
def change_password(request):
    user_id = request.GET.get("user_id")
    target_user = get_object_or_404(User, pk=user_id)

    if request.method == "POST":
        form = ChangePasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            target_user.password = make_password(new_password)
            target_user.save()
            messages.success(request, "Password updated successfully.")
            return redirect("user_profile:user_list")
    else:
        form = ChangePasswordForm()

    return render(request, "change_password.html", {
        "form": form,
        "target_user": target_user
    })


# Redirect based on user group after login
def group_dashboard_redirect(user):
    group = getattr(user.userprofile, "group", "")
    if user.is_superuser or group == "admin":
        return reverse("dashboard")
    elif group == "finance":
        return reverse("finance:finance_dashboard")
    elif group == "sales":
        return reverse("sales_logistics:sales_dashboard")
    elif group == "warehouse":
        return reverse("warehouse:warehouse_dashboard")
    elif group == "data_entry":
        return reverse("finance:finance_dashboard")
    return reverse("dashboard")
