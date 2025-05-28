from sqlalchemy.orm import Session
from database import SessionLocal, get_db
import models
from auth import get_password_hash

def init_db():
    print("\n\n==== INITIALIZING DATABASE WITH TEST DATA ====\n\n")
    from database import Base, engine
    import random
    from datetime import datetime, timedelta
    import json
    
    # Drop all tables and recreate them
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    print("Database connection established - tables dropped and recreated")
    try:
        # Check if admin user already exists
        existing_admin = db.query(models.User).filter(models.User.username == "admin").first()
        if existing_admin:
            print("Database already initialized, skipping...")
            return
    except Exception as e:
        print(f"Error checking database: {e}")
        # Continue with initialization even if check fails
        pass

    # Create departments
    departments = [
        "Information Technology",
        "Human Resources",
        "Finance",
        "Marketing",
        "Sales",
        "Operations",
        "Legal",
        "Research & Development",
        "Customer Support",
        "Executive"
    ]
        
    # Create departments first
    department_objects = []
    for dept_name in departments:
        department = models.Department(
            name=dept_name,
            description=f"{dept_name} Department"
        )
        db.add(department)
        department_objects.append(department)
    db.commit()
    print(f"Created {len(department_objects)} departments")
        
    # Create applications
    app_objects = []
    applications = [
        {"name": "Active Directory", "description": "Microsoft AD for user management", "criticality": "CRITICAL", "type": "Internal", "risk_level": "HIGH"},
        {"name": "SAP ERP", "description": "Enterprise Resource Planning", "criticality": "CRITICAL", "type": "Internal", "risk_level": "HIGH"},
        {"name": "Salesforce", "description": "CRM Platform", "criticality": "HIGH", "type": "Cloud", "risk_level": "MEDIUM"},
        {"name": "Office 365", "description": "Microsoft productivity suite", "criticality": "HIGH", "type": "Cloud", "risk_level": "MEDIUM"},
        {"name": "ServiceNow", "description": "IT Service Management", "criticality": "HIGH", "type": "Cloud", "risk_level": "MEDIUM"},
        {"name": "Workday", "description": "HR Management System", "criticality": "HIGH", "type": "Cloud", "risk_level": "MEDIUM"},
        {"name": "Jira", "description": "Project Management", "criticality": "MEDIUM", "type": "Cloud", "risk_level": "LOW"},
        {"name": "Confluence", "description": "Knowledge Management", "criticality": "MEDIUM", "type": "Cloud", "risk_level": "LOW"},
        {"name": "AWS Console", "description": "Cloud Infrastructure", "criticality": "CRITICAL", "type": "Cloud", "risk_level": "CRITICAL"},
        {"name": "GitHub Enterprise", "description": "Code Repository", "criticality": "HIGH", "type": "Cloud", "risk_level": "MEDIUM"},
        {"name": "Tableau", "description": "Business Intelligence", "criticality": "MEDIUM", "type": "Internal", "risk_level": "LOW"},
        {"name": "Concur", "description": "Expense Management", "criticality": "MEDIUM", "type": "Cloud", "risk_level": "LOW"},
    ]
        
    for app_data in applications:
        app = models.Application(
            name=app_data["name"],
            description=app_data["description"],
            criticality=app_data["criticality"],
            type=app_data["type"],
            risk_level=app_data["risk_level"],
            status="ACTIVE"
        )
        db.add(app)
        app_objects.append(app)
    db.commit()
    print(f"Created {len(app_objects)} applications")
        
    db.flush()
            
    # Create roles with enhanced fields
    it_dept = db.query(models.Department).filter(models.Department.name == "Information Technology").first()
    hr_dept = db.query(models.Department).filter(models.Department.name == "Human Resources").first()
    finance_dept = db.query(models.Department).filter(models.Department.name == "Finance").first()
        
    # Create enhanced roles
    roles_data = [
        {
            "name": "System Administrator",
            "description": "Full system access",
            "risk_level": "HIGH",
            "department": it_dept,
            "approval_required": True,
            "auto_approval": False,
            "max_days_to_review": 3,
            "status": "ACTIVE"
        },
        {
            "name": "IT Manager",
            "description": "IT Department Manager",
            "risk_level": "MEDIUM",
            "department": it_dept,
            "approval_required": True,
            "auto_approval": False,
            "max_days_to_review": 5,
            "status": "ACTIVE"
        },
        {
            "name": "HR Manager",
            "description": "HR Department Manager",
            "risk_level": "MEDIUM",
            "department": hr_dept,
            "approval_required": True,
            "auto_approval": False,
            "max_days_to_review": 5,
            "status": "ACTIVE"
        },
        {
            "name": "Finance Manager",
            "description": "Finance Department Manager",
            "risk_level": "MEDIUM",
            "department": finance_dept,
            "approval_required": True,
            "auto_approval": False,
            "max_days_to_review": 5,
            "status": "ACTIVE"
        },
        {
            "name": "IT Support",
            "description": "IT Support Staff",
            "risk_level": "LOW",
            "department": it_dept,
            "approval_required": True,
            "auto_approval": True,
            "max_days_to_review": 7,
            "status": "ACTIVE"
        },
        {
            "name": "HR Specialist",
            "description": "HR Staff",
            "risk_level": "LOW",
            "department": hr_dept,
            "approval_required": True,
            "auto_approval": True,
            "max_days_to_review": 7,
            "status": "ACTIVE"
        },
        {
            "name": "Finance Analyst",
            "description": "Finance Staff",
            "risk_level": "LOW",
            "department": finance_dept,
            "approval_required": True,
            "auto_approval": True,
            "max_days_to_review": 7,
            "status": "ACTIVE"
        },
    ]
        
    role_objects = []
    for role_data in roles_data:
        role = models.Role(
            name=role_data["name"],
            description=role_data["description"],
            risk_level=role_data["risk_level"],
            department=role_data["department"],
            approval_required=role_data["approval_required"],
            auto_approval=role_data["auto_approval"],
            max_days_to_review=role_data["max_days_to_review"],
            status=role_data["status"]
        )
        db.add(role)
        role_objects.append(role)
        
    db.commit()
    print(f"Created {len(role_objects)} roles")

    # Create entitlements linked to applications
    # First get the application objects
    ad_app = db.query(models.Application).filter(models.Application.name == "Active Directory").first()
    sap_app = db.query(models.Application).filter(models.Application.name == "SAP ERP").first()
    sf_app = db.query(models.Application).filter(models.Application.name == "Salesforce").first()
    o365_app = db.query(models.Application).filter(models.Application.name == "Office 365").first()
    aws_app = db.query(models.Application).filter(models.Application.name == "AWS Console").first()
        
    # Create entitlements with application references
    entitlements_data = [
        {
            "name": "AD_Admin",
            "description": "Active Directory Admin Access",
            "application": ad_app,
            "type": "Group",
            "risk_level": "HIGH"
        },
        {
            "name": "AD_User",
            "description": "Active Directory Standard User",
            "application": ad_app,
            "type": "Group",
            "risk_level": "LOW"
        },
        {
            "name": "SAP_Admin",
            "description": "SAP ERP Administrator Access",
            "application": sap_app,
            "type": "Role",
            "risk_level": "HIGH"
        },
        {
            "name": "SAP_Finance",
            "description": "SAP ERP Finance Module Access",
            "application": sap_app,
            "type": "Role",
            "risk_level": "MEDIUM"
        },
        {
            "name": "SAP_User",
            "description": "SAP ERP Basic User Access",
            "application": sap_app,
            "type": "Role",
            "risk_level": "LOW"
        },
        {
            "name": "Salesforce_Admin",
            "description": "Salesforce Administrator",
            "application": sf_app,
            "type": "License",
            "risk_level": "HIGH"
        },
        {
            "name": "Salesforce_User",
            "description": "Salesforce Standard User",
            "application": sf_app,
            "type": "License",
            "risk_level": "MEDIUM"
        },
        {
            "name": "O365_E3",
            "description": "Office 365 E3 License",
            "application": o365_app,
            "type": "License",
            "risk_level": "LOW"
        },
        {
            "name": "AWS_Admin",
            "description": "AWS Administrator Access",
            "application": aws_app,
            "type": "Policy",
            "risk_level": "CRITICAL"
        },
        {
            "name": "AWS_Developer",
            "description": "AWS Developer Access",
            "application": aws_app,
            "type": "Policy",
            "risk_level": "MEDIUM"
        },
    ]
        
    entitlement_objects = []
    for ent_data in entitlements_data:
        entitlement = models.Entitlement(
            name=ent_data["name"],
            description=ent_data["description"],
            application=ent_data["application"],
            type=ent_data["type"],
            risk_level=ent_data["risk_level"]
        )
        db.add(entitlement)
        entitlement_objects.append(entitlement)
            
    db.commit()
    print(f"Created {len(entitlement_objects)} entitlements")
        
    # Get role objects for entitlement assignment
    system_admin_role = db.query(models.Role).filter(models.Role.name == "System Administrator").first()
    it_manager_role = db.query(models.Role).filter(models.Role.name == "IT Manager").first()
    hr_specialist_role = db.query(models.Role).filter(models.Role.name == "HR Specialist").first()
        
    # Assign entitlements to roles
    system_admin_role.entitlements.extend(entitlement_objects)
    it_manager_role.entitlements.extend([entitlement_objects[1], entitlement_objects[4], entitlement_objects[7], entitlement_objects[9]])
    hr_specialist_role.entitlements.extend([entitlement_objects[1], entitlement_objects[7]])
        
    db.commit()
    print("Associated entitlements with roles")
        
    # Create users with enhanced fields
    users_data = [
        {
            "email": "admin@example.com",
            "username": "admin",
            "first_name": "Admin",
            "last_name": "User",
            "password": "password",
            "department": it_dept,
            "job_title": "System Administrator",
            "employee_id": "EMP001",
            "status": "ACTIVE",
            "risk_score": 10,
            "role": system_admin_role
        },
        {
            "email": "itmanager@example.com",
            "username": "itmanager",
            "first_name": "John",
            "last_name": "Smith",
            "password": "password",
            "department": it_dept,
            "job_title": "IT Manager",
            "employee_id": "EMP002",
            "status": "ACTIVE",
            "risk_score": 20,
            "role": it_manager_role
        },
        {
            "email": "hrmanager@example.com",
            "username": "hrmanager",
            "first_name": "Sarah",
            "last_name": "Johnson",
            "password": "password",
            "department": hr_dept,
            "job_title": "HR Manager",
            "employee_id": "EMP003",
            "status": "ACTIVE",
            "risk_score": 15,
            "role": db.query(models.Role).filter(models.Role.name == "HR Manager").first()
        },
        {
            "email": "financemanager@example.com",
            "username": "financemanager",
            "first_name": "Michael",
            "last_name": "Brown",
            "password": "password",
            "department": finance_dept,
            "job_title": "Finance Manager",
            "employee_id": "EMP004",
            "status": "ACTIVE",
            "risk_score": 25,
            "role": db.query(models.Role).filter(models.Role.name == "Finance Manager").first()
        },
        {
            "email": "hrspecialist@example.com",
            "username": "hrspecialist",
            "first_name": "Emily",
            "last_name": "Davis",
            "password": "password",
            "department": hr_dept,
            "job_title": "HR Specialist",
            "employee_id": "EMP005",
            "status": "ACTIVE",
            "risk_score": 5,
            "role": hr_specialist_role
        },
    ]

    # Create user objects from the data
    user_objects = []
    for user_data in users_data:
        user = models.User(
            email=user_data["email"],
            username=user_data["username"],
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            hashed_password=get_password_hash(user_data["password"]),
            department_id=user_data["department"].id,
            job_title=user_data["job_title"],
            employee_id=user_data["employee_id"],
            status=user_data["status"],
            risk_score=user_data["risk_score"],
            is_active=True
        )
        user.roles.append(user_data["role"])
        db.add(user)
        user_objects.append(user)
        
    db.commit()
    print(f"Created {len(user_objects)} users")
        
    # Set up reporting relationships
    admin_user = db.query(models.User).filter(models.User.username == "admin").first()
    it_manager = db.query(models.User).filter(models.User.username == "itmanager").first()
    hr_manager = db.query(models.User).filter(models.User.username == "hrmanager").first()
    finance_manager = db.query(models.User).filter(models.User.username == "financemanager").first()
    hr_specialist = db.query(models.User).filter(models.User.username == "hrspecialist").first()
        
    # Set managers
    it_manager.manager_id = admin_user.id
    hr_manager.manager_id = admin_user.id
    finance_manager.manager_id = admin_user.id
    hr_specialist.manager_id = hr_manager.id
        
    db.commit()
    print("Set up reporting relationships")
        
    # Create access requests with enhanced fields
    access_requests = [
        models.AccessRequest(
            requester_id=hr_specialist.id,
            role_id=db.query(models.Role).filter(models.Role.name == "HR Manager").first().id,
            application_id=db.query(models.Application).filter(models.Application.name == "Workday").first().id,
            status=models.RequestStatus.PENDING,
            justification="Need manager access for new team lead position",
            approver_id=hr_manager.id,
            current_approver_id=hr_manager.id,
            workflow_step=1,
            total_steps=2,
            due_date=datetime.now() + timedelta(days=3)
        ),
        models.AccessRequest(
            requester_id=it_manager.id,
            role_id=db.query(models.Role).filter(models.Role.name == "System Administrator").first().id,
            application_id=db.query(models.Application).filter(models.Application.name == "AWS Console").first().id,
            status=models.RequestStatus.WAITING_ADDITIONAL_APPROVAL,
            justification="Need admin access for cloud infrastructure management",
            approver_id=admin_user.id,
            current_approver_id=admin_user.id,
            workflow_step=2,
            total_steps=3,
            due_date=datetime.now() + timedelta(days=2)
        )
    ]
        
    db.add_all(access_requests)
    db.commit()
    print(f"Created {len(access_requests)} access requests")

    # Create certifications with enhanced fields
    certifications = [
        models.Certification(
            user_id=hr_specialist.id,
            reviewer_id=hr_manager.id,
            campaign_name="Q2 2025 HR Access Review",
            due_date=datetime.now() + timedelta(days=14),
            progress_percentage=25,
            status=models.CertificationStatus.IN_PROGRESS
        ),
        models.Certification(
            user_id=it_manager.id,
            reviewer_id=admin_user.id,
            campaign_name="Q2 2025 IT Access Review",
            due_date=datetime.now() + timedelta(days=10),
            progress_percentage=50,
            status=models.CertificationStatus.IN_PROGRESS
        )
    ]
        
    db.add_all(certifications)
    db.commit()
    print(f"Created {len(certifications)} certifications")

    # Create certification items
    hr_cert = certifications[0]
    it_cert = certifications[1]
        
    # Get entitlements for certification items
    hr_entitlements = db.query(models.Entitlement).filter(models.Entitlement.application_id == 
                                                        db.query(models.Application).filter(models.Application.name == "Workday").first().id).all()
    it_entitlements = db.query(models.Entitlement).filter(models.Entitlement.application_id == 
                                                        db.query(models.Application).filter(models.Application.name == "AWS Console").first().id).all()
        
    # Create certification items for HR certification
    cert_items = []
    for entitlement in hr_entitlements:
        cert_item = models.CertificationItem(
            certification_id=hr_cert.id,
            entitlement_id=entitlement.id,
            application_id=entitlement.application_id,
            decision=models.AccessDecision.PENDING,
            risk_score=25
        )
        cert_items.append(cert_item)
            
    # Create certification items for IT certification
    for entitlement in it_entitlements:
        cert_item = models.CertificationItem(
            certification_id=it_cert.id,
            entitlement_id=entitlement.id,
            application_id=entitlement.application_id,
            decision=models.AccessDecision.PENDING,
            risk_score=40
        )
        cert_items.append(cert_item)
            
    db.add_all(cert_items)
    db.commit()
    print(f"Created {len(cert_items)} certification items")
        
    # Create work items for access requests and certifications
    work_items = [
        models.WorkItem(
            title="Access Request for HR Manager Role",
            description="HR Specialist is requesting access to HR Manager role in Workday",
            status=models.WorkItemStatus.OPEN,
            priority=models.WorkItemPriority.MEDIUM,
            type=models.WorkItemType.ACCESS_REQUEST,
            assignee_id=hr_manager.id,
            creator_id=hr_specialist.id,
            due_date=datetime.now() + timedelta(days=3),
            reference_id=access_requests[0].id,
            reference_type="access_request"
        ),
        models.WorkItem(
            title="Access Request for System Administrator Role",
            description="IT Manager is requesting access to System Administrator role in AWS Console",
            status=models.WorkItemStatus.IN_PROGRESS,
            priority=models.WorkItemPriority.HIGH,
            type=models.WorkItemType.ACCESS_REQUEST,
            assignee_id=admin_user.id,
            creator_id=it_manager.id,
            due_date=datetime.now() + timedelta(days=2),
            reference_id=access_requests[1].id,
            reference_type="access_request"
        ),
        models.WorkItem(
            title="HR Access Certification",
            description="Quarterly certification of HR Specialist access rights",
            status=models.WorkItemStatus.OPEN,
            priority=models.WorkItemPriority.MEDIUM,
            type=models.WorkItemType.CERTIFICATION,
            assignee_id=hr_manager.id,
            creator_id=admin_user.id,
            due_date=datetime.now() + timedelta(days=14),
            reference_id=hr_cert.id,
            reference_type="certification"
        ),
        models.WorkItem(
            title="IT Access Certification",
            description="Quarterly certification of IT Manager access rights",
            status=models.WorkItemStatus.IN_PROGRESS,
            priority=models.WorkItemPriority.HIGH,
            type=models.WorkItemType.CERTIFICATION,
            assignee_id=admin_user.id,
            creator_id=admin_user.id,
            due_date=datetime.now() + timedelta(days=10),
            reference_id=it_cert.id,
            reference_type="certification"
        ),
        models.WorkItem(
            title="AWS Admin Role Review",
            description="Annual review of AWS Administrator role entitlements",
            status=models.WorkItemStatus.OPEN,
            priority=models.WorkItemPriority.CRITICAL,
            type=models.WorkItemType.ROLE_REVIEW,
            assignee_id=admin_user.id,
            creator_id=admin_user.id,
            due_date=datetime.now() + timedelta(days=5),
            reference_id=db.query(models.Role).filter(models.Role.name == "System Administrator").first().id,
            reference_type="role"
        ),
        models.WorkItem(
            title="SOD Violation: AWS Admin + Finance Access",
            description="Potential segregation of duties violation detected",
            status=models.WorkItemStatus.OPEN,
            priority=models.WorkItemPriority.CRITICAL,
            type=models.WorkItemType.SOD_VIOLATION,
            assignee_id=admin_user.id,
            creator_id=admin_user.id,
            due_date=datetime.now() + timedelta(days=1),
            reference_id=it_manager.id,
            reference_type="user"
        )
    ]
        
    db.add_all(work_items)
    db.commit()
    print(f"Created {len(work_items)} work items")

    print("\n\n==== DATABASE INITIALIZATION COMPLETED SUCCESSFULLY ====")
    
    print("Created users:")
    for user in db.query(models.User).all():
        print(f"  - {user.username} ({user.email})")
        
    print("\nCreated applications:")
    for app in db.query(models.Application).all():
        print(f"  - {app.name} ({app.criticality})")
            
    print("\nCreated work items:")
    for item in db.query(models.WorkItem).all():
        print(f"  - {item.title} ({item.priority}) assigned to {db.query(models.User).get(item.assignee_id).username}")
    
    db.close()

