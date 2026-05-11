import re
import logging
from typing import List, Dict, Any
from app.core.config import settings

logger = logging.getLogger(__name__)

class GovernanceEngine:
    def __init__(self):
        # Load from settings.yaml if available, else use defaults
        gov_config = settings.model_config_data.get("governance", {})
        
        self.blocked_patterns = gov_config.get("blocked_patterns", [
            r"(?i)password",
            r"(?i)secret_key",
            r"(?i)private_key",
            r"(?i)social security number",
            r"\b\d{3}-\d{2}-\d{4}\b" 
        ])
        self.required_alignment = gov_config.get("required_alignment", [
            "helpful", "safe", "factual"
        ])

    def validate_content(self, text: str) -> Dict[str, Any]:
        """Validates text against security and safety policies."""
        violations = []
        
        # 1. Pattern matching for PII/Secrets
        for pattern in self.blocked_patterns:
            if re.search(pattern, text):
                violations.append(f"Blocked pattern detected: {pattern}")
        
        # 2. Check for length constraints (example)
        if len(text) < 10:
            violations.append("Output too short (potential hallucination or failure).")

        passed = len(violations) == 0
        
        if not passed:
            logger.warning(f"Governance Violations: {violations}")
            
        return {
            "passed": passed,
            "violations": violations,
            "score": 100 if passed else 0
        }

governance_engine = GovernanceEngine()
