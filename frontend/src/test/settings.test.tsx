import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import SettingsPage from '@/pages/Settings';

describe('Settings', () => {
  it('disables unavailable controls without offering a save action', () => {
    render(<SettingsPage />);

    expect(screen.getByRole('switch', { name: 'Enable notifications' })).toBeDisabled();
    expect(screen.getByRole('switch', { name: 'Inactivity alerts' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: 'Save Settings' })).not.toBeInTheDocument();
  });

  it('explains storage and optional Gemini processing', () => {
    render(<SettingsPage />);

    expect(screen.getByText(/cleared when the server restarts/)).toBeInTheDocument();
    expect(screen.getByText(/sent to Google/)).toBeInTheDocument();
    expect(screen.queryByText(/30 days/)).not.toBeInTheDocument();
  });
});
