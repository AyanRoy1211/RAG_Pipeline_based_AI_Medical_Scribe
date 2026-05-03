// PulmoScribe - AI Medical Scribe Frontend
class PulmoScribe {
    constructor() {
        this.currentTab = 'qa';
        this.theme = localStorage.getItem('theme') || 'light';
        this.apiBaseUrl = 'http://localhost:5000';
        this.init();
    }

    init() {
        this.setupTheme();
        this.setupEventListeners();
        this.setupFileUploads();
        this.loadHistory();
    }

    setupTheme() {
        document.documentElement.classList.toggle('dark', this.theme === 'dark');
        this.updateThemeIcon();
    }

    setupEventListeners() {
        // Theme toggle
        document.getElementById('theme-toggle').addEventListener('click', () => {
            this.toggleTheme();
        });

        // Mobile menu
        document.getElementById('mobile-menu').addEventListener('click', () => {
            this.toggleSidebar();
        });

        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            const sidebar = document.getElementById('sidebar');
            const mobileMenu = document.getElementById('mobile-menu');
            if (!sidebar.contains(e.target) && !mobileMenu.contains(e.target) && window.innerWidth < 1024) {
                sidebar.classList.add('-translate-x-full');
            }
        });
    }

    setupFileUploads() {
        // PDF upload for Q&A
        const pdfUpload = document.getElementById('pdf-upload');
        pdfUpload.addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files[0], 'pdf');
        });

        // Prescription upload
        const prescriptionUpload = document.getElementById('prescription-upload');
        prescriptionUpload.addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files[0], 'prescription');
        });

        // Audio upload
        const audioUpload = document.getElementById('audio-upload');
        audioUpload.addEventListener('change', (e) => {
            this.handleFileUpload(e.target.files[0], 'audio');
        });

        // Drag and drop for file uploads
        this.setupDragAndDrop();
    }

    setupDragAndDrop() {
        const dropZones = ['pdf-upload', 'prescription-upload', 'audio-upload'];

        dropZones.forEach(id => {
            const label = document.querySelector(`label[for="${id}"]`);
            if (label) {
                label.addEventListener('dragover', (e) => {
                    e.preventDefault();
                    label.classList.add('dragover');
                });

                label.addEventListener('dragleave', () => {
                    label.classList.remove('dragover');
                });

                label.addEventListener('drop', (e) => {
                    e.preventDefault();
                    label.classList.remove('dragover');
                    const files = e.dataTransfer.files;
                    if (files.length > 0) {
                        document.getElementById(id).files = files;
                        this.handleFileUpload(files[0], id.replace('-upload', ''));
                    }
                });
            }
        });
    }

    toggleTheme() {
        this.theme = this.theme === 'light' ? 'dark' : 'light';
        localStorage.setItem('theme', this.theme);
        this.setupTheme();
    }

    updateThemeIcon() {
        const icon = document.querySelector('#theme-toggle i');
        if (this.theme === 'dark') {
            icon.className = 'fas fa-sun text-yellow-400 text-lg';
        } else {
            icon.className = 'fas fa-moon text-gray-600 text-lg';
        }
    }

    toggleSidebar() {
        const sidebar = document.getElementById('sidebar');
        sidebar.classList.toggle('-translate-x-full');
    }

    showTab(tabName) {
        // Hide all tabs
        const tabs = document.querySelectorAll('.tab-content');
        tabs.forEach(tab => tab.classList.add('hidden'));

        // Remove active class from nav items
        const navItems = document.querySelectorAll('.nav-item');
        navItems.forEach(item => item.classList.remove('active'));

        // Show selected tab
        document.getElementById(`${tabName}-tab`).classList.remove('hidden');

        // Add active class to clicked nav item
        event.target.closest('.nav-item').classList.add('active');

        // Update page title
        const titles = {
            'qa': 'Medical Q&A',
            'prescription': 'Prescription Parser',
            'transcriber': 'Consultation Transcriber',
            'interactions': 'Drug Interactions'
        };

        document.getElementById('page-title').textContent = titles[tabName];
        this.currentTab = tabName;
    }

    handleFileUpload(file, type) {
        if (!file) return;

        const statusElement = document.getElementById(`${type}-status`);
        if (statusElement) {
            statusElement.textContent = `Selected: ${file.name}`;
            statusElement.className = 'ml-3 text-sm text-green-600 dark:text-green-400';
        }

        // Store file reference
        this[`${type}File`] = file;
    }

    async askQuestion() {
        const question = document.getElementById('question-input').value.trim();
        if (!question) {
            this.showError('Please enter a question');
            return;
        }

        this.showLoading('Analyzing your question...', 'Searching medical knowledge base...');

        try {
            const formData = new FormData();
            formData.append('question', question);
            if (this.pdfFile) {
                formData.append('pdf_file', this.pdfFile);
            }

            const response = await fetch(`${this.apiBaseUrl}/api/ask-question`, {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.displayQAResult(result);
                this.saveToHistory('qa', { question, response: result.answer });
            } else {
                throw new Error(result.error || 'Failed to get answer');
            }
        } catch (error) {
            this.showError(`Error: ${error.message}`);
        } finally {
            this.hideLoading();
        }
    }

    async parsePrescription() {
        if (!this.prescriptionFile) {
            this.showError('Please upload a prescription image first');
            return;
        }

        this.showLoading('Analyzing prescription...', 'Using AI vision to extract information...');

        try {
            const formData = new FormData();
            formData.append('image', this.prescriptionFile);

            const response = await fetch(`${this.apiBaseUrl}/api/parse-prescription`, {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.displayPrescriptionResult(result);
            } else {
                throw new Error(result.error || 'Failed to parse prescription');
            }
        } catch (error) {
            this.showError(`Error: ${error.message}`);
        } finally {
            this.hideLoading();
        }
    }

    async transcribeAudio() {
        if (!this.audioFile) {
            this.showError('Please upload an audio file first');
            return;
        }

        this.showLoading('Transcribing audio...', 'Converting speech to text and generating SOAP note...');

        try {
            const formData = new FormData();
            formData.append('audio', this.audioFile);

            const response = await fetch(`${this.apiBaseUrl}/api/transcribe-audio`, {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                this.displayTranscriptionResult(result);
            } else {
                throw new Error(result.error || 'Failed to transcribe audio');
            }
        } catch (error) {
            this.showError(`Error: ${error.message}`);
        } finally {
            this.hideLoading();
        }
    }

    async checkInteractions() {
        const drugsText = document.getElementById('drugs-input').value.trim();
        if (!drugsText) {
            this.showError('Please enter at least two medications');
            return;
        }

        const drugs = drugsText.split('\n').map(d => d.trim()).filter(d => d);
        if (drugs.length < 2) {
            this.showError('Please enter at least two medications');
            return;
        }

        this.showLoading('Checking interactions...', 'Analyzing drug combinations...');

        try {
            const response = await fetch(`${this.apiBaseUrl}/api/check-interactions`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ drugs })
            });

            const result = await response.json();

            if (response.ok) {
                this.displayInteractionsResult(result);
                this.saveToHistory('interactions', { drugs, result: result.analysis });
            } else {
                throw new Error(result.error || 'Failed to check interactions');
            }
        } catch (error) {
            this.showError(`Error: ${error.message}`);
        } finally {
            this.hideLoading();
        }
    }

    displayQAResult(result) {
        const container = document.getElementById('qa-results');
        const resultDiv = document.createElement('div');
        resultDiv.className = 'result-card fade-in';
        resultDiv.innerHTML = `
            <div class="flex items-start space-x-3">
                <i class="fas fa-brain text-2xl text-green-600 mt-1"></i>
                <div class="flex-1">
                    <h3 class="font-semibold text-gray-800 dark:text-white mb-2">AI Response</h3>
                    <div class="prose dark:prose-invert max-w-none">${this.formatMarkdown(result.answer)}</div>
                    ${result.sources ? `<div class="mt-4 text-sm text-gray-600 dark:text-gray-400"><strong>Sources:</strong> ${result.sources.join(', ')}</div>` : ''}
                </div>
            </div>
        `;
        container.insertBefore(resultDiv, container.firstChild);
    }

    displayPrescriptionResult(result) {
        const container = document.getElementById('prescription-results');
        container.innerHTML = '';

        const resultDiv = document.createElement('div');
        resultDiv.className = 'result-card fade-in';

        let medicationsHtml = '';
        if (result.medications && result.medications.length > 0) {
            medicationsHtml = `
                <div class="mt-6">
                    <h4 class="font-semibold text-gray-800 dark:text-white mb-3">Medications Found</h4>
                    <div class="overflow-x-auto">
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>Drug Name</th>
                                    <th>Dosage</th>
                                    <th>Frequency</th>
                                    <th>Duration</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${result.medications.map(med => `
                                    <tr>
                                        <td>${med.drug_name || 'N/A'}</td>
                                        <td>${med.dosage || 'N/A'}</td>
                                        <td>${med.frequency || 'N/A'}</td>
                                        <td>${med.duration || 'N/A'}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>
            `;
        }

        resultDiv.innerHTML = `
            <div class="flex items-start space-x-3">
                <i class="fas fa-prescription text-2xl text-orange-600 mt-1"></i>
                <div class="flex-1">
                    <h3 class="font-semibold text-gray-800 dark:text-white mb-4">Prescription Analysis</h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                        <div>
                            <strong>Patient:</strong> ${result.patient_name || 'Not found'}
                        </div>
                        <div>
                            <strong>Doctor:</strong> ${result.doctor_name || 'Not found'}
                        </div>
                        <div>
                            <strong>Date:</strong> ${result.date || 'Not found'}
                        </div>
                        <div>
                            <strong>Diagnosis:</strong> ${result.diagnosis || 'Not found'}
                        </div>
                    </div>
                    ${medicationsHtml}
                    ${result.instructions ? `<div class="mt-4"><strong>Instructions:</strong> ${result.instructions}</div>` : ''}
                </div>
            </div>
        `;
        container.appendChild(resultDiv);
    }

    displayTranscriptionResult(result) {
        const container = document.getElementById('transcriber-results');
        container.innerHTML = '';

        const resultDiv = document.createElement('div');
        resultDiv.className = 'result-card fade-in';
        resultDiv.innerHTML = `
            <div class="flex items-start space-x-3">
                <i class="fas fa-file-alt text-2xl text-red-600 mt-1"></i>
                <div class="flex-1">
                    <h3 class="font-semibold text-gray-800 dark:text-white mb-4">Transcription & SOAP Note</h3>

                    <div class="mb-6">
                        <h4 class="font-medium text-gray-700 dark:text-gray-300 mb-2">📝 Transcript</h4>
                        <div class="bg-gray-50 dark:bg-gray-700 p-4 rounded-lg text-sm">${result.transcript}</div>
                    </div>

                    <div>
                        <h4 class="font-medium text-gray-700 dark:text-gray-300 mb-2">🏥 SOAP Note</h4>
                        <div class="bg-blue-50 dark:bg-blue-900/20 p-4 rounded-lg">${this.formatSOAP(result.soap_note)}</div>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(resultDiv);
    }

    displayInteractionsResult(result) {
        const container = document.getElementById('interactions-results');
        const resultDiv = document.createElement('div');
        resultDiv.className = 'warning-card fade-in';
        resultDiv.innerHTML = `
            <div class="flex items-start space-x-3">
                <i class="fas fa-exclamation-triangle text-2xl text-yellow-600 mt-1"></i>
                <div class="flex-1">
                    <h3 class="font-semibold text-gray-800 dark:text-white mb-2">Drug Interaction Analysis</h3>
                    <div class="prose dark:prose-invert max-w-none">${this.formatMarkdown(result.analysis)}</div>
                </div>
            </div>
        `;
        container.insertBefore(resultDiv, container.firstChild);
    }

    formatMarkdown(text) {
        // Simple markdown formatting
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>');
    }

    formatSOAP(text) {
        // Format SOAP note sections
        return text
            .replace(/^(S|O|A|P):/gm, '<strong class="text-blue-600">$&</strong>')
            .replace(/\n/g, '<br>');
    }

    showLoading(title, message) {
        document.getElementById('loading-title').textContent = title;
        document.getElementById('loading-message').textContent = message;
        document.getElementById('loading-modal').classList.remove('hidden');
    }

    hideLoading() {
        document.getElementById('loading-modal').classList.add('hidden');
    }

    showError(message) {
        const container = document.getElementById(`${this.currentTab}-results`);
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-card fade-in';
        errorDiv.innerHTML = `
            <div class="flex items-center space-x-3">
                <i class="fas fa-exclamation-circle text-2xl text-red-600"></i>
                <div>
                    <h3 class="font-semibold text-gray-800 dark:text-white">Error</h3>
                    <p class="text-red-600 dark:text-red-400">${message}</p>
                </div>
            </div>
        `;
        container.insertBefore(errorDiv, container.firstChild);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }

    clearHistory(type) {
        localStorage.removeItem(`${type}_history`);
        document.getElementById(`${type}-results`).innerHTML = '';
    }

    clearResults(type) {
        document.getElementById(`${type}-results`).innerHTML = '';
        if (type === 'prescription') {
            this.prescriptionFile = null;
            document.getElementById('prescription-status').textContent = '';
        } else if (type === 'transcriber') {
            this.audioFile = null;
        }
    }

    addCommonDrugs() {
        const commonDrugs = [
            'Aspirin',
            'Metformin',
            'Lisinopril',
            'Atorvastatin',
            'Omeprazole'
        ];

        const currentText = document.getElementById('drugs-input').value;
        const newText = currentText ? currentText + '\n' + commonDrugs.join('\n') : commonDrugs.join('\n');
        document.getElementById('drugs-input').value = newText;
    }

    saveToHistory(type, data) {
        const history = JSON.parse(localStorage.getItem(`${type}_history`) || '[]');
        history.unshift({ ...data, timestamp: new Date().toISOString() });
        // Keep only last 10 items
        if (history.length > 10) history.pop();
        localStorage.setItem(`${type}_history`, JSON.stringify(history));
    }

    loadHistory() {
        // Load history for current tab
        const history = JSON.parse(localStorage.getItem(`${this.currentTab}_history`) || '[]');
        // This would be implemented to display history
    }
}

// Initialize the app
document.addEventListener('DOMContentLoaded', () => {
    window.pulmoScribe = new PulmoScribe();
});

// Global functions for HTML onclick handlers
function showTab(tabName) {
    window.pulmoScribe.showTab(tabName);
}

function askQuestion() {
    window.pulmoScribe.askQuestion();
}

function parsePrescription() {
    window.pulmoScribe.parsePrescription();
}

function transcribeAudio() {
    window.pulmoScribe.transcribeAudio();
}

function checkInteractions() {
    window.pulmoScribe.checkInteractions();
}

function clearHistory(type) {
    window.pulmoScribe.clearHistory(type);
}

function clearResults(type) {
    window.pulmoScribe.clearResults(type);
}

function addCommonDrugs() {
    window.pulmoScribe.addCommonDrugs();
}