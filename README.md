# ATS Resume Tailor & Keyword Map

An AI-powered resume optimization platform that analyzes resumes against job descriptions to score ATS compatibility, identify keyword gaps, and generate targeted, actionable improvements.

Built as a production-style Streamlit application with a modular service architecture, strict schema validation, and testable AI integrations.

---

## Features

- **ATS Compatibility Scoring**
  - Evaluates resumes on ATS fit, clarity, impact, and formatting
- **Keyword Gap Analysis**
  - Identifies matched, missing, and low-confidence keywords based on the job description
- **Structured Resume Feedback**
  - Provides top fixes with clear *why* and *how* explanations
- **Bullet Rewrite Engine**
  - Generates 3 controlled rewrite versions (Concise, Balanced, Impact) per bullet
  - Includes before/after diff visualization for transparency
- **Multi-format Resume Support**
  - Supports PDF, DOCX, and TXT uploads
- **Demo Mode**
  - Runs fully offline using a sample JSON output (no API key required)
- **Testable Architecture**
  - Service-layer separation, schema validation, and mocked AI clients with pytest


---

## How It Works

1. Upload a resume (PDF / DOCX / TXT)
2. Paste a job description
3. The system:
   - Extracts resume text and bullet points
   - Evaluates ATS alignment and keyword coverage
   - Generates structured fixes and rewritten bullets
4. Results are displayed with scores, keyword maps, and diff-based rewrites

---



