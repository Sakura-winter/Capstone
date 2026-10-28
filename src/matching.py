def calculate_skill_coverage(required_skills, resume_skills):
    """
    Calculate the proportion of the required skills found in a resume.

    This is a simple baseline, not an AI predection.
    """
    required = {skill.strip().lower() for skill in required_skills}
    candidate = {skill.strip().lower() for skill in resume_skills}

    if not required:
        return 0.0, []

    if not candidate:
        return 0.0, missing

    matched = sorted(required & candidate)
    missing = sorted(required - candidate)

    coverage = len(matched) / len(required) * 100
    return round(coverage, 2), missing, matched

if __name__ == "__main__":
    job_skills = ["Python", "Machine Learning", "Data Analysis"]
    resume_skills = ["Python", "Data Analysis", "SQL"]

    score, missing, matched = calculate_skill_coverage(job_skills, resume_skills)
    print(f"Skill coverage: {score}%")
    print(f"Missing skills: {missing}")
    print(f"Matched skills: {matched}")