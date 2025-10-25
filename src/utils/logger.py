import json
import os
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

def convert_numpy(obj):
    """Recursively convert NumPy/Pandas types to native Python types."""
    import numpy as np
    if isinstance(obj, dict):
        return {k: convert_numpy(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy(v) for v in obj]
    elif isinstance(obj, np.generic):
        return obj.item()
    elif hasattr(obj, 'tolist'):
        return obj.tolist()
    else:
        return obj

class AgentLogger:
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"run_{self.current_run_id}.json"
        self.logs = {
            "run_id": self.current_run_id,
            "timestamp": datetime.now().isoformat(),
            "agents": []
        }

    def log_agent(self, agent_name: str, input_data: Any, output_data: Any, metadata: Dict = None):
        """Log agent execution"""
        log_entry = {
            "agent": agent_name,
            "timestamp": datetime.now().isoformat(),
            "input": str(input_data)[:500],  # Truncate for readability
            "output": output_data if isinstance(output_data, (dict, list)) else str(output_data)[:500],
            "metadata": metadata or {}
        }
        self.logs["agents"].append(log_entry)

    def save(self):
        """Save logs to file (handles numpy objects)"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(convert_numpy(self.logs), f, indent=2)
        print(f"✓ Logs saved to {self.log_file}")

    def get_run_id(self):
        return self.current_run_id
