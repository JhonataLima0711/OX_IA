/*
 * BLOCO: frontend da OX IA 2.0 (JavaScript puro, sem dependências).
 * Conversa com a API em /api/* usando cookie de sessão HttpOnly (credentials: same-origin).
 * Todo texto vindo do servidor/IA entra na tela via textContent (sem innerHTML) para evitar XSS.
 */
'use strict';

const $ = (selector) => document.querySelector(selector);

/* ---------------------------------------------------------------- estado */
const state = { conversationId: null, sending: false, authMode: 'login' };

const WELCOME = {
  title: 'Olá! Sou a OX IA.',
  text: 'Faça uma pergunta, resolva uma questão matemática ou converse comigo.',
  prompts: [
    ['Resolver cálculo', 'Quanto é 25 * 18?'],
    ['Tirar uma dúvida', 'Explique o que é inteligência artificial.'],
    ['Organizar estudos', 'Como posso organizar meus estudos?'],
  ],
};

/* ------------------------------------------------------------ utilidades */
function show(el, visible) { el.classList.toggle('hidden', !visible); }

function setText(el, text) {
  el.textContent = text || '';
  show(el, Boolean(text));
}

/** Chamada à API. Lança Error com .status e .code quando a resposta não for 2xx. */
async function api(path, options = {}) {
  let response;
  try {
    response = await fetch(path, {
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' },
      ...options,
    });
  } catch (_) {
    const err = new Error('Não foi possível conectar ao servidor. Verifique sua internet e tente de novo.');
    err.status = 0;
    throw err;
  }
  let data = null;
  try { data = await response.json(); } catch (_) { /* resposta sem corpo */ }
  if (!response.ok) {
    const err = new Error((data && data.error && data.error.message) || 'Falha na solicitação.');
    err.status = response.status;
    err.code = data && data.error && data.error.code;
    throw err;
  }
  return data;
}

/* ------------------------------------------------------------- mensagens */
const messagesBox = $('#messages');

function scrollToEnd() { messagesBox.scrollTop = messagesBox.scrollHeight; }

function renderWelcome(title, text) {
  messagesBox.replaceChildren();
  const box = document.createElement('div');
  box.className = 'welcome';
  const orb = document.createElement('div');
  orb.className = 'orb';
  orb.textContent = 'OX';
  const h2 = document.createElement('h2');
  h2.textContent = title;
  const p = document.createElement('p');
  p.textContent = text;
  box.append(orb, h2, p);
  if (title === WELCOME.title) {
    const row = document.createElement('div');
    row.className = 'suggestions';
    WELCOME.prompts.forEach(([label, prompt]) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = label;
      b.addEventListener('click', () => sendMessage(prompt));
      row.append(b);
    });
    box.append(row);
  }
  messagesBox.append(box);
}

function addMessage(role, text, extraClass) {
  const welcome = messagesBox.querySelector('.welcome');
  if (welcome) welcome.remove();
  const el = document.createElement('div');
  el.className = 'message ' + role + (extraClass ? ' ' + extraClass : '');
  el.textContent = text;
  messagesBox.append(el);
  scrollToEnd();
  return el;
}

function showSafety(safety) {
  const box = $('#alert');
  box.replaceChildren();
  if (!safety) { show(box, false); return; }
  const title = document.createElement('strong');
  title.textContent = '⚠ ' + safety.title;
  const body = document.createElement('span');
  body.textContent = safety.message;
  box.append(title, body);
  show(box, true);
}

/* -------------------------------------------------------------- histórico */
async function refreshHistory() {
  const box = $('#history');
  try {
    const rows = await api('/api/conversations');
    box.replaceChildren();
    rows.forEach((c) => {
      const item = document.createElement('div');
      item.className = 'history-item' + (c.id === state.conversationId ? ' active' : '');
      const open = document.createElement('button');
      open.type = 'button';
      open.className = 'open';
      open.textContent = c.title;
      open.title = c.title;
      open.addEventListener('click', () => openConversation(c.id));
      const del = document.createElement('button');
      del.type = 'button';
      del.className = 'del';
      del.textContent = '×';
      del.setAttribute('aria-label', 'Excluir conversa: ' + c.title);
      del.addEventListener('click', () => deleteConversation(c.id));
      item.append(open, del);
      box.append(item);
    });
  } catch (err) {
    if (err.status === 401) showAuth();
  }
}

async function openConversation(id) {
  try {
    const data = await api('/api/conversations/' + encodeURIComponent(id));
    state.conversationId = id;
    messagesBox.replaceChildren();
    data.messages.forEach((m) => addMessage(m.role, m.content));
    showSafety(null);
    setText($('#error'), '');
    refreshHistory();
  } catch (err) {
    setText($('#error'), err.message);
  }
}

async function deleteConversation(id) {
  if (!window.confirm('Excluir esta conversa? Essa ação não pode ser desfeita.')) return;
  try {
    await api('/api/conversations/' + encodeURIComponent(id), { method: 'DELETE' });
    if (state.conversationId === id) newConversation();
    refreshHistory();
  } catch (err) {
    setText($('#error'), err.message);
  }
}

function newConversation() {
  state.conversationId = null;
  renderWelcome('Nova conversa', 'Faça sua pergunta para a OX IA.');
  showSafety(null);
  setText($('#error'), '');
  refreshHistory();
  $('#prompt').focus();
}

