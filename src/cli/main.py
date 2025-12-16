"""
CLI interface
"""
import click

@click.group()
def cli():
    """K8s Resource Optimizer CLI"""
    pass

@cli.command()
def analyze():
    """Analyze resources"""
    click.echo("Analyzing...")

if __name__ == '__main__':
    cli()
