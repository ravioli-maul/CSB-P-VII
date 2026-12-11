from functools import wraps

from django.contrib import messages
from django.db import IntegrityError, connection
from django.shortcuts import get_object_or_404, redirect, render
from django.core.cache import cache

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


def admin_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        me = current_flamer(request)
        if me is None:
            return redirect('login')
        if not me.is_admin:
            messages.error(request, 'You do not have permission for that.')
            return redirect('index')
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
def search(request):
    query = request.GET.get('q', '')
    fires = []
    if query:
        # FLAW 3 (A03 Injection): the search text is inserted as is into the SQL query. Classic SQL injection.
        sql = "SELECT id, subject FROM Fires WHERE hidden = 0 AND subject LIKE '%" + query + "%'"
        params = []

        # FIX: comment out the sql line above and uncomment the next two to use parameterized query instead. This will prevent SQL injection.
        # sql = "SELECT id, subject FROM Fires WHERE hidden = 0 AND subject LIKE %s"
        # params = ['%' + query + '%']

        try:
            with connection.cursor() as cursor:
                if params:
                    cursor.execute(sql, params)
                else:
                    cursor.execute(sql)
                fires = cursor.fetchall()
        except Exception as error:
            messages.error(request, str(error))
    return render(request, 'search.html', {'query': query, 'fires': fires})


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
def new_fire(request):
    blazes = Blaze.objects.filter(hidden=False).order_by('name')
    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        content = request.POST.get('content', '').strip()
        blaze = Blaze.objects.filter(
            id=request.POST.get('blaze_id'),
            hidden=False,
        ).first()
        if not subject or not content or blaze is None:
            messages.error(request, 'A fire needs a blaze, a subject and a first flame.')
        else:
            me = current_flamer(request)
            fire = Fire.objects.create(subject=subject, blaze=blaze, created_by=me)
            Flame.objects.create(content=content, fire=fire, created_by=me)
            return redirect('fire', fire_id=fire.id)
    return render(request, 'new_fire.html', {
        'blazes': blazes,
        'selected': request.GET.get('blaze', ''),
    })


@login_required
def fire(request, fire_id):
    fire = get_object_or_404(
        Fire.objects.select_related('blaze', 'created_by'),
        id=fire_id,
        hidden=False,
    )
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if not content:
            messages.error(request, 'A flame needs some text.')
        else:
            Flame.objects.create(
                content=content,
                fire=fire,
                created_by=current_flamer(request),
            )
            return redirect('fire', fire_id=fire.id)
    flames = (
        Flame.objects.filter(fire=fire, hidden=False)
        .select_related('created_by')
        .order_by('created_at')
    )
    return render(request, 'fire.html', {
        'fire': fire,
        'flames': flames,
    })


@login_required
def profile(request, username):
    flamer = get_object_or_404(Flamer, username=username)
    profile_row = Profile.objects.filter(flamer=flamer).first()
    if profile_row is None:
        profile_row = Profile.objects.create(flamer=flamer)

    me = current_flamer(request)
    if request.method == 'POST':
        target_id = request.POST.get('flamer_id')

        # FLAW 1 (A01 Broken Access Control): Check for permissions is commented out. 
        # Anybody can change flamer_id in POST and edit someone else's profile. This is a classic broken access control vulnerability.
        # FIX: Uncomment checks
        #me_row = Flamer.objects.filter(pk=request.session.get('user_id')).first()
        #if me_row is None:
        #    return redirect('login')
        #if str(target_id) != str(me_row.id) and not me_row.is_admin:
        #    messages.error(request, 'You cannot edit this profile.')
        #    return redirect('profile', username=me_row.username)

        target = get_object_or_404(Profile, flamer_id=target_id)
        target.real_name = request.POST.get('real_name', '').strip()
        target.contact_info = request.POST.get('contact_info', '').strip()
        target.about_me = request.POST.get('about_me', '').strip()
        target.profile_image = request.POST.get('profile_image', '').strip()
        target.is_hidden = request.POST.get('is_hidden') == 'on'
        target.save()
        messages.success(request, 'Profile saved.')
        return redirect('profile', username=target.flamer.username)

    can_see = (not profile_row.is_hidden) or me.id == flamer.id or me.is_admin
    can_edit = me.id == flamer.id or me.is_admin
    latest_fires = Fire.objects.filter(created_by=flamer, hidden=False).order_by('-created_at')[:5]
    flame_count = Flame.objects.filter(created_by=flamer, hidden=False).count()
    return render(request, 'profile.html', {
        'flamer': flamer,
        'profile': profile_row,
        'can_see': can_see,
        'can_edit': can_edit,
        'latest_fires': latest_fires,
        'flame_count': flame_count,
    })


@login_required
def all_fires(request):
    fires = (
        Fire.objects.filter(hidden=False)
        .select_related('blaze', 'created_by')
        .order_by('-created_at')
    )
    return render(request, 'all_fires.html', {'fires': fires})


