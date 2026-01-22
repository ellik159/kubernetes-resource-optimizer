"""
Report generation
"""
import json

class ReportGenerator:
    def generate_json_report(self, analysis, recommendations):
        """Generate JSON report"""
        return {
            'analysis': analysis,
            'recommendations': recommendations,
            'summary': {
                'pods_analyzed': len(analysis.get('pods', [])),
                'containers_analyzed': sum(
                    len(pod.get('containers', [])) 
                    for pod in analysis.get('pods', [])
                )
            }
        }
    
    def generate_html_report(self, analysis, recommendations):
        """Generate HTML report (basic)"""
        html = """
        <html>
        <head><title>K8s Resource Optimization Report</title></head>
        <body>
            <h1>K8s Resource Optimization Report</h1>
            <p>Pods analyzed: {}</p>
        </body>
        </html>
        """.format(len(analysis.get('pods', [])))
        return html
