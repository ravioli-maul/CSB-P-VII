from django.shortcuts import get_object_or_404, render

from .models import Blaze, Fire, Flame


def index(request):
    blazes = Blaze.objects.filter(hidden=False).order_by('name')
    fire_count = Fire.objects.filter(hidden=False).count()
    flame_count = Flame.objects.filter(hidden=False).count()
    return render(request, 'index.html', {
        'blazes': blazes,
        'fire_count': fire_count,
        'flame_count': flame_count,
    })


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
