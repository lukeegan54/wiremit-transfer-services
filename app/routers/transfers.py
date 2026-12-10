from typing import Annotated, Any

import psycopg
from fastapi import APIRouter, Body, Depends, Path

from app import repository as repo
from app.deps import get_conn
from app.errors import Conflict, NotFound, ValidationFailed
from app.fees import calculate_total
from app.schemas import transfer_to_json
from app.validation import MAX_ID, validate_create_transfer

router = APIRouter(tags=["transfers"])

TransferId = Annotated[int, Path(gt=0, le=MAX_ID)]
Conn = Annotated[psycopg.Connection, Depends(get_conn)]
