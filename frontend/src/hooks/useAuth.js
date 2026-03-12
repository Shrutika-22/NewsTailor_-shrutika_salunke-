import { useSelector, useDispatch } from 'react-redux';
import { loginThunk, registerThunk, logout, clearError } from '../store/slices/authSlice';
import { useCallback } from 'react';
import { resetFeed } from '../store/slices/feedSlice';

export default function useAuth() {
  const dispatch = useDispatch();
  const { user, token, isAuthenticated, loading, error } = useSelector((state) => state.auth);

  const login = useCallback(
    (email, password) => dispatch(loginThunk({ email, password })),
    [dispatch]
  );

  const register = useCallback(
    (username, email, password, preferences) =>
      dispatch(registerThunk({ username, email, password, preferences })),
    [dispatch]
  );

  const handleLogout = useCallback(() => {
    dispatch(logout());
    dispatch(resetFeed());
  }, [dispatch]);

  const handleClearError = useCallback(() => {
    dispatch(clearError());
  }, [dispatch]);

  return {
    user,
    token,
    isAuthenticated,
    loading,
    error,
    login,
    register,
    logout: handleLogout,
    clearError: handleClearError,
  };
}
