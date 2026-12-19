import numpy as np
import pytest

from ml.detection_engine import (
    FeatureExtractor,
    AnomalyDetectionEngine,
    ThreatScoringEngine,
    ExplainabilityModule,
)


@pytest.mark.unit
def test_packet_feature_extraction():
    extractor = FeatureExtractor()
    packet = {"size": 1500, "ttl": 64, "protocol": "TCP", "payload": b"data", "flags": 2}

    features = extractor.extract_packet_features(packet)

    assert features["packet_size"] == 1500
    assert features["ttl"] == 64
    assert features["has_payload"] == 1
    assert len(features) == 5


@pytest.mark.unit
def test_flow_feature_extraction():
    extractor = FeatureExtractor()
    flow = {
        "packet_count": 100,
        "bytes_sent": 50000,
        "bytes_received": 75000,
        "duration": 30,
        "protocol": "TCP",
        "destination_port": 443,
    }

    features = extractor.extract_flow_features(flow)

    assert features["packet_count"] == 100
    assert features["bytes_sent"] == 50000
    assert features["duration"] == 30
    assert "port_anomaly" in features
    assert "byte_ratio" in features


@pytest.mark.unit
def test_anomaly_detection_untrained():
    engine = AnomalyDetectionEngine()
    score, severity = engine.detect_anomaly({"packet_count": 1})

    assert 0 <= score <= 1
    assert severity == "low"


@pytest.mark.unit
def test_anomaly_detection_trained():
    rng = np.random.RandomState(42)
    normal = rng.normal(loc=10.0, scale=1.0, size=(200, 4))
    engine = AnomalyDetectionEngine()
    engine.train(normal)

    normal_features = {"a": 10.0, "b": 9.8, "c": 10.2, "d": 10.1}
    abnormal_features = {"a": 100.0, "b": 0.1, "c": 500.0, "d": -30.0}

    normal_score, _ = engine.detect_anomaly(normal_features)
    abnormal_score, _ = engine.detect_anomaly(abnormal_features)

    assert 0 <= normal_score <= 1
    assert 0 <= abnormal_score <= 1
    assert abnormal_score > normal_score


@pytest.mark.unit
def test_risk_scoring():
    engine = ThreatScoringEngine()

    risk_score = engine.calculate_risk_score(
        anomaly_score=0.85,
        source_reputation=0.9,
        port_anomaly=0.5,
        byte_ratio_anomaly=0.3,
    )

    assert 0 <= risk_score <= 100
    assert risk_score > 50


@pytest.mark.unit
def test_confidence_calculation():
    engine = ThreatScoringEngine()

    confidence = engine.calculate_confidence(
        model_agreement=0.95,
        data_quality=0.9,
        historical_accuracy=0.92,
    )

    assert 0 <= confidence <= 100
    assert confidence > 85


@pytest.mark.unit
def test_severity_determination():
    engine = ThreatScoringEngine()

    assert engine.determine_severity(95) == "critical"
    assert engine.determine_severity(65) == "high"
    assert engine.determine_severity(45) == "medium"
    assert engine.determine_severity(25) == "low"
    assert engine.determine_severity(10) == "info"


@pytest.mark.unit
def test_explainability():
    module = ExplainabilityModule()
    features = {
        "request_rate": 1000,
        "port_anomaly": 0.6,
        "byte_ratio": 0.95,
    }

    explanation = module.generate_explanation(
        features=features,
        anomaly_score=0.85,
        risk_score=75,
    )

    assert isinstance(explanation, str)
    assert len(explanation) > 0
