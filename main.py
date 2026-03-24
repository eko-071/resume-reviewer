import json
from reviewer import review_resume

SAMPLE_RESUME = """
John Doe
johndoe@email.com | linkedin.com/in/johndoe

Objective
Looking for a software engineering job.

Experience
ABC Company — Developer (2021 - 2023)
- Worked on the backend
- Fixed bugs
- Attended meetings

Education
B.Sc Computer Science, XYZ University, 2021

Skills
Python, JavaScript
"""


def main():
    print("Sending resume to LLM for review...\n")

    try:
        result = review_resume(SAMPLE_RESUME)
    except ValueError as e:
        print(f"Error: {e}")
        return

    print(f"Overall Score : {result.overall_score} / 100")
    print(f"Grade         : {result.grade}")
    print(f"Strength      : {result.strength_level.value}")
    print(f"\nRecruiter says:\n  {result.recruiter_verdict}")

    print("\nSection Scores:")
    for s in result.section_scores:
        print(f"  {s.section_name:<20} {s.score}/10 — {s.feedback}")

    print(f"\nTop Strengths  : {', '.join(result.top_strengths)}")
    print(f"Critical Gaps  : {', '.join(result.critical_gaps)}")
    print(f"Quick Wins     : {', '.join(result.quick_wins)}")
    print(f"\nATS Score      : {result.ats_analysis.ats_score}/100")
    print(f"Missing Keywords: {', '.join(result.ats_analysis.missing_keywords)}")
    if result.ats_analysis.formatting_issues:
        print(f"Formatting Issues: {', '.join(result.ats_analysis.formatting_issues)}")

    if result.rewrite_hints:
        print("\nRewrite Hints:")
        for hint in result.rewrite_hints:
            print(f"  - {hint}")

    print("\nFull JSON output:")
    print(json.dumps(result.model_dump(), indent=2))


if __name__ == "__main__":
    main()