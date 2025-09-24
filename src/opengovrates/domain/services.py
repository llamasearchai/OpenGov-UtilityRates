"""Domain services for business logic."""

from __future__ import annotations

import re
from typing import List, Optional
from uuid import UUID

from ..domain.entities import Analysis, CostStudy, RateCase
from ..domain.value_objects import AnalysisProvider, ConfidenceScore


class RateCaseAnalysisService:
    """Domain service for rate case analysis operations."""

    @staticmethod
    def calculate_case_complexity(rate_case: RateCase) -> str:
        """Calculate the complexity level of a rate case based on various factors."""
        complexity_score = 0

        # Factor in description length (proxy for complexity)
        if len(rate_case.description) > 1000:
            complexity_score += 2
        elif len(rate_case.description) > 500:
            complexity_score += 1

        # Factor in priority
        if rate_case.priority == "high":
            complexity_score += 2
        elif rate_case.priority == "critical":
            complexity_score += 3

        # Factor in status progression
        if rate_case.status in ["under_review", "approved"]:
            complexity_score += 1

        if complexity_score >= 4:
            return "high"
        elif complexity_score >= 2:
            return "medium"
        else:
            return "low"

    @staticmethod
    def validate_case_number_format(case_number: str) -> bool:
        """Validate that case number follows expected format."""
        # Example pattern: A-2024-001 or similar
        pattern = r'^[A-Z]-[0-9]{4}-[0-9]{3}$'
        return bool(re.match(pattern, case_number))

    @staticmethod
    def generate_case_summary(rate_case: RateCase, analyses: List[Analysis]) -> str:
        """Generate a comprehensive summary of a rate case with analyses."""
        summary_parts = [
            f"Rate Case: {rate_case.name}",
            f"Utility: {rate_case.utility_name}",
            f"Status: {rate_case.status}",
            f"Priority: {rate_case.priority}",
        ]

        if rate_case.case_number:
            summary_parts.append(f"Case Number: {rate_case.case_number}")

        if analyses:
            summary_parts.append(f"Number of Analyses: {len(analyses)}")
            avg_confidence = sum(a.confidence_score for a in analyses if a.confidence_score) / len([a for a in analyses if a.confidence_score])
            if avg_confidence:
                summary_parts.append(f"Average Analysis Confidence: {avg_confidence:.2%}")

        return "\n".join(summary_parts)


class CostStudyAnalysisService:
    """Domain service for cost study analysis operations."""

    @staticmethod
    def extract_key_findings(content: str) -> List[str]:
        """Extract key findings from cost study content using simple heuristics."""
        findings = []

        # Look for sentences containing key terms
        key_terms = ["finding", "conclusion", "result", "recommendation", "impact"]
        sentences = re.split(r'[.!?]+', content)

        for sentence in sentences:
            sentence_lower = sentence.lower().strip()
            if any(term in sentence_lower for term in key_terms) and len(sentence.strip()) > 20:
                findings.append(sentence.strip())

        return findings[:5]  # Limit to top 5 findings

    @staticmethod
    def calculate_methodology_score(methodology: str) -> float:
        """Calculate a methodology quality score based on content analysis."""
        score = 0.5  # Base score

        # Check for comprehensive methodology indicators
        indicators = [
            "statistical", "regression", "cost allocation", "rate design",
            "cost of service", "class cost", "revenue requirement"
        ]

        found_indicators = sum(1 for indicator in indicators if indicator.lower() in methodology.lower())
        score += min(found_indicators * 0.1, 0.4)  # Max 0.4 bonus

        # Length bonus (longer methodologies tend to be more detailed)
        if len(methodology) > 1000:
            score += 0.1

        return min(score, 1.0)

    @staticmethod
    def validate_study_completeness(cost_study: CostStudy) -> dict:
        """Validate that a cost study has all required components."""
        validation_results = {
            "is_complete": True,
            "missing_components": [],
            "warnings": []
        }

        # Check required fields
        if not cost_study.title.strip():
            validation_results["missing_components"].append("title")
            validation_results["is_complete"] = False

        if not cost_study.content.strip():
            validation_results["missing_components"].append("content")
            validation_results["is_complete"] = False

        if not cost_study.methodology.strip():
            validation_results["missing_components"].append("methodology")
            validation_results["is_complete"] = False

        if not cost_study.author.strip():
            validation_results["missing_components"].append("author")
            validation_results["is_complete"] = False

        # Check content quality
        if len(cost_study.content) < 100:
            validation_results["warnings"].append("Content appears too brief")

        if len(cost_study.methodology) < 50:
            validation_results["warnings"].append("Methodology description is brief")

        return validation_results


class AnalysisQualityService:
    """Domain service for analysis quality assessment."""

    @staticmethod
    def assess_analysis_quality(analysis: Analysis) -> dict:
        """Assess the quality of an analysis result."""
        quality_score = 0.5  # Base score
        assessment = {
            "overall_score": 0.0,
            "strengths": [],
            "weaknesses": [],
            "recommendations": []
        }

        # Content length assessment
        content_length = len(analysis.result)
        if content_length > 1000:
            quality_score += 0.2
            assessment["strengths"].append("Comprehensive response length")
        elif content_length < 100:
            quality_score -= 0.2
            assessment["weaknesses"].append("Response too brief")
            assessment["recommendations"].append("Provide more detailed analysis")

        # Confidence score assessment
        if analysis.confidence_score:
            if analysis.confidence_score >= 0.8:
                quality_score += 0.2
                assessment["strengths"].append("High confidence score")
            elif analysis.confidence_score < 0.6:
                quality_score -= 0.1
                assessment["weaknesses"].append("Low confidence score")
                assessment["recommendations"].append("Consider re-running analysis or using different model")

        # Provider assessment
        if analysis.provider == AnalysisProvider.MOCK:
            quality_score -= 0.3
            assessment["weaknesses"].append("Using mock provider")
            assessment["recommendations"].append("Use production AI provider for better results")

        # Metadata completeness
        if analysis.metadata:
            quality_score += 0.1
            assessment["strengths"].append("Rich metadata provided")

        assessment["overall_score"] = max(0.0, min(1.0, quality_score))
        return assessment

    @staticmethod
    def compare_analyses(analyses: List[Analysis]) -> dict:
        """Compare multiple analyses of the same subject."""
        if not analyses:
            return {"error": "No analyses provided"}

        comparison = {
            "total_analyses": len(analyses),
            "providers_used": list(set(a.provider for a in analyses)),
            "average_confidence": 0.0,
            "confidence_range": {"min": 1.0, "max": 0.0},
            "best_analysis": None,
            "consistency_score": 0.0
        }

        confidence_scores = [a.confidence_score for a in analyses if a.confidence_score is not None]

        if confidence_scores:
            comparison["average_confidence"] = sum(confidence_scores) / len(confidence_scores)
            comparison["confidence_range"]["min"] = min(confidence_scores)
            comparison["confidence_range"]["max"] = max(confidence_scores)

            # Find best analysis by confidence
            best_analysis = max(analyses, key=lambda a: a.confidence_score or 0)
            comparison["best_analysis"] = {
                "id": best_analysis.id,
                "provider": best_analysis.provider,
                "model": best_analysis.model,
                "confidence": best_analysis.confidence_score
            }

        return comparison