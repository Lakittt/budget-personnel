from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, LoginForm, ProfileUpdateForm
from .models import Profile

def register(request):
    """Vue pour l'inscription d'un nouvel utilisateur."""
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Le mot de passe doit être hashé (UserRegisterForm s'en occupe si on utilise Meta)
            # Mais ici on a ajouté password manuellement dans le form, il faut le hasher.
            user.set_password(form.cleaned_data['password'])
            user.save()
            messages.success(request, f"Compte créé pour {user.username}! Vous pouvez maintenant vous connecter.")
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

def login_view(request):
    """Vue de connexion avec limitation à 3 tentatives."""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Récupérer le profil pour vérifier le blocage
            try:
                profile = Profile.objects.get(user__username=username)
                if profile.est_bloque:
                    messages.error(request, "Votre compte est bloqué suite à 3 tentatives infructueuses. Contactez l'admin.")
                    return render(request, 'users/login.html', {'form': form})
            except Profile.DoesNotExist:
                profile = None

            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                # Réinitialiser les tentatives en cas de succès
                if profile:
                    profile.tentatives_connexion = 0
                    profile.save()
                return redirect('dashboard')
            else:
                # Échec de connexion
                if profile:
                    profile.tentatives_connexion += 1
                    if profile.tentatives_connexion >= 3:
                        profile.est_bloque = True
                        messages.error(request, "Compte bloqué après 3 tentatives.")
                    else:
                        messages.warning(request, f"Identifiants incorrects. Tentative {profile.tentatives_connexion}/3.")
                    profile.save()
                else:
                    messages.error(request, "Utilisateur non trouvé.")
    else:
        form = LoginForm()
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    """Vue de déconnexion."""
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')

@login_required
def profile_view(request):
    """Vue pour gérer les préférences du profil."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Votre profil a été mis à jour.")
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    return render(request, 'users/profile.html', {'form': form})
