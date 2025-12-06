from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request, UploadFile, File, Form


user_router = APIRouter()