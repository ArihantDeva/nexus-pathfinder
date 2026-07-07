from __future__ import annotations

from app.models import TokenRouteDecision


class TokenRouter:
    def classify(
        self,
        task_type: str,
        semantic_complexity: float | None = None,
        accuracy_requirement: float | None = None,
        tokens: int = 800,
        sensitivity: float | None = None,
        abstraction: float | None = None,
    ) -> TokenRouteDecision:
        if semantic_complexity is None:
            semantic_complexity = abstraction if abstraction is not None else 0.5
        if accuracy_requirement is None:
            accuracy_requirement = sensitivity if sensitivity is not None else 0.5
        score = round((0.45 * semantic_complexity) + (0.55 * accuracy_requirement), 3)
        remote = score >= 0.65
        route_target = "fireworks_llama_3_3_70b_mock" if remote else "local_llama_3_8b_mock"
        model_label = "Fireworks Llama 3.3 70B mock" if remote else "Local Llama 3 8B mock"
        estimated_cost = round(tokens * 0.000002, 4) if remote else 0.0
        avoided_tokens = 0 if remote else tokens
        reason = (
            f"Score {score:.3f} meets remote threshold for higher accuracy work."
            if remote else
            f"Score {score:.3f} stays below remote threshold, so mock local inference is sufficient."
        )
        return TokenRouteDecision(
            task_type=task_type,
            score=score,
            route_target=route_target,
            model_label=model_label,
            estimated_tokens=tokens,
            avoided_tokens=avoided_tokens,
            estimated_cost_usd=estimated_cost,
            reason=reason,
        )
