from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Table, Enum, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base

# Association tables
user_role = Table('user_role', Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id')),
    Column('role_id', Integer, ForeignKey('roles.id'))
)

role_entitlement = Table('role_entitlement', Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id')),
    Column('entitlement_id', Integer, ForeignKey('entitlements.id'))
)

class RequestStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    WAITING_ADDITIONAL_APPROVAL = "WAITING_ADDITIONAL_APPROVAL"

class CertificationStatus(str, enum.Enum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    EXPIRED = "EXPIRED"

class AccessDecision(str, enum.Enum):
    MAINTAIN = "MAINTAIN"
    REVOKE = "REVOKE"
    PENDING = "PENDING"

class WorkItemStatus(str, enum.Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ESCALATED = "ESCALATED"
    DELEGATED = "DELEGATED"

class WorkItemPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class WorkItemType(str, enum.Enum):
    ACCESS_REQUEST = "ACCESS_REQUEST"
    CERTIFICATION = "CERTIFICATION"
    ROLE_REVIEW = "ROLE_REVIEW"
    POLICY_VIOLATION = "POLICY_VIOLATION"
    SOD_VIOLATION = "SOD_VIOLATION"
    ORPHANED_ACCOUNT = "ORPHANED_ACCOUNT"

class RiskLevel(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class ViolationType(str, enum.Enum):
    SOD = "SOD"
    POLICY = "POLICY"
    ORPHANED_ACCOUNT = "ORPHANED_ACCOUNT"
    EXCESSIVE_ACCESS = "EXCESSIVE_ACCESS"
    DORMANT_ACCOUNT = "DORMANT_ACCOUNT"
    PRIVILEGED_ACCESS = "PRIVILEGED_ACCESS"

class AnomalyType(str, enum.Enum):
    ACCESS_PATTERN = "ACCESS_PATTERN"
    LOGIN_BEHAVIOR = "LOGIN_BEHAVIOR"
    PERMISSION_USAGE = "PERMISSION_USAGE"
    ROLE_DEVIATION = "ROLE_DEVIATION"
    TIME_BASED = "TIME_BASED"
    LOCATION_BASED = "LOCATION_BASED"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=True)
    manager_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    is_active = Column(Boolean, default=True)
    job_title = Column(String, nullable=True)
    employee_id = Column(String, nullable=True)
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)  # For terminated employees
    last_login = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default="ACTIVE")  # ACTIVE, INACTIVE, TERMINATED, LOCKED
    risk_score = Column(Integer, default=0)  # AI-calculated risk score
    ai_risk_factors = Column(JSON, nullable=True)  # AI-identified risk factors
    behavioral_score = Column(Float, default=0.0)  # AI behavioral analysis score
    last_certification_date = Column(DateTime(timezone=True), nullable=True)
    next_certification_date = Column(DateTime(timezone=True), nullable=True)
    location = Column(String, nullable=True)
    cost_center = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    roles = relationship("Role", secondary=user_role, back_populates="users")
    direct_reports = relationship("User", backref="manager", remote_side=[id])
    department = relationship("Department", foreign_keys=[department_id], back_populates="users")
    access_requests = relationship("AccessRequest", back_populates="requester", foreign_keys="[AccessRequest.requester_id]")
    certifications = relationship("Certification", back_populates="user", foreign_keys="[Certification.user_id]")
    work_items_assigned = relationship("WorkItem", foreign_keys="[WorkItem.assignee_id]")
    work_items_created = relationship("WorkItem", foreign_keys="[WorkItem.creator_id]")
    risk_events = relationship("RiskEvent", back_populates="user")
    access_analytics = relationship("AccessAnalytics", back_populates="user")

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=True)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    status = Column(String, default="ACTIVE")  # ACTIVE, INACTIVE, PENDING_APPROVAL, UNDER_REVIEW
    approval_required = Column(Boolean, default=True)
    auto_approval = Column(Boolean, default=False)
    max_days_to_review = Column(Integer, default=7)
    last_reviewed_date = Column(DateTime(timezone=True), nullable=True)
    next_review_date = Column(DateTime(timezone=True), nullable=True)
    ai_risk_score = Column(Float, default=0.0)  # AI-calculated role risk
    usage_analytics = Column(JSON, nullable=True)  # AI usage analytics
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    users = relationship("User", secondary=user_role, back_populates="roles")
    entitlements = relationship("Entitlement", secondary=role_entitlement, back_populates="roles")
    department = relationship("Department", back_populates="roles")
    owner = relationship("User", foreign_keys=[owner_id], backref="owned_roles")
    work_items = relationship("WorkItem", primaryjoin="and_(WorkItem.reference_id==Role.id, WorkItem.reference_type=='role')", foreign_keys="[WorkItem.reference_id]", overlaps="department,owner")
    # Remove ambiguous relationship - will access through SodPolicy instead

