import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-change-in-prod')
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True
    # Use absolute path so SQLAlchemy can find the file regardless of cwd
    _basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(_basedir, 'instance', 'orbitlab_dev.db')
    )


class ProductionConfig(Config):
    DEBUG = False
    # On Railway: set DATABASE_URL=sqlite:////data/orbitlab.db
    # /data is the Railway persistent volume mount point (4 slashes = absolute path)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL', 'sqlite:////data/orbitlab.db'
    )


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
