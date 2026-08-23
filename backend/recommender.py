# Calculate simple overlap score
def calculate_skill_match(user_skills, required_skills):
    req_clean = [req.lower().strip() for req in required_skills if req and req.strip()]
    if not req_clean:
        return 0.0
    
    user_skill_names = [s.skill.lower().strip() for s in user_skills if s.skill and s.skill.strip()]
    if not user_skill_names:
        return 0.0
        
    matched = 0
    for req in req_clean:
        # Check for partial match either way
        if any(req in u_skill or u_skill in req for u_skill in user_skill_names):
            matched += 1
            
    return (matched / len(req_clean)) * 100.0

# Calculate readiness score deterministically
def calculate_readiness(skill_match: float, difficulty: str, user_experience: str = "beginner"):
    exp = user_experience.lower()
    
    # Easy is always 100 for everyone. Medium and Hard scale with experience.
    if exp == "expert":
        difficulty_scores = {"easy": 100.0, "medium": 95.0, "hard": 85.0}
    elif exp == "intermediate":
        difficulty_scores = {"easy": 100.0, "medium": 85.0, "hard": 65.0}
    else: # beginner or unstated
        difficulty_scores = {"easy": 100.0, "medium": 60.0, "hard": 40.0}
        
    diff_score = difficulty_scores.get(difficulty.lower(), 70.0)
    
    # Weighted average: 60% skills, 40% difficulty context
    readiness = (0.6 * skill_match) + (0.4 * diff_score)
    return round(min(readiness, 100.0), 2)

# Generate simple explanation
def generate_explanation(skill_match, difficulty, required_skills, user_skills):
    user_skill_names = [s.skill.lower() for s in user_skills]
    missing = [req for req in required_skills if req.lower() not in user_skill_names]
    
    explanation = f"This issue is rated as {difficulty}. Your skill match is {skill_match:.1f}%. "
    if missing:
        explanation += f"You might need to learn: {', '.join(missing)}."
    else:
        explanation += "You have all the required skills."
    return explanation