class Entitlement(Base):
    __tablename__ = "entitlements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String)
    application_id = Column(Integer, ForeignKey('applications.id'))
    type = Column(String)  # e.g., Permission, Group, License
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    is_privileged = Column(Boolean, default=False)
    usage_frequency = Column(Float, default=0.0)  # AI-calculated usage frequency
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    roles = relationship("Role", secondary=role_entitlement, back_populates="entitlements")
    application = relationship("Application", back_populates="entitlements")

class AccessRequest(Base):
    __tablename__ = "access_requests"

    id = Column(Integer, primary_key=True, index=True)
    requester_id = Column(Integer, ForeignKey('users.id'))
    role_id = Column(Integer, ForeignKey('roles.id'))
    application_id = Column(Integer, ForeignKey('applications.id'), nullable=True)
    status = Column(Enum(RequestStatus), default=RequestStatus.PENDING)
    justification = Column(Text)
    approver_id = Column(Integer, ForeignKey('users.id'))
    approver_comments = Column(Text)
    current_approver_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    workflow_step = Column(Integer, default=1)
    total_steps = Column(Integer, default=1)
    due_date = Column(DateTime(timezone=True), nullable=True)
    ai_risk_assessment = Column(JSON, nullable=True)  # AI risk assessment
    ai_recommendation = Column(String, nullable=True)  # AI recommendation
    auto_approved = Column(Boolean, default=False)  # AI auto-approval flag
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    requester = relationship("User", foreign_keys=[requester_id], back_populates="access_requests")
    approver = relationship("User", foreign_keys=[approver_id], backref="approved_requests")
    current_approver = relationship("User", foreign_keys=[current_approver_id], backref="pending_approvals")
    role = relationship("Role")
    application = relationship("Application")
    work_items = relationship("WorkItem", primaryjoin="and_(WorkItem.reference_id==AccessRequest.id, WorkItem.reference_type=='access_request')", foreign_keys="[WorkItem.reference_id]", overlaps="application,current_approver,role")

