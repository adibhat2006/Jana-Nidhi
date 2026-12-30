import { postReminder } from '../api/client';

const PENDING_GUEST_KEY = 'jn_pending_guest';

export function savePendingGuestContext({ personaCode, profileAnswers, pendingSchemeId }) {
  try {
    sessionStorage.setItem(
      PENDING_GUEST_KEY,
      JSON.stringify({
        persona_code: personaCode || null,
        profile_answers: profileAnswers || null,
        pendingSchemeId: pendingSchemeId || null,
      })
    );
  } catch {
    // Ignore storage errors
  }
}

export async function resolvePostAuthDestination(authedUser, updateProfile) {
  let pending = null;
  try {
    const raw = sessionStorage.getItem(PENDING_GUEST_KEY);
    if (raw) {
      pending = JSON.parse(raw);
      sessionStorage.removeItem(PENDING_GUEST_KEY);
    }
  } catch {
    pending = null;
  }

  if (pending?.persona_code && pending?.profile_answers) {
    sessionStorage.setItem(
      `jn_wizard_${pending.persona_code}`,
      JSON.stringify({ answers: pending.profile_answers, step: 0 })
    );
    if (updateProfile) {
      await updateProfile({
        persona_code: pending.persona_code,
        profile_answers: pending.profile_answers,
      }).catch(() => {});
    }
    if (pending.pendingSchemeId) {
      await postReminder(pending.pendingSchemeId, authedUser?.email).catch(() => {});
    }
    return `/results/${pending.persona_code}`;
  }

  if (pending?.pendingSchemeId) {
    await postReminder(pending.pendingSchemeId, authedUser?.email).catch(() => {});
    return `/schemes/${pending.pendingSchemeId}`;
  }

  if (authedUser?.persona_code && authedUser?.profile_answers) {
    sessionStorage.setItem(
      `jn_wizard_${authedUser.persona_code}`,
      JSON.stringify({ answers: authedUser.profile_answers, step: 0 })
    );
    return `/results/${authedUser.persona_code}`;
  }

  return '/';
}
