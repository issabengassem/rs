import { render, screen } from '@testing-library/react';
import App from './App';

test('renders the public navigation', () => {
  render(<App />);
  expect(screen.getByRole('link', { name: 'Connexion' })).toBeInTheDocument();
  expect(screen.getByRole('link', { name: "S'inscrire" })).toBeInTheDocument();
});
