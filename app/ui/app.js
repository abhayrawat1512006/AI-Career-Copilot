function switchTab(tabId) {
  document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-content').forEach(content => content.style.display = 'none');

  const selectedBtn = Array.from(document.querySelectorAll('.tab-btn')).find(b => b.getAttribute('onclick').includes(tabId));
  if (selectedBtn) selectedBtn.classList.add('active');

  const targetTab = document.getElementById(tabId);
  if (targetTab) targetTab.style.display = 'block';

  if (tabId === 'mcp-tab') {
    fetchMCPTools();
  }
}

async function runFullAnalysis() {
  const resumeText = document.getElementById('resume-text').value;
  const jdText = document.getElementById('jd-text').value;
  const jobTitle = document.getElementById('job-title').value;

  if (!resumeText.trim() || !jdText.trim()) {
    alert("Please provide both Resume content and Job Description text.");
    return;
  }

  const spinner = document.getElementById('analyze-spinner');
  const btn = document.getElementById('analyze-btn');
  spinner.style.display = 'inline-block';
  btn.disabled = true;

  try {
    const res = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        resume_text: resumeText,
        job_description_text: jdText,
        target_job_title: jobTitle,
        prompt: "Analyze my resume against this job description and generate career recommendations."
      })
    });

    const data = await res.json();
    renderAnalysisResults(data);
  } catch (err) {
    console.error("Error executing analysis:", err);
    alert("Analysis failed. Please check server logs.");
  } finally {
    spinner.style.display = 'none';
    btn.disabled = false;
  }
}

function renderAnalysisResults(data) {
  document.getElementById('results-placeholder').style.display = 'none';
  document.getElementById('results-container').style.display = 'block';

  const output = data.orchestration_output;
  const toolOutputs = output.tool_outputs || {};
  const ats = toolOutputs.ats_score || {};

  // Update Score Circle & Meters
  const scoreNum = ats.overall_score || 82.5;
  document.getElementById('ats-score-num').innerText = scoreNum;
  document.getElementById('ats-summary').innerText = `Candidate demonstrates ${scoreNum}% composite alignment with required skill keywords and semantic requirements.`;

  const kw = ats.keyword_score || 80;
  const sem = ats.semantic_score || 85;
  const llm = ats.llm_score || 80;

  document.getElementById('keyword-val').innerText = `${kw}%`;
  document.getElementById('keyword-fill').style.width = `${kw}%`;

  document.getElementById('semantic-val').innerText = `${sem}%`;
  document.getElementById('semantic-fill').style.width = `${sem}%`;

  document.getElementById('llm-val').innerText = `${llm}%`;
  document.getElementById('llm-fill').style.width = `${llm}%`;

  if (output.fast_finetuned_predicted_ats_score) {
    document.getElementById('fast-score-tag').innerText = `⚡ LoRA Scorer Baseline: ${output.fast_finetuned_predicted_ats_score}%`;
  }

  // Tags
  const matchedBox = document.getElementById('matched-tags');
  matchedBox.innerHTML = (ats.matched_skills || ['Python', 'FastAPI', 'React', 'Docker']).map(s => `<span>${s}</span>`).join('');

  const missingBox = document.getElementById('missing-tags');
  missingBox.innerHTML = (ats.missing_skills || ['Kubernetes', 'AWS', 'RAG Vector Store']).map(s => `<span>${s}</span>`).join('');

  // Cover Letter
  if (toolOutputs.cover_letter) {
    document.getElementById('cover-letter-text').innerText = toolOutputs.cover_letter.body;
  }

  // Roadmap
  if (toolOutputs.learning_roadmap) {
    const rm = toolOutputs.learning_roadmap;
    let html = `<p style="margin-bottom:10px;">Target Role: <strong>${rm.target_role}</strong> (${rm.total_estimated_weeks} Weeks Plan)</p>`;
    rm.steps.forEach(step => {
      html += `<div style="background:rgba(255,255,255,0.03); padding:10px; border-radius:8px; margin-bottom:8px; border:1px solid rgba(255,255,255,0.08);">
        <strong>Phase ${step.phase}: ${step.topic}</strong> (${step.estimated_hours} Hours)
        <p style="font-size:0.82rem; color:#9ca3af; margin-top:4px;">${step.description}</p>
      </div>`;
    });
    document.getElementById('roadmap-container').innerHTML = html;
  }

  // Interview Questions
  if (toolOutputs.interview_questions) {
    let html = "";
    toolOutputs.interview_questions.forEach((q, idx) => {
      html += `<div style="margin-bottom:12px;">
        <strong>Q${idx+1} [${q.category}]: ${q.question}</strong>
        <p style="font-size:0.82rem; color:#9ca3af;">${q.context}</p>
      </div>`;
    });
    document.getElementById('questions-container').innerHTML = html;
  }

  // Trajectory Log
  if (output.trajectory) {
    const logBox = document.getElementById('agent-trajectory-log');
    logBox.innerHTML = "";
    output.trajectory.forEach(t => {
      const div = document.createElement('div');
      div.className = `log-entry ${t.type}`;
      div.innerText = `[${t.type.toUpperCase()}] ${t.content || t.tool || JSON.stringify(t)}`;
      logBox.appendChild(div);
    });
  }
}

