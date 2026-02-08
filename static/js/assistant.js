let isListening = false;
let commandCount = 0;
let commandHistory = [];

// Update status
function updateStatus(text, subtext = '', badge = 'secondary') {
    document.getElementById('statusText').textContent = text;
    document.getElementById('statusSubtext').textContent = subtext;
    document.getElementById('statusBadge').className = `badge bg-${badge}`;
    document.getElementById('statusBadge').textContent = text;
}

// Start listening for voice
async function startListening() {
    if (isListening) return;
    
    isListening = true;
    const micButton = document.getElementById('micButton');
    const voiceAnimation = document.getElementById('voiceAnimation');
    
    // Visual feedback
    micButton.classList.add('listening');
    voiceAnimation.classList.add('active');
    updateStatus('Listening...', 'Speak now', 'primary');
    
    // Play listening sound
    playSound('listeningSound');
    
    try {
        const response = await fetch('/listen', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Play success sound
            playSound('successSound');
            
            // Show what was heard
            updateStatus('Processing...', `You said: "${data.text}"`, 'info');
            
            // Add to history
            addToHistory(data.text, data.response);
            
            // Display response
            displayResponse(data.response);
            
            // Speak response
            speakText(data.response.speak);
            
            // Update status
            setTimeout(() => {
                updateStatus('Ready', 'Click the microphone to speak', 'success');
            }, 2000);
        } else {
            updateStatus('Error', data.error, 'danger');
            setTimeout(() => {
                updateStatus('Ready', 'Click the microphone to try again', 'secondary');
            }, 3000);
        }
    } catch (error) {
        console.error('Error:', error);
        updateStatus('Error', 'Failed to process voice input', 'danger');
        setTimeout(() => {
            updateStatus('Ready', 'Click the microphone to try again', 'secondary');
        }, 3000);
    } finally {
        isListening = false;
        micButton.classList.remove('listening');
        voiceAnimation.classList.remove('active');
    }
}

// Send text command
async function sendTextCommand(text) {
    if (!text || text.trim() === '') return;
    
    updateStatus('Processing...', `Command: "${text}"`, 'info');
    
    try {
        const response = await fetch('/command', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });
        
        const data = await response.json();
        
        if (data.success) {
            addToHistory(data.text, data.response);
            displayResponse(data.response);
            speakText(data.response.speak);
            updateStatus('Ready', 'Command processed successfully', 'success');
        } else {
            updateStatus('Error', data.error, 'danger');
        }
    } catch (error) {
        console.error('Error:', error);
        updateStatus('Error', 'Failed to process command', 'danger');
    }
}

// Send text input
function sendTextInput() {
    const input = document.getElementById('textInput');
    const text = input.value.trim();
    
    if (text) {
        sendTextCommand(text);
        input.value = '';
    }
}

// Handle Enter key in text input
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendTextInput();
    }
}

// Speak text using TTS
async function speakText(text) {
    try {
        await fetch('/speak', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });
    } catch (error) {
        console.error('TTS Error:', error);
    }
}

