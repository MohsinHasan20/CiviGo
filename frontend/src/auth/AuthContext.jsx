/**
 * Authentication context.
 *
 * Holds the current user, exposes login/register/logout/profile actions, and
 * rehydrates the session from localStorage on first mount so a page refresh
 * keeps the user signed in.
 */

import { createContext, useContext, useEffect, useMemo, useState, useCallback } from 'react';
import { api } from '../api';
import { getCurrentUser, getToken, saveSession, clearSession, updateStoredUser } from './session';
import { auth } from '../api/firebase';
import { signInWithEmailAndPassword, createUserWithEmailAndPassword, signOut, sendEmailVerification } from 'firebase/auth';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => getCurrentUser());
  const [initialising, setInitialising] = useState(true);

  useEffect(() => {
    // Rehydrate: if a token exists, trust the stored user snapshot.
    const token = getToken();
    if (token && getCurrentUser()) {
      setUser(getCurrentUser());
    } else {
      clearSession();
      setUser(null);
    }
    setInitialising(false);
  }, []);

  const login = useCallback(async (credentials) => {
    // 1. Authenticate with Firebase
    const userCred = await signInWithEmailAndPassword(auth, credentials.email, credentials.password);
    
    if (!userCred.user.emailVerified) {
      await signOut(auth);
      throw new Error('Please verify your email address before logging in.');
    }
    
    // 2. Fetch our custom user profile from backend
    let user;
    if (String(import.meta.env.VITE_USE_MOCK_API) === 'true') {
      try {
        const res = await api.auth.login(credentials);
        user = res.user;
      } catch (err) {
        if (err.message === 'Invalid email or password' || err.status === 401 || err.status === 404) {
          // Cross-device sync: user exists in Firebase but not in this device's localStorage
          const res = await api.auth.register({
            email: credentials.email,
            password: credentials.password,
            fullName: userCred.user.displayName || credentials.email.split('@')[0],
            phone: '0000000000',
            ward: 'Ward 1',
            address: 'Synced from another device',
            pincode: ''
          });
          user = res;
        } else {
          throw err;
        }
      }
    } else {
      user = await api.auth.me();
    }
    
    const res = { token: await auth.currentUser.getIdToken(), user };
    saveSession(res);
    setUser(user);
    return user;
  }, []);

  const register = useCallback(async (form) => {
    // 1. We still create the user in the backend first (so it's in our local DB)
    await api.auth.register(form);
    
    // 2. We can create it in Firebase or assume backend did it.
    let userCred;
    try {
      userCred = await createUserWithEmailAndPassword(auth, form.email, form.password);
    } catch(e) {
      if (e.code === 'auth/email-already-in-use') {
        userCred = await signInWithEmailAndPassword(auth, form.email, form.password);
      } else {
        throw e;
      }
    }
    
    // 3. Send verification email and sign out
    if (!userCred.user.emailVerified) {
      await sendEmailVerification(userCred.user, {
        url: window.location.origin + '/login'
      });
      await signOut(auth);
      return { needsVerification: true };
    }
    
    return { needsVerification: false };
  }, []);

  const logout = useCallback(async () => {
    try {
      await signOut(auth);
    } catch (e) {
      console.error('Firebase sign out failed', e);
    }
    clearSession();
    setUser(null);
  }, []);

  const refreshProfile = useCallback(async (patch) => {
    const updated = await api.auth.updateProfile(patch);
    updateStoredUser(updated);
    setUser(updated);
    return updated;
  }, []);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      role: user?.role || null,
      initialising,
      login,
      register,
      logout,
      refreshProfile,
    }),
    [user, initialising, login, register, logout, refreshProfile],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
}
