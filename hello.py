from flask import Flask, request, url_for, render_template, abort, redirect, session
from markupsafe import escape
from werkzeug.utils import secure_filename

app = Flask(__name__)

@app.route("/")
def hello_world():
    return "<p>Hello, World!<p>"

# About __name__:

# __name__ is a Python built-in variable that tells Flask the name of the application’s module so Flask can set up paths and other internal things correctly.

# 1. when the script is running directly, __name__=__main__
# 2. when the script is imoorted as a module, __name__=the module name(here "hello")

# - Flask uses the value of __name__ to determine the location of the application—this is important for finding resources, templates, static files, etc.
# - It also helps Flask to know if the app is being run directly or imported, which is useful for certain behaviors (like enabling debug features).

# ----

# Run with:

# "flask --app ./hello:app run" or "flask --app ./hello run" or "flask --app hello run"

# Respectively: module_path:name or mudule_path or module

# If we do not specify name it search the Flask object named "app"

# ----

# Run with:

# $ flask run --host=0.0.0.0

# will listen on all interfaces in the subnet (if using LAN)

# --host=127.0.0.1, means only listen on local(default)

# SJTU-WLAN is too big, use PC and mac connect to my phone's wifi will make ip on a same /24 subnet, and it will work that I can ping from one to another.

# ----

@app.route("/hello")
def hello():
    name = request.args.get("name", "Flask") # The second parameter is the default value if it is not received a GET method
    # return f"Hello, {name}"
    # Directly using this will cause injection, since HTML templates rendered by Jinja will run the script given (what we called template injection)
    return f"Hello, {escape(name)}"
    # escape() will force it to be rendered as plain text

@app.route("/user/<username>")
def show_user_profile(username):
    
    return f"User {escape(username)}"

@app.route("/path/<path:subpath>")
def show_subpath(subpath):

    return f"Subpath {escape(subpath)}"

# Use <> to pass on the url-param as the func-param

# Use converter:name to specify the type of the param (no Space!)

# Converters:

# string: (default) accepts any text without a slash

# int: accepts positive integers

# float: accepts positive floating point values

# path: like string but also accepts slashes

# uuid: accepts UUID strings

@app.route("/project/")
def show_project():
    return f"This is my project."

@app.route("/about")
def show_about():
    return f"This is about the website..."

# The canonical url should have a slash at the end, like what we do with "/project/"; in this way, when you visit "/project", the backend will redirect you to "/project/"

# But if you define url like "/about", visiting "/about/" will fail

@app.route("/urlfor1")
def do_urlfor1():
    return f"This is urlfor1."

@app.route("/urlfor2")
def do_urlfor2():
    return f"This is urlfor2."

@app.route("/urlfor3/<param>")
def do_urlfor3(param):
    return f"This is {escape(param)}"

with app.test_request_context():
    print(url_for('do_urlfor1'))
    print(url_for('do_urlfor2'))
    print(url_for('do_urlfor2', what='islove'))
    print(url_for('do_urlfor3', param='JaneDoe'))

# Test url_for() which helps generate the url to the object function

# /urlfor1
# /urlfor2
# /urlfor2?what=islove
# /urlfor3/JaneDoe

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        return f"Do the login"
    else:
        return f"Print the login form"

# Provide special "app.get" to handle different HTTP method:

# @app.get('/login')
# def login_get():
#     return show_the_login_form()

# @app.post('/login')
# def login_post():
#     return do_the_login()

with app.test_request_context():
    print(url_for('static', filename='style.css'))

# To generate URLs for static files, use the special 'static' endpoint name

# Store our static resource in the "/static" directory

@app.route("/sayhello/")
@app.route("/sayhello/<name>")
def sayhello(name=None):
    return render_template('hello.html', person=name)

# Use render_template() to easily form the python code and reuse html template

# Flask will look for template under './templates'

# if it's a package:

# /application
#     /__init__.py
#     /templates
#         /hello.html

# More use of the templates will be learned later....

@app.route("/loginreal", methods=['GET', 'POST'])
def loginreal():
    error = None
    if request.method == 'POST':
        if valid_login(request.form['username'], request.form['password']):
            return log_the_user_in(request.form['username'])
        else:
            error = 'Invalid username/password'
    # the code below is executed if the request method
    # was GET or the credentials were invalid
    return render_template('login.html', error=error)

# use request.form[] to get the request params (from POST)

@app.route("/food")
def give_food():
    food = request.args.get('food', '')

    if food:
        return f"Here is your {food}"
    else:
        return f"You are not hungry at all, huh?"

# Why use .get()?

# Using request.args['q'] when q is missing will raise a KeyError and result in a 400 Bad Request unless you handle that error.

# Using .get('q', '') provides a default value and a friendlier user experience, avoiding unnecessary errors.

@app.route("/upload", methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files['the_file']
        file.save(f"/var/www/uploads/{secure_filename(file.filename)}")

# Use 'files' attribute to fetch the file

# use file.filename to access the filename in request(can be forged)

@app.route('/redirect')
def redirecting():
    return redirect(url_for('aborting'))

@app.route('/abort')
def aborting():
    abort(404)
    this_is_never_executed()

@app.errorhandler(404)
def page_not_found(error):
    return render_template("page_not_found.html"), 404

# Use redirect() to redirect client to the page we want

# Use abort() to stop the app and raising an error-code

# Use .errorhanlder() to customize error-display

# ----

# The response message (what we "return") is actually a response object

# when we return something else, flask will automatically put it into a response object

# (commonly a string is turned into an object with "200/OK" and "text/html")

from flask import make_response

@app.errorhandler(401)
def not_found(error):
    resp = make_response(render_template('error.html'), 401)
    resp.headers['X-Something'] = 'A value'
    return resp

# if you want to edit the response object, use make_response then modify it

app.secret_key = b'_5#y2L"F4Q8z\n\xec]/'

@app.route('/safe')
def safe_index():
    if 'username' in session:
        return f"Loggged in as {session['username']}"
    return 'You are not logged in yet'

@app.route('/safe/login', methods=['GET', 'POST'])
def safe_login():
    if request.method == 'POST':
        session['username'] = request.form['username']
        return redirect(url_for('safe_index'))
    return '''
        <form method="post">
            <p><input type=text name=username>
            <p><input type=submit value=Login>
        </form>
    '''

@app.route('/safe/logout')
def safe_logout():
    # remove the username
    session.pop('username', None)
    return redirect(url_for('safe_index'))

# session is implemented on top of cookies and signs the cookies cryptographically, which means the cookies and be viewed but cannot be modified

# Flask will take the values you put into the session object and serialize them into a cookie. 

# When a client logs in (or when you put something in session), Flask serializes (encodes) the session data, signs it and sends it back to the browser as a cookie.
