"""
JSON Exporter Module

Exports SOS report analysis data to JSON format.
"""

import json
from pathlib import Path
from typing import Dict


class JSONExporter:
    """Exports analysis data to JSON format."""

    def __init__(self, data: Dict, output_path: str):
        """
        Initialize the JSON exporter.

        Args:
            data: Complete analysis data dictionary
            output_path: Path where JSON file will be saved
        """
        self.data = data
        self.output_path = Path(output_path)

    def export(self):
        """Export data to JSON file."""
        # Ensure output directory exists
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, default=str)

        print(f"JSON export saved to: {self.output_path.absolute()}")

    def get_json_string(self) -> str:
        """
        Get JSON data as a string.

        Returns:
            JSON-formatted string
        """
        return json.dumps(self.data, indent=2, default=str)
