const sessionId = sessionStorage.getItem('session_id');

function scoreClass(score) {
  if (score >= 75) return 'score-high';
  if (score >= 50) return 'score-mid';
  return 'score-low';
}

async function loadReport() {
  if (!sessionId) {
    window.location.href = '/';
    return;
  }

  const res = await fetch(`/api/report/${sessionId}`);
  const data = await res.json();

  if (!res.ok) {
    document.getElementById('summaryText').textContent = 'Error loading report: ' + (data.error || '');
    return;
  }

  const s = data.summary;
  const circle = document.getElementById('overallScoreCircle');
  circle.textContent = s.overall_score;
  circle.classList.add(scoreClass(s.overall_score));

  document.getElementById('jobRoleLabel').textContent = `Role: ${data.job_role}`;
  document.getElementById('summaryText').textContent = s.summary || '';
  document.getElementById('strengthsText').textContent = s.strengths || '—';
  document.getElementById('weaknessesText').textContent = s.weaknesses || '—';
  document.getElementById('recommendationText').textContent = s.recommendation || '—';

  const container = document.getElementById('qaContainer');
  container.innerHTML = '';
  data.qa_pairs.forEach((qa, i) => {
    const block = document.createElement('div');
    block.className = 'qa-block';
    block.innerHTML = `
      <span class="badge ${qa.type}">${qa.type}</span>
      <h3>Q${i + 1}: ${qa.question}</h3>
      <p><strong>Your answer:</strong> ${qa.answer}</p>
      <p><strong>Score:</strong> ${qa.score}/100</p>
      <p class="muted">${qa.feedback}</p>
    `;
    container.appendChild(block);
  });
}

loadReport();