// Display response
function displayResponse(response) {
    const container = document.getElementById('responseContainer');
    const content = document.getElementById('responseContent');
    
    let html = '';
    
    // Weather response
    if (response.action === 'weather' && response.data.success) {
        const w = response.data;
        html = `
            <div class="weather-card">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <h4>${w.city}, ${w.country}</h4>
                        <p class="text-capitalize mb-2">${w.description}</p>
                    </div>
                    <div class="text-end">
                        <h2 class="mb-0">${w.temperature}°C</h2>
                        <small class="text-muted">Feels like ${w.feels_like}°C</small>
                    </div>
                </div>
                <div class="row mt-3">
                    <div class="col-6">
                        <i class="bi bi-droplet me-1"></i> Humidity: ${w.humidity}%
                    </div>
                    <div class="col-6">
                        <i class="bi bi-wind me-1"></i> Wind: ${w.wind_speed} km/h
                    </div>
                </div>
            </div>
        `;
    }
    
    // News response
    else if (response.action === 'news' && response.data.success) {
        const headlines = response.data.headlines;
        html = `
            <h5 class="mb-3">Top ${headlines.length} Headlines</h5>
            <div class="list-group">
        `;
        headlines.forEach((item, index) => {
            html += `
                <a href="${item.url}" target="_blank" class="list-group-item list-group-item-action">
                    <div class="d-flex w-100 justify-content-between">
                        <h6 class="mb-1">${index + 1}. ${item.title}</h6>
                    </div>
                    <small class="text-muted">${item.source}</small>
                </a>
            `;
        });
        html += '</div>';
    }
    
    // Reminder response
    else if (response.action === 'reminder') {
        html = `
            <div class="alert alert-success">
                <i class="bi bi-bell-fill me-2"></i>
                ${response.speak}
            </div>
        `;
    }
    
    // Timer response
    else if (response.action === 'timer') {
        html = `
            <div class="alert alert-info">
                <i class="bi bi-stopwatch-fill me-2"></i>
                ${response.speak}
            </div>
        `;
    }
    
    // Joke response
    else if (response.action === 'joke') {
        html = `
            <div class="joke-card p-4 bg-light rounded">
                <i class="bi bi-emoji-laughing fs-1 text-warning mb-3"></i>
                <p class="lead mb-0">${response.data.joke}</p>
            </div>
        `;
    }
    
    // Time/Date response
    else if (response.action === 'time' || response.action === 'date') {
        html = `
            <div class="alert alert-primary">
                <i class="bi bi-clock me-2"></i>
                ${response.speak}
            </div>
        `;
    }
    
    // Default response
    else {
        html = `
            <div class="alert alert-secondary">
                <i class="bi bi-chat-left-quote me-2"></i>
                ${response.speak}
            </div>
        `;
    }
    
    content.innerHTML = html;
    container.classList.remove('d-none');
}

// Clear response
function clearResponse() {
    document.getElementById('responseContainer').classList.add('d-none');
}

// Add to history
function addToHistory(command, response) {
    commandCount++;
    document.getElementById('commandCount').textContent = commandCount;
    
    const timestamp = new Date().toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    
    const historyItem = {
        command: command,
        action: response.action,
        timestamp: timestamp
    };
    
    commandHistory.unshift(historyItem);
    
    if (commandHistory.length > 10) {
        commandHistory = commandHistory.slice(0, 10);
    }
    
    renderHistory();
}

// Render history
function renderHistory() {
    const historyList = document.getElementById('historyList');
    
    if (commandHistory.length === 0) {
        historyList.innerHTML = '<p class="text-muted small mb-0">No commands yet.</p>';
        return;
    }
    
    let html = '';
    commandHistory.forEach(item => {
        const icon = getActionIcon(item.action);
        html += `
            <div class="history-item">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <i class="bi ${icon} me-2 text-primary"></i>
                        <span>${item.command}</span>
                    </div>
                    <small class="text-muted">${item.timestamp}</small>
                </div>
            </div>
        `;
    });
    
    historyList.innerHTML = html;
}

// Get action icon
function getActionIcon(action) {
    const icons = {
        weather: 'bi-cloud-sun',
        news: 'bi-newspaper',
        joke: 'bi-emoji-smile',
        time: 'bi-clock',
        date: 'bi-calendar',
        reminder: 'bi-bell',
        timer: 'bi-stopwatch',
        greeting: 'bi-hand-wave',
        unknown: 'bi-question-circle'
    };
    return icons[action] || 'bi-chat-dots';
}

// Clear history
function clearHistory() {
    if (confirm('Clear all command history?')) {
        commandHistory = [];
        commandCount = 0;
        document.getElementById('commandCount').textContent = commandCount;
        renderHistory();
    }
}

// Play sound
function playSound(soundId) {
    const audio = document.getElementById(soundId);
    if (audio) {
        audio.currentTime = 0;
        audio.play().catch(e => console.log('Audio play failed:', e));
    }
}

// Initialize on page load
window.addEventListener('load', () => {
    updateStatus('Ready', 'Click the microphone to speak', 'secondary');
    renderHistory();
});