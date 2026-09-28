# FlamerBoard

FlamerBoard (formerly TSoHa-app) is a discussion forum application. This is the first full release, some functionality is still in development. The app has reached basic working status, but needs more development to be fully functional.
This application was recently rebranded after an extensive focus group survey. The new name reflects better the expected nature of semi-anonymous discussions on the Internet.

## Implemented functionality
The first full release is expected to include these mandatory features. The full implementation and instructions are still not ready.
+ User accounts. Users must register an account and log in to read or write posts.
+ User profiles
+ Image support for user profiles
+ Account management. Users are able to edit their profile information and hide profile. 
+ Administrator accounts that have ability to change user profile information and edit or delete/hide discussion threads (These are called Fires).
+ Grouping Fires in categories (Blazes); administrators can create Blazes.
+ Fires: users can start new Fires by writing a Flame with a new Fire subject. Fires are grouped into Blazes.
+ Replies (Flames)  are grouped by Fire.


## Future functionality
These features will be implemented in later releases
+ Delete/close account
+ Image support for messages - likely not in the first release.
+ Full edit support for Fires and Flames.
+ Keyword search functionality for messages

## Development status 22 OCT 2023
+ Database working in full 1st release status
+ Fly.io deployment working. See: https://flamerboard.fly.dev/
Local development and Fly.io deployment have a minor configuration difference. Make sure you choose the correct app.config['SQLALCHEMY_DATABASE_URI'] in app.py.
+ Fly.io testing credentials are in database schema
+ Core functions have been implemented
+ Templates are working.
+ Image support for user profiles is ready. Images are stored as URLs.
+ Database schema includes a few test accounts.
+ Included are createdb.sh and loremIpsum.sql for testing.
+ Admin interface is partially implemented. Missing are functionality to lock and unlock user access and edit Blazes/Fires/Flames. Hide/unhide works.

## Local install & run instructions
+ Follow the process outlined in the course material:
+ python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
+ create database and tables from schema.sql, optionally populate with loremIpsum.sql
+ Set environment variables DATABASE_URL and SECRET_KEY
+ flask run
