import os
from dotenv import load_dotenv
load_dotenv(".env")
from backend import github_api, database, rag

db = database.get_db()
print("Fetching repo...")
repo, gh_repo = github_api.fetch_repo_metadata(db, "containers/podman")
print(f"Repo fetched: {repo['name']}")

print("Fetching issues...")
count = github_api.fetch_open_issues(db, repo, gh_repo, limit=2)
print(f"Issues fetched: {count}")

issues = list(db.issues.find({"repository_id": str(repo["_id"])}))
for issue in issues[:2]:
    print(f"Analyzing issue {issue['github_issue_number']}...")
    try:
        analysis = rag.analyze_issue_with_llm(issue["title"], issue.get("body", "") or "")
        print(f"Analysis complete: {analysis.issue_type}")
    except Exception as e:
        print(f"Error: {e}")
print("Done!")
