import os
from github import Github
from datetime import datetime

# Initialize GitHub API client
def get_github_client():
    token = os.getenv("GITHUB_TOKEN")
    return Github(token) if token else Github()

# Fetch repository metadata
def fetch_repo_metadata(db, repo_url: str):
    client = get_github_client()
    repo_path = repo_url.replace("https://github.com/", "").replace("http://github.com/", "").strip("/")
    gh_repo = client.get_repo(repo_path)
    
    # Save repo metadata to MongoDB
    repo_doc = {
        "owner": gh_repo.owner.login,
        "name": gh_repo.name,
        "description": gh_repo.description,
        "updated_at": datetime.utcnow()
    }
    
    # Upsert repo
    db.repositories.update_one(
        {"owner": repo_doc["owner"], "name": repo_doc["name"]},
        {"$set": repo_doc},
        upsert=True
    )
    
    repo = db.repositories.find_one({"owner": repo_doc["owner"], "name": repo_doc["name"]})
    return repo, gh_repo

# Fetch open issues
def fetch_open_issues(db, repo, gh_repo, limit=10):
    issues = gh_repo.get_issues(state="open")
    count = 0
    for gh_issue in issues:
        if gh_issue.pull_request:
            continue # Skip PRs
            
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
        db.issues.update_one(
            {"repository_id": str(repo["_id"]), "github_issue_number": gh_issue.number},
            {"$set": issue_doc},
            upsert=True
        )
        count += 1
        if count >= limit:
            break
            
    return count
