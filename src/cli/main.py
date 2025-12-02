"""
CLI for K8s resource optimizer
TODO: refactor this file, it's getting a bit long
"""
import click
import json
import sys
import logging
from typing import Optional
from pathlib import Path

from src.analyzer import ResourceAnalyzer
from src.optimizer import ResourceOptimizer, BinPackingOptimizer
from src.utils.config import load_config
from src.utils.report import ReportGenerator

# Setup logging - TODO: make this configurable
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# debug flag - left over from testing
DEBUG_MODE = False


@click.group()
@click.version_option(version="0.3.1")
def cli():
    """K8s Resource Optimizer CLI"""
    pass


@cli.command()
@click.option('-n', '--namespace', default='default', help='Kubernetes namespace')
@click.option('-d', '--days', default=7, help='Days to analyze')
@click.option('-o', '--output', type=click.Path(), help='Output file (JSON)')
def analyze(namespace: str, days: int, output: Optional[str]):
    """Analyze resource usage for namespace"""
    try:
        click.echo(f"🔍 Analyzing namespace: {namespace}")
        
        config = load_config()
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        
        results = analyzer.analyze_pod_resources(namespace=namespace, days=days)
        
        if output:
            with open(output, 'w') as f:
                json.dump(results, f, indent=2)
            click.echo(f"✅ Results saved to {output}")
        else:
            click.echo(json.dumps(results, indent=2))
        
        # Summary
        pod_count = len(results['pods'])
        click.echo(f"\n📊 Summary: Analyzed {pod_count} pods in namespace '{namespace}'")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('-n', '--namespace', default='default', help='Kubernetes namespace')
@click.option('-m', '--margin', default=0.2, help='Safety margin (default 0.2 = 20%)')
@click.option('-o', '--output', type=click.Path(), help='Output file (JSON)')
def recommend(namespace: str, margin: float, output: Optional[str]):
    """Generate resource recommendations"""
    try:
        click.echo(f"💡 Generating recommendations for: {namespace}")
        
        config = load_config()
        
        # Analyze
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        analysis = analyzer.analyze_pod_resources(namespace=namespace)
        
        # Optimize
        optimizer = ResourceOptimizer(safety_margin=margin)
        recommendations = optimizer.generate_recommendations(analysis)
        
        if output:
            with open(output, 'w') as f:
                json.dump(recommendations, f, indent=2)
            click.echo(f"✅ Recommendations saved to {output}")
        else:
            # Print summary
            click.echo("\n📋 Recommendations:")
            for pod in recommendations['pods']:
                click.echo(f"\nPod: {pod['name']}")
                for container in pod['containers']:
                    click.echo(f"  Container: {container['name']}")
                    
                    current_cpu = container['current']['requests']['cpu']
                    rec_cpu = container['recommended']['requests']['cpu']
                    current_mem = container['current']['requests']['memory']
                    rec_mem = container['recommended']['requests']['memory']
                    
                    click.echo(f"    CPU: {current_cpu}m -> {rec_cpu}m")
                    click.echo(f"    Memory: {current_mem / 1024 / 1024:.0f}Mi -> {rec_mem / 1024 / 1024:.0f}Mi")
                    
                    savings = container.get('savings', {})
                    monthly = savings.get('monthly', 0)
                    if monthly > 0:
                        click.echo(f"    💰 Estimated savings: ${monthly:.2f}/month")
    
    except Exception as e:
        logger.error(f"Recommendation failed: {e}")
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('-n', '--namespace', default='default', help='Kubernetes namespace')
@click.option('--bin-packing/--no-bin-packing', default=True, help='Enable bin packing optimization')
@click.option('-o', '--output', type=click.Path(), help='Output file (JSON)')
def optimize(namespace: str, bin_packing: bool, output: Optional[str]):
    """Run full optimization"""
    try:
        click.echo(f"⚡ Running optimization for: {namespace}")
        
        config = load_config()
        
        # Analyze
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        analysis = analyzer.analyze_pod_resources(namespace=namespace)
        
        # Optimize
        optimizer = ResourceOptimizer(
            safety_margin=config.get('optimizer', {}).get('safety_margin', 0.2)
        )
        recommendations = optimizer.generate_recommendations(analysis)
        
        result = {
            'namespace': namespace,
            'recommendations': recommendations
        }
        
        # Bin packing
        if bin_packing:
            click.echo("📦 Running bin packing optimization...")
            nodes = analyzer.get_node_capacity()
            bin_optimizer = BinPackingOptimizer(
                target_utilization=config.get('optimizer', {}).get('target_utilization', 0.8)
            )
            
            placement = bin_optimizer.optimize_placement(analysis['pods'], nodes)
            result['bin_packing'] = placement
            
            click.echo(f"   Optimization score: {placement['optimization_score']}")
        
        if output:
            with open(output, 'w') as f:
                json.dump(result, f, indent=2)
            click.echo(f"✅ Results saved to {output}")
        else:
            click.echo(json.dumps(result, indent=2))
    
    except Exception as e:
        logger.error(f"Optimization failed: {e}")
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('-n', '--namespace', default='default', help='Kubernetes namespace')
@click.option('-o', '--output', default='report.html', help='Output file')
@click.option('-f', '--format', type=click.Choice(['html', 'json']), default='html', help='Report format')
def report(namespace: str, output: str, format: str):
    """Generate optimization report"""
    try:
        click.echo(f"📄 Generating {format.upper()} report for: {namespace}")
        
        config = load_config()
        
        # Analyze and optimize
        analyzer = ResourceAnalyzer(
            kubeconfig=config.get('kubernetes', {}).get('kubeconfig'),
            context=config.get('kubernetes', {}).get('context')
        )
        analysis = analyzer.analyze_pod_resources(namespace=namespace)
        
        optimizer = ResourceOptimizer(
            safety_margin=config.get('optimizer', {}).get('safety_margin', 0.2)
        )
        recommendations = optimizer.generate_recommendations(analysis)
        
        # Generate report
        generator = ReportGenerator()
        
        if format == 'html':
            report_content = generator.generate_html_report(analysis, recommendations)
            with open(output, 'w') as f:
                f.write(report_content)
        else:
            report_content = generator.generate_json_report(analysis, recommendations)
            with open(output, 'w') as f:
                json.dump(report_content, f, indent=2)
        
        click.echo(f"✅ Report saved to {output}")
    
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        click.echo(f"❌ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def version():
    """Show version information"""
    click.echo("K8s Resource Optimizer v0.3.1")
    click.echo("Author: Mario Perez")


if __name__ == '__main__':
    cli()
