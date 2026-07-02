const questions = JSON.parse(sessionStorage.getItem('questions') || '[]');
const sessionId = sessionStorage.getItem('session_id');
let currentIndex = 0;

const questionNum = document.getElementById('questionNum');
const typeBadge = document.getElementById('typeBadge');
const questionText = document.getElementById('questionText');
const voiceSection = document.getElementById('voiceSection');
const codeSection = document.getElementById('codeSection');
const answerText = document.getElementById('answerText');
const codeAnswer = document.getElementById('codeAnswer');
const codeLang = document.getElementById('codeLang');
const submitBtn = document.getElementById('submitBtn');
const nextBtn = document.getElementById('nextBtn');
const feedbackBox = document.getElementById('feedbackBox');
const progressFill = document.getElementById('progressFill');
const micBtn = document.getElementById('micBtn');

if (!questions.length) {
  window.location.href = '/';
}

function loadQuestion() {
  feedbackBox.style.display = 'none';
  submitBtn.style.display = 'inline-block';
  answerText.value = '';
  codeAnswer.value = '';

  const q = questions[currentIndex];
  questionNum.textContent = `Question ${currentIndex + 1} of ${questions.length}`;
  typeBadge.textContent = q.type;
  typeBadge.className = 'badge ' + q.type;
  questionText.textContent = q.question;
  progressFill.style.width = `${(currentIndex / questions.length) * 100}%`;

  if (q.type === 'coding') {
    voiceSection.style.display = 'none';
    codeSection.style.display = 'block';
  } else {
    voiceSection.style.display = 'block';
    codeSection.style.display = 'none';
  }
}

// ---- Voice recognition (Web Speech API) ----
let recognition = null;
let recording = false;
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
  recognition = new SpeechRecognition();
  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.lang = 'en-US';

  recognition.onresult = (event) => {
    let transcript = '';
    for (let i = 0; i < event.results.length; i++) {
      transcript += event.results[i][0].transcript + ' ';
    }
    answerText.value = transcript.trim();
  };

  recognition.onerror = () => {
    recording = false;
    micBtn.classList.remove('recording');
  };
} else {
  micBtn.disabled = true;
  micBtn.title = "Voice input not supported in this browser — please type your answer.";
}

micBtn.addEventListener('click', () => {
  if (!recognition) return;
  if (!recording) {
    recognition.start();
    recording = true;
    micBtn.classList.add('recording');
  } else {
    recognition.stop();
    recording = false;
    micBtn.classList.remove('recording');
  }
});

// ---- Submit answer ----
submitBtn.addEventListener('click', async () => {
  const q = questions[currentIndex];
  const isCoding = q.type === 'coding';
  const answer = isCoding ? codeAnswer.value : answerText.value;

  if (!answer.trim()) {
    alert('Please provide an answer before submitting.');
    return;
  }

  submitBtn.disabled = true;
  submitBtn.textContent = 'Evaluating with AI...';

  try {
    const res = await fetch('/api/submit_answer', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question_id: q.id,
        question_type: q.type,
        question_text: q.question,
        answer: answer,
        language: isCoding ? codeLang.value : undefined,
      }),
    });
    const data = await res.json();

    if (!res.ok) {
      alert('Error: ' + (data.error || 'evaluation failed'));
      submitBtn.disabled = false;
      submitBtn.textContent = 'Submit Answer';
      return;
    }

    document.getElementById('feedbackScore').textContent = `Score: ${data.score}/100`;
    document.getElementById('feedbackText').textContent = data.feedback;
    document.getElementById('feedbackStrengths').textContent = data.strengths || '—';
    document.getElementById('feedbackImprovements').textContent = data.improvements || '—';
    feedbackBox.style.display = 'block';
    submitBtn.style.display = 'none';
  } catch (err) {
    alert('Network error: ' + err.message);
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Submit Answer';
  }
});

nextBtn.addEventListener('click', () => {
  currentIndex++;
  if (currentIndex >= questions.length) {
    progressFill.style.width = '100%';
    window.location.href = '/report';
  } else {
    loadQuestion();
  }
});

loadQuestion();
