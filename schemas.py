from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
from models import RequestStatus, CertificationStatus, AccessDecision

class UserBase(BaseModel):
    email: EmailStr
    username: str
    first_name: str
    last_name: str
    department: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class RoleBase(BaseModel):
    name: str
    description: str
    risk_level: str

class RoleCreate(RoleBase):
    pass

class Role(RoleBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class EntitlementBase(BaseModel):
    name: str
    description: str
    application: str
    type: str
    risk_level: str

class EntitlementCreate(EntitlementBase):
    pass

class Entitlement(EntitlementBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class AccessRequestBase(BaseModel):
    role_id: int
    justification: str

class AccessRequestCreate(AccessRequestBase):
    pass

class AccessRequestDecision(BaseModel):
    status: RequestStatus
    comments: str

class AccessRequest(AccessRequestBase):
    id: int
    requester_id: int
    status: RequestStatus
    approver_id: Optional[int]
    approver_comments: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class CertificationItemBase(BaseModel):
    role_id: int

class CertificationItemCreate(CertificationItemBase):
    pass

class CertificationDecision(BaseModel):
    decision: AccessDecision
    comments: str

class CertificationItem(CertificationItemBase):
    id: int
    certification_id: int
    decision: AccessDecision
    reviewer_comments: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class CertificationBase(BaseModel):
    user_id: int

class CertificationCreate(CertificationBase):
    pass

class Certification(CertificationBase):
    id: int
    reviewer_id: int
    status: CertificationStatus
    start_date: datetime
    end_date: datetime
    created_at: datetime
    updated_at: Optional[datetime]
    items: List[CertificationItem]

    class Config:
        from_attributes = True
