"""
API routers package
"""

from app.api import auth
from app.api import jobs
from app.api import skills
from app.api import students
from app.api import analysis
from app.api import recommendations

__all__ = ["auth", "jobs", "skills", "students", "analysis", "recommendations"]