class Certification(Base):
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    reviewer_id = Column(Integer, ForeignKey('users.id'))
    status = Column(Enum(CertificationStatus), default=CertificationStatus.IN_PROGRESS)
    campaign_name = Column(String, nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    completion_date = Column(DateTime(timezone=True), nullable=True)
    progress_percentage = Column(Integer, default=0)
    start_date = Column(DateTime(timezone=True), server_default=func.now())
    end_date = Column(DateTime(timezone=True))
    ai_insights = Column(JSON, nullable=True)  # AI-generated insights
    risk_prioritized = Column(Boolean, default=False)  # AI risk prioritization
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", foreign_keys=[user_id], back_populates="certifications")
    reviewer = relationship("User", foreign_keys=[reviewer_id], backref="assigned_certifications")
    items = relationship("CertificationItem", back_populates="certification")
    work_items = relationship("WorkItem", primaryjoin="and_(WorkItem.reference_id==Certification.id, WorkItem.reference_type=='certification')", foreign_keys="[WorkItem.reference_id]", overlaps="reviewer,user")

class CertificationItem(Base):
    __tablename__ = "certification_items"

    id = Column(Integer, primary_key=True, index=True)
    certification_id = Column(Integer, ForeignKey('certifications.id'))
    role_id = Column(Integer, ForeignKey('roles.id'))
    entitlement_id = Column(Integer, ForeignKey('entitlements.id'), nullable=True)
    application_id = Column(Integer, ForeignKey('applications.id'), nullable=True)
    decision = Column(Enum(AccessDecision), default=AccessDecision.PENDING)
    reviewer_comments = Column(Text)
    last_reviewed_date = Column(DateTime(timezone=True), nullable=True)
    risk_score = Column(Integer, default=0)
    ai_recommendation = Column(String, nullable=True)  # AI recommendation
    usage_analytics = Column(JSON, nullable=True)  # AI usage analytics
    is_exception = Column(Boolean, default=False)
    exception_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    certification = relationship("Certification", back_populates="items")
    role = relationship("Role")
    entitlement = relationship("Entitlement", backref="certification_items")
    application = relationship("Application")
    work_item = relationship("WorkItem", primaryjoin="and_(WorkItem.reference_id==CertificationItem.id, WorkItem.reference_type=='certification_item')", foreign_keys="[WorkItem.reference_id]", uselist=False, overlaps="application,certification,entitlement,role")

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String)
    manager_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    parent_department_id = Column(Integer, ForeignKey('departments.id'), nullable=True)
    risk_score = Column(Float, default=0.0)  # AI-calculated department risk
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    manager = relationship("User", foreign_keys=[manager_id], backref="managed_departments")
    parent_department = relationship("Department", remote_side=[id], backref="child_departments")
    roles = relationship("Role", back_populates="department")
    users = relationship("User", foreign_keys="[User.department_id]", back_populates="department")

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    criticality = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    status = Column(String, default="ACTIVE")
    type = Column(String, nullable=True)  # Internal, External, Cloud, On-Premise
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    last_reviewed_date = Column(DateTime(timezone=True), nullable=True)
    next_review_date = Column(DateTime(timezone=True), nullable=True)
    ai_security_score = Column(Float, default=0.0)  # AI security assessment
    usage_analytics = Column(JSON, nullable=True)  # AI usage analytics
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    entitlements = relationship("Entitlement", back_populates="application")
    owner = relationship("User", foreign_keys=[owner_id], backref="owned_applications")
    work_items = relationship("WorkItem", primaryjoin="and_(WorkItem.reference_id==Application.id, WorkItem.reference_type=='application')", foreign_keys="[WorkItem.reference_id]", overlaps="entitlements,owner")

class WorkItem(Base):
    __tablename__ = "work_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    status = Column(Enum(WorkItemStatus), default=WorkItemStatus.OPEN)
    priority = Column(Enum(WorkItemPriority), default=WorkItemPriority.MEDIUM)
    type = Column(Enum(WorkItemType))
    assignee_id = Column(Integer, ForeignKey('users.id'))
    creator_id = Column(Integer, ForeignKey('users.id'))
    due_date = Column(DateTime(timezone=True))
    reference_type = Column(String)  # Type of referenced object
    reference_id = Column(Integer)  # ID of referenced object
    ai_priority_score = Column(Float, default=0.0)  # AI-calculated priority
    estimated_effort = Column(Float, nullable=True)  # AI-estimated effort hours
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    assignee = relationship("User", foreign_keys=[assignee_id], backref="assigned_work_items")
    creator = relationship("User", foreign_keys=[creator_id], backref="created_work_items")

# NEW AI-POWERED IGA MODELS

class RiskEvent(Base):
    __tablename__ = "risk_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    event_type = Column(Enum(ViolationType))
    severity = Column(Enum(RiskLevel))
    description = Column(Text)
    details = Column(JSON)  # Detailed event information
    status = Column(String, default="OPEN")  # OPEN, INVESTIGATING, RESOLVED, FALSE_POSITIVE
    ai_confidence = Column(Float, default=0.0)  # AI confidence score
    remediation_suggestion = Column(Text, nullable=True)  # AI remediation suggestion
    resolved_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="risk_events")

