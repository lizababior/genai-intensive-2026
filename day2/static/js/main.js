// Application State
const state = {
    releases: [],
    activeCategory: 'all',
    searchQuery: '',
    lastSyncTime: null
};

// SVG Progress Ring calculations
const circle = document.getElementById('progress-circle');
const radius = circle.r.baseVal.value;
const circumference = radius * 2 * Math.PI;

circle.style.strokeDasharray = `${circumference} ${circumference}`;
circle.style.strokeDashoffset = circumference;

// DOM Elements
const releasesContainer = document.getElementById('releases-container');
const loadingState = document.getElementById('loading-state');
const errorState = document.getElementById('error-state');
const emptyState = document.getElementById('empty-state');
const errorMessage = document.getElementById('error-message');

const searchInput = document.getElementById('search-input');
const clearSearchBtn = document.getElementById('clear-search-btn');
const categoryTabs = document.querySelectorAll('.tab-btn');
const refreshBtn = document.getElementById('refresh-btn');
const refreshIcon = document.getElementById('refresh-icon');

// Stats Elements
const statTotal = document.querySelector('#stat-total .stat-value');
const statFeatures = document.querySelector('#stat-features .stat-value');
const statIssues = document.querySelector('#stat-issues .stat-value');
const statCached = document.querySelector('#stat-cached .stat-value');

// Modal Elements
const tweetModal = document.getElementById('tweet-modal');
const tweetTextarea = document.getElementById('tweet-textarea');
const charCount = document.getElementById('char-count');
const postTweetBtn = document.getElementById('post-tweet-btn');
const cancelTweetBtn = document.getElementById('cancel-tweet-btn');
const closeModalBtn = document.getElementById('close-modal-btn');
const tweetWarning = document.getElementById('tweet-warning');

const previewBadge = document.getElementById('preview-badge');
const previewDate = document.getElementById('preview-date');
const previewSnippet = document.getElementById('preview-snippet');

// Initial Setup
document.addEventListener('DOMContentLoaded', () => {
    fetchReleases();
    setupEventListeners();
});

// Event Listeners setup
function setupEventListeners() {
    // Refresh feed buttons
    refreshBtn.addEventListener('click', () => fetchReleases(true));
    document.getElementById('retry-btn').addEventListener('click', () => fetchReleases(true));

    // Search input handlers
    searchInput.addEventListener('input', (e) => {
        state.searchQuery = e.target.value.trim().toLowerCase();
        toggleClearSearchButton();
        renderReleases();
    });

    clearSearchBtn.addEventListener('click', () => {
        searchInput.value = '';
        state.searchQuery = '';
        toggleClearSearchButton();
        searchInput.focus();
        renderReleases();
    });

    // Reset filters empty state button
    document.getElementById('reset-filters-btn').addEventListener('click', resetFilters);

    // Tab buttons for categories
    categoryTabs.forEach(tab => {
        tab.addEventListener('click', (e) => {
            categoryTabs.forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');
            state.activeCategory = e.target.dataset.category;
            renderReleases();
        });
    });

    // Tweet Composer Input event for live count and progress ring
    tweetTextarea.addEventListener('input', updateCharCount);

    // Modal Action buttons
    closeModalBtn.addEventListener('click', closeComposer);
    cancelTweetBtn.addEventListener('click', closeComposer);
    postTweetBtn.addEventListener('click', handlePostTweet);

    // Close modal on outside card click
    tweetModal.addEventListener('click', (e) => {
        if (e.target === tweetModal) {
            closeComposer();
        }
    });

    // Keyboard support: Escape closes composer modal
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !tweetModal.classList.contains('hidden')) {
            closeComposer();
        }
    });
}

