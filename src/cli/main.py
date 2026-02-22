"""
CLI interface
"""
import click
import json

@click.group()
@click.version_option(version="0.3.1")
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

@cli.command()
@click.option('-n', '--namespace', default='default')
@click.option('-o', '--output', default='report.json')
def report(namespace, output):
    """Generate optimization report"""
    from src.analyzer import ResourceAnalyzer
    from src.optimizer import ResourceOptimizer
    from src.utils.report import ReportGenerator
    
    analyzer = ResourceAnalyzer()
    optimizer = ResourceOptimizer()
    generator = ReportGenerator()
    
    analysis = analyzer.analyze_pod_resources(namespace)
    recommendations = optimizer.generate_recommendations(analysis)
    
    report_data = generator.generate_json_report(analysis, recommendations)
    
    with open(output, 'w') as f:
        json.dump(report_data, f, indent=2)
    
    click.echo(f"Report saved to {output}")
