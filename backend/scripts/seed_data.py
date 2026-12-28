#!/usr/bin/env python
"""Seed the database with sample data for development.

Run after the tables exist, for example: python backend/scripts/seed_data.py
This only makes sense against a throwaway local database. It wipes whatever
is already there before inserting the sample records.
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models.threat import Threat
from models.user import User
from models.extended import (
    Alert,
    AlertStatus,
    AlertPriority,
    Incident,
    IncidentStatus,
    IOC,
    IOCType,
    ThreatIntelligence,
    AuditLog,
    NetworkFlow,
)
from core.database import Base, engine, SessionLocal
from core.security import hash_password
from core.rbac import Role


def seed_database() -> None:
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    now = datetime.utcnow()

    try:
        # Dev only: start from a clean slate.
        session.query(AuditLog).delete()
        session.query(NetworkFlow).delete()
        session.query(Alert).delete()
        session.query(Incident).delete()
        session.query(IOC).delete()
        session.query(Threat).delete()
        session.query(ThreatIntelligence).delete()
        session.query(User).delete()
        session.commit()

        users = [
            User(name="System Administrator", email="admin@netsentinel.io",
                 hashed_password=hash_password("admin123456"),
                 role=Role.SUPERADMIN.value, is_active=True, is_verified=True),
            User(name="SOC Analyst", email="analyst@netsentinel.io",
                 hashed_password=hash_password("analyst123"),
                 role=Role.SECURITY_ANALYST.value, is_active=True, is_verified=True),
            User(name="Incident Responder", email="responder@netsentinel.io",
                 hashed_password=hash_password("responder123"),
                 role=Role.INCIDENT_RESPONDER.value, is_active=True, is_verified=True),
        ]
        session.add_all(users)
        session.commit()
        print(f"Created {len(users)} users")

        threats = [
            ThreatIntelligence(
                threat_name="LokiBot Trojan",
                threat_actor="Unattributed",
                severity="critical",
                risk_score=95,
                confidence=0.92,
                source="manual",
                malware_families=["LokiBot", "Marcher"],
                kill_chain="Delivery, Installation, Command and Control",
                mitre_techniques=["T1566.002", "T1189"],
                mitre_tactics=["TA0001", "TA0002"],
            ),
            ThreatIntelligence(
                threat_name="APT29 Campaign",
                threat_actor="Russian State",
                severity="critical",
                risk_score=98,
                confidence=0.96,
                source="manual",
                malware_families=["Cozy Bear", "The Dukes"],
                kill_chain="Reconnaissance, Weaponization, Delivery, Exploitation",
                mitre_techniques=["T1087", "T1201"],
                mitre_tactics=["TA0007", "TA0009"],
            ),
            ThreatIntelligence(
                threat_name="Emotet Banking Malware",
                threat_actor="Eastern Europe",
                severity="high",
                risk_score=85,
                confidence=0.9,
                source="manual",
                malware_families=["Emotet", "Heodo"],
                kill_chain="Delivery, Installation, Command and Control",
                mitre_techniques=["T1566", "T1070"],
                mitre_tactics=["TA0001", "TA0005"],
            ),
        ]
        session.add_all(threats)
        session.commit()
        print(f"Created {len(threats)} threat intelligence records")

        # Alerts point at detected threats, not at the intelligence records above.
        detected = [
            Threat(threat_name="LokiBot Trojan", threat_type="malware", severity="critical",
                   description="Outbound traffic matching a known trojan",
                   source_ip="192.168.1.50", destination_ip="203.0.113.45", protocol="HTTPS",
                   confidence_score=0.92, detected_at=now - timedelta(hours=2),
                   created_by=users[0].id),
            Threat(threat_name="Emotet Banking Malware", threat_type="malware", severity="high",
                   description="File signature matched on one host",
                   source_ip="192.168.1.102", destination_ip="10.0.0.5", protocol="TCP",
                   confidence_score=0.9, detected_at=now - timedelta(hours=1),
                   created_by=users[0].id),
        ]
        session.add_all(detected)
        session.commit()
        print(f"Created {len(detected)} detected threats")

        iocs = [
            IOC(ioc_type=IOCType.IP, value="192.168.1.100",
                description="Suspicious internal host", reputation=0.85,
                risk_score=90, confidence=0.95, source="VirusTotal",
                tags=["malware", "c2", "botnet"]),
            IOC(ioc_type=IOCType.DOMAIN, value="malicious.example.com",
                description="Known phishing domain", reputation=0.92,
                risk_score=95, confidence=0.98, source="AbuseIPDB",
                tags=["phishing", "c2"]),
            IOC(ioc_type=IOCType.HASH, value="5d41402abc4b2a76b9719d911017c592",
                description="Known trojan hash", reputation=0.88,
                risk_score=92, confidence=0.96, source="AlienVault OTX",
                tags=["trojan", "banking_malware"]),
        ]
        session.add_all(iocs)
        session.commit()
        print(f"Created {len(iocs)} IOCs")

        alerts = [
            Alert(
                alert_type="network_anomaly",
                title="Suspicious Outbound Connection",
                message="Unusual data exfiltration pattern from internal host",
                priority=AlertPriority.CRITICAL,
                severity="critical",
                status=AlertStatus.OPEN,
                anomaly_score=0.92,
                risk_score=95,
                confidence=0.98,
                source_ip="192.168.1.50",
                destination_ip="203.0.113.45",
                protocol="HTTPS",
                threat_id=detected[0].id,
                record_metadata={"port": 443, "bytes_transferred": 5000000},
            ),
            Alert(
                alert_type="authentication_anomaly",
                title="Multiple Failed Login Attempts",
                message="Possible brute force attack on user account",
                priority=AlertPriority.HIGH,
                severity="high",
                status=AlertStatus.ASSIGNED,
                anomaly_score=0.78,
                risk_score=80,
                confidence=0.92,
                source_ip="192.168.1.101",
                destination_ip="192.168.1.10",
                protocol="SSH",
                assigned_to=users[1].id,
                record_metadata={"failed_attempts": 15, "user": "admin"},
            ),
            Alert(
                alert_type="malware_detection",
                title="Known Malware Detected",
                message="Signature match for Emotet banking malware",
                priority=AlertPriority.CRITICAL,
                severity="critical",
                status=AlertStatus.ESCALATED,
                anomaly_score=0.99,
                risk_score=98,
                confidence=0.99,
                source_ip="192.168.1.102",
                destination_ip="10.0.0.5",
                protocol="TCP",
                threat_id=detected[1].id,
                record_metadata={"signature": "Emotet.A",
                                "hash": "5d41402abc4b2a76b9719d911017c592"},
            ),
        ]
        session.add_all(alerts)
        session.commit()
        print(f"Created {len(alerts)} alerts")

        incidents = [
            Incident(title="Data Breach Investigation",
                     description="Investigating potential exfiltration of customer PII",
                     severity="critical", status=IncidentStatus.INVESTIGATING,
                     risk_score=92, threat_count=1, alert_count=3, evidence_count=5),
            Incident(title="Malware Outbreak",
                     description="Multiple systems infected with banking malware",
                     severity="critical", status=IncidentStatus.CONTAINMENT,
                     risk_score=95, threat_count=1, alert_count=5, evidence_count=8),
        ]
        session.add_all(incidents)
        session.commit()
        print(f"Created {len(incidents)} incidents")

        alerts[0].incident_id = incidents[0].id
        alerts[2].incident_id = incidents[1].id
        session.commit()

        flows = [
            NetworkFlow(source_ip="192.168.1.50", destination_ip="203.0.113.45",
                        source_port=54321, destination_port=443, protocol="TCP",
                        bytes_sent=1000000, bytes_received=500000,
                        packet_count=12500, duration=300,
                        anomaly_score=0.85, risk_score=82,
                        timestamp=now - timedelta(hours=2)),
            NetworkFlow(source_ip="192.168.1.101", destination_ip="192.168.1.10",
                        source_port=22, destination_port=2222, protocol="SSH",
                        bytes_sent=50000, bytes_received=75000,
                        packet_count=500, duration=120,
                        anomaly_score=0.45, risk_score=35,
                        timestamp=now - timedelta(hours=1)),
        ]
        session.add_all(flows)
        session.commit()
        print(f"Created {len(flows)} network flows")

        logs = [
            AuditLog(user_id=users[0].id, username=users[0].name,
                     role=users[0].role, action="ALERT_CREATE",
                     entity_type="Alert", entity_id=alerts[0].id,
                     new_value={"title": alerts[0].title, "priority": "critical"},
                     ip_address="192.168.1.1", timestamp=now - timedelta(hours=2)),
            AuditLog(user_id=users[1].id, username=users[1].name,
                     role=users[1].role, action="ALERT_ASSIGN",
                     entity_type="Alert", entity_id=alerts[1].id,
                     old_value={"status": "open"},
                     new_value={"status": "assigned", "assigned_to": users[1].id},
                     ip_address="192.168.1.2", timestamp=now - timedelta(hours=1)),
        ]
        session.add_all(logs)
        session.commit()
        print(f"Created {len(logs)} audit logs")

        print("Database seeding completed")
        print("Sample logins:")
        print("  admin@netsentinel.io / admin123456")
        print("  analyst@netsentinel.io / analyst123")
        print("  responder@netsentinel.io / responder123")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed_database()
