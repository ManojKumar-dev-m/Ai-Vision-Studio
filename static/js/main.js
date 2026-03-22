// Common JS functions for AI Vision Studio

// Handle loading overlays
function showLoading(message = "Generating your masterpiece...") {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        document.getElementById('loadingMessage').textContent = message;
        overlay.classList.remove('hidden');
    }
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.classList.add('hidden');
    }
}

// Auto-hide flash messages after 5 seconds
document.addEventListener('DOMContentLoaded', () => {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Core API for Enhancing text
    async function enhancePromptText(text) {
        if (!text) return null;
        try {
            const response = await fetch('/enhance-prompt', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt: text })
            });
            const data = await response.json();
            if (response.ok && data.enhanced_prompt) {
                return data.enhanced_prompt;
            } else {
                console.error('Error enhancing prompt: ' + (data.error || 'Unknown error'));
                return null;
            }
        } catch (error) {
            console.error('Error:', error);
            return null;
        }
    }

    // Voice to Image logic
    const micButton = document.getElementById('micButton');
    const promptInput = document.getElementById('prompt');
    const micStatus = document.getElementById('micStatus');
    const voiceFlowIndicator = document.getElementById('voiceFlowIndicator');
    const stepVoice = document.getElementById('stepVoice');
    const stepEnhance = document.getElementById('stepEnhance');
    const stepGenerate = document.getElementById('stepGenerate');
    const generateAutoBtn = document.getElementById('generateAutoBtn');

    // UI helpers for flow
    function resetFlowUI() {
        if (!voiceFlowIndicator) return;
        voiceFlowIndicator.classList.add('d-none');
        [stepVoice, stepEnhance, stepGenerate].forEach(step => {
            step.classList.remove('text-primary');
            step.classList.add('text-muted');
        });
    }

    function setFlowStep(stepEl) {
        if (!voiceFlowIndicator) return;
        voiceFlowIndicator.classList.remove('d-none');
        stepEl.classList.remove('text-muted');
        stepEl.classList.add('text-primary');
    }

    if (micButton && promptInput) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;

            recognition.onstart = function () {
                micStatus.textContent = "Listening...";
                micButton.classList.add('btn-danger');
                micButton.classList.remove('btn-outline-secondary');
                resetFlowUI();
                setFlowStep(stepVoice);
            };

            recognition.onresult = async function (event) {
                const transcript = event.results[0][0].transcript;
                promptInput.value = transcript;
                promptInput.classList.add('border-primary');

                // Automatic enhancement phase
                setFlowStep(stepEnhance);

                const enhanced = await enhancePromptText(transcript);
                if (enhanced) {
                    promptInput.value = enhanced;
                    setTimeout(() => promptInput.classList.remove('border-primary'), 1000);

                    // Automatic generation phase
                    setFlowStep(stepGenerate);
                    if (generateAutoBtn) {
                        setTimeout(() => {
                            generateAutoBtn.click();
                        }, 500); // Small delay to let user see it populated
                    }
                } else {
                    alert("Could not automatically enhance prompt.");
                    resetFlowUI();
                }
            };

            recognition.onerror = function (event) {
                console.error('Speech recognition error', event.error);
                if (event.error === 'not-allowed') {
                    alert("Microphone access is required for voice prompts.");
                } else if (event.error === 'no-speech') {
                    alert("Could not detect speech. Please try again.");
                }
                resetMicButton();
                resetFlowUI();
            };

            recognition.onend = function () {
                resetMicButton();
                // We do not resetFlowUI here because it might still be generating!
            };

            function resetMicButton() {
                micStatus.textContent = "Voice Input";
                micButton.classList.remove('btn-danger');
                micButton.classList.add('btn-outline-secondary');
            }

            micButton.addEventListener('click', () => {
                if (micStatus.textContent === "Listening...") {
                    recognition.stop();
                    resetFlowUI();
                } else {
                    try {
                        recognition.start();
                    } catch (e) {
                        console.error("Error starting recognition", e);
                    }
                }
            });
        } else {
            micButton.style.display = 'none';
            console.warn("Web Speech API is not supported in this browser.");
        }
    }

    // Enhance Prompt Logic
    const enhanceBtn = document.getElementById('enhanceBtn');

    if (enhanceBtn && promptInput) {
        enhanceBtn.addEventListener('click', async () => {
            const currentPrompt = promptInput.value.trim();

            if (!currentPrompt) {
                alert("Please enter a short prompt first to enhance.");
                return;
            }

            // Set loading state
            const originalText = enhanceBtn.innerHTML;
            enhanceBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Enhancing...';
            enhanceBtn.disabled = true;

            try {
                const enhanced = await enhancePromptText(currentPrompt);

                if (enhanced) {
                    promptInput.value = enhanced;
                    promptInput.classList.add('border-primary');
                    setTimeout(() => promptInput.classList.remove('border-primary'), 1000);
                } else {
                    alert('Error enhancing prompt, please try again.');
                }
            } finally {
                // Restore button state
                enhanceBtn.innerHTML = originalText;
                enhanceBtn.disabled = false;
            }
        });
    }

    // Image to Description Logic
    const describeImageForm = document.getElementById('describeImageForm');
    if (describeImageForm) {
        const uploadImage = document.getElementById('uploadImage');
        const describeBtn = document.getElementById('describeBtn');
        const descriptionResultContainer = document.getElementById('descriptionResultContainer');
        const generatedDescriptionText = document.getElementById('generatedDescriptionText');
        const copyDescBtn = document.getElementById('copyDescBtn');
        const useDescPromptBtn = document.getElementById('useDescPromptBtn');

        describeImageForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const file = uploadImage.files[0];
            if (!file) {
                alert("Please select an image to upload.");
                return;
            }

            // Client-side size validation
            if (file.size > 5 * 1024 * 1024) {
                alert("Image file size exceeds the 5MB limit. Please choose a smaller file.");
                return;
            }

            // Set loading state
            const originalBtnHtml = describeBtn.innerHTML;
            describeBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Generating...';
            describeBtn.disabled = true;
            descriptionResultContainer.classList.add('d-none');

            const formData = new FormData();
            formData.append('image', file);

            try {
                console.log(`Sending image for description: ${file.name} (${file.size} bytes)`);
                
                const response = await fetch('/describe-image', {
                    method: 'POST',
                    body: formData
                });

                console.log(`Response status: ${response.status} ${response.statusText}`);
                
                const data = await response.json();
                console.log('Response data:', data);

                if (response.ok && data.description) {
                    generatedDescriptionText.textContent = data.description;
                    descriptionResultContainer.classList.remove('d-none');
                } else {
                    const errorMsg = data.error || 'Unknown server error';
                    console.error('Error describing image:', errorMsg);
                    alert('Error describing image: ' + errorMsg);
                }
            } catch (error) {
                console.error('Fetch Error:', error);
                alert('An error occurred while describing the image. Check console for details.');
            } finally {
                describeBtn.innerHTML = originalBtnHtml;
                describeBtn.disabled = false;
            }
        });

        // Copy to clipboard functionality
        if (copyDescBtn) {
            copyDescBtn.addEventListener('click', () => {
                const textToCopy = generatedDescriptionText.textContent;
                navigator.clipboard.writeText(textToCopy).then(() => {
                    const originalHtml = copyDescBtn.innerHTML;
                    copyDescBtn.innerHTML = '<i class="bi bi-check2"></i> Copied!';
                    copyDescBtn.classList.replace('btn-outline-light', 'btn-success');

                    setTimeout(() => {
                        copyDescBtn.innerHTML = originalHtml;
                        copyDescBtn.classList.replace('btn-success', 'btn-outline-light');
                    }, 2000);
                }).catch(err => {
                    console.error('Failed to copy text: ', err);
                    alert("Failed to copy description to clipboard.");
                });
            });
        }

        // Use as prompt functionality
        if (useDescPromptBtn && promptInput) {
            useDescPromptBtn.addEventListener('click', () => {
                const descText = generatedDescriptionText.textContent;
                if (descText) {
                    promptInput.value = descText;
                    promptInput.classList.add('border-primary');
                    setTimeout(() => promptInput.classList.remove('border-primary'), 1000);

                    // Scroll to top to show it in the generator form
                    window.scrollTo({
                        top: promptInput.getBoundingClientRect().top + window.scrollY - 100,
                        behavior: 'smooth'
                    });
                }
            });
        }
    }
});
