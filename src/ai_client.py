import json
from typing import Any, Dict, Optional

from openai import OpenAI

# Strict schema for your app's expected output
RESULT_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        "scores": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "ats_fit": {"type": "integer", "minimum": 0, "maximum": 100},
                "clarity": {"type": "integer", "minimum": 0, "maximum": 100},
                "impact": {"type": "integer", "minimum": 0, "maximum": 100},
                "formatting": {"type": "integer", "minimum": 0, "maximum": 100},
            },
            "required": ["ats_fit", "clarity", "impact", "formatting"],
        },
        "top_fixes": {
            "type": "array",
            "minItems": 5,
            "maxItems": 5,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "title": {"type": "string"},
                    "why_it_matters": {"type": "string"},
                    "how_to_fix": {"type": "string"},
                },
                "required": ["title", "why_it_matters", "how_to_fix"],
            },
        },
        "keyword_map": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "matched": {"type": "array", "items": {"type": "string"}},
                "missing": {"type": "array", "items": {"type": "string"}},
                "low_confidence": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["matched", "missing", "low_confidence"],
        },
        "bullet_rewrites": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "properties": {
                    "original": {"type": "string"},
                    "rewrites": {
                        "type": "array",
                        "minItems": 3,
                        "maxItems": 3,
                        "items": {
                            "type": "object",
                            "additionalProperties": False,
                            "properties": {
                                "version_name": {"type": "string"},
                                "rewrite": {"type": "string"},
                                "suggested_metrics": {"type": "array", "items": {"type": "string"}},
                                "keywords_added": {"type": "array", "items": {"type": "string"}},
                            },
                            "required": ["version_name", "rewrite", "suggested_metrics", "keywords_added"],
                        },
                    },
                },
                "required": ["original", "rewrites"],
            },
        },
        "ats_tailored_summary": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "headline": {"type": "string"},
                "core_skills_to_emphasize": {"type": "array", "items": {"type": "string"}},
                "projects_or_experience_to_move_up": {"type": "array", "items": {"type": "string"}},
                "sections_to_add_or_adjust": {"type": "array", "items": {"type": "string"}},
            },
            "required": [
                "headline",
                "core_skills_to_emphasize",
                "projects_or_experience_to_move_up",
                "sections_to_add_or_adjust",
            ],
        },
    },
    "required": ["scores", "top_fixes", "keyword_map", "bullet_rewrites", "ats_tailored_summary"],
}


def call_llm_json(
    prompt: str,
    api_key: str,
    model: str = "gpt-4o-mini",
    temperature: float = 0.2,
    client: Optional[OpenAI] = None,
) -> Dict[str, Any]:
    """
    Enforces schema adherence using Structured Outputs (strict JSON schema).
    client is injectable for tests; if None, constructs OpenAI(api_key=...).
    """
    if client is None:
        client = OpenAI(api_key=api_key)

    # Responses API with Structured Outputs (strict schema)
    resp = client.responses.create(
        model=model,
        input=prompt,
        temperature=temperature,
        text={
            "format": {
                "type": "json_schema",
                "name": "resume_ats_result",
                "schema": RESULT_SCHEMA,
                "strict": True,
            }
        },
    )

    # `output_text` is a helper that returns the final text content.
    # With json_schema formatting, this will be a JSON string matching RESULT_SCHEMA.
    return json.loads(resp.output_text)
