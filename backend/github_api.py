import os
import asyncio
from github import Github
from datetime import datetime

# Initialize GitHub API client
def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    return Github(token) if token else Github()

# Fetch repository metadata
async def fetch_repo_metadata(db, repo_url: str):
    client = get_github_client()
    repo_path = repo_url.replace("https://github.com/", "").replace("http://github.com/", "").strip("/")
    gh_repo = await asyncio.to_thread(client.get_repo, repo_path)
    
    # Save repo metadata to MongoDB
    repo_doc = {
        "owner": gh_repo.owner.login,
        "name": gh_repo.name,
        "description": gh_repo.description,
        "updated_at": datetime.utcnow()
    }
    
    # Upsert repo
    await db.repositories.update_one(
        {"owner": repo_doc["owner"], "name": repo_doc["name"]},
        {"$set": repo_doc},
        upsert=True
    )
    
    repo = await db.repositories.find_one({"owner": repo_doc["owner"], "name": repo_doc["name"]})
    return repo, gh_repo

# Fetch open issues
async def fetch_open_issues(db, repo, gh_repo, limit=10):
    def _fetch():
        issues = gh_repo.get_issues(state="open")
        out = []
        for gh_issue in issues:
            if gh_issue.pull_request:
                continue
            out.append(gh_issue)
            if len(out) >= limit:
                break
        return out

    issue_list = await asyncio.to_thread(_fetch)
    
    count = 0
    for gh_issue in issue_list:
        issue_doc = {
            "repository_id": str(repo["_id"]),
            "github_issue_number": gh_issue.number,
            "title": gh_issue.title,
            "body": gh_issue.body,
            "state": gh_issue.state,
            "labels": [l.name for l in gh_issue.labels],
            "updated_at": datetime.utcnow()
        }
        
        # Upsert issue
        await db.issues.update_one(
            {"repository_id": str(repo["_id"]), "github_issue_number": gh_issue.number},
            {"$set": issue_doc},
            upsert=True
        )
        count += 1
            
    return count
