from datetime import datetime, timedelta
from typing import List
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import models, schemas, auth
from database import engine, get_db
import ai_analytics_api
import os

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Identity Governance API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:4002", "http://127.0.0.1:4002", "*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Include AI Analytics router
app.include_router(ai_analytics_api.router)

# Authentication endpoints
@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": access_token, "token_type": "bearer"}

# User endpoints
@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        first_name=user.first_name,
        last_name=user.last_name,
        department=user.department
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.get("/users/me", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(auth.get_current_active_user)):
    # Convert the user model to dict and handle department relationship
    user_dict = {
        "id": current_user.id,
        "email": current_user.email,
        "username": current_user.username,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "department": current_user.department.name if current_user.department else "Unknown",
        "is_active": current_user.is_active,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at
    }
    return user_dict

# Access Request endpoints
@app.post("/access-requests/", response_model=schemas.AccessRequest)
def create_access_request(
    request: schemas.AccessRequestCreate,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    db_request = models.AccessRequest(
        requester_id=current_user.id,
        role_id=request.role_id,
        justification=request.justification
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

@app.get("/access-requests/", response_model=List[schemas.AccessRequest])
def list_access_requests(
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    # If user is a manager, show requests from their direct reports
    if db.query(models.User).filter(models.User.manager_id == current_user.id).first():
        return db.query(models.AccessRequest).join(
            models.User, models.AccessRequest.requester_id == models.User.id
        ).filter(models.User.manager_id == current_user.id).all()
    # Otherwise, show only their own requests
    return db.query(models.AccessRequest).filter(
        models.AccessRequest.requester_id == current_user.id
    ).all()

@app.put("/access-requests/{request_id}", response_model=schemas.AccessRequest)
def update_access_request(
    request_id: int,
    decision: schemas.AccessRequestDecision,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    db_request = db.query(models.AccessRequest).filter(
        models.AccessRequest.id == request_id
    ).first()
    if not db_request:
        raise HTTPException(status_code=404, detail="Access request not found")
    
    # Verify the current user is the manager of the requester
    requester = db.query(models.User).filter(models.User.id == db_request.requester_id).first()
    if requester.manager_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to approve this request")
    
    db_request.status = decision.status
    db_request.approver_id = current_user.id
    db_request.approver_comments = decision.comments
    db_request.updated_at = datetime.utcnow()
    
    if decision.status == models.RequestStatus.APPROVED:
        # Grant the role to the user
        requester.roles.append(db_request.role)
    
    db.commit()
    db.refresh(db_request)
    return db_request

# Dashboard endpoints
@app.get("/dashboard/stats")
def get_dashboard_stats(current_user: models.User = Depends(auth.get_current_active_user), db: Session = Depends(get_db)):
    # Get pending access requests count
    pending_requests = db.query(models.AccessRequest).filter(
        models.AccessRequest.status == models.RequestStatus.PENDING
    ).count()

    # Get active certifications count
    active_certifications = db.query(models.Certification).filter(
        models.Certification.status == models.CertificationStatus.IN_PROGRESS
    ).count()

    # Get total users count
    total_users = db.query(models.User).count()

    # Get recent approvals count (last 30 days)
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_approvals = db.query(models.AccessRequest).filter(
        models.AccessRequest.status == models.RequestStatus.APPROVED,
        models.AccessRequest.updated_at >= thirty_days_ago
    ).count()

    return {
        "pendingRequests": pending_requests,
        "activeCertifications": active_certifications,
        "totalUsers": total_users,
        "recentApprovals": recent_approvals
    }

# Certification endpoints
@app.post("/certifications/", response_model=schemas.Certification)
def create_certification(
    cert: schemas.CertificationCreate,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    # Create the certification campaign
    db_cert = models.Certification(
        user_id=cert.user_id,
        reviewer_id=current_user.id,
        end_date=datetime.utcnow() + timedelta(days=30)  # 30-day campaign
    )
    db.add(db_cert)
    db.flush()
    
    # Create certification items for each role
    user = db.query(models.User).filter(models.User.id == cert.user_id).first()
    for role in user.roles:
        item = models.CertificationItem(
            certification_id=db_cert.id,
            role_id=role.id
        )
        db.add(item)
    
    db.commit()
    db.refresh(db_cert)
    return db_cert

@app.get("/certifications/", response_model=List[schemas.Certification])
def list_certifications(
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Certification).filter(
        models.Certification.reviewer_id == current_user.id
    ).all()

@app.put("/certifications/{cert_id}/items/{item_id}", response_model=schemas.CertificationItem)
def update_certification_item(
    cert_id: int,
    item_id: int,
    decision: schemas.CertificationDecision,
    current_user: models.User = Depends(auth.get_current_active_user),
    db: Session = Depends(get_db)
):
    db_item = db.query(models.CertificationItem).filter(
        models.CertificationItem.id == item_id,
        models.CertificationItem.certification_id == cert_id
    ).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Certification item not found")
    
    # Verify the current user is the reviewer
    cert = db.query(models.Certification).filter(models.Certification.id == cert_id).first()
    if cert.reviewer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to review this certification")
    
    db_item.decision = decision.decision
    db_item.reviewer_comments = decision.comments
    db_item.updated_at = datetime.utcnow()
    
    if decision.decision == models.AccessDecision.REVOKE:
        # Remove the role from the user
        user = cert.user
        role = db_item.role
        user.roles.remove(role)
    
    db.commit()
    db.refresh(db_item)
    return db_item

# Initialize database with test data on startup
@app.on_event("startup")
async def startup_db_client():
    # Create database tables
    models.Base.metadata.create_all(bind=engine)
    
    # Initialize database with test data
    try:
        from initial_data import init_db, create_synthetic_risk_data
        print("Initializing database with test data...")
        init_db()
        create_synthetic_risk_data()
        print("Database initialization complete!")
        
        # Verify admin user exists
        from database import SessionLocal
        db = SessionLocal()
        admin_user = db.query(models.User).filter(models.User.username == "admin").first()
        if admin_user:
            print(f"Admin user exists: {admin_user.username}")
        else:
            print("WARNING: Admin user does not exist!")
        db.close()
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.commit()

# Health check endpoint for debugging
@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "environment": os.environ.get("ENV", "development"),
        "database": "connected" if engine.connect() else "disconnected"
    }

# Debug endpoint to check static files
@app.get("/debug")
async def debug_page():
    if os.path.exists("static/debug.html"):
        return FileResponse("static/debug.html")
    return {"error": "Debug page not found"}

@app.get("/debug/files")
async def debug_files():
    """Debug endpoint to show the directory structure"""
    result = {}
    
    # Check root static directory
    if os.path.exists("static"):
        result["static_exists"] = True
        result["static_files"] = os.listdir("static")
    else:
        result["static_exists"] = False
    
    # Check nested static directory
    if os.path.exists("static/static"):
        result["static_static_exists"] = True
        result["static_static_files"] = os.listdir("static/static")
    else:
        result["static_static_exists"] = False
    
    # Check JS directory
    if os.path.exists("static/static/js"):
        result["js_exists"] = True
        result["js_files"] = os.listdir("static/static/js")
    else:
        result["js_exists"] = False
    
    # Check CSS directory
    if os.path.exists("static/static/css"):
        result["css_exists"] = True
        result["css_files"] = os.listdir("static/static/css")
    else:
        result["css_exists"] = False
        
    return result

# Serve static files (frontend build)
if os.path.exists("static"):
    # Mount the root static files first (this will handle favicon, manifest, etc.)
    app.mount("/", StaticFiles(directory="static", html=True), name="root_static")
    
    # Special route for index.html to ensure it's always served correctly
    @app.get("/")
    async def serve_frontend():
        print("Serving index.html from root path")
        return FileResponse("static/index.html")
    
    # Special route for JS and CSS files
    @app.get("/static/{folder}/{file}")
    async def serve_static_assets(folder: str, file: str):
        print(f"Serving static asset: /static/{folder}/{file}")
        if os.path.exists(f"static/static/{folder}/{file}"):
            return FileResponse(f"static/static/{folder}/{file}")
        raise HTTPException(status_code=404, detail="Asset not found")
    
    # All other paths that aren't API or docs serve index.html for SPA routing
    @app.get("/{path:path}")
    async def serve_frontend_routes(path: str):
        print(f"Requested path: {path}")
        # Skip API and docs routes
        if path.startswith("api") or path.startswith("docs") or path.startswith("static") or path.startswith("debug"):
            print(f"Path not handled by SPA router: {path}")
            raise HTTPException(status_code=404, detail="Not found")
            
        # For all other routes, serve the index.html for SPA routing
        print(f"Serving index.html for SPA route: {path}")
        return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
