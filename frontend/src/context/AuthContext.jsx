import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  USER_PROFILE_KEY,
  authClearProfile,
  authLogin,
  authMe,
  authRequestOtp,
  authSignup,
  authUpdateProfile,
  authVerifyOtp,
  clearUserAuth,
  getUserToken,
  setUserToken,
} from '../api/client';

const AuthContext = createContext({
  user: null,
  token: null,
  loading: false,
  drawerOpen: false,
  openDrawer: () => {},
  closeDrawer: () => {},
  login: async () => {},
  signup: async () => {},
  requestOtp: async () => {},
  verifyOtp: async () => {},
  updateProfile: async () => {},
  clearProfile: async () => {},
  logout: () => {},
});

function loadStoredUser() {
  try {
    const raw = localStorage.getItem(USER_PROFILE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => getUserToken());
  const [user, setUser] = useState(() => (getUserToken() ? loadStoredUser() : null));
  const [loading, setLoading] = useState(() => Boolean(getUserToken()));
  const [drawerOpen, setDrawerOpen] = useState(false);

  const openDrawer = useCallback(() => setDrawerOpen(true), []);
  const closeDrawer = useCallback(() => setDrawerOpen(false), []);

  useEffect(() => {
    if (!token) {
      setLoading(false);
      return;
    }
    let active = true;
    authMe()
      .then((profile) => {
        if (!active) return;
        setUser(profile);
        localStorage.setItem(USER_PROFILE_KEY, JSON.stringify(profile));
      })
      .catch(() => {
        if (!active) return;
        clearUserAuth();
        setToken(null);
        setUser(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [token]);

  const persistSession = useCallback((data) => {
    setUserToken(data.access_token);
    localStorage.setItem(USER_PROFILE_KEY, JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  }, []);

  const login = useCallback(
    async ({ email, password }) => {
      const data = await authLogin({ email, password });
      return persistSession(data);
    },
    [persistSession]
  );

  const signup = useCallback(
    async ({ email, full_name, password, preferred_lang }) => {
      const data = await authSignup({ email, full_name, password, preferred_lang });
      return persistSession(data);
    },
    [persistSession]
  );

  const requestOtp = useCallback(async ({ phone_number, purpose = 'login' }) => {
    return authRequestOtp({ phone_number, purpose });
  }, []);

  const verifyOtp = useCallback(
    async ({ phone_number, otp_code, full_name, preferred_lang }) => {
      const data = await authVerifyOtp({ phone_number, otp_code, full_name, preferred_lang });
      return persistSession(data);
    },
    [persistSession]
  );

  const updateProfile = useCallback(async ({ persona_code, profile_answers }) => {
    const updatedUser = await authUpdateProfile({ persona_code, profile_answers });
    localStorage.setItem(USER_PROFILE_KEY, JSON.stringify(updatedUser));
    setUser(updatedUser);
    return updatedUser;
  }, []);

  const clearProfile = useCallback(async () => {
    const updatedUser = await authClearProfile();
    localStorage.setItem(USER_PROFILE_KEY, JSON.stringify(updatedUser));
    setUser(updatedUser);
    return updatedUser;
  }, []);

  const logout = useCallback(() => {
    clearUserAuth();
    for (const key of Object.keys(localStorage)) {
      if (/^(jn_|jana|persona|profile|answers|results|auth|token)/i.test(key)) {
        localStorage.removeItem(key);
      }
    }
    sessionStorage.clear();
    setToken(null);
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        drawerOpen,
        openDrawer,
        closeDrawer,
        login,
        signup,
        requestOtp,
        verifyOtp,
        updateProfile,
        clearProfile,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  return useContext(AuthContext);
}
