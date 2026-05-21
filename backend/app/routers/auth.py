from fastapi import APIRouter, Depends, HTTPException, status, Response, Cookie
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid, secrets, hashlib
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.models.user import User, Organization, OrgMember, Role
from app.schemas.auth import UserRegister, UserLogin, TokenResponse, UserOut, OrgOut

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
async def register(body: UserRegister, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        full_name=body.full_name,
    )
    db.add(user)
    await db.flush()

    slug = body.org_name.lower().replace(" ", "-") + "-" + secrets.token_hex(4)
    org = Organization(name=body.org_name, slug=slug)
    db.add(org)
    await db.flush()

    member = OrgMember(user_id=user.id, org_id=org.id, role=Role.owner)
    db.add(member)
    await db.commit()

    access_token = create_access_token({"sub": str(user.id), "org_id": str(org.id)})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    response.set_cookie("refresh_token", refresh_token, httponly=True, samesite="lax", max_age=60*60*24*7)
    return {"access_token": access_token}


@router.post("/login", response_model=TokenResponse)
async def login(body: UserLogin, response: Response, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    member_res = await db.execute(select(OrgMember).where(OrgMember.user_id == user.id))
    member = member_res.scalars().first()
    org_id = str(member.org_id) if member else None

    access_token = create_access_token({"sub": str(user.id), "org_id": org_id})
    refresh_token = create_refresh_token({"sub": str(user.id)})
    response.set_cookie("refresh_token", refresh_token, httponly=True, samesite="lax", max_age=60*60*24*7)
    return {"access_token": access_token}


@router.post("/refresh", response_model=TokenResponse)
async def refresh(refresh_token: str | None = Cookie(None), db: AsyncSession = Depends(get_db)):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="No refresh token")
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    result = await db.execute(select(User).where(User.id == str(uuid.UUID(payload["sub"]))))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    member_res = await db.execute(select(OrgMember).where(OrgMember.user_id == user.id))
    member = member_res.scalars().first()
    access_token = create_access_token({"sub": str(user.id), "org_id": str(member.org_id) if member else None})
    return {"access_token": access_token}


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}