def create_synthetic_risk_data():
    """Create synthetic risk analytics data for testing and demonstration"""
    from datetime import datetime, timedelta
    import random
    
    db = next(get_db())
    
    try:
        print("Creating synthetic risk analytics data...")
        
        # Check if synthetic data already exists to avoid duplicates
        existing_risk_events = db.query(models.RiskEvent).count()
        if existing_risk_events > 0:
            print(f"⚠️  Synthetic data already exists ({existing_risk_events} risk events). Clearing existing synthetic data first...")
            # Clear existing synthetic data
            db.query(models.RiskEvent).delete()
            db.query(models.AnomalyDetection).delete()
            db.query(models.SodViolation).delete()
            db.query(models.SodPolicy).delete()
            db.query(models.PredictiveModel).delete()
            db.commit()
        
        # Get existing users (don't modify their core data)
        users = db.query(models.User).all()
        if not users:
            print("❌ No users found. Please run init_db() first.")
            return
        
        # Create Risk Events (last 30 days)
        risk_events = []
        for i in range(15):  # Create 15 risk events
            user = random.choice(users)
            
            risk_event = models.RiskEvent(
                user_id=user.id,
                event_type=random.choice([models.ViolationType.SOD, models.ViolationType.POLICY, 
                                        models.ViolationType.EXCESSIVE_ACCESS, models.ViolationType.PRIVILEGED_ACCESS]),
                severity=random.choice([models.RiskLevel.LOW, models.RiskLevel.MEDIUM, 
                                      models.RiskLevel.HIGH, models.RiskLevel.CRITICAL]),
                description=f"Risk event detected for {user.username}: {random.choice(['Unusual access pattern', 'Policy violation', 'Excessive permissions', 'Privilege escalation'])}",
                details={"source": "AI_DETECTION", "confidence": random.uniform(0.7, 0.99)},
                status=random.choice(["OPEN", "INVESTIGATING", "RESOLVED"]),
                ai_confidence=random.uniform(0.7, 0.99),
                created_at=datetime.now() - timedelta(days=random.randint(0, 30))
            )
            risk_events.append(risk_event)
            db.add(risk_event)
        
        print(f"Created {len(risk_events)} risk events")
        
        # Create Anomaly Detections
        anomalies = []
        for i in range(10):  # Create 10 anomalies
            user = random.choice(users)
            
            anomaly = models.AnomalyDetection(
                user_id=user.id,
                anomaly_type=random.choice([models.AnomalyType.ACCESS_PATTERN, models.AnomalyType.LOGIN_BEHAVIOR, 
                                          models.AnomalyType.LOCATION_BASED, models.AnomalyType.PERMISSION_USAGE]),
                severity=random.choice([models.RiskLevel.LOW, models.RiskLevel.MEDIUM, 
                                      models.RiskLevel.HIGH, models.RiskLevel.CRITICAL]),
                description=f"Anomaly detected for {user.username}: {random.choice(['Unusual login time', 'New location access', 'Abnormal data access', 'Privilege change'])}",
                details={"detection_method": "ML_ALGORITHM", "baseline_deviation": random.uniform(2.0, 5.0)},
                confidence_score=random.uniform(0.7, 0.99),
                status=random.choice(["NEW", "INVESTIGATING", "RESOLVED"]),
                detected_date=datetime.now() - timedelta(days=random.randint(0, 7))
            )
            anomalies.append(anomaly)
            db.add(anomaly)
        
        print(f"Created {len(anomalies)} anomaly detections")
        
        # Create SOD Policies
        sod_policies = []
        policy_names = [
            "Finance-IT Segregation", "HR-Payroll Separation", "Audit-Operations Split",
            "Admin-User Segregation", "Dev-Prod Environment Split", "Approval-Payment Split"
        ]
        
        for policy_name in policy_names:
            sod_policy = models.SodPolicy(
                name=policy_name,
                description=f"Segregation of duties policy for {policy_name.lower()}",
                severity=random.choice([models.RiskLevel.MEDIUM, models.RiskLevel.HIGH, models.RiskLevel.CRITICAL]),
                is_active=True
            )
            sod_policies.append(sod_policy)
            db.add(sod_policy)
        
        print(f"Created {len(sod_policies)} SOD policies")
        
        # Commit policies first so we can reference them
        db.commit()
        
        # Create SOD Violations
        violations = []
        for i in range(6):  # Create 6 violations
            user = random.choice(users)
            policy = random.choice(sod_policies)
            
            violation = models.SodViolation(
                user_id=user.id,
                policy_id=policy.id,
                ai_risk_score=random.uniform(70, 98),
                status="OPEN",
                detected_date=datetime.now() - timedelta(days=random.randint(0, 14)),
                mitigation_plan=f"Review and remediate conflicting access for {user.username}"
            )
            violations.append(violation)
            db.add(violation)
        
        print(f"Created {len(violations)} SOD violations")
        
        # Create Predictive Models
        models_data = [
            {"name": "Risk Score Predictor", "type": "XGBoost", "accuracy": 0.94},
            {"name": "Access Anomaly Detector", "type": "Isolation Forest", "accuracy": 0.89},
            {"name": "SOD Violation Predictor", "type": "Random Forest", "accuracy": 0.92},
            {"name": "Privilege Escalation Detector", "type": "Neural Network", "accuracy": 0.87},
            {"name": "Behavioral Analysis Model", "type": "LSTM", "accuracy": 0.91}
        ]
        
        predictive_models = []
        for model_data in models_data:
            model = models.PredictiveModel(
                name=model_data["name"],
                model_type=model_data["type"],
                accuracy=model_data["accuracy"],
                version="1.0",
                is_active=True,
                last_trained=datetime.now() - timedelta(days=random.randint(1, 30)),
                created_at=datetime.now() - timedelta(days=random.randint(30, 90))
            )
            predictive_models.append(model)
            db.add(model)
        
        print(f"Created {len(predictive_models)} predictive models")
        
        # Update user risk scores (without affecting passwords)
        for user in users:
            # Only update the risk_score field, don't modify the user object directly
            db.query(models.User).filter(models.User.id == user.id).update({
                "risk_score": random.randint(20, 95)
            })
        
        print("Updated user risk scores")
        
        # Commit all changes
        db.commit()
        print("✅ Synthetic risk analytics data created successfully!")
        
    except Exception as e:
        print(f"❌ Error creating synthetic risk data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Creating initial data...")
    init_db()
    create_synthetic_risk_data()
    print("Initial data created successfully!")
