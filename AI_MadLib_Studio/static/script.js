document.addEventListener('DOMContentLoaded', () => {
    // 0. Theme Toggle & Stars
    const toggleSwitch = document.querySelector('.theme-switch input[type="checkbox"]');
    const currentTheme = localStorage.getItem('theme');
    const starsContainer = document.getElementById('stars-container');

    function createStars() {
        if (!starsContainer) return;
        starsContainer.innerHTML = '';
        for (let i = 0; i < 100; i++) {
            const star = document.createElement('div');
            star.className = 'star';
            const x = Math.random() * 100;
            const y = Math.random() * 100;
            const size = Math.random() * 3;
            const duration = 2 + Math.random() * 3;
            
            star.style.left = `${x}%`;
            star.style.top = `${y}%`;
            star.style.width = `${size}px`;
            star.style.height = `${size}px`;
            star.style.setProperty('--duration', `${duration}s`);
            
            starsContainer.appendChild(star);
        }
    }

    if (currentTheme) {
        document.body.classList.add(currentTheme);
        if (currentTheme === 'night-mode') {
            toggleSwitch.checked = true;
            createStars();
        }
    }

    if (toggleSwitch) {
        toggleSwitch.addEventListener('change', (e) => {
            if (e.target.checked) {
                document.body.classList.add('night-mode');
                localStorage.setItem('theme', 'night-mode');
                createStars();
            } else {
                document.body.classList.remove('night-mode');
                localStorage.setItem('theme', 'light-mode');
                if (starsContainer) starsContainer.innerHTML = '';
            }
        });
    }

    // 1. Random Word Generator
    const randomBtn = document.getElementById('random-btn');
    if (randomBtn) {
        randomBtn.addEventListener('click', () => {
            randomBtn.classList.add('pulse-once');
            fillRandomWords();
            setTimeout(() => randomBtn.classList.remove('pulse-once'), 500);
        });
    }

    // 1.1 Mood Music Logic (Ambient Atmosphere)
    const moodMusicSelect = document.getElementById('mood-music');
    let currentAudio = null;

    const audioMap = {
        'magical': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3', // Example placeholder
        'adventure': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
        'spooky': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3',
        'calm': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3'
    };

    if (moodMusicSelect) {
        moodMusicSelect.addEventListener('change', (e) => {
            const mood = e.target.value;
            if (currentAudio) {
                currentAudio.pause();
                currentAudio = null;
            }
            if (mood !== 'none' && audioMap[mood]) {
                currentAudio = new Audio(audioMap[mood]);
                currentAudio.loop = true;
                currentAudio.volume = 0.3;
                currentAudio.play().catch(err => console.log("Audio play blocked by browser. Click anywhere to start."));
            }
        });
    }

    // 2. Loading Overlay Logic
    const form = document.getElementById('madlib-form');
    const loadingOverlay = document.getElementById('loading-overlay');
    if (form && loadingOverlay) {
        form.addEventListener('submit', () => {
            loadingOverlay.classList.remove('hidden');
        });
    }

    // 3. Voice Narration (Web Speech API)
    const playBtn = document.getElementById('play-btn');
    const pauseBtn = document.getElementById('pause-btn');
    const stopBtn = document.getElementById('stop-btn');
    const voiceRate = document.getElementById('voice-rate');
    
    let synth = window.speechSynthesis;
    let utterance = null;

    if (playBtn) {
        playBtn.addEventListener('click', () => {
            const storyText = document.querySelector('.story-text').innerText;
            const continuationText = document.querySelector('.new-continuation')?.innerText || '';
            const fullTextToRead = storyText + ' ' + continuationText;

            if (synth.paused && utterance) {
                synth.resume();
            } else {
                synth.cancel(); // Stop any current speech
                utterance = new SpeechSynthesisUtterance(fullTextToRead);
                utterance.rate = voiceRate ? parseFloat(voiceRate.value) : 1.0;
                utterance.pitch = 1.0;
                
                // Add active state to play button
                playBtn.classList.add('btn-primary');
                utterance.onend = () => playBtn.classList.remove('btn-primary');
                
                synth.speak(utterance);
            }
        });
    }

    if (pauseBtn) {
        pauseBtn.addEventListener('click', () => {
            if (synth.speaking) {
                synth.pause();
            }
        });
    }

    if (stopBtn) {
        stopBtn.addEventListener('click', () => {
            synth.cancel();
            playBtn.classList.remove('btn-primary');
        });
    }

    // 4. Grammar Tutor Interactions & Pronunciation
    window.pronounce = (word) => {
        const utterance = new SpeechSynthesisUtterance(word);
        utterance.rate = 0.9;
        window.speechSynthesis.speak(utterance);
    };

    window.showTutorPopup = (element) => {
        const word = element.getAttribute('data-word');
        const type = element.getAttribute('data-type');
        
        // 1. Show the popup above the word
        document.querySelectorAll('.tutor-popup').forEach(p => p.remove());
        const popup = document.createElement('div');
        popup.className = 'tutor-popup';
        popup.innerHTML = `<strong>${type}</strong><br>Click to ask why!`;
        element.appendChild(popup);
        setTimeout(() => popup.remove(), 2000);

        // 2. Trigger the Tutor Explanation Section at the bottom
        askTutor(`Why is '${word}' a ${type.toLowerCase()}?`, word, type);
    };

    // Grammar word click listener (delegated)
    document.addEventListener('click', (e) => {
        const grammarWord = e.target.closest('.grammar-word');
        if (grammarWord && !e.target.closest('.pronounce-btn')) {
            showTutorPopup(grammarWord);
        }
    });

    const tutorResponseBox = document.getElementById('tutor-response-box');
    const tutorText = document.getElementById('tutor-text');
    const childQuestionInput = document.getElementById('child-question');
    const askBtn = document.getElementById('ask-btn');

    if (askBtn) {
        askBtn.addEventListener('click', () => {
            const question = childQuestionInput.value.trim();
            if (question) {
                askTutor(question);
            }
        });
    }

    function askTutor(question, word = '', type = '') {
        // Show a "thinking" message
        tutorText.innerText = "Let me think...";
        tutorResponseBox.classList.remove('hidden');

        fetch('/ask_question', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question, word, type })
        })
        .then(res => res.json())
        .then(data => {
            tutorText.innerHTML = data.answer;
            tutorResponseBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });
    }

    // 5. Mini Quiz Logic
    const quizOptions = document.querySelectorAll('.quiz-option-btn');
    const quizFeedback = document.getElementById('quiz-feedback');
    const feedbackText = document.getElementById('feedback-text');

    quizOptions.forEach(btn => {
        btn.addEventListener('click', () => {
            const isCorrect = btn.innerText === btn.getAttribute('data-correct');
            quizFeedback.classList.remove('hidden', 'correct-feedback', 'incorrect-feedback');
            
            if (isCorrect) {
                feedbackText.innerHTML = '<strong><i class="fas fa-check-circle"></i> Correct!</strong> You are a grammar superstar!';
                quizFeedback.classList.add('correct-feedback');
                btn.style.background = '#27ae60';
                btn.style.color = 'white';
            } else {
                feedbackText.innerHTML = '<strong><i class="fas fa-times-circle"></i> Not quite!</strong> Try again, you can do it!';
                quizFeedback.classList.add('incorrect-feedback');
                btn.style.background = '#d63031';
                btn.style.color = 'white';
            }
        });
    });

    // 7. Save Story to Storybook
    const saveStoryBtn = document.getElementById('save-story-btn');
    if (saveStoryBtn) {
        saveStoryBtn.addEventListener('click', () => {
            const storyText = document.querySelector('.story-text').innerText;
            const continuationText = document.querySelector('.new-continuation')?.innerText || '';
            const fullStory = (storyText + ' ' + continuationText).trim();
            const date = new Date().toLocaleString();

            const storyData = {
                id: Date.now(),
                story: fullStory,
                date: date
            };

            // Save to localStorage for persistence in this demo
            let savedStories = JSON.parse(localStorage.getItem('my_storybook') || '[]');
            savedStories.unshift(storyData);
            localStorage.setItem('my_storybook', JSON.stringify(savedStories));

            // NEW: Save to Firebase Firestore if available
            if (window.saveStoryToFirebase) {
                window.saveStoryToFirebase(fullStory, 'Anonymous', 'General')
                    .then(() => console.log('Story synced to Firebase'))
                    .catch(err => console.error('Firebase sync failed:', err));
            }

            const originalHTML = saveStoryBtn.innerHTML;
            saveStoryBtn.innerHTML = '<i class="fas fa-check"></i> Saved!';
            saveStoryBtn.classList.replace('btn-secondary', 'btn-primary');
            setTimeout(() => {
                saveStoryBtn.innerHTML = originalHTML;
                saveStoryBtn.classList.replace('btn-primary', 'btn-secondary');
            }, 2000);
        });
    }

    // Storybook List rendering
    const storybookList = document.getElementById('storybook-list');
    if (storybookList) {
        // First load from localStorage for speed
        const savedStories = JSON.parse(localStorage.getItem('my_storybook') || '[]');
        if (savedStories.length > 0) {
            renderStorybook(savedStories);
        }

        // Then sync from Firebase if available
        if (window.getStoriesFromFirebase) {
            window.getStoriesFromFirebase()
                .then(firebaseStories => {
                    if (firebaseStories.length > 0) {
                        // Merge or replace with Firebase data
                        const combinedStories = firebaseStories.map(s => ({
                            id: s.id,
                            story: s.story,
                            date: s.timestamp ? s.timestamp.toDate().toLocaleString() : 'Recently'
                        }));
                        renderStorybook(combinedStories);
                    }
                })
                .catch(err => console.error('Error fetching from Firebase:', err));
        }
    }

    function renderStorybook(stories) {
        storybookList.innerHTML = stories.map(s => `
            <div class="storybook-item section-card">
                <p class="story-date"><i class="far fa-calendar-alt"></i> ${s.date}</p>
                <p class="story-preview">${s.story}</p>
                <button class="btn btn-small btn-secondary delete-story" onclick="deleteStory('${s.id}')"><i class="fas fa-trash"></i></button>
            </div>
        `).join('');
    }

    window.deleteStory = (id) => {
        // Delete from Firebase if it's a Firestore ID (string)
        if (typeof id === 'string' && window.deleteStoryFromFirebase) {
            window.deleteStoryFromFirebase(id)
                .then(() => location.reload())
                .catch(err => console.error('Error deleting from Firebase:', err));
        } else {
            // Otherwise it's a localStorage ID (number)
            let savedStories = JSON.parse(localStorage.getItem('my_storybook') || '[]');
            savedStories = savedStories.filter(s => s.id != id);
            localStorage.setItem('my_storybook', JSON.stringify(savedStories));
            location.reload();
        }
    };

    // 8. Copy & Download Utilities
    const copyBtn = document.getElementById('copy-btn');
    if (copyBtn) {
        copyBtn.addEventListener('click', () => {
            const storyText = document.querySelector('.story-text').innerText;
            const continuationText = document.querySelector('.new-continuation')?.innerText || '';
            const fullText = storyText + '\n\n' + continuationText;

            navigator.clipboard.writeText(fullText.trim()).then(() => {
                const originalHTML = copyBtn.innerHTML;
                copyBtn.innerHTML = '<i class="fas fa-check"></i> Copied!';
                copyBtn.classList.replace('btn-secondary', 'btn-primary');
                setTimeout(() => {
                    copyBtn.innerHTML = originalHTML;
                    copyBtn.classList.replace('btn-primary', 'btn-secondary');
                }, 2000);
            });
        });
    }

    const downloadBtn = document.getElementById('download-btn');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', () => {
            const storyText = document.querySelector('.story-text').innerText;
            const continuationText = document.querySelector('.new-continuation')?.innerText || '';
            const fullText = storyText + '\n\n' + continuationText;
            
            const blob = new Blob([fullText.trim()], { type: 'text/plain' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'my-ai-story-lesson.txt';
            a.click();
            window.URL.revokeObjectURL(url);
        });
    }
});

