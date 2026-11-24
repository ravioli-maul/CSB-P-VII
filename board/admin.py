from django.contrib import admin

from .models import Blaze, Fire, Flame, Flamer, Profile

admin.site.register(Flamer)
admin.site.register(Profile)
admin.site.register(Blaze)
admin.site.register(Fire)
admin.site.register(Flame)

