import { useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { useNavigate } from "react-router-dom";
import { fetchMe, logout } from "../store/slices/authSlice";

/**
 * useAuth - centralised auth state and helpers
 *
 * Usage:
 *   const { user, token, isAuthenticated, signOut, loadUser } = useAuth();
 */
export function useAuth() {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user, token, loading, error } = useSelector((s) => s.auth);

  // Hydrate user profile on mount when token exists but user data isn't loaded
  useEffect(() => {
    if (token && !user) {
      dispatch(fetchMe());
    }
  }, [token, user, dispatch]);

  const signOut = () => {
    dispatch(logout());
    navigate("/login", { replace: true });
  };

  const loadUser = () => dispatch(fetchMe());

  return {
    user,
    token,
    loading,
    error,
    isAuthenticated: !!token,
    isAdmin: user?.is_admin ?? false,
    signOut,
    loadUser,
  };
}

export default useAuth;
