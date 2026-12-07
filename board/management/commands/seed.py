from django.core.management.base import BaseCommand

from board.models import Blaze, Fire, Flame, Flamer, Profile
from board.passwords import hash_password


# Create same dummy users and posts as origianl Flamerboard (old/loremIpsum.sql).
# AdminFlamer / password
# RegularFlamer / 123456
# AnotherFlamer / abcdef
# 4rthFlamer / asdfgh

FLAMERS = [
    ('AdminFlamer', 'password', True),
    ('RegularFlamer', '123456', False),
    ('AnotherFlamer', 'abcdef', False),
    ('4rthFlamer', 'asdfgh', False),
]

PROFILES = [
    ('Admin Real Name', 'flameradmin@example.com', 'I am the admin of this platform.', 'https://picsum.photos/400/200'),
    ('Regular Real Name', 'regular@example.com', 'I am just a regular flamer.', 'https://picsum.photos/500/300'),
    ('Another Real Name', 'another@example.com', 'I am another regular flamer.', 'https://picsum.photos/400/200'),
    ('Clearly a Fake Name', 'junk@example.com', 'I was created for test purposes', 'https://picsum.photos/450/350'),
]

BLAZES = [
    ('Tech Discussions', 'A place to discuss all things tech.'),
    ('Nature Talks', 'Share your love for the great outdoors.'),
    ('Food Lovers', 'For those who live to eat and cook.'),
    ('Movie Buffs', 'Discuss the latest movies and classics.'),
]

# Topic, blaze id, flamer id
FIRES = [
    ('Latest Tech Trends', 1, 1),
    ('Best Programming Languages in 2023', 1, 2),
    ('Hiking Trails in Europe', 2, 3),
    ('Wildlife Photography Tips', 2, 4),
    ('Best Pizza Toppings', 3, 1),
    ('Homemade Pasta Recipes', 3, 2),
    ('Top Movies of 2022', 4, 3),
    ('Oscar Predictions for 2023', 4, 4),
    ('Virtual Reality in Gaming', 1, 3),
    ('Benefits of Meditation', 2, 4),
]