// Fetch releases from Flask endpoint
async function fetchReleases(forceRefresh = false) {
    showLoading();
    refreshIcon.classList.add('spinning');
    refreshBtn.disabled = true;

    try {
        const url = `/api/releases${forceRefresh ? '?refresh=true' : ''}`;
        const response = await fetch(url);
        const data = await response.json();

        if (data.success) {
            state.releases = data.releases;
            state.lastSyncTime = new Date(data.cached_at * 1000);
            
            // Calculate and display statistics
            updateStats();
            
            // Render releases in UI
            renderReleases();
        } else {
            showError(data.error || 'Server returned an error.');
        }
    } catch (err) {
        showError('Network error. Failed to reach the backend server.');
        console.error(err);
    } finally {
        refreshIcon.classList.remove('spinning');
        refreshBtn.disabled = false;
    }
}

// Update stats board with counts
function updateStats() {
    statTotal.textContent = state.releases.length;
    
    const features = state.releases.filter(r => r.category === 'Feature').length;
    statFeatures.textContent = features;
    
    const issues = state.releases.filter(r => r.category === 'Issue').length;
    statIssues.textContent = issues;
    
    // Format timestamp nicely
    updateSyncTimeDisplay();
}

function updateSyncTimeDisplay() {
    if (!state.lastSyncTime) return;
    const now = new Date();
    const diffMs = now - state.lastSyncTime;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) {
        statCached.textContent = 'Just now';
    } else if (diffMins < 60) {
        statCached.textContent = `${diffMins}m ago`;
    } else {
        // format as hh:mm
        const hrs = state.lastSyncTime.getHours().toString().padStart(2, '0');
        const mins = state.lastSyncTime.getMinutes().toString().padStart(2, '0');
        statCached.textContent = `${hrs}:${mins}`;
    }
}

// Periodic update of sync time in the header
setInterval(updateSyncTimeDisplay, 30000);

// Filter and Render release cards
function renderReleases() {
    hideStates();
    
    // Filter
    const filtered = state.releases.filter(item => {
        // Category check
        const categoryMatch = state.activeCategory === 'all' || 
                              item.category.toLowerCase() === state.activeCategory.toLowerCase();
        
        // Search query check
        const textContent = `${item.category} ${item.date} ${item.content_text}`.toLowerCase();
        const searchMatch = !state.searchQuery || textContent.includes(state.searchQuery);
        
        return categoryMatch && searchMatch;
    });

    // Render logic
    if (filtered.length === 0) {
        showEmpty();
        releasesContainer.innerHTML = '';
        return;
    }

    releasesContainer.innerHTML = filtered.map(item => {
        const catClass = `cat-${item.category.toLowerCase()}`;
        const badgeClass = item.category.toLowerCase();
        
        return `
            <article class="release-card ${catClass}" data-id="${item.id}">
                <div class="card-meta">
                    <span class="badge ${badgeClass}">${item.category}</span>
                    <div class="card-date-link">
                        <span class="date-text">${item.date}</span>
                        ${item.link ? `
                            <a href="${item.link}" target="_blank" class="source-link" title="Open source documentation" aria-label="Open source documentation">
                                <i class="fa-solid fa-arrow-up-right-from-square"></i>
                            </a>
                        ` : ''}
                    </div>
                </div>
                <div class="card-content">
                    ${item.content_html}
                </div>
                <div class="card-actions">
                    <button class="tweet-action-btn" onclick="openTweetComposer('${item.id}')" aria-label="Share this release on X">
                        <i class="fa-brands fa-x-twitter"></i>
                        <span>Tweet Update</span>
                    </button>
                </div>
            </article>
        `;
    }).join('');
}

// Reset filters to defaults
function resetFilters() {
    searchInput.value = '';
    state.searchQuery = '';
    toggleClearSearchButton();
    state.activeCategory = 'all';
    
    categoryTabs.forEach(t => {
        if (t.dataset.category === 'all') {
            t.classList.add('active');
        } else {
            t.classList.remove('active');
        }
    });
    
    renderReleases();
}

// Helper to toggle Search clear icon
function toggleClearSearchButton() {
    if (state.searchQuery.length > 0) {
        clearSearchBtn.style.display = 'block';
    } else {
        clearSearchBtn.style.display = 'none';
    }
}