// Helper function for random words
function fillRandomWords() {
    const names = ['Oliver', 'Luna', 'Felix', 'Zara', 'Milo', 'Eara', 'Jasper', 'Nova', 'Aria', 'Leo'];
    const roles = [
        'a space explorer', 'a brave knight', 'a clever detective', 'a magical wizard', 
        'a friendly robot', 'a mysterious ninja', 'a curious scientist', 'a dragon rider',
        'a time traveler', 'a deep-sea diver', 'a jungle adventurer', 'a forest fairy'
    ];
    const actions = [
        'discovering secrets', 'flying high', 'fighting monsters', 'solving puzzles', 
        'casting spells', 'racing rockets', 'building machines', 'saving the world',
        'finding treasure', 'talking to animals', 'exploring Mars', 'painting rainbows'
    ];
    const feelings = [
        'brave', 'excited', 'curious', 'shimmering', 'invisible', 'super fast', 
        'magical', 'unbeatable', 'determined', 'joyful', 'wondering', 'mighty'
    ];
    const adventures = [
        'The Floating Island', 'A Secret Cave', 'The Galactic Core', 'A Haunted Castle', 
        'The Underwater City', 'A Hidden Valley', 'Future Tokyo', 'The Candy Kingdom',
        'The Dinosaur Age', 'A Giant Treehouse', 'The North Pole', 'A Magic Library'
    ];
    const genres = ['Funny', 'Horror', 'Sci-Fi', 'Adventure', 'Romance', 'Mystery'];

    document.getElementById('name').value = names[Math.floor(Math.random() * names.length)];
    document.getElementById('noun').value = roles[Math.floor(Math.random() * roles.length)];
    document.getElementById('verb').value = actions[Math.floor(Math.random() * actions.length)];
    document.getElementById('adjective').value = feelings[Math.floor(Math.random() * feelings.length)];
    document.getElementById('place').value = adventures[Math.floor(Math.random() * adventures.length)];
    document.getElementById('genre').value = genres[Math.floor(Math.random() * genres.length)];
}
