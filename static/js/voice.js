// Web Speech API for HR Answer Recording
document.addEventListener('DOMContentLoaded', function() {
    const startBtn = document.getElementById('start-record');
    const stopBtn = document.getElementById('stop-record');
    const resultText = document.getElementById('voice-result');
    const statusText = document.getElementById('recording-status');

    if (!startBtn) return; // Only run on pages with voice recording

    // Check compatibility
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
        statusText.textContent = "Speech Recognition API not supported in this browser. Please use Chrome.";
        statusText.classList.add('text-danger');
        startBtn.disabled = true;
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    let finalTranscript = '';

    recognition.onstart = function() {
        startBtn.style.display = 'none';
        stopBtn.style.display = 'inline-block';
        stopBtn.classList.add('recording');
        statusText.textContent = "Listening... Speak now.";
        statusText.classList.remove('text-muted');
        statusText.classList.add('text-danger', 'recording-text');
    };

    recognition.onerror = function(event) {
        console.error('Speech recognition error', event.error);
        statusText.textContent = "Error occurred: " + event.error;
    };

    recognition.onend = function() {
        stopBtn.classList.remove('recording');
        stopBtn.style.display = 'none';
        startBtn.style.display = 'inline-block';
        statusText.textContent = "Recording stopped. You can edit the text manually if needed.";
        statusText.classList.remove('text-danger', 'recording-text');
        statusText.classList.add('text-muted');
        
        // Make textbox editable after speaking just in case
        resultText.removeAttribute('readonly');
    };

    recognition.onresult = function(event) {
        let interimTranscript = '';
        
        for (let i = event.resultIndex; i < event.results.length; ++i) {
            if (event.results[i].isFinal) {
                finalTranscript += event.results[i][0].transcript;
            } else {
                interimTranscript += event.results[i][0].transcript;
            }
        }
        
        resultText.value = finalTranscript + interimTranscript;
    };

    startBtn.addEventListener('click', function() {
        finalTranscript = resultText.value; // Append to existing text if restarted
        recognition.start();
    });

    stopBtn.addEventListener('click', function() {
        recognition.stop();
    });
});