@login_required
def my_fires(request):
    me = current_flamer(request)
    fires = (
        Fire.objects.filter(created_by=me, hidden=False)
        .select_related('blaze')
        .order_by('-created_at')
    )
    return render(request, 'my_fires.html', {'fires': fires})


@admin_required
def manage(request):
    return render(request, 'manage.html')


@admin_required
def create_blaze(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        if not name:
            messages.error(request, 'A blaze needs a name.')
        else:
            try:
                Blaze.objects.create(name=name, description=description)
            except IntegrityError:
                messages.error(request, 'That blaze name is already used.')
            else:
                messages.success(request, 'New blaze created.')
                return redirect('index')
    return render(request, 'create_blaze.html')


@admin_required
def manage_fires(request):
    fires = Fire.objects.select_related('blaze', 'created_by').order_by('-created_at')
    return render(request, 'manage_fires.html', {'fires': fires})


@admin_required
def set_fire_hidden(request, fire_id):
    if request.method != 'POST':
        return redirect('manage_fires')
    fire = get_object_or_404(Fire, id=fire_id)
    fire.hidden = request.POST.get('hidden') == '1'
    fire.save()
    if fire.hidden:
        messages.success(request, 'The fire was put out.')
    else:
        messages.success(request, 'The fire has been relit.')
    return redirect('manage_fires')


@admin_required
def manage_flames(request, fire_id):
    fire = get_object_or_404(Fire.objects.select_related('blaze'), id=fire_id)
    flames = Flame.objects.filter(fire=fire).select_related('created_by').order_by('created_at')
    return render(request, 'manage_flames.html', {'fire': fire, 'flames': flames})


@admin_required
def set_flame_hidden(request, flame_id):
    if request.method != 'POST':
        return redirect('manage_fires')
    flame = get_object_or_404(Flame, id=flame_id)
    flame.hidden = request.POST.get('hidden') == '1'
    flame.save()
    messages.success(request, 'Flame updated.')
    return redirect('manage_flames', fire_id=flame.fire_id)


@admin_required
def manage_flamers(request):
    rows = []
    for flamer in Flamer.objects.order_by('username'):
        profile_row = Profile.objects.filter(flamer=flamer).first()
        hidden = profile_row.is_hidden if profile_row else False
        rows.append({'flamer': flamer, 'hidden': hidden})
    return render(request, 'manage_flamers.html', {'rows': rows})


@admin_required
def set_profile_hidden(request, flamer_id):
    if request.method != 'POST':
        return redirect('manage_flamers')
    flamer = get_object_or_404(Flamer, id=flamer_id)
    profile_row = Profile.objects.filter(flamer=flamer).first()
    if profile_row is None:
        profile_row = Profile.objects.create(flamer=flamer)
    profile_row.is_hidden = request.POST.get('hidden') == '1'
    profile_row.save()
    messages.success(request, 'Profile updated.')
    return redirect('manage_flamers')


def register(request):
    if current_flamer(request):
        return redirect('index')
    request.session.pop('user_id', None)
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
                is_admin=not Flamer.objects.exists(),
            )
            Profile.objects.create(flamer=flamer)
            request.session['user_id'] = flamer.id
            return redirect('index')
    return render(request, 'register.html')


def login_view(request):
    if current_flamer(request):
        return redirect('index')
    request.session.pop('user_id', None)
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        # FLAW 4 (A07 Identification and Authentication Failures):
        # No limit on failed login attempts.
        # FIX FLAW 4: uncomment below to force cool-down after 5 failed attempts for 5 minutes.
        #key = f'failed_count:{username}'
        #count = cache.get(key, 0)
        #if count >= 5:
        #    messages.error(request, 'Too many failed login attempts. Please wait 5 minutes.')
        #    return render(request, 'login.html')

        flamer = Flamer.objects.filter(username=username).first()
        if flamer and password_ok(password, flamer.password):
            # FIX FLAW 4: delete failed login count on successful login.
            #cache.delete(key)
            #
            # FIX FLAW 2 updated 20261211:
            #if '$' not in flamer.password:
            #    flamer.password = hash_password(password)
            #    flamer.save(update_fields=['password'])
            request.session['user_id'] = flamer.id
            return redirect('index')
        # FIX FLAW 4: increment failed login count on failed login.
        #cache.set(key, count + 1, timeout=300)
        #
        # FLAW 5 (A09 Security Logging and Monitoring Failures):
        # Failed login attempts are not logged.
        # FIX: uncomment below to enable logging.
        #import logging
        #log = logging.getLogger('security')
        #log.warning(
        #    'Failed login attempt for username=%s from IP=%s',
        #    username,
        #    request.META.get('REMOTE_ADDR'),
        #)
        messages.error(request, 'Wrong username or password.')
    return render(request, 'login.html')


def logout_view(request):
    if request.method == 'POST':
        request.session.flush()
    return redirect('login')
