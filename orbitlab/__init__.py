import os
from flask import Flask
from .extensions import db, login_manager
from config import config


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(
        __name__,
        template_folder='templates',
        static_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static'),
    )
    app.config.from_object(config[config_name])

    # Ensure instance folder exists (for local SQLite)
    # app.root_path is orbitlab/ — go up one level to get the project root
    project_root = os.path.dirname(app.root_path)
    instance_dir = os.path.join(project_root, 'instance')
    os.makedirs(instance_dir, exist_ok=True)


    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)

    # User loader
    from .models.user import User

    @login_manager.user_loader
    def load_user(uid):
        return User.query.get(int(uid))

    # Jinja filters
    from .filters import register_filters
    register_filters(app)

    # Register blueprints
    from .blueprints.auth import auth_bp
    from .blueprints.main import main_bp
    from .blueprints.api import api_bp
    from .blueprints.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(admin_bp, url_prefix='/admin')

    with app.app_context():
        db.create_all()
        # Add any columns present in models but missing from existing tables
        from sqlalchemy import inspect, text
        inspector = inspect(db.engine)
        for table_name, model in db.Model.metadata.tables.items():
            if table_name in inspector.get_table_names():
                existing_cols = {c['name'] for c in inspector.get_columns(table_name)}
                for col in model.columns:
                    if col.name not in existing_cols:
                        col_type = col.type.compile(db.engine.dialect)
                        db.session.execute(text(
                            f'ALTER TABLE {table_name} ADD COLUMN {col.name} {col_type}'
                        ))
        db.session.commit()
        from .services.demo_seed import seed_demos
        seed_demos()

    return app
