# FlamerBoard

FlamerBoard is a small discussion forum. This repository is a port of my TSoHa-course 2023 Flask app to Django. The old Flask files are kept under `old/` for the database shape and the sample posts. The running app does not use them.
The purpose of this app is to showcase 5 OWASP 2021 security flaws in a live app, and also their fixes in code. The flaws impact only the app, but you should not enter anything sensitive or confidential into this app. The app and related report is work for UH CSB course and not intended for public use. DO NOT USE unless you are on the course and know what you are doing.

## Features

- Register, log in and log out. Reading and posting require a login.
- The first account created in an empty database is an admin. `seed` already creates several accounts as in the repository.
- Profiles: real name, contact info, about text, and a profile image stored as a URL. A user can edit their own profile and hide it. An admin can edit any profile.
- Blazes are the categories. An admin can create them.
- Fires are the topics. A user starts one with a subject and a first flame.
- Flames are the replies under a fire.
- Lists for all fires and for the fires you started.
- Admin management at `/manage/`: hide and unhide fires, flames and profiles.

Django's own admin site is still at `/admin/`. That is separate from the forum accounts. You do not (and should not) need it to use FlamerBoard.

## Development status 25 Nov 2026

- Ported from Flask and Postgres to Django 6.1 and SQLite.
- The tables match `old/schema.sql`: Flamers, Profiles, Blazes, Fires, Flames.
- Sample users and posts from `old/loremIpsum.sql` are loaded by `python3 manage.py seed`.
- Passwords are stored with Django's password hasher (After applying the FIXes). One flaw makes use of insecure hashing.
- Hide and unhide works for fires, flames and profiles.
- `old/createdb.sh` is the old Postgres setup. Do not run it for this app.
- Anything in `old/` is old, duh. Not needed for this app, and exist only for my reference.

## Local install and run

Python 3.12 or newer is required.

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py seed
python3 manage.py runserver
```

Open http://127.0.0.1:8000/ and log in.

Seed accounts:

- AdminFlamer / password
- RegularFlamer / 123456
- AnotherFlamer / abcdef
- 4rthFlamer / asdfgh

`seed` deletes the forum rows and loads demo forum again. Also user accounts are recreated, modify ```board/management/commands/seed.py``` if this behavior has to change.
