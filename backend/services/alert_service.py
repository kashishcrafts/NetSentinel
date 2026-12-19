from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from models.extended import Alert, AlertPriority, AlertStatus, AlertComment
from schemas.extended import AlertCreate, AlertUpdate


def _status_member(value) -> Optional[AlertStatus]:
    try:
        return AlertStatus(value)
    except (ValueError, TypeError):
        return None


def _priority_member(value) -> Optional[AlertPriority]:
    try:
        return AlertPriority(value)
    except (ValueError, TypeError):
        return None


class AlertService:
    @staticmethod
    def create_alert(db: Session, alert: AlertCreate) -> Alert:
        db_alert = Alert(
            alert_type=alert.alert_type,
            title=alert.title,
            message=alert.message,
            priority=_priority_member(alert.priority) or AlertPriority.MEDIUM,
            severity=alert.severity,
            anomaly_score=alert.anomaly_score,
            risk_score=alert.risk_score,
            confidence=alert.confidence,
            source_ip=alert.source_ip,
            destination_ip=alert.destination_ip,
            protocol=alert.protocol,
            threat_id=alert.threat_id,
            record_metadata=alert.metadata,
        )
        db.add(db_alert)
        db.commit()
        db.refresh(db_alert)
        return db_alert

    @staticmethod
    def get_alerts(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        severity: Optional[str] = None,
    ) -> tuple[List[Alert], int]:
        query = db.query(Alert)

        status_member = _status_member(status)
        if status_member is not None:
            query = query.filter(Alert.status == status_member)

        priority_member = _priority_member(priority)
        if priority_member is not None:
            query = query.filter(Alert.priority == priority_member)

        if severity:
            query = query.filter(Alert.severity == severity)

        total = query.count()
        alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
        return alerts, total

    @staticmethod
    def get_alert_by_id(db: Session, alert_id: int) -> Optional[Alert]:
        return db.query(Alert).filter(Alert.id == alert_id).first()

    @staticmethod
    def update_alert(db: Session, alert_id: int, update: AlertUpdate) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        update_data = update.model_dump(exclude_unset=True)
        if "status" in update_data:
            update_data["status"] = _status_member(update_data["status"]) or alert.status
        if "priority" in update_data:
            update_data["priority"] = _priority_member(update_data["priority"]) or alert.priority

        for key, value in update_data.items():
            setattr(alert, key, value)

        alert.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def assign_alert(db: Session, alert_id: int, user_id: int) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        alert.assigned_to = user_id
        alert.status = AlertStatus.ASSIGNED
        alert.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def escalate_alert(db: Session, alert_id: int) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        alert.status = AlertStatus.ESCALATED
        alert.priority = AlertPriority.CRITICAL
        alert.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def resolve_alert(db: Session, alert_id: int) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        alert.status = AlertStatus.RESOLVED
        alert.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def mark_as_read(db: Session, alert_id: int) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        alert.is_read = True
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def add_comment(db: Session, alert_id: int, user_id: int, comment: str) -> AlertComment:
        db_comment = AlertComment(alert_id=alert_id, user_id=user_id, comment=comment)
        db.add(db_comment)
        db.commit()
        db.refresh(db_comment)
        return db_comment

    @staticmethod
    def get_alert_comments(db: Session, alert_id: int) -> List[AlertComment]:
        return (
            db.query(AlertComment)
            .filter(AlertComment.alert_id == alert_id)
            .order_by(AlertComment.created_at)
            .all()
        )

    @staticmethod
    def get_critical_alerts_count(db: Session) -> int:
        return (
            db.query(Alert)
            .filter(Alert.priority == AlertPriority.CRITICAL, Alert.status == AlertStatus.OPEN)
            .count()
        )

    @staticmethod
    def get_open_alerts_count(db: Session) -> int:
        return db.query(Alert).filter(Alert.status == AlertStatus.OPEN).count()

    @staticmethod
    def get_alerts_by_severity(db: Session, severity: str) -> List[Alert]:
        return (
            db.query(Alert)
            .filter(Alert.severity == severity)
            .order_by(Alert.created_at.desc())
            .all()
        )

    @staticmethod
    def get_recent_alerts(db: Session, hours: int = 24) -> List[Alert]:
        time_threshold = datetime.utcnow() - timedelta(hours=hours)
        return (
            db.query(Alert)
            .filter(Alert.created_at >= time_threshold)
            .order_by(Alert.created_at.desc())
            .all()
        )

    @staticmethod
    def delete_alert(db: Session, alert_id: int) -> bool:
        db_alert = AlertService.get_alert_by_id(db, alert_id)
        if not db_alert:
            return False
        db.delete(db_alert)
        db.commit()
        return True
