import { useState, useEffect } from 'react';
import { getRecommendations } from '../api';
import { CheckCircle, AlertTriangle, ExternalLink } from 'lucide-react';


function Recommendations({ profileId, repoUrl }) {
    const [issues, setIssues] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (profileId && repoUrl) {
            getRecommendations(repoUrl, profileId).then(res => {
                setIssues(res.recommendations);
                setLoading(false);
            }).catch(err => {
                console.error(err);
                setLoading(false);
            });
        }
    }, [profileId, repoUrl]);

    if (loading) {
        return <div className="container"><h2>Loading recommendations...</h2></div>;
    }

    return (
        <div className="container">
            <h1>Recommended Issues</h1>
            <p className="text-muted" style={{marginBottom: '2rem'}}>
                Based on your skills and the issues in {repoUrl}.
            </p>
            
            <div className="grid">
                {issues.map(issue => (
                    <div key={issue.issue_id} className="glass-panel" style={{display: 'flex', flexDirection: 'column'}}>
                        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start'}}>
                            <h3 style={{marginBottom: '8px', lineHeight: '1.4'}}>{issue.title}</h3>
                            <a href={issue.url} target="_blank" rel="noreferrer" style={{color: 'var(--accent)'}}>
                                <ExternalLink size={20}/>
                            </a>
                        </div>
                        
                        <div style={{marginBottom: '16px'}}>
                            <div className="badge">Readiness: {issue.readiness}%</div>
                            <div className="badge">Difficulty: {issue.difficulty}</div>
                            <div className="badge" style={{background: 'rgba(16, 185, 129, 0.2)', color: '#6ee7b7'}}>
                                Match: {issue.skill_match.toFixed(0)}%
                            </div>
                        </div>

                        <div style={{flexGrow: 1, padding: '16px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px'}}>
                            <h4 style={{marginTop: 0, marginBottom: '8px', fontSize: '0.9rem', color: 'var(--text-muted)'}}>
                                WHY THIS ISSUE?
                            </h4>
                            <p style={{fontSize: '0.9rem', margin: 0, lineHeight: '1.5'}}>
                                {issue.explanation}
                            </p>
                        </div>
                        
                        <div style={{marginTop: '16px'}}>
                            <h4 style={{fontSize: '0.9rem', color: 'var(--text-muted)', marginBottom: '8px'}}>REQUIRED KNOWLEDGE</h4>
                            <div style={{display: 'flex', flexWrap: 'wrap', gap: '8px'}}>
                                {issue.required_skills.map((skill, i) => (
                                    <span key={i} style={{fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '4px'}}>
                                        <CheckCircle size={14} color="var(--success)"/> {skill}
                                    </span>
                                ))}
                                {issue.required_skills.length === 0 && <span style={{fontSize: '0.8rem'}}>None specified</span>}
                            </div>
                        </div>
                    </div>
                ))}
            </div>
            {issues.length === 0 && <p>No suitable issues found.</p>}
        </div>
    );
}

export default Recommendations;
