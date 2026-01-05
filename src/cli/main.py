"""
CLI interface
"""
import click
import json

@click.group()
def cli():
    """K8s Resource Optimizer CLI"""
    pass

@cli.command()
@click.option('-n', '--namespace', default='default')
def analyze(namespace):
    """Analyze resources"""
    from src.analyzer import ResourceAnalyzer
    
    analyzer = ResourceAnalyzer()
    results = analyzer.analyze_pod_resources(namespace)
    click.echo(json.dumps(results, indent=2))

@cli.command()
@click.option('-n', '--namespace', default='default')
def recommend(namespace):
    """Generate recommendations"""
    from src.analyzer import ResourceAnalyzer
    from src.optimizer import ResourceOptimizer
    
    analyzer = ResourceAnalyzer()
    optimizer = ResourceOptimizer()
    
    analysis = analyzer.analyze_pod_resources(namespace)
    recommendations = optimizer.generate_recommendations(analysis)
    click.echo(json.dumps(recommendations, indent=2))

if __name__ == '__main__':
    cli()
