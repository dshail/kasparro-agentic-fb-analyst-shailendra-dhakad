import json
from typing import Dict, List

class PlannerAgent:
    def __init__(self, config: Dict):
        self.config = config

    def parse_query(self, user_query: str) -> List[Dict]:
        """
        Parse user query and generate task plan
        """
        # Simple rule-based planning (can be enhanced with LLM)
        task_plan = []

        # Always start with data loading
        task_plan.append({
            "task_id": "T1",
            "description": "Load and summarize dataset",
            "agent": "data_agent",
            "dependencies": [],
            "required_inputs": ["data_path"],
            "expected_output": "data_summary"
        })

        # Check query intent
        if "roas" in user_query.lower() or "drop" in user_query.lower():
            task_plan.append({
                "task_id": "T2",
                "description": "Generate hypotheses for ROAS changes",
                "agent": "insight_agent",
                "dependencies": ["T1"],
                "required_inputs": ["data_summary"],
                "expected_output": "hypotheses"
            })

            task_plan.append({
                "task_id": "T3",
                "description": "Validate hypotheses quantitatively",
                "agent": "evaluator",
                "dependencies": ["T2"],
                "required_inputs": ["hypotheses", "data_summary"],
                "expected_output": "validated_insights"
            })

        if "creative" in user_query.lower() or "ctr" in user_query.lower():
            task_plan.append({
                "task_id": "T4",
                "description": "Generate creative recommendations",
                "agent": "creative_generator",
                "dependencies": ["T1"],
                "required_inputs": ["data_summary", "insights"],
                "expected_output": "creative_recommendations"
            })

        return task_plan

    def reflect(self, completed_tasks: List[Dict], confidence_scores: List[float]) -> bool:
        """
        Reflect on completed tasks and decide if retry is needed
        """
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        return avg_confidence >= self.config.get('confidence_min', 0.6)
