import os

from flask import Flask

def create_app(test_config=None):
    # Create and config app
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY='dev',
        DATABASE=os.path.join(app.instance_path, 'flaskr.qlite')
    )

    if test_config is None:
        # load the config if the instance config already exists when not testing
        app.config.from_pyfile('config.py', silent=True)
    else:
        # load the tese config if passedin
        app.config.from_mapping(test_config)
    
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass


    @app.route('/hello')
    def hello():
        return "Hello, world!"
    
    from . import db

    db.init_app(app)

    from .auth import bp as auth_bp

    app.register_blueprint(auth_bp)

    from .blog import bp as blog_bp

    app.register_blueprint(blog_bp)

    app.add_url_rule("/", endpoint="index")

    return app
    