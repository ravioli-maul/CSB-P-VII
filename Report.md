LINK: https://github.com/ravioli-maul/CSB-P-VII

This project is FlamerBoard, a small discussion forum I ported from my older Flask and Postgres app for TSoHa-course 2023. To run it locally you need Python 3.12 or newer, Django and SQLite. Exact requirements are listed in requirements.txt. Installation and running the code:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py seed
python3 manage.py runserver
```

Open http://127.0.0.1:8000/. Seeding creates accounts / passwords and primes the board with some initial discussions (Content courtesy of ChatGPT in 2023). Everything gets droppped and recreated every time seed runs, so modify the script code if you need to alter behavior or eg add persistent non-default user accounts. Alter seed.py for any desired changes. The initial provided accounts / passwords are: AdminFlamer / password, RegularFlamer / 123456, AnotherFlamer / abcdef, 4rthFlamer / asdfgh.
The five flaws are in the backend and their matching fixes are described and commented out in the same files. After the password-hashing fix for FLAW 2 you must run `python3 manage.py seed` again or otherwise replace the stored hashes, because passwords in the database using old insecure hash will no longer match the new secure hash.

FLAW 1:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L167-L186

This is an example of A01:2021 Broken Access Control. The profile page accepts a POST that includes a hidden `flamer_id` field and then writes the submitted real name, contact info, about text, image URL and the hidden flag onto that profile. The permission check is commented out. Any logged-in user can change `flamer_id` in the request, for example with the browser developer tools or a manually created POST request and edit someone else's profile, including the administrator's. The form on the page is only shown when `can_edit` is true, but that flag is not enforced when the POST is handled, so hiding the form does not protect the data. In practice: log in as RegularFlamer, open own profile so the editor is on the page, change the hidden `flamer_id` to `1`, and submit. AdminFlamer's stored profile is then overwritten with whatever was in the form data.

Fix is commented block:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L170-L175

Uncomment the lines. They load the caller from the session, redirect to login if the session is empty, and allow the write only if the target profile is the caller's or the caller is an admin. The check runs on the server, so changing the HTML form is not enough to bypass it. This fix should be enabled together with the FLAW 4 fix. FLAW 4 can overwrite `session['user_id']` from the query string before the check runs, which would make the FLAW 1 fix believe the caller is someone else. For testing the flaws, you should leave only one flaw enabled at a time. 

FLAW 2:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/passwords.py#L4-L19

This is an example of A02:2021 Cryptographic Failures. Functions `hash_password()` and `password_ok()` store and compare passwords as unsalted MD5 hex digests. MD5 is fast to brute-force, and unsalted hashes can be looked up in rainbow tables. The demo passwords such as `123456` and `password` are well-known examples but the bad hashing fuction flaw applies also for more complex passwords. After seeding, RegularFlamer's stored value is the public MD5 of `123456`. Registration and login both use these two functions, so every new account is stored the same way.

Fix are commented Django hasher calls:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/passwords.py#L11-L12
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/passwords.py#L22-L23

Comment out the two active MD5 lines and uncomment `make_password()` and `check_password()`. Django then stores a salted PBKDF2 hash. Both functions must be changed at the same time. After that, run `python3 manage.py seed` again. Any changes and additions to the flamerbord data or users will be wiped with this step, so the real fix would be to add password reset function to the system. If you skip that step, the seed users cannot log in, because the database still holds MD5 strings. New user registrations work immediately after the code change, and login with pre-existing accounts works again once the stored hashes are changed to the new scheme (Not implemented in this application).

FLAW 3:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L70-L71

This is an example of A03:2021 Injection. The search view builds an SQL statement by concatenating the `q` query parameter into a `LIKE` clause and executing it as is with no checks. Because the input is trusted as SQL, a search such as `' OR 1=1 --` changes the meaning of the `WHERE` clause and returns every fire, including hidden ones. A `' UNION SELECT id, username || ':' || password FROM Flamers --` will pull usernames and password hashes out of the Flamers table and show them in the result list. Since the original query expects to return two columns, we must also concatenate injection results to two. If the SQL statement is invalid, database error output is written on the page, which makes the flaw easier to study and exploit. 

Fix is a parameterized query:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L75-L76

Comment out the concatenated `sql` line and the empty `params` list (L71-L72), and uncomment two lines for the fix so the user text is passed as a bound parameter. The database query then treats all of parameter as data, not as SQL. Normal searches such as "Tech" work the same and return the expected topics. Current search fucntionality is very limited, but the same logic should be applied for developing more complex search functions as well.

FLAW 4:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L12-L15

This is an example of A07:2021 Identification and Authentication Failures. The helper `current_flamer` copies a `user_id` value from the URL query string into the session and then loads that Flamer. After seeding, AdminFlamer has id 1, so visiting http://127.0.0.1:8000/?user_id=1 is enough to become the administrator. This works even without logging in, because the same helper is used by `@login_required` and `@admin_required`. The session user stays set to whatever was chosen, and `/manage/` is available for admins. In other words, the application lets the client choose its own identity without authentication.

Fix is to comment out the two-line `if` block and keep only the session lookup:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L14-L16

After the change, `?user_id=1` no longer changes the session user. Unauthenticated requests are sent to login page, a regular user stays a regular user, and ordinary login and registration still work.

FLAW 5:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L341-L350

This is an example of A09:2021 Security Logging and Monitoring Failures. When a login fails, the view only shows a generic "Wrong username or password" message. The application does not record the attempted username or the client address, so a guessing attack leaves no trace in the application logs. That is especially bad combined with FLAW 2, because the stored hashes are fast to guess and no error is logged. 

Fix is the commented out logging block:
https://github.com/ravioli-maul/CSB-P-VII/blob/main/board/views.py#L344-L350

Uncomment those lines. A failed attempt then writes a warning to the `security` logger, including the username and `REMOTE_ADDR`. The error message user sees is still generic. In a real life application logging should be enabled in many other places as well using better logging mechanisms, but this already demonstrates the logging failure flaw.
