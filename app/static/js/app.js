/**
 * Ghostwriter - Frontend Application Logic
 */

// Store current form data for regeneration
let currentFormData = null;
let currentEndpoint = null;
let currentTitle = '';

/**
 * Handle content type selection
 */
function selectType(element) {
    // Remove active class from all cards
    document.querySelectorAll('.type-card').forEach(card => {
        card.classList.remove('active');
    });
    
    // Add active class to selected card
    element.classList.add('active');
    
    // Hide output container if visible
    document.getElementById('output-container').style.display = 'none';
    document.getElementById('error-container').style.display = 'none';
}

/**
 * Go back to content type selection
 */
function goBack() {
    document.getElementById('form-container').innerHTML = `
        <div class="placeholder">
            <p>Select a content type above to get started</p>
        </div>
    `;
    
    // Remove active class from all cards
    document.querySelectorAll('.type-card').forEach(card => {
        card.classList.remove('active');
    });
}

/**
 * Show generating state
 */
function showGenerating() {
    const form = document.getElementById('content-form');
    const submitBtn = form.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    
    // Store form data for potential regeneration
    currentFormData = new FormData(form);
    currentEndpoint = form.getAttribute('hx-post');
    
    // Update button state
    if (btnText) {
        btnText.style.display = 'none';
    }
}

/**
 * Reset submit button state after generation finishes.
 */
function hideGenerating() {
    const form = document.getElementById('content-form');
    if (!form) return;

    const submitBtn = form.querySelector('button[type="submit"]');
    if (!submitBtn) return;

    const btnText = submitBtn.querySelector('.btn-text');
    if (btnText) {
        btnText.style.display = '';
    }
}

/**
 * Handle successful content generation
 * This is called by HTMX after receiving response
 */
