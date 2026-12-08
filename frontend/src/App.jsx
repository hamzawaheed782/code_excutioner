import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import LandingPage from "./pages/LandingPage";
import EditorPage from "./pages/EditorPage";
import HistoryPage from "./pages/HistoryPage";

const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return null;
  console.info("[ROUTE]", "Protected route check", {
    path: window.location.pathname,
    authenticated: Boolean(user),
    loading,
  });
  if (!user) {
    console.warn("[ROUTE]", "Authentication required — redirecting to /");
  }
  return user ? children : <Navigate to="/" replace />;
};

const AppRoutes = () => (
  <Routes>
    <Route path="/" element={<LandingPage />} />
    <Route
      path="/editor"
      element={
        <ProtectedRoute>
          <EditorPage />
        </ProtectedRoute>
      }
    />
    <Route
      path="/history"
      element={
        <ProtectedRoute>
          <HistoryPage />
        </ProtectedRoute>
      }
    />
  </Routes>
);

const App = () => (
  <BrowserRouter>
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  </BrowserRouter>
);

export default App;
