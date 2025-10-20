"""HTML report generator."""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any
from jinja2 import Environment, PackageLoader, select_autoescape


def write_html(result: Dict[str, Any], path: Path) -> None:
    """Write findings to HTML file."""
    # Set up Jinja2 environment
    env = Environment(
        loader=PackageLoader("agentic_sentrykit.reporters", "templates"),
        autoescape=select_autoescape(['html', 'xml'])
    )
    
    # Add custom filter for JSON formatting
    env.filters['tojson'] = json.dumps
    
    # Load template
    template = env.get_template("report.html.j2")
    
    # Add timestamp
    result["timestamp"] = datetime.now().isoformat()
    
    # Render template
    html_content = template.render(**result)
    
    # Write to file
    with open(path, "w", encoding="utf-8") as f:
        f.write(html_content)
