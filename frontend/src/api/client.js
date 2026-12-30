/**
 * API client for communicating with the Jana-Nidhi backend.
 */

export const ADMIN_TOKEN_KEY = 'jn_admin_token';
export const USER_TOKEN_KEY = 'jn_user_token';
export const USER_PROFILE_KEY = 'jn_user_profile';

export function getUserToken() {
  return localStorage.getItem(USER_TOKEN_KEY);
}

export function setUserToken(token) {
  localStorage.setItem(USER_TOKEN_KEY, token);
}

export function clearUserAuth() {
  localStorage.removeItem(USER_TOKEN_KEY);
  localStorage.removeItem(USER_PROFILE_KEY);
}

export function getAdminToken() {
  return sessionStorage.getItem(ADMIN_TOKEN_KEY);
}

export function setAdminToken(token) {
  sessionStorage.setItem(ADMIN_TOKEN_KEY, token);
}

export function clearAdminToken() {
  sessionStorage.removeItem(ADMIN_TOKEN_KEY);
}

async function requestJson(url, options = {}, { isAdmin = false, isUser = false } = {}) {
  const headers = { ...(options.headers || {}) };
  if (isAdmin) {
    const token = getAdminToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  } else if (isUser) {
    const token = getUserToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  const response = await fetch(url, { ...options, headers });
  if (response.status === 401 && isAdmin) {
    clearAdminToken();
  } else if (response.status === 401 && isUser) {
    clearUserAuth();
  }

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      if (body?.detail?.detail) {
        message = body.detail.detail;
      } else if (typeof body?.detail === 'string') {
        message = body.detail;
      }
    } catch {
      // Ignore JSON parse error on error response
    }
    const err = new Error(message);
    err.status = response.status;
    throw err;
  }

  if (response.status === 204) {
    return null;
  }
  return response.json();
}

export function getHealth() {
  return requestJson('/health');
}

export function getPersonas(lang = 'en') {
  return requestJson(`/personas?lang=${encodeURIComponent(lang)}`);
}

export function getPersonaQuestions(code, lang = 'en') {
  return requestJson(
    `/personas/${encodeURIComponent(code)}/questions?lang=${encodeURIComponent(lang)}`
  );
}

export function getQuestions(persona, lang = 'en') {
  const params = new URLSearchParams({ lang });
  if (persona) {
    params.set('persona', persona);
  }
  return requestJson(`/questions?${params.toString()}`);
}

export function postMatch({ persona, lang = 'en', answers = {} }) {
  return requestJson('/match', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ persona, lang, answers }),
  });
}

export function getSchemeDetail(id, lang = 'en') {
  return requestJson(`/schemes/${encodeURIComponent(id)}?lang=${encodeURIComponent(lang)}`);
}

export function postReminder(schemeId, email) {
  const payload = { scheme_id: Number(schemeId) };
  if (email) {
    payload.email = email;
  }
  const hasToken = Boolean(getUserToken());
  return requestJson(
    '/reminders',
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    },
    { isUser: hasToken }
  );
}

export function authSignup({ email, full_name, password, preferred_lang = 'en' }) {
  return requestJson('/auth/signup', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, full_name, password, preferred_lang }),
  });
}

export function authLogin({ email, password }) {
  return requestJson('/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
}

export function authRequestOtp({ phone_number, purpose = 'login' }) {
  return requestJson('/auth/phone/request-otp', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone_number, purpose }),
  });
}

export function authVerifyOtp({ phone_number, otp_code, full_name, preferred_lang = 'en' }) {
  return requestJson('/auth/phone/verify-otp', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ phone_number, otp_code, full_name, preferred_lang }),
  });
}

export function authMe() {
  return requestJson('/auth/me', {}, { isUser: true });
}

export function authUpdateProfile({ persona_code, profile_answers }) {
  return requestJson(
    '/auth/profile',
    {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ persona_code, profile_answers }),
    },
    { isUser: true }
  );
}

export function authClearProfile() {
  return requestJson('/auth/profile', { method: 'DELETE' }, { isUser: true });
}

export function getMyReminders(lang = 'en') {
  return requestJson(`/reminders/me?lang=${encodeURIComponent(lang)}`, {}, { isUser: true });
}

export function deleteReminder(reminderId) {
  return requestJson(
    `/reminders/${encodeURIComponent(reminderId)}`,
    { method: 'DELETE' },
    { isUser: true }
  );
}

export function getSearchHistory() {
  return requestJson('/history', {}, { isUser: true });
}

export function postSearchHistory({ persona_code, profile_answers, match_count, label }) {
  return requestJson(
    '/history',
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ persona_code, profile_answers, match_count, label }),
    },
    { isUser: true }
  );
}

export function deleteSearchHistory(historyId) {
  return requestJson(
    `/history/${encodeURIComponent(historyId)}`,
    { method: 'DELETE' },
    { isUser: true }
  );
}

export async function adminLogin(email, password) {
  const data = await requestJson('/admin/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  setAdminToken(data.access_token);
  return data;
}

export function adminGetSchemes() {
  return requestJson('/admin/schemes', {}, { isAdmin: true });
}

export function adminCreateScheme(payload) {
  return requestJson(
    '/admin/schemes',
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    },
    { isAdmin: true }
  );
}

export function adminUpdateScheme(id, payload) {
  return requestJson(
    `/admin/schemes/${encodeURIComponent(id)}`,
    {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    },
    { isAdmin: true }
  );
}

export function adminDeleteScheme(id) {
  return requestJson(
    `/admin/schemes/${encodeURIComponent(id)}`,
    { method: 'DELETE' },
    { isAdmin: true }
  );
}

export function adminVerifyScheme(id, isSample = null) {
  return requestJson(
    `/admin/schemes/${encodeURIComponent(id)}/verify`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(isSample === null ? {} : { is_sample: isSample }),
    },
    { isAdmin: true }
  );
}

export function adminAddRule(schemeId, payload) {
  return requestJson(
    `/admin/schemes/${encodeURIComponent(schemeId)}/rules`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    },
    { isAdmin: true }
  );
}

export function adminDeleteRule(ruleId) {
  return requestJson(
    `/admin/rules/${encodeURIComponent(ruleId)}`,
    { method: 'DELETE' },
    { isAdmin: true }
  );
}

export function adminGetDocuments() {
  return requestJson('/admin/documents', {}, { isAdmin: true });
}
