import os
import sys

from flask import Flask

from config import Config
from models import db, login_manager


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath(os.path.dirname(__file__)), relative_path)


def create_app(config_class=Config):
    app = Flask(
        __name__,
        instance_relative_config=True,
        static_folder=resource_path("static"),
        template_folder=resource_path("templates"),
    )
    app.config.from_object(config_class)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from routes import register_routes

    register_routes(app)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
