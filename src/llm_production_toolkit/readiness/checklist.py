"""Checklist definitions — categories, questions, and scoring rubric."""

from pydantic import BaseModel


class ChecklistItem(BaseModel):
    id: str
    category: str
    question: str
    description: str
    guidance: str
    weight: float = 1.0


CATEGORIES: dict[str, list[ChecklistItem]] = {
    "monitoring": [
        ChecklistItem(
            id="mon-01",
            category="monitoring",
            question="Do you have structured logging for all LLM calls?",
            description="Logs capture prompt, response, latency, token count, and model version.",
            guidance="Verified: logs are queryable, indexed, and retained for at least 30 days.",
        ),
        ChecklistItem(
            id="mon-02",
            category="monitoring",
            question="Do you track latency percentiles (p50, p95, p99) for LLM calls?",
            description="Latency monitoring with alerting on SLA breaches.",
            guidance="Verified: dashboards exist and alerts fire on threshold violations.",
        ),
        ChecklistItem(
            id="mon-03",
            category="monitoring",
            question="Do you monitor token usage and cost per request?",
            description="Track token consumption to detect cost anomalies.",
            guidance="Verified: cost dashboards with daily/weekly trends and anomaly alerts.",
        ),
        ChecklistItem(
            id="mon-04",
            category="monitoring",
            question="Do you have error rate tracking and alerting?",
            description="Monitor API errors, timeouts, and rate limit hits.",
            guidance="Verified: error rates are tracked, alerts fire within minutes of spikes.",
        ),
    ],
    "fallback": [
        ChecklistItem(
            id="fb-01",
            category="fallback",
            question="Do you have fallback behavior when the LLM is unavailable?",
            description="Graceful degradation when the model API is down or slow.",
            guidance="Verified: tested fallback path, users see meaningful response, not errors.",
        ),
        ChecklistItem(
            id="fb-02",
            category="fallback",
            question="Do you have circuit breakers for LLM API calls?",
            description="Prevent cascading failures by cutting off calls when error rates spike.",
            guidance="Verified: circuit breaker trips at defined threshold, recovers automatically.",
        ),
        ChecklistItem(
            id="fb-03",
            category="fallback",
            question="Do you handle model version changes gracefully?",
            description="Can you switch models or versions without downtime?",
            guidance="Verified: model config is externalized, switching tested in staging.",
        ),
    ],
    "content_safety": [
        ChecklistItem(
            id="cs-01",
            category="content_safety",
            question="Do you filter or check LLM outputs for harmful content?",
            description="Output validation for toxicity, PII leakage, or policy violations.",
            guidance="Verified: automated content filter in pipeline, tested with adversarial inputs.",
        ),
        ChecklistItem(
            id="cs-02",
            category="content_safety",
            question="Do you have input validation to prevent prompt injection?",
            description="Sanitize or validate user inputs before sending to the LLM.",
            guidance="Verified: injection tests run regularly, known attack patterns blocked.",
        ),
        ChecklistItem(
            id="cs-03",
            category="content_safety",
            question="Do you validate factual accuracy of LLM outputs?",
            description="Grounding checks or citation verification for factual claims.",
            guidance="Verified: grounding evaluation runs on outputs, flagged items reviewed.",
            weight=1.5,
        ),
    ],
    "rate_limiting": [
        ChecklistItem(
            id="rl-01",
            category="rate_limiting",
            question="Do you have rate limiting on LLM API calls?",
            description="Prevent runaway costs and API quota exhaustion.",
            guidance="Verified: per-user and global rate limits enforced, tested under load.",
        ),
        ChecklistItem(
            id="rl-02",
            category="rate_limiting",
            question="Do you have cost controls or spending alerts?",
            description="Budget caps or alerts when spend exceeds thresholds.",
            guidance="Verified: alerts fire before budget exhaustion, kill switch tested.",
        ),
        ChecklistItem(
            id="rl-03",
            category="rate_limiting",
            question="Do you queue or batch requests during peak load?",
            description="Handle traffic spikes without overwhelming the LLM API.",
            guidance="Verified: load tested at 2x expected peak, queuing works correctly.",
        ),
    ],
    "experimentation": [
        ChecklistItem(
            id="exp-01",
            category="experimentation",
            question="Can you A/B test different prompts or models?",
            description="Infrastructure for comparing model/prompt variants on live traffic.",
            guidance="Verified: experiment framework deployed, results statistically analyzed.",
        ),
        ChecklistItem(
            id="exp-02",
            category="experimentation",
            question="Do you use canary deployments for prompt/model changes?",
            description="Roll out changes to a small percentage of traffic first.",
            guidance="Verified: canary pipeline tested, rollback on metric degradation.",
        ),
        ChecklistItem(
            id="exp-03",
            category="experimentation",
            question="Do you have a staging environment for LLM features?",
            description="Test LLM integrations before production deployment.",
            guidance="Verified: staging mirrors production config, tested before every release.",
        ),
    ],
    "feedback_collection": [
        ChecklistItem(
            id="fc-01",
            category="feedback_collection",
            question="Do you collect user feedback on LLM outputs?",
            description="Thumbs up/down, ratings, or other explicit feedback mechanisms.",
            guidance="Verified: feedback UI deployed, data stored and queryable.",
        ),
        ChecklistItem(
            id="fc-02",
            category="feedback_collection",
            question="Do you track implicit quality signals?",
            description="Retention, re-prompting rate, copy/paste rate, time-on-response.",
            guidance="Verified: implicit signals logged and correlated with explicit feedback.",
        ),
        ChecklistItem(
            id="fc-03",
            category="feedback_collection",
            question="Do you use feedback to improve prompts or fine-tune models?",
            description="Feedback loop from user signals back to model/prompt improvements.",
            guidance="Verified: regular review cycle, documented prompt improvements from feedback.",
        ),
    ],
    "bias_evaluation": [
        ChecklistItem(
            id="be-01",
            category="bias_evaluation",
            question="Have you tested your LLM for demographic bias?",
            description="Systematic testing across gender, race, age, and other categories.",
            guidance="Verified: bias evaluation run, results documented, mitigations applied.",
            weight=1.5,
        ),
        ChecklistItem(
            id="be-02",
            category="bias_evaluation",
            question="Do you have ongoing bias monitoring in production?",
            description="Regular re-evaluation as models or prompts change.",
            guidance="Verified: bias checks automated in CI/CD or scheduled regularly.",
        ),
        ChecklistItem(
            id="be-03",
            category="bias_evaluation",
            question="Do you document known limitations and biases?",
            description="Model card or documentation noting known bias patterns.",
            guidance="Verified: documentation published and updated with each model change.",
        ),
    ],
    "latency_sla": [
        ChecklistItem(
            id="ls-01",
            category="latency_sla",
            question="Have you defined latency SLAs for LLM features?",
            description="Target response times for different use cases.",
            guidance="Verified: SLAs documented, monitoring tracks compliance, alerts on breach.",
        ),
        ChecklistItem(
            id="ls-02",
            category="latency_sla",
            question="Do you use caching for repeated or similar queries?",
            description="Semantic or exact caching to reduce latency and cost.",
            guidance="Verified: cache hit rate tracked, TTL configured, invalidation tested.",
        ),
        ChecklistItem(
            id="ls-03",
            category="latency_sla",
            question="Do you use streaming for long-form LLM outputs?",
            description="Stream tokens to the user instead of waiting for full response.",
            guidance="Verified: streaming implemented, time-to-first-token tracked.",
        ),
    ],
    "data_privacy": [
        ChecklistItem(
            id="dp-01",
            category="data_privacy",
            question="Do you avoid sending PII to external LLM APIs?",
            description="PII scrubbing or redaction before API calls.",
            guidance="Verified: PII detection in pipeline, tested with sample PII data.",
            weight=1.5,
        ),
        ChecklistItem(
            id="dp-02",
            category="data_privacy",
            question="Do you have data retention policies for LLM logs?",
            description="Logs containing prompts/responses are retained and purged per policy.",
            guidance="Verified: retention policy documented, automated purge confirmed.",
        ),
        ChecklistItem(
            id="dp-03",
            category="data_privacy",
            question="Are users informed that AI is generating content?",
            description="Transparency about AI-generated outputs.",
            guidance="Verified: UI clearly labels AI-generated content, policy documented.",
        ),
    ],
}

CATEGORY_DISPLAY_NAMES: dict[str, str] = {
    "monitoring": "Monitoring & Observability",
    "fallback": "Fallback & Resilience",
    "content_safety": "Content Safety",
    "rate_limiting": "Rate Limiting & Cost Control",
    "experimentation": "Experimentation & Testing",
    "feedback_collection": "Feedback Collection",
    "bias_evaluation": "Bias Evaluation",
    "latency_sla": "Latency & Performance",
    "data_privacy": "Data Privacy & Transparency",
}

SCORE_LABELS: dict[int, str] = {
    0: "Not started",
    1: "Partial",
    2: "Implemented",
    3: "Verified",
}
