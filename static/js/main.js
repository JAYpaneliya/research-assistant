// DOM Elements
const questionInput = document.getElementById('questionInput');
const researchBtn = document.getElementById('researchBtn');
const loadingSection = document.getElementById('loadingSection');
const loadingText = document.getElementById('loadingText');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const queriesList = document.getElementById('queriesList');
const answerContent = document.getElementById('answerContent');
const sourcesList = document.getElementById('sourcesList');

// Event Listeners
researchBtn.addEventListener('click', handleResearch);
questionInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
        handleResearch();
    }
});

// Main Research Function
async function handleResearch() {
    const question = questionInput.value.trim();
    
    // Validation
    if (!question) {
        showError('Please enter a question');
        return;
    }
    
    if (question.length > 500) {
        showError('Question is too long (max 500 characters)');
        return;
    }
    
    // Hide previous results and errors
    hideAll();
    
    // Show loading
    loadingSection.style.display = 'block';
    researchBtn.disabled = true;
    
    // Simulate loading steps
    const loadingSteps = [
        'Analyzing your question...',
        'Generating search queries...',
        'Searching the web...',
        'Gathering information...',
        'Synthesizing answer...'
    ];
    
    let stepIndex = 0;
    const loadingInterval = setInterval(() => {
        if (stepIndex < loadingSteps.length) {
            loadingText.textContent = loadingSteps[stepIndex];
            stepIndex++;
        }
    }, 1000);
    
    try {
        // Make API request
        const response = await fetch('/research', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question: question })
        });
        
        clearInterval(loadingInterval);
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'An error occurred');
        }
        
        if (data.success) {
            displayResults(data);
        } else {
            showError(data.error || 'Failed to get results');
        }
        
    } catch (error) {
        clearInterval(loadingInterval);
        showError(error.message || 'Failed to connect to server');
    } finally {
        loadingSection.style.display = 'none';
        researchBtn.disabled = false;
    }
}

// Display Results
function displayResults(data) {
    // Display queries
    queriesList.innerHTML = '';
    data.queries.forEach(query => {
        const tag = document.createElement('span');
        tag.className = 'query-tag';
        tag.textContent = query;
        queriesList.appendChild(tag);
    });
    
    // Display answer
    answerContent.innerHTML = formatAnswer(data.answer);
    
    // Display sources
    sourcesList.innerHTML = '';
    if (data.sources && data.sources.length > 0) {
        data.sources.forEach((source, index) => {
            const sourceItem = document.createElement('div');
            sourceItem.className = 'source-item';
            sourceItem.innerHTML = `
                <strong>[${index + 1}] ${escapeHtml(source.title)}</strong>
                <a href="${escapeHtml(source.url)}" target="_blank" rel="noopener noreferrer">
                    ${escapeHtml(source.url)}
                </a>
            `;
            sourcesList.appendChild(sourceItem);
        });
    } else {
        sourcesList.innerHTML = '<p>No sources were cited.</p>';
    }
    
    // Show results
    resultsSection.style.display = 'block';
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Format answer with paragraphs
function formatAnswer(answer) {
    return answer
        .split('\n\n')
        .map(para => `<p>${escapeHtml(para)}</p>`)
        .join('');
}

// Show error
function showError(message) {
    errorMessage.textContent = message;
    errorSection.style.display = 'block';
    setTimeout(() => {
        errorSection.style.display = 'none';
    }, 5000);
}

// Hide all sections
function hideAll() {
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';
    loadingSection.style.display = 'none';
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}