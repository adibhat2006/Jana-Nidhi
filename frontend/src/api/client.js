/**
 * API client for communicating with the Jana-Nidhi backend.
 */

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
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