// Modal tweet composer functionality
function openTweetComposer(id) {
    const item = state.releases.find(r => r.id === id);
    if (!item) return;

    // Compose formatted tweet with smart character constraint handling
    const categoryUpper = item.category.toUpperCase();
    const dateText = item.date;
    const directLink = item.link || 'https://cloud.google.com/bigquery/docs/release-notes';
    
    // Core text tags and template layout
    const prefix = `BigQuery Update [${dateText}] — ${categoryUpper}:\n\n`;
    const suffix = `\n\nRead details: ${directLink}\n#BigQuery #GoogleCloud`;
    
    // Calculate remaining character space for details text
    const maxChars = 280;
    const reservedChars = prefix.length + suffix.length;
    const availableChars = maxChars - reservedChars;
    
    let detailText = item.content_text;
    if (detailText.length > availableChars) {
        detailText = detailText.substring(0, availableChars - 3) + '...';
    }

    const fullTweetText = `${prefix}${detailText}${suffix}`;
    
    // Set textarea value
    tweetTextarea.value = fullTweetText;
    
    // Setup composer UI previews
    previewBadge.textContent = item.category;
    previewBadge.className = `preview-badge badge ${item.category.toLowerCase()}`;
    previewDate.textContent = item.date;
    previewSnippet.textContent = item.content_text;

    // Show modal
    tweetModal.classList.remove('hidden');
    document.body.style.overflow = 'hidden'; // prevent page scroll
    
    // Focus composer & update count
    tweetTextarea.focus();
    updateCharCount();
}

// Character counter and SVG radial ring
function updateCharCount() {
    const text = tweetTextarea.value;
    const currentLength = text.length;
    const limit = 280;
    const remaining = limit - currentLength;
    
    charCount.textContent = remaining;
    
    // Styling states based on remaining characters
    charCount.className = 'char-count';
    tweetWarning.classList.add('hidden');
    postTweetBtn.classList.remove('disabled');
    
    if (remaining < 0) {
        charCount.classList.add('danger');
        tweetWarning.classList.remove('hidden');
        postTweetBtn.classList.add('disabled');
    } else if (remaining <= 20) {
        charCount.classList.add('warning');
    }
    
    // Circular progress ring offset calculation
    const progressPercent = Math.min(100, (currentLength / limit) * 100);
    const offset = circumference - (progressPercent / 100) * circumference;
    
    circle.style.strokeDashoffset = offset;
    
    // Color transitions for the circular progress ring
    if (remaining < 0) {
        circle.style.stroke = 'var(--accent-pink)';
    } else if (remaining <= 20) {
        circle.style.stroke = 'var(--accent-orange)';
    } else {
        circle.style.stroke = 'var(--x-blue)';
    }
}

// Post Tweet action
function handlePostTweet() {
    const tweetText = tweetTextarea.value;
    
    if (tweetText.length > 280) {
        return; // UI safeguards it, but extra security check
    }
    
    const intentUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(tweetText)}`;
    window.open(intentUrl, '_blank');
    closeComposer();
}

// Close tweet composer modal
function closeComposer() {
    tweetModal.classList.add('hidden');
    document.body.style.overflow = ''; // restore scroll
}

// Loading/Error/Empty states helpers
function showLoading() {
    loadingState.classList.remove('hidden');
    releasesContainer.classList.add('hidden');
    errorState.classList.add('hidden');
    emptyState.classList.add('hidden');
}

function showError(msg) {
    loadingState.classList.add('hidden');
    releasesContainer.classList.add('hidden');
    errorState.classList.remove('hidden');
    emptyState.classList.add('hidden');
    errorMessage.textContent = msg;
}

function showEmpty() {
    loadingState.classList.add('hidden');
    releasesContainer.classList.add('hidden');
    errorState.classList.add('hidden');
    emptyState.classList.remove('hidden');
}

function hideStates() {
    loadingState.classList.add('hidden');
    releasesContainer.classList.remove('hidden');
    errorState.classList.add('hidden');
    emptyState.classList.add('hidden');
}
