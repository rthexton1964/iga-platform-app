from database import SessionLocal, engine
import models
from auth import get_password_hash

# Create database tables if they don't exist
models.Base.metadata.create_all(bind=engine)

# Create a database session
db = SessionLocal()

try:
    # Check if admin user exists
    admin_user = db.query(models.User).filter(models.User.username == "admin").first()
    
    if admin_user:
        print(f"Admin user already exists: {admin_user.username}")
        # Update password to ensure it's correct
        admin_user.hashed_password = get_password_hash("password")
        print("Updated admin password")
    else:
        # Create admin user
        admin_user = models.User(
            username="admin",
            email="admin@example.com",
            first_name="Admin",
            last_name="User",
            hashed_password=get_password_hash("password"),
            is_active=True,
            status="ACTIVE"
        )
        db.add(admin_user)
        print("Created new admin user")
    
    db.commit()
    print("Admin user setup complete!")
    
except Exception as e:
    print(f"Error setting up admin user: {e}")
    db.rollback()
finally:
    db.close()
