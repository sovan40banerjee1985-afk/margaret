from fastapi import HTTPException as Err
from app.models import *
from app.repositories import user_repository
def me(db): return user_repository.first(db)