class SodPolicy(Base):
    __tablename__ = "sod_policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text)
    conflicting_role_1_id = Column(Integer, ForeignKey('roles.id'))
    conflicting_role_2_id = Column(Integer, ForeignKey('roles.id'))
    severity = Column(Enum(RiskLevel))
    is_active = Column(Boolean, default=True)
    auto_remediate = Column(Boolean, default=False)  # AI auto-remediation
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    conflicting_role_1 = relationship("Role", foreign_keys=[conflicting_role_1_id])
    conflicting_role_2 = relationship("Role", foreign_keys=[conflicting_role_2_id])
    violations = relationship("SodViolation", back_populates="policy")

class SodViolation(Base):
    __tablename__ = "sod_violations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    policy_id = Column(Integer, ForeignKey('sod_policies.id'))
    status = Column(String, default="OPEN")  # OPEN, MITIGATED, ACCEPTED, RESOLVED
    mitigation_plan = Column(Text, nullable=True)
    ai_risk_score = Column(Float, default=0.0)  # AI risk assessment
    detected_date = Column(DateTime(timezone=True), server_default=func.now())
    resolved_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", backref="sod_violations")
    policy = relationship("SodPolicy", back_populates="violations")

class AccessAnalytics(Base):
    __tablename__ = "access_analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    application_id = Column(Integer, ForeignKey('applications.id'), nullable=True)
    role_id = Column(Integer, ForeignKey('roles.id'), nullable=True)
    access_frequency = Column(Float, default=0.0)  # Daily access frequency
    last_access_date = Column(DateTime(timezone=True), nullable=True)
    usage_pattern = Column(JSON, nullable=True)  # AI-analyzed usage patterns
    anomaly_score = Column(Float, default=0.0)  # AI anomaly detection score
    peer_comparison = Column(JSON, nullable=True)  # AI peer comparison data
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="access_analytics")
    application = relationship("Application", backref="access_analytics")
    role = relationship("Role", backref="access_analytics")

class AnomalyDetection(Base):
    __tablename__ = "anomaly_detections"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    anomaly_type = Column(Enum(AnomalyType))
    severity = Column(Enum(RiskLevel))
    description = Column(Text)
    details = Column(JSON)  # Detailed anomaly information
    confidence_score = Column(Float, default=0.0)  # AI confidence score
    status = Column(String, default="NEW")  # NEW, INVESTIGATING, RESOLVED, FALSE_POSITIVE
    baseline_data = Column(JSON, nullable=True)  # Baseline for comparison
    detected_date = Column(DateTime(timezone=True), server_default=func.now())
    resolved_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", backref="anomalies")

class PredictiveModel(Base):
    __tablename__ = "predictive_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    model_type = Column(String)  # RISK_SCORING, ANOMALY_DETECTION, ACCESS_PREDICTION
    version = Column(String)
    accuracy = Column(Float, default=0.0)
    last_trained = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True)
    parameters = Column(JSON, nullable=True)  # Model parameters
    performance_metrics = Column(JSON, nullable=True)  # Performance metrics
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class RiskDashboardMetrics(Base):
    __tablename__ = "risk_dashboard_metrics"

    id = Column(Integer, primary_key=True, index=True)
    metric_date = Column(DateTime(timezone=True), server_default=func.now())
    total_users = Column(Integer, default=0)
    high_risk_users = Column(Integer, default=0)
    total_applications = Column(Integer, default=0)
    critical_applications = Column(Integer, default=0)
    open_violations = Column(Integer, default=0)
    resolved_violations = Column(Integer, default=0)
    pending_certifications = Column(Integer, default=0)
    overdue_certifications = Column(Integer, default=0)
    access_requests_pending = Column(Integer, default=0)
    ai_predictions_accuracy = Column(Float, default=0.0)
    risk_trend = Column(String, nullable=True)  # INCREASING, DECREASING, STABLE
    created_at = Column(DateTime(timezone=True), server_default=func.now())