/* ------------------------------------------------------------------ envio */
async function sendMessage(forcedText) {
  if (state.sending) return;
  const input = $('#prompt');
  const text = (forcedText !== undefined ? forcedText : input.value).trim();
  if (!text) return;

  state.sending = true;
  $('#send').disabled = true;
  setText($('#error'), '');
  showSafety(null);
  input.value = '';
  autoGrow();

  const userBubble = addMessage('user', text);
  const pending = addMessage('assistant', 'Pensando…', 'pending');
  try {
    const data = await api('/api/chat', {
      method: 'POST',
      body: JSON.stringify({ conversation_id: state.conversationId, message: text }),
    });
    state.conversationId = data.conversation_id;
    pending.classList.remove('pending');
    pending.textContent = data.reply;
    showSafety(data.safety);
    scrollToEnd();
    refreshHistory();
  } catch (err) {
    /* Falha: remove os balões e devolve o texto ao campo, sem perder o que o usuário escreveu. */
    pending.remove();
    userBubble.remove();
    input.value = text;
    autoGrow();
    if (err.status === 401) showAuth(); else setText($('#error'), err.message);
  } finally {
    state.sending = false;
    $('#send').disabled = false;
    input.focus();
  }
}

function autoGrow() {
  const input = $('#prompt');
  input.style.height = 'auto';
  input.style.height = Math.min(input.scrollHeight, 150) + 'px';
}

/* ------------------------------------------------------------ autenticação */
function setAuthMode(mode) {
  state.authMode = mode;
  const login = mode === 'login';
  $('#tab-login').classList.toggle('active', login);
  $('#tab-register').classList.toggle('active', !login);
  $('#tab-login').setAttribute('aria-selected', String(login));
  $('#tab-register').setAttribute('aria-selected', String(!login));
  $('#auth-submit').textContent = login ? 'Entrar' : 'Criar conta';
  $('#auth-password').autocomplete = login ? 'current-password' : 'new-password';
  $('#auth-hint').textContent = login ? '' : '(mínimo 8 caracteres)';
  setText($('#auth-error'), '');
}

function showAuth() {
  state.conversationId = null;
  show($('#app-view'), false);
  show($('#auth-view'), true);
  setAuthMode('login');
  $('#auth-email').focus();
}

function showApp(user) {
  show($('#auth-view'), false);
  show($('#app-view'), true);
  $('#user-email').textContent = user.email;
  renderWelcome(WELCOME.title, WELCOME.text);
  refreshHistory();
  checkHealth();
  $('#prompt').focus();
}

async function submitAuth(event) {
  event.preventDefault();
  const button = $('#auth-submit');
  button.disabled = true;
  setText($('#auth-error'), '');
  try {
    const path = state.authMode === 'login' ? '/api/auth/login' : '/api/auth/register';
    const data = await api(path, {
      method: 'POST',
      body: JSON.stringify({ email: $('#auth-email').value, password: $('#auth-password').value }),
    });
    $('#auth-password').value = '';
    showApp(data.user);
  } catch (err) {
    setText($('#auth-error'), err.message);
  } finally {
    button.disabled = false;
  }
}

async function logout() {
  try { await api('/api/auth/logout', { method: 'POST' }); } catch (_) { /* sai mesmo assim */ }
  showAuth();
}

/* ------------------------------------------------------------- diagnóstico */
async function checkHealth() {
  const status = $('#status');
  try {
    const data = await api('/api/health');
    status.classList.toggle('offline', !data.db_ok);
    $('#status-text').textContent = data.db_ok ? 'Sistema online' : 'Banco de dados indisponível';
  } catch (_) {
    status.classList.add('offline');
    $('#status-text').textContent = 'Sistema offline';
  }
}

/* ---------------------------------------------------------- configurações */
function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  $('#theme').value = theme;
}

function loadTheme() {
  let theme = 'dark';
  try { theme = localStorage.getItem('ox-theme') || 'dark'; } catch (_) { /* armazenamento bloqueado */ }
  applyTheme(theme === 'light' ? 'light' : 'dark');
}

async function saveKnowledge() {
  const feedback = $('#kb-feedback');
  const question = $('#kb-question').value.trim();
  const answer = $('#kb-answer').value.trim();
  if (question.length < 2 || !answer) { feedback.textContent = 'Preencha pergunta e resposta.'; return; }
  try {
    await api('/api/knowledge', { method: 'POST', body: JSON.stringify({ question, answer }) });
    $('#kb-question').value = '';
    $('#kb-answer').value = '';
    feedback.textContent = 'Conhecimento salvo.';
  } catch (err) {
    feedback.textContent = err.message;
  }
}

/* ------------------------------------------------------------------ início */
function bindEvents() {
  $('#auth-form').addEventListener('submit', submitAuth);
  $('#tab-login').addEventListener('click', () => setAuthMode('login'));
  $('#tab-register').addEventListener('click', () => setAuthMode('register'));

  $('#composer').addEventListener('submit', (e) => { e.preventDefault(); sendMessage(); });
  $('#prompt').addEventListener('input', autoGrow);
  $('#prompt').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); sendMessage(); }
  });

  $('#new-chat').addEventListener('click', newConversation);
  $('#logout-btn').addEventListener('click', logout);
  $('#settings-btn').addEventListener('click', () => { $('#kb-feedback').textContent = ''; $('#settings').showModal(); });
  $('#settings-close').addEventListener('click', () => $('#settings').close());
  $('#theme').addEventListener('change', (e) => {
    applyTheme(e.target.value);
    try { localStorage.setItem('ox-theme', e.target.value); } catch (_) { /* ignora */ }
  });
  $('#kb-save').addEventListener('click', saveKnowledge);
}

async function init() {
  loadTheme();
  bindEvents();
  try {
    const data = await api('/api/auth/me');
    showApp(data.user);
  } catch (_) {
    showAuth();
  }
}

init();
