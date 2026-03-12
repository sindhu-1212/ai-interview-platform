document.addEventListener('DOMContentLoaded', function() {
    const testMicBtn = document.getElementById('test-mic-btn');
    const micStatus = document.getElementById('mic-status');
    const testSpeakerBtn = document.getElementById('test-speaker-btn');
    const startInterviewBtn = document.getElementById('start-interview-btn');
    const testAudio = document.getElementById('test-audio');

    let micTested = false;
    let speakerTested = false;

    function checkEnableStart() {
        if (micTested && speakerTested) {
            startInterviewBtn.classList.remove('disabled');
        }
    }

    if(testMicBtn) {
        testMicBtn.addEventListener('click', async function() {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                micStatus.textContent = "Status: OK! (Microphone Detected)";
                micStatus.classList.remove('text-muted', 'text-danger');
                micStatus.classList.add('text-success');
                testMicBtn.classList.add('btn-success');
                testMicBtn.classList.remove('btn-outline-primary');
                testMicBtn.textContent = "Tested";
                
                // Stop tracks to release mic
                stream.getTracks().forEach(track => track.stop());
                
                micTested = true;
                checkEnableStart();
            } catch (err) {
                micStatus.textContent = "Status: Failed (" + err.message + ")";
                micStatus.classList.remove('text-muted');
                micStatus.classList.add('text-danger');
            }
        });
    }

    if(testSpeakerBtn) {
        testSpeakerBtn.addEventListener('click', function() {
            testAudio.play().then(() => {
                testSpeakerBtn.classList.add('btn-success');
                testSpeakerBtn.classList.remove('btn-outline-success');
                testSpeakerBtn.textContent = "Tested";
                speakerTested = true;
                checkEnableStart();
            }).catch(e => {
                console.error("Audio playback failed", e);
            });
        });
    }
});