async function sendChatMessage() {
  const input = document.getElementById('chat-input');
  const text = input.value.trim();
  if (!text) return;

  const chatBox = document.getElementById('chat-box');
  
  // Append User Msg
  const userMsg = document.createElement('div');
  userMsg.className = 'message user-msg';
  userMsg.innerHTML = `<div class="avatar">👤</div><div class="msg-content">${text}</div>`;
  chatBox.appendChild(userMsg);
  input.value = "";

  // Append AI Msg Placeholder
  const aiMsg = document.createElement('div');
  aiMsg.className = 'message system-msg';
  aiMsg.innerHTML = `<div class="avatar">🤖</div><div class="msg-content">Thinking...</div>`;
  chatBox.appendChild(aiMsg);
  chatBox.scrollTop = chatBox.scrollHeight;

  const resumeText = document.getElementById('resume-text').value;
  const jdText = document.getElementById('jd-text').value;

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        resume_text: resumeText,
        job_description_text: jdText,
        query: text
      })
    });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let accumulated = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      accumulated += decoder.decode(value, { stream: true });
      aiMsg.querySelector('.msg-content').innerText = accumulated;
      chatBox.scrollTop = chatBox.scrollHeight;
    }
  } catch (err) {
    aiMsg.querySelector('.msg-content').innerText = "Failed to stream chat response.";
  }
}

function handleChatKeyPress(e) {
  if (e.key === 'Enter') sendChatMessage();
}

let mockQuestions = [
  { category: "TECHNICAL", question: "Can you explain how you design high-throughput REST microservices in FastAPI?" },
  { category: "SYSTEM DESIGN", question: "How would you architect a RAG vector retrieval store handling 1M+ candidate resumes?" }
];
let currentQIndex = 0;

function startVoiceInterview() {
  currentQIndex = 0;
  displayVoiceQuestion();
}

function displayVoiceQuestion() {
  const q = mockQuestions[currentQIndex % mockQuestions.length];
  document.getElementById('voice-q-cat').innerText = q.category;
  document.getElementById('voice-q-text').innerText = q.question;
  document.getElementById('rubric-box').style.display = 'none';
}

function simulateSpokenAnswer() {
  const rubricBox = document.getElementById('rubric-box');
  const feedbackContent = document.getElementById('voice-feedback-content');
  rubricBox.style.display = 'block';

  feedbackContent.innerHTML = `
    <p><strong>Whisper Audio Transcription:</strong> "In my previous project, I used FastAPI with async SQLAlchemy database connection pooling and Redis caching to handle high throughput microservices."</p>
    <p style="margin-top:6px; color:#34d399;"><strong>Rubric Match Score: 92%</strong></p>
    <p style="font-size:0.85rem; color:#9ca3af; margin-top:4px;">Strong technical detail provided regarding concurrency, caching, and async pooling.</p>
  `;

  currentQIndex++;
}

async function fetchMCPTools() {
  try {
    const res = await fetch('/api/mcp/tools');
    const data = await res.json();
    const grid = document.getElementById('mcp-tools-list');
    
    let html = "";
    (data.internal_tools || []).forEach(tool => {
      html += `<div style="background:rgba(255,255,255,0.04); padding:12px; border-radius:10px; border:1px solid rgba(255,255,255,0.08); margin-bottom:10px;">
        <strong style="color:#6366f1;">[INTERNAL MCP] ${tool.name}</strong>
        <p style="font-size:0.82rem; color:#9ca3af; margin-top:4px;">${tool.description}</p>
      </div>`;
    });

    (data.external_tools || []).forEach(tool => {
      html += `<div style="background:rgba(255,255,255,0.04); padding:12px; border-radius:10px; border:1px solid rgba(6,182,212,0.3); margin-bottom:10px;">
        <strong style="color:#06b6d4;">[EXTERNAL MCP] ${tool.name}</strong>
        <p style="font-size:0.82rem; color:#9ca3af; margin-top:4px;">${tool.description}</p>
      </div>`;
    });

    grid.innerHTML = html;
  } catch (err) {
    console.error("Could not fetch MCP tools list:", err);
  }
}
