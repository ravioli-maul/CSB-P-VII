from functools import wraps

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .models import Blaze, Fire, Flame, Flamer, Profile
from .passwords import hash_password, password_ok


def current_flamer(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return None
    try:
        return Flamer.objects.get(pk=user_id)
    except (Flamer.DoesNotExist, ValueError):
        return None


def current_flamer_context(request):
    return {'current_flamer': current_flamer(request)}


def login_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if current_flamer(request) is None:
            return redirect('login')
        return view(request, *args, **kwargs)
    return wrapped


@login_required
def index(request):
    blazes = Blaze.objects.filter(hidden=False).order_by('name')
    fire_count = Fire.objects.filter(hidden=False).count()
    flame_count = Flame.objects.filter(hidden=False).count()
    return render(request, 'index.html', {
        'blazes': blazes,
        'fire_count': fire_count,
        'flame_count': flame_count,
    })


@login_required
def blaze(request, blaze_id):
    blaze = get_object_or_404(Blaze, id=blaze_id, hidden=False)
    fires = (
        Fire.objects.filter(blaze=blaze, hidden=False)
        .select_related('created_by')
        .order_by('-created_at')
    )
    return render(request, 'blaze.html', {
        'blaze': blaze,
        'fires': fires,
    })


@login_required
def fire(request, fire_id):
    fire = get_object_or_404(
        Fire.objects.select_related('blaze', 'created_by'),
        id=fire_id,
        hidden=False,
    )
    flames = (
        Flame.objects.filter(fire=fire, hidden=False)
        .select_related('created_by')
        .order_by('created_at')
    )
    return render(request, 'fire.html', {
        'fire': fire,
        'flames': flames,
    })


def register(request):
    if request.session.get('user_id'):
        return redirect('index')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if len(username) < 4:
            messages.error(request, 'Username must be at least 4 characters.')
        elif len(password) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
        elif Flamer.objects.filter(username=username).exists():
            messages.error(request, 'That username is already taken.')
        else:
            flamer = Flamer.objects.create(
                username=username,
                password=hash_password(password),
                is_admin=False,
            )
            Profile.objects.create(flamer=flamer)
            request.session['user_id'] = flamer.id
            return redirect('index')
    return render(request, 'register.html')


def login_view(request):
    if request.session.get('user_id'):
        return redirect('index')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        flamer = Flamer.objects.filter(username=username).first()
        if flamer and password_ok(password, flamer.password):
            request.session['user_id'] = flamer.id
            return redirect('index')
        messages.error(request, 'Wrong username or password.')
    return render(request, 'login.html')


def logout_view(request):
    if request.method == 'POST':
        request.session.flush()
    return redirect('login')