document.addEventListener('htmx:afterSwap', function(evt) {
    const targetId = evt.detail.target.id;
    
    if (targetId === 'output-container') {
        // Show output container
        const outputContainer = document.getElementById('output-container');
        outputContainer.style.display = 'block';
        
        // Parse the response
        try {
            const response = JSON.parse(evt.detail.xhr.response);
            displayContent(response);
        } catch (e) {
            console.error('Failed to parse response:', e);
            showError('Failed to process the generated content.');
        }
        
        // Scroll to output
        outputContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
});

/**
 * Handle HTMX responses without swapping JSON into the DOM.
 *
 * Our generate endpoints return JSON. All content rendering is done via JS.
 */
document.addEventListener('htmx:afterRequest', function(evt) {
    const elt = evt.detail.elt;
    if (!elt || elt.id !== 'content-form') return;

    const xhr = evt.detail.xhr;
    const status = xhr.status;

    // Always restore the submit button text
    hideGenerating();

    // Success path
    if (status >= 200 && status < 300) {
        try {
            const data = JSON.parse(xhr.responseText);
            displayContent(data);

            const outputContainer = document.getElementById('output-container');
            outputContainer.style.display = 'block';
            document.getElementById('error-container').style.display = 'none';
            outputContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } catch (e) {
            console.error('Failed to parse response:', e);
            showError('Failed to process the generated content.');
        }
    }
});

/**
 * Display generated content in the editor
 */
function displayContent(data) {
    currentTitle = data.title || 'Generated Content';
    
    // Set content in editor
    const editor = document.getElementById('content-editor');
    if (editor) {
        editor.value = data.raw_content || '';
    }
    
    // Update metadata
    const metaContainer = document.getElementById('output-meta');
    if (metaContainer && data.metadata) {
        let metaHTML = '';
        
        if (data.metadata.word_count) {
            metaHTML += `<span>📄 ${data.metadata.word_count} words</span>`;
        }
        
        if (data.metadata.estimated_read_time) {
            metaHTML += `<span>⏱️ ${data.metadata.estimated_read_time}</span>`;
        }
        
        if (data.metadata.character_count) {
            metaHTML += `<span>🔤 ${data.metadata.character_count} chars</span>`;
        }
        
        if (data.metadata.hashtags && data.metadata.hashtags.length > 0) {
            metaHTML += `<span>🏷️ ${data.metadata.hashtags.length} hashtags</span>`;
        }
        
        metaContainer.innerHTML = metaHTML;
    }
}

/**
 * Handle errors
 */
document.addEventListener('htmx:responseError', function(evt) {
    const errorContainer = document.getElementById('error-container');
    const errorText = document.getElementById('error-text');
    
    let message = 'An unexpected error occurred. Please try again.';
    
    try {
        const response = JSON.parse(evt.detail.xhr.response);
        message = response.detail || message;
    } catch (e) {
        message = evt.detail.xhr.responseText || message;
    }
    
    showError(message);
});

function showError(message) {
    const errorContainer = document.getElementById('error-container');
    const errorText = document.getElementById('error-text');
    
    errorText.textContent = message;
    errorContainer.style.display = 'block';
    
    // Hide output if visible
    document.getElementById('output-container').style.display = 'none';
    
    // Scroll to error
    errorContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function dismissError() {
    document.getElementById('error-container').style.display = 'none';
}

/**
 * Regenerate content with same parameters
 */
function regenerate() {
    if (!currentFormData || !currentEndpoint) {
        showError('No previous generation to regenerate from.');
        return;
    }
    
    // Show generating state
    const outputContainer = document.getElementById('output-container');
    outputContainer.innerHTML = `
        <div class="loading-indicator">
            <div class="spinner"></div>
            <p>Regenerating content...</p>
        </div>
    `;
    
    // Make the request
    fetch(currentEndpoint, {
        method: 'POST',
        body: currentFormData
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Generation failed');
        }
        return response.json();
    })
    .then(data => {
        // Restore the output container structure
        outputContainer.innerHTML = `
            <div class="output-header">
                <h2>Generated Content</h2>
                <div class="output-meta" id="output-meta"></div>
            </div>
            
            <div class="editor-container">
                <textarea id="content-editor" class="content-editor"></textarea>
            </div>

            <div class="export-actions">
                <span class="export-label">Export as:</span>
                <button class="btn btn-secondary" onclick="exportContent('markdown')">
                    Markdown
                </button>
                <button class="btn btn-secondary" onclick="exportContent('text')">
                    Plain Text
                </button>
                <button class="btn btn-secondary" onclick="exportContent('pdf')">
                    PDF
                </button>
            </div>

            <div class="actions">
                <button class="btn btn-primary" onclick="regenerate()">
                    <span class="btn-icon">↻</span> Regenerate
                </button>
                <button class="btn btn-outline" onclick="startOver()">
                    Start Over
                </button>
            </div>
        `;
        
        displayContent(data);
    })
    .catch(error => {
        showError('Failed to regenerate content. Please try again.');
    });
}

/**
 * Export current content as a downloadable file.
 * Supported formats: markdown, text, pdf
 */
function exportContent(format) {
    const editor = document.getElementById('content-editor');
    if (!editor) {
        showError('No content to export yet. Generate something first.');
        return;
    }

    const content = editor.value || '';
    if (!content.trim()) {
        showError('No content to export yet.');
        return;
    }

    const allowed = new Set(['markdown', 'text', 'pdf']);
    if (!allowed.has(format)) {
        showError('Unsupported export format.');
        return;
    }

    const endpoint = `/export/${format}`;
    const formData = new FormData();
    formData.append('content', content);
    formData.append('title', currentTitle || 'Generated Content');

    fetch(endpoint, {
        method: 'POST',
        body: formData
    })
    .then(async (response) => {
        if (!response.ok) {
            let message = 'Export failed.';
            try {
                const err = await response.json();
                message = err.detail || message;
            } catch (_) {
                // ignore
            }
            throw new Error(message);
        }

        const blob = await response.blob();

        // Prefer filename from Content-Disposition if present
        const disposition = response.headers.get('Content-Disposition') || '';
        const match = disposition.match(/filename\*=UTF-8''([^;]+)|filename="?([^";]+)"?/i);
        const filename = decodeURIComponent((match && (match[1] || match[2])) || `export.${format === 'markdown' ? 'md' : format}`);

        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
    })
    .catch((err) => {
        showError(err.message || 'Export failed. Please try again.');
    });
}

/**
 * Start over - reset everything
 */
function startOver() {
    // Reset stored data
    currentFormData = null;
    currentEndpoint = null;
    currentTitle = '';
    
    // Hide output and error containers
    document.getElementById('output-container').style.display = 'none';
    document.getElementById('error-container').style.display = 'none';
    
    // Reset form container
    document.getElementById('form-container').innerHTML = `
        <div class="placeholder">
            <p>Select a content type above to get started</p>
        </div>
    `;
    
    // Remove active class from all cards
    document.querySelectorAll('.type-card').forEach(card => {
        card.classList.remove('active');
    });
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Copy content to clipboard
 */
function copyToClipboard() {
    const editor = document.getElementById('content-editor');
    if (!editor) return;
    
    editor.select();
    document.execCommand('copy');
    
    // Show feedback
    const btn = event.target;
    const originalText = btn.textContent;
    btn.textContent = 'Copied!';
    setTimeout(() => {
        btn.textContent = originalText;
    }, 2000);
}

/**
 * Initialize app
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('Ghostwriter initialized');
});
