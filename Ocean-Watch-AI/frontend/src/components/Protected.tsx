import { Navigate } from 'react-router-dom';
import { getToken } from '../lib/api';

export default function Protected({ children }: { children: JSX.Element }) {
  if (!getToken()) return <Navigate to="/login" replace />;
  return children;
}
