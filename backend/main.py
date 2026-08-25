import asyncio
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from bson.objectid import ObjectId

import models, database, github_api, rag, recommender

app = FastAPI(title="Open-Source Contribution Navigator API")

# Setup CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Profile endpoint
@app.post("/api/profile")
async def create_profile(profile: models.ProfileCreate, db=Depends(database.get_db)):
    skills = []
    for lang in profile.languages:
        skills.append({"skill": lang, "category": "language"})
    for tech in profile.technologies:
        skills.append({"skill": tech, "category": "technology"})
    for concept in profile.concepts:
        skills.append({"skill": concept, "category": "concept"})
        
    user_doc = {
        "experience": profile.experience,
        "skills": skills
    }
    
    result = await db.users.insert_one(user_doc)
    return {"message": "Profile created", "user_id": str(result.inserted_id)}

# Repository analyze endpoint
@app.post("/api/repositories/analyze")
async def analyze_repo(req: models.RepoAnalyzeRequest, db=Depends(database.get_db)):
    # 1. Fetch Repo
    repo, gh_repo = await github_api.fetch_repo_metadata(db, req.repository_url)
    repo_id_str = str(repo["_id"])
    
    # Index the repository docs into ChromaDB for RAG context
    await asyncio.to_thread(rag.index_repo_docs, gh_repo)
    
    # 2. Fetch Issues
    issue_count = await github_api.fetch_open_issues(db, repo, gh_repo, limit=50)
    
    # 3. Analyze Issues with LLM
    issues = await db.issues.find({"repository_id": repo_id_str}).to_list(length=None)
    sem = asyncio.Semaphore(5)
    
    async def process_issue(issue):
        # Check if already analyzed
        existing_analysis = await db.analyses.find_one({"issue_id": str(issue["_id"])})
        if not existing_analysis:
            async with sem:
                try:
                    analysis_out = await rag.analyze_issue_with_llm(issue["title"], issue.get("body", "") or "", gh_repo.full_name)
                    analysis_doc = {
                        "issue_id": str(issue["_id"]),
                        "issue_type": analysis_out.issue_type,
                        "difficulty": analysis_out.difficulty,
                        "analysis_data": analysis_out.model_dump()
                    }
                    await db.analyses.insert_one(analysis_doc)
                except Exception as e:
                    print(f"Skipping issue {issue['_id']} due to error: {e}")
                    
    tasks = [process_issue(issue) for issue in issues]
    await asyncio.gather(*tasks)
            
    return {"message": "Repository analyzed", "repo_id": repo_id_str, "issues_analyzed": issue_count}

# Recommendations endpoint
@app.post("/api/recommendations")
async def get_recommendations(req: models.RecommendationRequest, db=Depends(database.get_db)):
    try:
        user_id = ObjectId(req.profile_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user ID format")
        
    user = await db.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Extract owner and name from "owner/name" string
    repo_path = req.repository.replace("https://github.com/", "").replace("http://github.com/", "").strip("/")
    try:
        owner, name = repo_path.split("/")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid repository format, should be 'owner/name'")
        
    repo = await db.repositories.find_one({"owner": owner, "name": name})
    if not repo:
        raise HTTPException(status_code=404, detail="Repo not found")
        
    issues = await db.issues.find({"repository_id": str(repo["_id"])}).to_list(length=None)
    
    # Prepare dummy skill objects for compatibility with existing recommender logic
    class DummySkill:
        def __init__(self, skill):
            self.skill = skill
            
    user_skills_dummy = [DummySkill(s["skill"]) for s in user.get("skills", [])]
    user_exp = user.get("experience", "beginner")
    
    results = []
    for issue in issues:
        analysis = await db.analyses.find_one({"issue_id": str(issue["_id"])})
        if not analysis:
            continue
            
        req_skills = analysis.get("analysis_data", {}).get("required_skills", [])
        skill_match = recommender.calculate_skill_match(user_skills_dummy, req_skills)
        readiness = recommender.calculate_readiness(skill_match, analysis.get("difficulty", "medium"), user_exp)
        explanation = recommender.generate_explanation(skill_match, analysis.get("difficulty", "medium"), req_skills, user_skills_dummy)
        
        results.append({
            "issue_id": str(issue["_id"]),
            "title": issue["title"],
            "readiness": readiness,
            "difficulty": analysis.get("difficulty", "medium"),
            "skill_match": skill_match,
            "explanation": explanation,
            "required_skills": req_skills,
            "url": f"{req.repository}/issues/{issue['github_issue_number']}"
        })
        
    # Sort by readiness
    results.sort(key=lambda x: x["readiness"], reverse=True)
    return {"recommendations": results}

# Single issue endpoint
@app.get("/api/issues/{issue_id}")
async def get_issue(issue_id: str, db=Depends(database.get_db)):
    try:
        issue_obj_id = ObjectId(issue_id)
    except Exception:
        # It's possible we are querying by the string representation if it was saved that way, but let's try direct first
        issue = await db.issues.find_one({"_id": issue_id})
        if not issue:
            raise HTTPException(status_code=400, detail="Invalid issue ID format")
            
    issue = await db.issues.find_one({"_id": ObjectId(issue_id)}) if ObjectId.is_valid(issue_id) else await db.issues.find_one({"_id": issue_id})
    
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")
        
    analysis = await db.analyses.find_one({"issue_id": str(issue["_id"])})
    
    # Make issue serializable (remove ObjectId)
    issue["_id"] = str(issue["_id"])
    if analysis:
        analysis["_id"] = str(analysis["_id"])
        
    return {"issue": issue, "analysis": analysis.get("analysis_data") if analysis else None}
