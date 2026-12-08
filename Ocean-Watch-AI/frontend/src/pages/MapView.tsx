import { useEffect, useRef, useState } from 'react';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import { api } from '../lib/api';
import { PageHeader } from '../components/Ui';

export default function MapView() {
  const mapRef = useRef<HTMLDivElement>(null);
  const mapObj = useRef<maplibregl.Map|null>(null);
  const [layer, setLayer] = useState<'observations'|'incidents'|'sensors'|'habitats'>('observations');
  const [msg, setMsg] = useState('');

  useEffect(() => {
    if (!mapRef.current || mapObj.current) return;
    const map = new maplibregl.Map({
      container: mapRef.current,
      style: 'https://demotiles.maplibre.org/style.json',
      center: [178.0, -18.0],
      zoom: 4
    });
    map.addControl(new maplibregl.NavigationControl(), 'top-right');
    mapObj.current = map;
    return () => { map.remove(); mapObj.current = null; };
  }, []);

  useEffect(() => {
    const map = mapObj.current;
    if (!map) return;
    const load = async () => {
      setMsg('Loading layer...');
      try {
        const data = await api.get(`/geo/${layer}`);
        const sourceId = 'geo-data';
        const layerId = 'geo-layer';
        const outlineId = 'geo-outline';
        const add = () => {
          if (map.getLayer(layerId)) map.removeLayer(layerId);
          if (map.getLayer(outlineId)) map.removeLayer(outlineId);
          if (map.getSource(sourceId)) map.removeSource(sourceId);
          map.addSource(sourceId, { type: 'geojson', data } as any);
          if (layer === 'habitats') {
            map.addLayer({ id: layerId, type: 'fill', source: sourceId, paint: { 'fill-color': '#14b8a6', 'fill-opacity': 0.25 } });
            map.addLayer({ id: outlineId, type: 'line', source: sourceId, paint: { 'line-color': '#2dd4bf', 'line-width': 2 } });
          } else {
            map.addLayer({ id: layerId, type: 'circle', source: sourceId, paint: {
              'circle-radius': 6,
              'circle-color': layer==='incidents' ? '#f59e0b' : layer==='sensors' ? '#60a5fa' : '#2dd4bf',
              'circle-stroke-width': 1, 'circle-stroke-color': '#ffffff'
            }});
          }
          map.on('click', layerId, (e: any) => {
            const f = e.features?.[0]; if(!f) return;
            const p = f.properties || {};
            new maplibregl.Popup().setLngLat(e.lngLat).setHTML(`<div style="color:#111"><b>${p.title||p.name||'Feature'}</b><br/>Type: ${p.type||p.incident_type||p.sensor_type||p.habitat_type||''}<br/>Status: ${p.status||p.condition||''}<br/>${p.is_sample ? '<em>Sample record</em>' : ''}</div>`).addTo(map);
          });
          setMsg(`Loaded ${data.features?.length || 0} features.`);
        };
        if (map.isStyleLoaded()) add(); else map.once('load', add);
      } catch (e:any) { setMsg(e.message); }
    };
    load();
  }, [layer]);

  return (
    <div>
      <PageHeader title="Marine GIS Map" subtitle="Interactive geospatial view of observations, pollution incidents, sensors, and habitat boundaries." right={
        <select className="input w-52" value={layer} onChange={e=>setLayer(e.target.value as any)}>
          <option value="observations">Observations</option>
          <option value="incidents">Pollution Incidents</option>
          <option value="sensors">Sensors</option>
          <option value="habitats">Habitats</option>
        </select>
      } />
      <div className="card p-2">
        <div ref={mapRef} className="w-full h-[70vh] rounded-lg overflow-hidden" />
      </div>
      <div className="text-xs text-slate-400 mt-2">{msg} Map tiles: MapLibre demo tiles (public). Data layers come from the platform API.</div>
    </div>
  );
}
