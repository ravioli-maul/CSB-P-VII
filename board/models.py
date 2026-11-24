from django.db import models


# Same tables as old/schema.sql.

class Flamer(models.Model):
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255)
    is_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Flamers'

    def __str__(self):
        return self.username


class Profile(models.Model):
    flamer = models.OneToOneField(
        Flamer,
        on_delete=models.CASCADE,
        primary_key=True,
        db_column='flamer_id',
    )
    real_name = models.CharField(max_length=100, blank=True)
    contact_info = models.TextField(blank=True)
    about_me = models.TextField(blank=True)
    profile_image = models.CharField(max_length=255, blank=True)
    is_hidden = models.BooleanField(default=False)

    class Meta:
        db_table = 'Profiles'

    def __str__(self):
        return self.flamer.username


class Blaze(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'Blazes'

    def __str__(self):
        return self.name


class Fire(models.Model):
    subject = models.CharField(max_length=255)
    blaze = models.ForeignKey(Blaze, on_delete=models.CASCADE, db_column='blaze_id')
    hidden = models.BooleanField(default=False)
    created_by = models.ForeignKey(Flamer, on_delete=models.CASCADE, db_column='created_by')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'Fires'

    def __str__(self):
        return self.subject


class Flame(models.Model):
    content = models.TextField()
    fire = models.ForeignKey(Fire, on_delete=models.CASCADE, db_column='fire_id')
    hidden = models.BooleanField(default=False)
    created_by = models.ForeignKey(Flamer, on_delete=models.CASCADE, db_column='created_by')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)

    class Meta:
        db_table = 'Flames'

    def __str__(self):
        return self.content[:40]

