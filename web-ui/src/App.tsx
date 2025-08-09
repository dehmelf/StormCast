import { useEffect, useRef } from 'react'
import maplibregl from 'maplibre-gl'

export default function App() {
  const mapRef = useRef<maplibregl.Map | null>(null)
  const containerRef = useRef<HTMLDivElement | null>(null)

  useEffect(() => {
    if (containerRef.current && !mapRef.current) {
      mapRef.current = new maplibregl.Map({
        container: containerRef.current,
        style: {
          version: 8,
          sources: {
            osm: {
              type: 'raster',
              tiles: ['https://a.tile.openstreetmap.org/{z}/{x}/{y}.png'],
              tileSize: 256,
            },
          },
          layers: [{ id: 'osm', type: 'raster', source: 'osm' }],
        },
        center: [-122.3, 37.75],
        zoom: 7,
      })
    }
  }, [])

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', height: '100%' }}>
      <div ref={containerRef} />
      <div style={{ padding: 12, overflow: 'auto' }}>
        <h3>EO-Weather</h3>
        <div>
          <strong>Layers</strong>
          <ul>
            <li>GOES smoke</li>
            <li>Cloud mask</li>
            <li>Stations</li>
          </ul>
        </div>
        <div>
          <strong>Alerts</strong>
          <div id="alerts">No alerts yet</div>
        </div>
      </div>
    </div>
  )
} 