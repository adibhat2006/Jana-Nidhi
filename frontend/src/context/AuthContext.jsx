import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  USER_PROFILE_KEY,
  authLogin,
  authMe,
  authSignup,
  clearUserAuth,
  getUserToken,
  setUserToken,
} from '../api/client';

const AuthContext = createContext({
  user: null,
  token: null,
  loading: false,
  login: async () => {},
  signup: async () => {},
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

  const logout = useCallback(() => {
    clearUserAuth();
    setToken(null);
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, token, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  return useContext(AuthContext);
}
