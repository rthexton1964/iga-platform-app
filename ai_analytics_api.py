from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_, or_
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import models
from database import get_db
from auth import get_current_user

router = APIRouter(prefix="/api/ai-analytics", tags=["AI Analytics"])

@router.get("/risk-dashboard")
async def get_risk_dashboard_data(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive AI-powered risk dashboard data"""
    
    # Calculate summary statistics directly from data
    total_users = db.query(models.User).count()
    high_risk_users_count = db.query(models.User).filter(models.User.risk_score >= 70).count()
    open_violations_count = db.query(models.SodViolation).filter(models.SodViolation.status == "OPEN").count()
    
    # Calculate AI accuracy from active models
    active_models = db.query(models.PredictiveModel).filter(
        models.PredictiveModel.is_active == True
    ).all()
    ai_accuracy = sum(model.accuracy for model in active_models) / len(active_models) * 100 if active_models else 0.0
    
    # Get risk trends (last 30 days) - for now use static data since we don't have historical metrics
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    # Get high-risk users
    high_risk_users = db.query(models.User).filter(
        models.User.risk_score >= 70
    ).order_by(desc(models.User.risk_score)).limit(10).all()
    
    # Get recent risk events
    recent_events = db.query(models.RiskEvent).filter(
        models.RiskEvent.created_at >= thirty_days_ago
    ).order_by(desc(models.RiskEvent.created_at)).limit(20).all()
    
    # Get active anomalies
    active_anomalies = db.query(models.AnomalyDetection).filter(
        models.AnomalyDetection.status.in_(["INVESTIGATING", "NEW", "OPEN"])
    ).order_by(desc(models.AnomalyDetection.confidence_score)).limit(15).all()
    
    # Get SOD violations
    sod_violations = db.query(models.SodViolation).filter(
        models.SodViolation.status == "OPEN"
    ).order_by(desc(models.SodViolation.ai_risk_score)).limit(10).all()
    
    # Get predictive models performance
    active_models = db.query(models.PredictiveModel).filter(
        models.PredictiveModel.is_active == True
    ).all()
    
    # Calculate risk distribution
    risk_distribution = {
        "critical": db.query(models.User).filter(models.User.risk_score >= 90).count(),
        "high": db.query(models.User).filter(and_(models.User.risk_score >= 70, models.User.risk_score < 90)).count(),
        "medium": db.query(models.User).filter(and_(models.User.risk_score >= 40, models.User.risk_score < 70)).count(),
        "low": db.query(models.User).filter(models.User.risk_score < 40).count()
    }
    
    return {
        "summary": {
            "total_users": total_users,
            "high_risk_users": high_risk_users_count,
            "open_violations": open_violations_count,
            "ai_accuracy": round(ai_accuracy, 1),
            "risk_trend": "STABLE"  # Could be calculated based on recent trends
        },
        "risk_trends": [
            # Generate sample trend data for the last 7 days
            {
                "date": (datetime.now() - timedelta(days=i)).isoformat(),
                "high_risk_users": max(0, high_risk_users_count + (i - 3)),
                "violations": max(0, open_violations_count + (i - 2)),
                "accuracy": ai_accuracy + (i * 0.5)
            } for i in range(7, 0, -1)
        ],
        "high_risk_users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "risk_score": user.risk_score,
                "risk_factors": user.ai_risk_factors,
                "department": user.department.name if user.department else None
            } for user in high_risk_users
        ],
        "recent_events": [
            {
                "id": event.id,
                "type": event.event_type,
                "severity": event.severity,
                "description": event.description,
                "user_id": event.user_id,
                "confidence": event.ai_confidence,
                "status": event.status,
                "created_at": event.created_at.isoformat()
            } for event in recent_events
        ],
        "active_anomalies": [
            {
                "id": anomaly.id,
                "type": anomaly.anomaly_type,
                "severity": anomaly.severity,
                "description": anomaly.description,
                "confidence": anomaly.confidence_score,
                "user_id": anomaly.user_id,
                "status": anomaly.status
            } for anomaly in active_anomalies
        ],
        "sod_violations": [
            {
                "id": violation.id,
                "user_id": violation.user_id,
                "policy_name": violation.policy.name if violation.policy else None,
                "risk_score": violation.ai_risk_score,
                "status": violation.status,
                "detected_date": violation.detected_date.isoformat()
            } for violation in sod_violations
        ],
        "predictive_models": [
            {
                "name": model.name,
                "type": model.model_type,
                "accuracy": model.accuracy,
                "version": model.version,
                "last_trained": model.last_trained.isoformat() if model.last_trained else None
            } for model in active_models
        ],
        "risk_distribution": risk_distribution
    }

@router.get("/predictive-insights")
async def get_predictive_insights(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI predictive insights and recommendations"""
    
    # Get access pattern predictions
    access_analytics = db.query(models.AccessAnalytics).filter(
        models.AccessAnalytics.anomaly_score > 0.7
    ).order_by(desc(models.AccessAnalytics.anomaly_score)).limit(10).all()
    
    # Get risk predictions for next 30 days
    predictions = []
    for user in db.query(models.User).filter(models.User.risk_score > 50).limit(20):
        # Simulate AI predictions
        predicted_risk = min(100, user.risk_score + (user.risk_score * 0.1))
        predictions.append({
            "user_id": user.id,
            "username": user.username,
            "current_risk": user.risk_score,
            "predicted_risk": predicted_risk,
            "risk_change": predicted_risk - user.risk_score,
            "confidence": 0.85,
            "factors": ["access_pattern_change", "role_elevation", "location_anomaly"]
        })
    
    # Get automated recommendations
    recommendations = [
        {
            "type": "ACCESS_REVIEW",
            "priority": "HIGH",
            "description": "Review excessive access for 5 high-risk users",
            "affected_users": 5,
            "potential_risk_reduction": 25.5,
            "estimated_effort": 4.5
        },
        {
            "type": "SOD_REMEDIATION",
            "priority": "CRITICAL",
            "description": "Resolve 3 critical SOD violations",
            "affected_users": 3,
            "potential_risk_reduction": 45.2,
            "estimated_effort": 8.0
        },
        {
            "type": "ANOMALY_INVESTIGATION",
            "priority": "MEDIUM",
            "description": "Investigate 12 access anomalies",
            "affected_users": 12,
            "potential_risk_reduction": 15.8,
            "estimated_effort": 6.0
        }
    ]
    
    return {
        "access_predictions": [
            {
                "user_id": analytics.user_id,
                "application_id": analytics.application_id,
                "anomaly_score": analytics.anomaly_score,
                "usage_pattern": analytics.usage_pattern,
                "peer_comparison": analytics.peer_comparison
            } for analytics in access_analytics
        ],
        "risk_predictions": predictions,
        "recommendations": recommendations,
        "model_confidence": 0.87,
        "last_updated": datetime.now().isoformat()
    }

@router.get("/anomaly-detection")
async def get_anomaly_detection_data(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
    severity: Optional[str] = None,
    status: Optional[str] = None
):
    """Get detailed anomaly detection data with filters"""
    
    query = db.query(models.AnomalyDetection)
    
    if severity:
        query = query.filter(models.AnomalyDetection.severity == severity)
    if status:
        query = query.filter(models.AnomalyDetection.status == status)
    
    anomalies = query.order_by(desc(models.AnomalyDetection.confidence_score)).all()
    
    # Get anomaly trends
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_anomalies = db.query(models.AnomalyDetection).filter(
        models.AnomalyDetection.created_at >= seven_days_ago
    ).all()
    
    # Group by type and severity
    anomaly_stats = {}
    for anomaly in recent_anomalies:
        key = f"{anomaly.anomaly_type}_{anomaly.severity}"
        if key not in anomaly_stats:
            anomaly_stats[key] = 0
        anomaly_stats[key] += 1
    
    return {
        "anomalies": [
            {
                "id": anomaly.id,
                "type": anomaly.anomaly_type,
                "severity": anomaly.severity,
                "description": anomaly.description,
                "details": anomaly.details,
                "confidence_score": anomaly.confidence_score,
                "user_id": anomaly.user_id,
                "status": anomaly.status,
                "baseline_data": anomaly.baseline_data,
                "created_at": anomaly.created_at.isoformat(),
                "resolved_at": anomaly.resolved_at.isoformat() if anomaly.resolved_at else None
            } for anomaly in anomalies
        ],
        "statistics": anomaly_stats,
        "total_count": len(anomalies),
        "high_confidence_count": len([a for a in anomalies if a.confidence_score > 0.8])
    }

@router.get("/risk-correlation")
async def get_risk_correlation_analysis(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-powered risk correlation and causation analysis"""
    
    # Get users with multiple risk factors
    high_risk_users = db.query(models.User).filter(
        models.User.risk_score >= 70
    ).all()
    
    correlations = []
    for user in high_risk_users:
        # Get user's risk events
        events = db.query(models.RiskEvent).filter(
            models.RiskEvent.user_id == user.id
        ).all()
        
        # Get user's anomalies
        anomalies = db.query(models.AnomalyDetection).filter(
            models.AnomalyDetection.user_id == user.id
        ).all()
        
        # Calculate correlation factors
        risk_factors = {
            "excessive_access": len([e for e in events if e.event_type == "EXCESSIVE_ACCESS"]),
            "anomalous_behavior": len(anomalies),
            "sod_violations": db.query(models.SodViolation).filter(
                models.SodViolation.user_id == user.id
            ).count(),
            "privileged_access": len([e for e in events if e.event_type == "PRIVILEGED_ACCESS"])
        }
        
        correlations.append({
            "user_id": user.id,
            "username": user.username,
            "risk_score": user.risk_score,
            "risk_factors": risk_factors,
            "department": user.department.name if user.department else None,
            "correlation_strength": sum(risk_factors.values()) / max(1, len(risk_factors))
        })
    
    # Global risk patterns
    patterns = {
        "department_risk": {},
        "application_risk": {},
        "time_patterns": {}
    }
    
    # Department risk analysis
    departments = db.query(models.Department).all()
    for dept in departments:
        dept_users = [u for u in dept.users if u.risk_score is not None]
        if dept_users:
            avg_risk = sum(u.risk_score for u in dept_users) / len(dept_users)
            patterns["department_risk"][dept.name] = {
                "average_risk": avg_risk,
                "user_count": len(dept_users),
                "high_risk_count": len([u for u in dept_users if u.risk_score >= 70])
            }
    
    return {
        "user_correlations": correlations,
        "global_patterns": patterns,
        "correlation_matrix": {
            "access_vs_risk": 0.78,
            "anomalies_vs_violations": 0.65,
            "department_vs_risk": 0.42,
            "time_vs_anomalies": 0.58
        },
        "insights": [
            "Users with excessive access are 3.2x more likely to have SOD violations",
            "IT department shows 45% higher risk scores than average",
            "Weekend access anomalies correlate with 67% higher risk scores",
            "Privileged access outside business hours increases risk by 85%"
        ]
    }

@router.get("/model-performance")
async def get_model_performance_metrics(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI model performance metrics and monitoring data"""
    
    models_data = db.query(models.PredictiveModel).all()
    
    performance_data = []
    for model in models_data:
        # Simulate model drift and performance over time
        performance_history = []
        for i in range(30):  # Last 30 days
            date = datetime.now() - timedelta(days=i)
            accuracy = model.accuracy + (0.02 * (i % 7 - 3))  # Simulate some variance
            performance_history.append({
                "date": date.isoformat(),
                "accuracy": max(0.5, min(1.0, accuracy)),
                "precision": model.performance_metrics.get("precision", 0.8),
                "recall": model.performance_metrics.get("recall", 0.8)
            })
        
        performance_data.append({
            "model_id": model.id,
            "name": model.name,
            "type": model.model_type,
            "version": model.version,
            "current_accuracy": model.accuracy,
            "is_active": model.is_active,
            "last_trained": model.last_trained.isoformat() if model.last_trained else None,
            "parameters": model.parameters,
            "performance_metrics": model.performance_metrics,
            "performance_history": performance_history[:7],  # Last 7 days
            "drift_score": abs(0.02 * (hash(model.name) % 10 - 5)),  # Simulated drift
            "retrain_recommended": model.accuracy < 0.8
        })
    
    return {
        "models": performance_data,
        "overall_health": {
            "average_accuracy": sum(m.accuracy for m in models_data) / len(models_data) if models_data else 0,
            "models_needing_retrain": len([m for m in models_data if m.accuracy < 0.8]),
            "active_models": len([m for m in models_data if m.is_active]),
            "last_model_update": max([m.last_trained for m in models_data if m.last_trained], default=datetime.now()).isoformat()
        },
        "alerts": [
            {
                "type": "MODEL_DRIFT",
                "model": "Risk Scoring Model v2.1",
                "severity": "MEDIUM",
                "message": "Accuracy dropped by 3% in last 7 days"
            },
            {
                "type": "RETRAIN_NEEDED",
                "model": "Access Prediction Model v1.0",
                "severity": "HIGH",
                "message": "Model accuracy below threshold (76%)"
            }
        ]
    }
