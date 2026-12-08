import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Protected from './components/Protected';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Observations from './pages/Observations';
import SpeciesId from './pages/SpeciesId';
import SpeciesCatalogue from './pages/SpeciesCatalogue';
import Pollution from './pages/Pollution';
import Detection from './pages/Detection';
import WaterQuality from './pages/WaterQuality';
import Sensors from './pages/Sensors';
import MapView from './pages/MapView';
import Habitats from './pages/Habitats';
import Projects from './pages/Projects';
import Alerts from './pages/Alerts';
import Reports from './pages/Reports';
import Audit from './pages/Audit';
import Settings from './pages/Settings';

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<Protected><Layout /></Protected>}>
        <Route index element={<Dashboard />} />
        <Route path="observations" element={<Observations />} />
        <Route path="species-id" element={<SpeciesId />} />
        <Route path="species-catalogue" element={<SpeciesCatalogue />} />
        <Route path="pollution" element={<Pollution />} />
        <Route path="detection" element={<Detection />} />
        <Route path="water-quality" element={<WaterQuality />} />
        <Route path="sensors" element={<Sensors />} />
        <Route path="map" element={<MapView />} />
        <Route path="habitats" element={<Habitats />} />
        <Route path="projects" element={<Projects />} />
        <Route path="alerts" element={<Alerts />} />
        <Route path="reports" element={<Reports />} />
        <Route path="audit" element={<Audit />} />
        <Route path="settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
