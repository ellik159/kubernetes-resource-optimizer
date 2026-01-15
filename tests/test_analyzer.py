"""
Tests for analyzer module
"""
from src.analyzer import ResourceAnalyzer

def test_analyzer_initialization():
    analyzer = ResourceAnalyzer()
    assert analyzer is not None

def test_analyze_pod_resources():
    analyzer = ResourceAnalyzer()
    results = analyzer.analyze_pod_resources()
    assert 'namespace' in results
    assert 'pods' in results
