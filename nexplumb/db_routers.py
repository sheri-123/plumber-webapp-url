# nexplumb/db_routers.py

class MongoDBRouter:
    """
    A router to control all database operations on models in specific apps.
    Routes database operations for listed apps to 'mongodb' database,
    and others to 'default' (SQLite).
    """
    mongo_apps = ['dashboard', 'inventory', 'bookings', 'projects']

    def db_for_read(self, model, **hints):
        if model._meta.app_label in self.mongo_apps:
            return 'mongodb'
        return 'default'

    def db_for_write(self, model, **hints):
        if model._meta.app_label in self.mongo_apps:
            return 'mongodb'
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        # Allow relations only if both objects are in the same database
        db_obj1 = self.db_for_read(obj1.__class__)
        db_obj2 = self.db_for_read(obj2.__class__)
        return db_obj1 == db_obj2

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        # Allow migrations only on the default database (SQLite)
        if db == 'default':
            return True
        # Prevent migrations on MongoDB database
        return False
