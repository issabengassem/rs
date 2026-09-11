// jest-dom adds custom jest matchers for asserting on DOM nodes.
// allows you to do things like:
// expect(element).toHaveTextContent(/react/i)
// learn more: https://github.com/testing-library/jest-dom
import '@testing-library/jest-dom';

// react-leaflet publishes ESM modules that CRA's Jest runtime does not
// transform from node_modules. The map itself is not relevant to component
// tests, so provide a lightweight DOM-safe mock for the test environment.
jest.mock('react-leaflet', () => {
  const React = require('react');

  return {
    MapContainer: ({ children }) =>
      React.createElement('div', { 'data-testid': 'map-container' }, children),
    TileLayer: () => null,
    Marker: () => null,
    useMapEvents: () => {},
    useMap: () => ({
      getZoom: () => 13,
      setView: () => {},
    }),
  };
});