# Flame content, fire id, flamer id
FLAMES = [
    ('I think Python is still one of the best languages to learn.', 1, 1),
    ('Rust is gaining a lot of traction lately.', 1, 2),
    ('JavaScript frameworks are evolving rapidly.', 1, 3),
    ('The Swiss Alps are a must-visit for every hiker.', 3, 4),
    ('I love capturing birds in their natural habitat.', 4, 1),
    ('Pepperoni and mushrooms are the best combo!', 5, 2),
    ('I tried making pasta at home and it was a disaster!', 6, 3),
    ('The Shawshank Redemption will always be my favorite.', 7, 4),
    ('I think "Dune" might win the Oscar next year.', 8, 1),
    ('VR gaming is the future!', 9, 2),
    ('Meditation has helped me reduce stress.', 10, 3),
    ('I recently watched "Inception" again and it blew my mind.', 7, 2),
    ('Has anyone tried the new VR headset from Oculus?', 9, 4),
    ('Mushroom risotto is my go-to comfort food.', 5, 3),
    ('I recently visited the Grand Canyon and it was breathtaking.', 3, 1),
    ('Angular vs React? Thoughts?', 1, 4),
    ('I love the serenity of nature.', 2, 1),
    ('The Godfather series is a masterpiece.', 7, 3),
    ('I think AI will play a huge role in the future of tech.', 1, 3),
    ('Homemade pizzas are the best!', 5, 4),
    ('Machine learning is shaping the future of tech.', 1, 4),
    ('I love the peacefulness of the mountains.', 3, 2),
    ('Anyone tried the new vegan burger?', 5, 3),
    ('The Matrix series is thought-provoking.', 7, 1),
    ("I'm excited about the advancements in quantum computing.", 1, 3),
    ("Beaches or mountains? What's your pick?", 2, 4),
    ("I can't wait for the next Marvel movie!", 7, 2),
    ('Augmented reality is the next big thing after VR.', 9, 1),
    ('I find solace in the woods.', 2, 3),
    ('Spaghetti carbonara is a classic!', 6, 4),
    ('The Northern Lights are on my bucket list.', 3, 1),
    ('Functional programming is a game-changer.', 1, 2),
    ('The Grand Budapest Hotel is a visual treat.', 7, 3),
    ("I've started using TypeScript and it's amazing.", 1, 4),
    ('The beauty of nature is unparalleled.', 2, 1),
    ('Star Wars or Star Trek?', 7, 2),
    ('Blockchain technology is revolutionary.', 1, 3),
    ('I love the aroma of freshly baked bread.', 6, 4),
    ('The Himalayas are majestic.', 3, 1),
    ("Django vs Flask? What's your preference?", 1, 4),
    ('The sound of rain is so calming.', 2, 1),
    ('Interstellar had an amazing soundtrack.', 7, 3),
    ("I'm looking forward to 5G technology.", 1, 2),
    ('Homemade ice cream is the best!', 6, 3),
    ('The Amazon rainforest is a treasure.', 3, 4),
    ('React Native is great for mobile app development.', 1, 1),
    ('I love stargazing on a clear night.', 2, 3),
    ('The Lord of the Rings trilogy is epic.', 7, 4),
    ('Edge computing is gaining popularity.', 1, 2),
    ('I love the crunch of autumn leaves.', 2, 1),
    ('The Dark Knight was a masterpiece.', 7, 3),
    ('IoT devices are becoming ubiquitous.', 1, 4),
    ('Freshly brewed coffee is a morning essential.', 6, 1),
    ('The Sahara desert is vast and mesmerizing.', 3, 2),
    ('AI ethics is an important discussion.', 1, 3),
    ('The sound of the ocean is therapeutic.', 2, 4),
    ('Parasite was a brilliant movie.', 7, 1),
    ('Serverless architecture is the way forward.', 1, 2),
    ('I love the chirping of birds in the morning.', 2, 3),
    ('Pulp Fiction had iconic characters.', 7, 4),
    ('Cybersecurity is of utmost importance.', 1, 1),
    ('Sunsets by the beach are magical.', 2, 3),
    ('Inception had a mind-bending plot.', 7, 2),
    ('Cloud computing is transforming businesses.', 1, 4),
    ('The aroma of fresh flowers is delightful.', 2, 1),
    ("Schindler's List was a poignant film.", 7, 3),
    ('Big Data is driving decision-making.', 1, 2),
    ('I love the serenity of lakes.', 2, 4),
    ('The Harry Potter series was enchanting.', 7, 1),
    ('Digital transformation is reshaping industries.', 1, 3),
]


class Command(BaseCommand):
    help = 'Load demo flamers, blazes, fires and flames. Replaces old board rows.'

    def handle(self, *args, **options):
        Flame.objects.all().delete()
        Fire.objects.all().delete()
        Profile.objects.all().delete()
        Flamer.objects.all().delete()
        Blaze.objects.all().delete()

        flamers = []
        for flamer_id, (username, raw_password, is_admin) in enumerate(FLAMERS, start=1):
            flamer = Flamer.objects.create(
                id=flamer_id,
                username=username,
                password=hash_password(raw_password),
                is_admin=is_admin,
            )
            flamers.append(flamer)

        for flamer, profile in zip(flamers, PROFILES):
            real_name, contact_info, about_me, profile_image = profile
            Profile.objects.create(
                flamer=flamer,
                real_name=real_name,
                contact_info=contact_info,
                about_me=about_me,
                profile_image=profile_image,
            )

        blazes = []
        for name, description in BLAZES:
            blazes.append(Blaze.objects.create(name=name, description=description))

        fires = []
        for subject, blaze_no, flamer_no in FIRES:
            fires.append(Fire.objects.create(
                subject=subject,
                blaze=blazes[blaze_no - 1],
                created_by=flamers[flamer_no - 1],
            ))

        for content, fire_no, flamer_no in FLAMES:
            Flame.objects.create(
                content=content,
                fire=fires[fire_no - 1],
                created_by=flamers[flamer_no - 1],
            )

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {len(flamers)} flamers, {len(blazes)} blazes, '
            f'{len(fires)} fires, {len(FLAMES)} flames.'
        ))
