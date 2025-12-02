"""
Optimization algorithms for resource allocation and bin packing
"""
import logging
from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import pickle

logger = logging.getLogger(__name__)


class ResourceOptimizer:
    """Optimizes resource requests and limits based on usage patterns"""
    
    def __init__(self, safety_margin: float = 0.2):
        """
        Initialize optimizer
        
        Args:
            safety_margin: Safety buffer for recommendations (0.2 = 20%)
        """
        self.safety_margin = safety_margin
        self.model = None
        # TODO: add more sophisticated ML model
    
    def generate_recommendations(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate resource recommendations based on analysis
        
        Args:
            analysis_results: Output from ResourceAnalyzer
        
        Returns:
            Dict with recommendations for each pod/container
        """
        recommendations = {
            'namespace': analysis_results['namespace'],
            'timestamp': analysis_results['timestamp'],
            'pods': []
        }
        
        for pod in analysis_results['pods']:
            pod_recommendations = {
                'name': pod['name'],
                'containers': []
            }
            
            for container in pod['containers']:
                current_requests = container['requests']
                current_limits = container['limits']
                current_usage = container['current_usage']
                
                # Calculate recommendations
                # This is a simple heuristic - could be improved with ML
                recommended = self._calculate_recommendation(
                    current_usage, 
                    current_requests,
                    current_limits
                )
                
                # Calculate potential savings
                savings = self._calculate_savings(current_requests, recommended['requests'])
                
                container_rec = {
                    'name': container['name'],
                    'current': {
                        'requests': current_requests,
                        'limits': current_limits
                    },
                    'recommended': recommended,
                    'savings': savings,
                    'rationale': self._generate_rationale(
                        current_usage, 
                        current_requests, 
                        recommended
                    )
                }
                
                pod_recommendations['containers'].append(container_rec)
            
            recommendations['pods'].append(pod_recommendations)
        
        return recommendations
    
    def _calculate_recommendation(
        self, 
        usage: Dict[str, float], 
        requests: Dict[str, float],
        limits: Dict[str, float]
    ) -> Dict[str, Dict[str, float]]:
        """Calculate recommended requests/limits"""
        
        # If no current usage data, can't make good recommendation
        if not usage or usage.get('cpu', 0) == 0:
            # Return current values with a note
            return {
                'requests': requests,
                'limits': limits,
                'confidence': 'low'
            }
        
        # Apply safety margin to usage
        cpu_recommendation = usage['cpu'] * (1 + self.safety_margin)
        memory_recommendation = usage['memory'] * (1 + self.safety_margin)
        
        # Round to reasonable values
        cpu_recommendation = self._round_cpu(cpu_recommendation)
        memory_recommendation = self._round_memory(memory_recommendation)
        
        # Limits should be higher than requests
        cpu_limit = cpu_recommendation * 1.5
        memory_limit = memory_recommendation * 1.3
        
        recommended = {
            'requests': {
                'cpu': cpu_recommendation,
                'memory': memory_recommendation
            },
            'limits': {
                'cpu': self._round_cpu(cpu_limit),
                'memory': self._round_memory(memory_limit)
            },
            'confidence': 'medium'  # would be higher with more historical data
        }
        
        return recommended
    
    def _round_cpu(self, millicores: float) -> float:
        """Round CPU to reasonable increments"""
        if millicores < 100:
            # Round to nearest 10m
            return round(millicores / 10) * 10
        elif millicores < 1000:
            # Round to nearest 50m
            return round(millicores / 50) * 50
        else:
            # Round to nearest 100m
            return round(millicores / 100) * 100
    
    def _round_memory(self, bytes_val: int) -> int:
        """Round memory to reasonable increments"""
        mi = 1024 * 1024
        gi = 1024 * 1024 * 1024
        
        if bytes_val < 128 * mi:
            # Round to nearest 32Mi
            return round(bytes_val / (32 * mi)) * (32 * mi)
        elif bytes_val < 1 * gi:
            # Round to nearest 64Mi
            return round(bytes_val / (64 * mi)) * (64 * mi)
        else:
            # Round to nearest 256Mi
            return round(bytes_val / (256 * mi)) * (256 * mi)
    
    def _calculate_savings(
        self, 
        current: Dict[str, float], 
        recommended: Dict[str, float]
    ) -> Dict[str, Any]:
        """Calculate potential cost savings"""
        
        # Simple cost model (adjust based on cloud provider)
        CPU_COST_PER_MCORE = 0.00005  # $/hour
        MEMORY_COST_PER_BYTE = 0.000000001  # $/hour
        
        current_cpu = current.get('cpu', 0)
        current_mem = current.get('memory', 0)
        rec_cpu = recommended.get('cpu', 0)
        rec_mem = recommended.get('memory', 0)
        
        cpu_savings_hourly = (current_cpu - rec_cpu) * CPU_COST_PER_MCORE
        mem_savings_hourly = (current_mem - rec_mem) * MEMORY_COST_PER_BYTE
        
        total_hourly = cpu_savings_hourly + mem_savings_hourly
        
        return {
            'hourly': round(total_hourly, 4),
            'daily': round(total_hourly * 24, 2),
            'monthly': round(total_hourly * 24 * 30, 2),
            'cpu_reduction_percent': round((current_cpu - rec_cpu) / current_cpu * 100 if current_cpu > 0 else 0, 1),
            'memory_reduction_percent': round((current_mem - rec_mem) / current_mem * 100 if current_mem > 0 else 0, 1)
        }
    
    def _generate_rationale(
        self, 
        usage: Dict, 
        requests: Dict, 
        recommended: Dict
    ) -> str:
        """Generate human-readable rationale for recommendation"""
        
        if not usage or usage.get('cpu', 0) == 0:
            return "Insufficient usage data - keeping current values"
        
        cpu_current = requests.get('cpu', 0)
        cpu_rec = recommended['requests'].get('cpu', 0)
        
        if cpu_rec < cpu_current * 0.5:
            return f"Significant over-provisioning detected. Current usage is much lower than requests."
        elif cpu_rec > cpu_current * 1.5:
            return f"Under-provisioned. Recommend increasing to avoid throttling."
        else:
            return f"Minor adjustment recommended based on observed usage patterns."


class BinPackingOptimizer:
    """
    Bin packing optimizer for node resource allocation
    
    Uses First Fit Decreasing algorithm
    """
    
    def __init__(self, target_utilization: float = 0.8):
        self.target_utilization = target_utilization
    
    def optimize_placement(
        self, 
        pods: List[Dict], 
        nodes: Dict[str, Dict]
    ) -> Dict[str, Any]:
        """
        Optimize pod placement across nodes
        
        Args:
            pods: List of pods with resource requirements
            nodes: Dict of nodes with capacity
        
        Returns:
            Optimized placement recommendations
        """
        
        # Sort pods by resource requirements (descending)
        sorted_pods = sorted(
            pods, 
            key=lambda p: self._pod_resource_score(p),
            reverse=True
        )
        
        # Initialize node bins
        node_bins = {}
        for node_name, node_info in nodes.items():
            node_bins[node_name] = {
                'capacity': node_info['allocatable'],
                'allocated': {'cpu': 0, 'memory': 0},
                'pods': []
            }
        
        # Place pods using First Fit Decreasing
        unplaced_pods = []
        
        for pod in sorted_pods:
            placed = False
            pod_resources = self._get_pod_resources(pod)
            
            for node_name, bin_info in node_bins.items():
                if self._can_fit(pod_resources, bin_info):
                    # Place pod in this node
                    bin_info['pods'].append(pod['name'])
                    bin_info['allocated']['cpu'] += pod_resources['cpu']
                    bin_info['allocated']['memory'] += pod_resources['memory']
                    placed = True
                    break
            
            if not placed:
                unplaced_pods.append(pod)
        
        # Calculate utilization
        utilization = self._calculate_utilization(node_bins)
        
        return {
            'placement': node_bins,
            'unplaced_pods': unplaced_pods,
            'utilization': utilization,
            'optimization_score': self._calculate_optimization_score(utilization)
        }
    
    def _pod_resource_score(self, pod: Dict) -> float:
        """Calculate resource score for sorting"""
        resources = self._get_pod_resources(pod)
        # Weighted score favoring memory (usually more constrained)
        return resources['cpu'] + (resources['memory'] / 1024 / 1024 / 1024) * 2000
    
    def _get_pod_resources(self, pod: Dict) -> Dict[str, float]:
        """Extract total resource requirements from pod"""
        total_cpu = 0
        total_memory = 0
        
        for container in pod.get('containers', []):
            requests = container.get('requests', {})
            total_cpu += requests.get('cpu', 0)
            total_memory += requests.get('memory', 0)
        
        return {'cpu': total_cpu, 'memory': total_memory}
    
    def _can_fit(self, pod_resources: Dict, bin_info: Dict) -> bool:
        """Check if pod can fit in node bin"""
        remaining_cpu = bin_info['capacity']['cpu'] - bin_info['allocated']['cpu']
        remaining_memory = bin_info['capacity']['memory'] - bin_info['allocated']['memory']
        
        return (pod_resources['cpu'] <= remaining_cpu and 
                pod_resources['memory'] <= remaining_memory)
    
    def _calculate_utilization(self, node_bins: Dict) -> Dict[str, float]:
        """Calculate resource utilization per node"""
        utilization = {}
        
        for node_name, bin_info in node_bins.items():
            cpu_util = bin_info['allocated']['cpu'] / bin_info['capacity']['cpu'] if bin_info['capacity']['cpu'] > 0 else 0
            mem_util = bin_info['allocated']['memory'] / bin_info['capacity']['memory'] if bin_info['capacity']['memory'] > 0 else 0
            
            utilization[node_name] = {
                'cpu': round(cpu_util * 100, 2),
                'memory': round(mem_util * 100, 2),
                'average': round((cpu_util + mem_util) / 2 * 100, 2)
            }
        
        return utilization
    
    def _calculate_optimization_score(self, utilization: Dict) -> float:
        """Calculate overall optimization score"""
        if not utilization:
            return 0.0
        
        # Score based on how close we are to target utilization
        scores = []
        for node_util in utilization.values():
            avg_util = node_util['average'] / 100
            # Penalty for being too far from target
            deviation = abs(avg_util - self.target_utilization)
            score = max(0, 1 - deviation)
            scores.append(score)
        
        return round(sum(scores) / len(scores) * 100, 2)
