"""Flask extensions initialization.

Extensions are instantiated here without an app instance, then
initialized with the app in the factory function.
"""

from __future__ import annotations

from flask_marshmallow import Marshmallow
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
ma = Marshmallow()
