"""
Machine Learning module for Canteen Management System
Provides predictive analytics and recommendations
"""

from .recommendation_engine import RecommendationEngine
from .demand_forecaster import DemandForecaster
from .order_predictor import OrderPredictor
from .customer_segmentation import CustomerSegmentation
from .price_optimizer import PriceOptimizer
from .anomaly_detector import AnomalyDetector

__all__ = [
    'RecommendationEngine',
    'DemandForecaster',
    'OrderPredictor',
    'CustomerSegmentation',
    'PriceOptimizer',
    'AnomalyDetector'
]
