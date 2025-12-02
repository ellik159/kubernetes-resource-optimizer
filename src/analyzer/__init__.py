"""
Resource usage analyzer for Kubernetes pods
"""
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from kubernetes import client, config
from kubernetes.client.rest import ApiException

logger = logging.getLogger(__name__)


class ResourceAnalyzer:
    """Analyzes resource usage for Kubernetes pods"""
    
    def __init__(self, kubeconfig: Optional[str] = None, context: Optional[str] = None):
        """
        Initialize analyzer with k8s config
        
        Args:
            kubeconfig: Path to kubeconfig file
            context: Kubernetes context to use
        """
        try:
            if kubeconfig:
                config.load_kube_config(config_file=kubeconfig, context=context)
            else:
                # Try in-cluster config first, then local kubeconfig
                try:
                    config.load_incluster_config()
                except:
                    config.load_kube_config(context=context)
            
            self.v1 = client.CoreV1Api()
            self.custom_api = client.CustomObjectsApi()
            self.apps_v1 = client.AppsV1Api()
        except Exception as e:
            logger.error(f"Failed to initialize k8s client: {e}")
            raise
    
    def get_pods(self, namespace: str = "default") -> List[Any]:
        """Get all pods in namespace"""
        try:
            pods = self.v1.list_namespaced_pod(namespace=namespace)
            return pods.items
        except ApiException as e:
            logger.error(f"Error fetching pods: {e}")
            return []
    
    def get_pod_metrics(self, namespace: str = "default") -> Dict[str, Dict]:
        """
        Get current resource metrics for pods
        
        Returns dict with pod name as key and metrics as value
        """
        metrics = {}
        
        try:
            # Get metrics from metrics API
            pod_metrics = self.custom_api.list_namespaced_custom_object(
                group="metrics.k8s.io",
                version="v1beta1",
                namespace=namespace,
                plural="pods"
            )
            
            for pod in pod_metrics.get('items', []):
                pod_name = pod['metadata']['name']
                containers_metrics = {}
                
                for container in pod.get('containers', []):
                    container_name = container['name']
                    usage = container.get('usage', {})
                    
                    containers_metrics[container_name] = {
                        'cpu': self._parse_cpu(usage.get('cpu', '0')),
                        'memory': self._parse_memory(usage.get('memory', '0'))
                    }
                
                metrics[pod_name] = {
                    'timestamp': pod['timestamp'],
                    'containers': containers_metrics
                }
        
        except ApiException as e:
            if e.status == 404:
                logger.warning("Metrics API not available - is metrics-server installed?")
            else:
                logger.error(f"Error fetching pod metrics: {e}")
        
        return metrics
    
    def analyze_pod_resources(self, namespace: str = "default", days: int = 7) -> Dict[str, Any]:
        """
        Analyze resource usage for pods in namespace
        
        Args:
            namespace: K8s namespace to analyze
            days: Number of days to look back (not fully implemented yet)
        
        Returns:
            Dict with analysis results
        """
        pods = self.get_pods(namespace)
        current_metrics = self.get_pod_metrics(namespace)
        
        analysis_results = {
            'namespace': namespace,
            'timestamp': datetime.utcnow().isoformat(),
            'pods': []
        }
        
        for pod in pods:
            pod_name = pod.metadata.name
            pod_status = pod.status.phase
            
            # Skip non-running pods
            if pod_status not in ['Running', 'Pending']:
                continue
            
            pod_analysis = {
                'name': pod_name,
                'status': pod_status,
                'node': pod.spec.node_name,
                'containers': []
            }
            
            # Analyze each container
            for container in pod.spec.containers:
                container_name = container.name
                
                # Get resource requests/limits
                resources = container.resources
                requests = resources.requests or {}
                limits = resources.limits or {}
                
                # Get current usage
                current_usage = {}
                if pod_name in current_metrics:
                    container_metrics = current_metrics[pod_name]['containers'].get(container_name, {})
                    current_usage = {
                        'cpu': container_metrics.get('cpu', 0),
                        'memory': container_metrics.get('memory', 0)
                    }
                
                container_analysis = {
                    'name': container_name,
                    'image': container.image,
                    'requests': {
                        'cpu': self._parse_cpu(requests.get('cpu', '0')),
                        'memory': self._parse_memory(requests.get('memory', '0'))
                    },
                    'limits': {
                        'cpu': self._parse_cpu(limits.get('cpu', '0')),
                        'memory': self._parse_memory(limits.get('memory', '0'))
                    },
                    'current_usage': current_usage
                }
                
                pod_analysis['containers'].append(container_analysis)
            
            analysis_results['pods'].append(pod_analysis)
        
        return analysis_results
    
    def _parse_cpu(self, cpu_str: str) -> float:
        """Parse CPU string to millicores"""
        if not cpu_str:
            return 0.0
        
        cpu_str = str(cpu_str)
        
        if cpu_str.endswith('m'):
            return float(cpu_str[:-1])
        elif cpu_str.endswith('n'):
            # nanocores to millicores
            return float(cpu_str[:-1]) / 1000000
        else:
            # cores to millicores
            return float(cpu_str) * 1000
    
    def _parse_memory(self, mem_str: str) -> int:
        """Parse memory string to bytes"""
        if not mem_str:
            return 0
        
        mem_str = str(mem_str)
        
        # Handle different units
        units = {
            'Ki': 1024,
            'Mi': 1024 ** 2,
            'Gi': 1024 ** 3,
            'Ti': 1024 ** 4,
            'K': 1000,
            'M': 1000 ** 2,
            'G': 1000 ** 3,
            'T': 1000 ** 4,
        }
        
        for unit, multiplier in units.items():
            if mem_str.endswith(unit):
                return int(float(mem_str[:-len(unit)]) * multiplier)
        
        # No unit means bytes
        return int(mem_str)
    
    def get_node_capacity(self) -> Dict[str, Dict]:
        """Get capacity and allocatable resources for all nodes"""
        nodes_capacity = {}
        
        try:
            nodes = self.v1.list_node()
            
            for node in nodes.items:
                node_name = node.metadata.name
                capacity = node.status.capacity
                allocatable = node.status.allocatable
                
                nodes_capacity[node_name] = {
                    'capacity': {
                        'cpu': self._parse_cpu(capacity.get('cpu', '0')),
                        'memory': self._parse_memory(capacity.get('memory', '0'))
                    },
                    'allocatable': {
                        'cpu': self._parse_cpu(allocatable.get('cpu', '0')),
                        'memory': self._parse_memory(allocatable.get('memory', '0'))
                    }
                }
        
        except ApiException as e:
            logger.error(f"Error fetching node capacity: {e}")
        
        return nodes_capacity
