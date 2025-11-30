"""
Agent Evaluation System

Evaluates agent performance and output quality:
- CV quality scoring
- Cover letter relevance
- Job match accuracy
- A/B testing support
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass
import json


@dataclass
class EvaluationResult:
    """Result of agent evaluation."""
    agent_name: str
    operation: str
    evaluation_id: str
    scores: Dict[str, float]  # {"quality": 0.85, "relevance": 0.92, ...}
    overall_score: float
    feedback: str
    evaluated_at: datetime
    metadata: Dict[str, Any]


class AgentEvaluator:
    """Evaluates agent outputs for quality and relevance."""
    
    def __init__(self):
        self.evaluations: List[EvaluationResult] = []
    
    def evaluate_cv_quality(
        self,
        cv_content: str,
        job_description: str,
        job_requirements: Dict[str, Any]
    ) -> EvaluationResult:
        """Evaluate CV quality and relevance."""
        scores = {}
        
        # Check structure completeness
        required_sections = ["experience", "education", "skills", "contact"]
        sections_found = sum(1 for section in required_sections if section.lower() in cv_content.lower())
        scores["structure_completeness"] = sections_found / len(required_sections)
        
        # Check keyword relevance
        required_skills = job_requirements.get("required_skills", [])
        if required_skills:
            cv_lower = cv_content.lower()
            matched_skills = sum(1 for skill in required_skills if skill.lower() in cv_lower)
            scores["keyword_relevance"] = matched_skills / len(required_skills)
        else:
            scores["keyword_relevance"] = 0.5
        
        # Check length appropriateness (not too short, not too long)
        word_count = len(cv_content.split())
        if 300 <= word_count <= 800:
            scores["length_appropriateness"] = 1.0
        elif 200 <= word_count < 300 or 800 < word_count <= 1200:
            scores["length_appropriateness"] = 0.7
        else:
            scores["length_appropriateness"] = 0.4
        
        # Check formatting (has bullets, dates, etc.)
        has_bullets = "•" in cv_content or "-" in cv_content or "*" in cv_content
        has_dates = any(char.isdigit() for char in cv_content)
        scores["formatting"] = 0.8 if (has_bullets and has_dates) else 0.4
        
        # Overall score (weighted average)
        overall_score = (
            scores["structure_completeness"] * 0.3 +
            scores["keyword_relevance"] * 0.4 +
            scores["length_appropriateness"] * 0.2 +
            scores["formatting"] * 0.1
        )
        
        # Generate feedback
        feedback_parts = []
        if scores["keyword_relevance"] < 0.6:
            feedback_parts.append("CV could better match job requirements")
        if scores["structure_completeness"] < 0.8:
            feedback_parts.append("CV is missing some standard sections")
        if scores["length_appropriateness"] < 0.7:
            feedback_parts.append("CV length could be optimized")
        if not feedback_parts:
            feedback_parts.append("CV quality is good")
        
        feedback = ". ".join(feedback_parts)
        
        evaluation = EvaluationResult(
            agent_name="cv_tailoring_agent",
            operation="tailor_cv",
            evaluation_id=f"eval_{int(datetime.now().timestamp())}",
            scores=scores,
            overall_score=overall_score,
            feedback=feedback,
            evaluated_at=datetime.now(),
            metadata={
                "cv_length": len(cv_content),
                "job_requirements_count": len(required_skills)
            }
        )
        
        self.evaluations.append(evaluation)
        return evaluation
    
    def evaluate_cover_letter(
        self,
        cover_letter: str,
        job_description: str,
        cv_content: str
    ) -> EvaluationResult:
        """Evaluate cover letter quality and relevance."""
        scores = {}
        
        # Check personalization (mentions company, job title)
        job_lower = job_description.lower()
        cl_lower = cover_letter.lower()
        
        mentions_company = any(word in cl_lower for word in ["company", "organization", "team"])
        mentions_position = any(word in cl_lower for word in ["position", "role", "opportunity"])
        scores["personalization"] = 0.8 if (mentions_company and mentions_position) else 0.4
        
        # Check relevance to job
        job_keywords = self._extract_keywords(job_description)
        cl_keywords = self._extract_keywords(cover_letter)
        common_keywords = set(job_keywords) & set(cl_keywords)
        scores["job_relevance"] = len(common_keywords) / len(job_keywords) if job_keywords else 0.5
        
        # Check alignment with CV
        cv_keywords = self._extract_keywords(cv_content)
        cl_cv_overlap = len(set(cl_keywords) & set(cv_keywords))
        scores["cv_alignment"] = min(1.0, cl_cv_overlap / 10)  # Normalize
        
        # Check length appropriateness
        word_count = len(cover_letter.split())
        if 200 <= word_count <= 400:
            scores["length_appropriateness"] = 1.0
        elif 150 <= word_count < 200 or 400 < word_count <= 600:
            scores["length_appropriateness"] = 0.7
        else:
            scores["length_appropriateness"] = 0.4
        
        # Check structure (has greeting, body, closing)
        has_greeting = any(word in cl_lower for word in ["dear", "hello", "greetings"])
        has_closing = any(word in cl_lower for word in ["sincerely", "regards", "best"])
        scores["structure"] = 0.8 if (has_greeting and has_closing) else 0.4
        
        # Overall score
        overall_score = (
            scores["personalization"] * 0.3 +
            scores["job_relevance"] * 0.3 +
            scores["cv_alignment"] * 0.2 +
            scores["length_appropriateness"] * 0.1 +
            scores["structure"] * 0.1
        )
        
        # Generate feedback
        feedback_parts = []
        if scores["personalization"] < 0.6:
            feedback_parts.append("Cover letter could be more personalized")
        if scores["job_relevance"] < 0.6:
            feedback_parts.append("Cover letter could better address job requirements")
        if not feedback_parts:
            feedback_parts.append("Cover letter quality is good")
        
        feedback = ". ".join(feedback_parts)
        
        evaluation = EvaluationResult(
            agent_name="cover_letter_agent",
            operation="generate_cover_letter",
            evaluation_id=f"eval_{int(datetime.now().timestamp())}",
            scores=scores,
            overall_score=overall_score,
            feedback=feedback,
            evaluated_at=datetime.now(),
            metadata={
                "cover_letter_length": len(cover_letter),
                "job_keywords_count": len(job_keywords)
            }
        )
        
        self.evaluations.append(evaluation)
        return evaluation
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text."""
        # Simple keyword extraction (can be enhanced)
        common_keywords = [
            "experience", "skills", "qualifications", "requirements",
            "responsibilities", "team", "project", "development", "management",
            "analysis", "design", "implementation", "collaboration"
        ]
        
        text_lower = text.lower()
        found_keywords = [kw for kw in common_keywords if kw in text_lower]
        
        return found_keywords
    
    def get_agent_performance(
        self,
        agent_name: str,
        operation: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get performance statistics for an agent."""
        agent_evals = [
            e for e in self.evaluations
            if e.agent_name == agent_name and (not operation or e.operation == operation)
        ]
        
        if not agent_evals:
            return {"error": "No evaluations found"}
        
        avg_score = sum(e.overall_score for e in agent_evals) / len(agent_evals)
        avg_scores = {}
        
        # Average individual scores
        for key in agent_evals[0].scores.keys():
            avg_scores[key] = sum(e.scores.get(key, 0) for e in agent_evals) / len(agent_evals)
        
        return {
            "agent_name": agent_name,
            "operation": operation or "all",
            "total_evaluations": len(agent_evals),
            "average_overall_score": round(avg_score, 3),
            "average_scores": {k: round(v, 3) for k, v in avg_scores.items()},
            "recent_evaluations": [
                {
                    "evaluation_id": e.evaluation_id,
                    "overall_score": e.overall_score,
                    "feedback": e.feedback,
                    "evaluated_at": e.evaluated_at.isoformat()
                }
                for e in agent_evals[-5:]
            ]
        }
    
    def compare_strategies(
        self,
        strategy_a_evaluations: List[EvaluationResult],
        strategy_b_evaluations: List[EvaluationResult]
    ) -> Dict[str, Any]:
        """Compare two strategies (A/B testing)."""
        if not strategy_a_evaluations or not strategy_b_evaluations:
            return {"error": "Need evaluations for both strategies"}
        
        avg_a = sum(e.overall_score for e in strategy_a_evaluations) / len(strategy_a_evaluations)
        avg_b = sum(e.overall_score for e in strategy_b_evaluations) / len(strategy_b_evaluations)
        
        return {
            "strategy_a": {
                "average_score": round(avg_a, 3),
                "sample_size": len(strategy_a_evaluations)
            },
            "strategy_b": {
                "average_score": round(avg_b, 3),
                "sample_size": len(strategy_b_evaluations)
            },
            "winner": "strategy_a" if avg_a > avg_b else "strategy_b",
            "improvement": round(abs(avg_a - avg_b) * 100, 2)
        }


# Global instance
agent_evaluator = AgentEvaluator()

