import random
import json
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import get_db
import models
from auth import get_password_hash

def generate_synthetic_iga_data():
    """Generate comprehensive synthetic data for AI-powered IGA system"""
    db = next(get_db())
    
    # Clear existing data
    db.query(models.RiskDashboardMetrics).delete()
    db.query(models.AnomalyDetection).delete()
    db.query(models.AccessAnalytics).delete()
    db.query(models.SodViolation).delete()
    db.query(models.SodPolicy).delete()
    db.query(models.RiskEvent).delete()
    db.query(models.PredictiveModel).delete()
    
    # Generate SOD Policies
    sod_policies = [
        {
            "name": "Finance-IT Segregation",
            "description": "Finance and IT roles cannot be held by same user",
            "conflicting_role_1_id": 1,  # Admin
            "conflicting_role_2_id": 4,  # Finance Manager
            "severity": models.RiskLevel.HIGH,
            "auto_remediate": False
        },
        {
            "name": "Procurement-Approval Segregation", 
            "description": "Cannot both procure and approve purchases",
            "conflicting_role_1_id": 2,  # IT Manager
            "conflicting_role_2_id": 3,  # HR Manager
            "severity": models.RiskLevel.MEDIUM,
            "auto_remediate": True
        }
    ]
    
    for policy_data in sod_policies:
        policy = models.SodPolicy(**policy_data)
        db.add(policy)
    
    db.commit()
    
    # Generate SOD Violations
    violations = [
        {
            "user_id": 1,  # admin user
            "policy_id": 1,
            "status": "OPEN",
            "mitigation_plan": "Transfer finance role to dedicated finance user",
            "ai_risk_score": 8.5,
            "detected_date": datetime.now() - timedelta(days=5)
        },
        {
            "user_id": 2,  # itmanager
            "policy_id": 2,
            "status": "MITIGATED",
            "mitigation_plan": "Removed procurement permissions",
            "ai_risk_score": 6.2,
            "detected_date": datetime.now() - timedelta(days=15),
            "resolved_date": datetime.now() - timedelta(days=3)
        }
    ]
    
    for violation_data in violations:
        violation = models.SodViolation(**violation_data)
        db.add(violation)
    
    # Generate Risk Events
    risk_events = [
        {
            "user_id": 1,
            "event_type": models.ViolationType.EXCESSIVE_ACCESS,
            "severity": models.RiskLevel.HIGH,
            "description": "User has access to 15+ critical applications",
            "details": {"applications": 18, "critical_count": 8, "last_access": "2024-05-26"},
            "status": "INVESTIGATING",
            "ai_confidence": 0.92,
            "remediation_suggestion": "Review and remove unnecessary application access"
        },
        {
            "user_id": 3,
            "event_type": models.ViolationType.DORMANT_ACCOUNT,
            "severity": models.RiskLevel.MEDIUM,
            "description": "Account inactive for 45 days",
            "details": {"last_login": "2024-04-10", "inactive_days": 45},
            "status": "OPEN",
            "ai_confidence": 0.88,
            "remediation_suggestion": "Disable account or require reactivation"
        },
        {
            "user_id": 4,
            "event_type": models.ViolationType.PRIVILEGED_ACCESS,
            "severity": models.RiskLevel.CRITICAL,
            "description": "Privileged access detected outside business hours",
            "details": {"access_time": "2024-05-25 23:30", "application": "Financial System"},
            "status": "RESOLVED",
            "ai_confidence": 0.95,
            "remediation_suggestion": "Implement time-based access controls"
        }
    ]
    
    for event_data in risk_events:
        event = models.RiskEvent(**event_data)
        db.add(event)
    
    # Generate Access Analytics
    users = db.query(models.User).all()
    applications = db.query(models.Application).all()
    
    for user in users[:10]:  # First 10 users
        for app in applications[:5]:  # First 5 applications
            analytics = models.AccessAnalytics(
                user_id=user.id,
                application_id=app.id,
                access_frequency=random.uniform(0.1, 5.0),
                last_access_date=datetime.now() - timedelta(days=random.randint(1, 30)),
                usage_pattern={
                    "peak_hours": [9, 10, 14, 15],
                    "weekly_pattern": [1, 2, 3, 4, 5],
                    "avg_session_duration": random.randint(15, 120)
                },
                anomaly_score=random.uniform(0.0, 1.0),
                peer_comparison={
                    "percentile": random.randint(10, 90),
                    "similar_users": random.randint(5, 20)
                }
            )
            db.add(analytics)
    
    # Generate Anomaly Detections
    anomalies = [
        {
            "user_id": 1,
            "anomaly_type": models.AnomalyType.ACCESS_PATTERN,
            "severity": models.RiskLevel.HIGH,
            "description": "Unusual access pattern detected - 300% increase in weekend access",
            "details": {
                "baseline_weekend_access": 2,
                "current_weekend_access": 8,
                "increase_percentage": 300
            },
            "confidence_score": 0.87,
            "status": "INVESTIGATING",
            "baseline_data": {"avg_weekend_access": 2.1, "std_dev": 0.5}
        },
        {
            "user_id": 2,
            "anomaly_type": models.AnomalyType.LOGIN_BEHAVIOR,
            "severity": models.RiskLevel.MEDIUM,
            "description": "Login from new geographic location",
            "details": {
                "new_location": "Singapore",
                "usual_locations": ["New York", "Boston"],
                "distance_km": 17000
            },
            "confidence_score": 0.76,
            "status": "RESOLVED",
            "baseline_data": {"usual_locations": ["New York", "Boston"]}
        },
        {
            "user_id": 3,
            "anomaly_type": models.AnomalyType.PERMISSION_USAGE,
            "severity": models.RiskLevel.LOW,
            "description": "Using permissions not typical for role",
            "details": {
                "unusual_permissions": ["admin_delete", "system_config"],
                "role": "HR Specialist",
                "usage_frequency": "daily"
            },
            "confidence_score": 0.65,
            "status": "FALSE_POSITIVE"
        }
    ]
    
    for anomaly_data in anomalies:
        anomaly = models.AnomalyDetection(**anomaly_data)
        db.add(anomaly)
    
    # Generate Predictive Models
    models_data = [
        {
            "name": "Risk Scoring Model v2.1",
            "model_type": "RISK_SCORING",
            "version": "2.1.0",
            "accuracy": 0.89,
            "last_trained": datetime.now() - timedelta(days=7),
            "is_active": True,
            "parameters": {
                "algorithm": "XGBoost",
                "features": ["access_frequency", "role_risk", "dept_risk", "time_patterns"],
                "hyperparameters": {"max_depth": 6, "learning_rate": 0.1}
            },
            "performance_metrics": {
                "precision": 0.87,
                "recall": 0.91,
                "f1_score": 0.89,
                "auc_roc": 0.94
            }
        },
        {
            "name": "Anomaly Detection Model v1.5",
            "model_type": "ANOMALY_DETECTION", 
            "version": "1.5.2",
            "accuracy": 0.82,
            "last_trained": datetime.now() - timedelta(days=3),
            "is_active": True,
            "parameters": {
                "algorithm": "Isolation Forest",
                "contamination": 0.05,
                "features": ["login_patterns", "access_times", "location_data"]
            },
            "performance_metrics": {
                "precision": 0.78,
                "recall": 0.85,
                "false_positive_rate": 0.12
            }
        },
        {
            "name": "Access Prediction Model v1.0",
            "model_type": "ACCESS_PREDICTION",
            "version": "1.0.1", 
            "accuracy": 0.76,
            "last_trained": datetime.now() - timedelta(days=14),
            "is_active": False,
            "parameters": {
                "algorithm": "LSTM",
                "sequence_length": 30,
                "features": ["historical_access", "role_changes", "dept_moves"]
            },
            "performance_metrics": {
                "precision": 0.74,
                "recall": 0.78,
                "mae": 0.23
            }
        }
    ]
    
    for model_data in models_data:
        model = models.PredictiveModel(**model_data)
        db.add(model)
    
    # Generate Risk Dashboard Metrics (historical data)
    for i in range(30):  # 30 days of historical data
        date = datetime.now() - timedelta(days=i)
        metrics = models.RiskDashboardMetrics(
            metric_date=date,
            total_users=random.randint(450, 500),
            high_risk_users=random.randint(15, 35),
            total_applications=random.randint(85, 95),
            critical_applications=random.randint(12, 18),
            open_violations=random.randint(8, 25),
            resolved_violations=random.randint(5, 15),
            pending_certifications=random.randint(20, 50),
            overdue_certifications=random.randint(3, 12),
            access_requests_pending=random.randint(10, 30),
            ai_predictions_accuracy=random.uniform(0.75, 0.95),
            risk_trend="STABLE" if i < 10 else "DECREASING" if i < 20 else "INCREASING"
        )
        db.add(metrics)
    
    # Update existing users with AI risk data
    for user in users:
        user.risk_score = random.randint(0, 100)
        user.ai_risk_factors = {
            "excessive_access": random.choice([True, False]),
            "unusual_hours": random.choice([True, False]),
            "geographic_anomaly": random.choice([True, False]),
            "role_deviation": random.choice([True, False])
        }
        user.behavioral_score = random.uniform(0.0, 10.0)
        user.location = random.choice(["New York", "Boston", "Chicago", "San Francisco", "Remote"])
        user.cost_center = f"CC-{random.randint(1000, 9999)}"
    
    # Update existing roles with AI data
    roles = db.query(models.Role).all()
    for role in roles:
        role.ai_risk_score = random.uniform(0.0, 10.0)
        role.usage_analytics = {
            "active_users": random.randint(5, 50),
            "avg_access_frequency": random.uniform(1.0, 10.0),
            "peak_usage_hours": [9, 10, 14, 15],
            "compliance_score": random.uniform(0.7, 1.0)
        }
    
    # Update existing applications with AI data
    for app in applications:
        app.ai_security_score = random.uniform(6.0, 10.0)
        app.usage_analytics = {
            "daily_active_users": random.randint(10, 100),
            "peak_hours": [9, 10, 11, 14, 15, 16],
            "security_incidents": random.randint(0, 5),
            "compliance_rating": random.uniform(0.8, 1.0)
        }
    
    # Update existing access requests with AI data
    access_requests = db.query(models.AccessRequest).all()
    for request in access_requests:
        request.ai_risk_assessment = {
            "risk_score": random.uniform(0.0, 10.0),
            "factors": {
                "role_appropriateness": random.uniform(0.5, 1.0),
                "user_history": random.uniform(0.6, 1.0),
                "application_sensitivity": random.uniform(0.4, 0.9)
            }
        }
        request.ai_recommendation = random.choice([
            "APPROVE", "REJECT", "REQUIRE_ADDITIONAL_APPROVAL", "REQUEST_JUSTIFICATION"
        ])
        request.auto_approved = random.choice([True, False])
    
    # Update certifications with AI insights
    certifications = db.query(models.Certification).all()
    for cert in certifications:
        cert.ai_insights = {
            "risk_prioritized_items": random.randint(5, 20),
            "auto_recommendations": random.randint(10, 30),
            "anomalies_detected": random.randint(0, 5),
            "compliance_score": random.uniform(0.8, 1.0)
        }
        cert.risk_prioritized = random.choice([True, False])
    
    db.commit()
    print("✅ Comprehensive AI-powered IGA synthetic data generated successfully!")

if __name__ == "__main__":
    generate_synthetic_iga_data()
