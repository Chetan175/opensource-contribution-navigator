import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { analyzeRepository } from '../api';

function Repository({ setRepoUrl }) {
    const navigate = useNavigate();
    const [url, setUrl] = useState('containers/podman');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            await analyzeRepository(url);
            setRepoUrl(url);
            navigate('/recommendations');
        } catch (error) {
            console.error("Error analyzing repo:", error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container">
            <h1>Analyze Repository</h1>
            <p className="text-muted" style={{marginBottom: '2rem'}}>Enter a GitHub repository to analyze its issues and documentation.</p>
            
            <form onSubmit={handleSubmit} className="glass-panel" style={{maxWidth: '600px'}}>
                <label>Repository (owner/name)</label>
                <input 
                    className="input-text" 
                    value={url} 
                    onChange={e => setUrl(e.target.value)} 
                    placeholder="e.g. containers/podman"
                />

                <button type="submit" className="btn-primary" style={{width: '100%', marginTop: '1rem'}} disabled={loading}>
                    {loading ? 'Analyzing... (this may take a minute)' : 'Analyze Issues'}
                </button>
            </form>
        </div>
    );
}

export default Repository;
