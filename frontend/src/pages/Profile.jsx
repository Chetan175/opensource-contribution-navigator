import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { createProfile } from '../api';

function Profile({ setProfileId }) {
    const navigate = useNavigate();
    const [langs, setLangs] = useState('C++, Python, JavaScript');
    const [techs, setTechs] = useState('React, Docker, Git');
    const [concepts, setConcepts] = useState('Networking, Data Structures');
    const [experience, setExperience] = useState('intermediate');

    const handleSubmit = async (e) => {
        e.preventDefault();
        const data = {
            languages: langs.split(',').map(s => s.trim()),
            technologies: techs.split(',').map(s => s.trim()),
            concepts: concepts.split(',').map(s => s.trim()),
            experience
        };
        try {
            const res = await createProfile(data);
            setProfileId(res.user_id);
            navigate('/repository');
        } catch (error) {
            console.error("Error creating profile:", error);
        }
    };

    return (
        <div className="container">
            <h1>Create Your Profile</h1>
            <p className="text-muted" style={{marginBottom: '2rem'}}>Tell us about your skills to find the perfect issue.</p>
            
            <form onSubmit={handleSubmit} className="glass-panel" style={{maxWidth: '600px'}}>
                <label>Programming Languages</label>
                <input className="input-text" value={langs} onChange={e => setLangs(e.target.value)} />

                <label>Technologies</label>
                <input className="input-text" value={techs} onChange={e => setTechs(e.target.value)} />

                <label>Concepts</label>
                <input className="input-text" value={concepts} onChange={e => setConcepts(e.target.value)} />

                <label>Experience Level</label>
                <select className="input-text" value={experience} onChange={e => setExperience(e.target.value)}>
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                </select>

                <button type="submit" className="btn-primary" style={{width: '100%', marginTop: '1rem'}}>
                    Save Profile & Continue
                </button>
            </form>
        </div>
    );
}

export default Profile;
