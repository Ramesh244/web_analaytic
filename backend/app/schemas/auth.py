from pydantic import BaseModel, EmailStr

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None
    org_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: str
    email: str
    full_name: str | None
    is_active: bool
    model_config = {"from_attributes": True}

class OrgOut(BaseModel):
    id: str
    name: str
    slug: str
    model_config = {"from_attributes": True}

class InviteCreate(BaseModel):
    email: EmailStr
    role: str = "viewer"

class InviteAccept(BaseModel):
    token: str