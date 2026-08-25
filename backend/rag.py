import os
import asyncio
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from pydantic import BaseModel, Field
from typing import List

# Setup LLM and Embeddings
def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-3.6-flash", 
        temperature=0, 
        google_api_key=os.getenv("GEMINI_API_KEY")
    )

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=os.getenv("GEMINI_API_KEY")
    )

# Pydantic schema for structured LLM output
class IssueAnalysisOutput(BaseModel):
    issue_type: str = Field(description="Bug, feature, docs, etc.")
    component: str = Field(description="The component affected (e.g. networking)")
    technologies: List[str] = Field(description="List of technologies mentioned")
    concepts: List[str] = Field(description="List of technical concepts")
    difficulty: str = Field(description="Easy, Medium, Hard")
    required_skills: List[str] = Field(description="Skills required to solve this")
    likely_files: List[str] = Field(description="Likely files or paths affected")

# Analyze issue using LLM
async def analyze_issue_with_llm(issue_title: str, issue_body: str, repo_full_name: str) -> IssueAnalysisOutput:
    llm = get_llm()
    structured_llm = llm.with_structured_output(IssueAnalysisOutput)
    
    # Fetch RAG Context
    embeddings = get_embeddings()
    vectorstore = Chroma(embedding_function=embeddings, persist_directory="./chroma_db")
    query = f"{issue_title}\n{issue_body}"
    docs = await asyncio.to_thread(vectorstore.similarity_search, query, k=2, filter={"repo": repo_full_name})
    context = "\n".join([doc.page_content for doc in docs])
    
    prompt = f"Analyze this GitHub issue:\nTitle: {issue_title}\nBody: {issue_body}\n\nRepository Context:\n{context}"
    try:
        return await structured_llm.ainvoke(prompt)
    except Exception as e:
        print(f"LLM Error: {e}")
        # Fallback for local testing
        return IssueAnalysisOutput(
            issue_type="unknown", component="general", technologies=[], concepts=[],
            difficulty="medium", required_skills=[], likely_files=[]
        )

# Simple RAG document ingestion for repo
def index_repo_docs(gh_repo):
    embeddings = get_embeddings()
    vectorstore = Chroma(embedding_function=embeddings, persist_directory="./chroma_db")
    try:
        readme = gh_repo.get_readme().decoded_content.decode('utf-8')
        doc = Document(page_content=readme, metadata={"source": "README", "repo": gh_repo.full_name})
        vectorstore.add_documents([doc])
    except Exception:
        pass # Ignore if no README
    return vectorstore
