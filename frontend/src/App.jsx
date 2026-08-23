import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Profile from './pages/Profile';
import Repository from './pages/Repository';
import Recommendations from './pages/Recommendations';

function App() {
    const [profileId, setProfileId] = useState(null);
    const [repoUrl, setRepoUrl] = useState('');

    return (
        <Router>
            <div style={{minHeight: '100vh'}}>
                <nav style={{background: 'rgba(15, 23, 42, 0.9)', padding: '16px 24px', borderBottom: '1px solid var(--border)'}}>
                    <div style={{maxWidth: '1200px', margin: '0 auto', display: 'flex', alignItems: 'center'}}>
                        <strong style={{fontSize: '1.2rem', background: 'linear-gradient(to right, #60a5fa, #a78bfa)', WebkitBackgroundClip: 'text', color: 'transparent'}}>
                            Contribution Navigator
                        </strong>
                    </div>
                </nav>
                <Routes>
                    <Route path="/" element={<Profile setProfileId={setProfileId} />} />
                    <Route 
                        path="/repository" 
                        element={profileId ? <Repository setRepoUrl={setRepoUrl} /> : <Navigate to="/" />} 
                    />
                    <Route 
                        path="/recommendations" 
                        element={repoUrl ? <Recommendations profileId={profileId} repoUrl={repoUrl} /> : <Navigate to="/repository" />} 
                    />
                </Routes>
            </div>
        </Router>
    );
}

export default App;
