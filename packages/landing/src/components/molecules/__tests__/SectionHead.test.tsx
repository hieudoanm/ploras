import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import SectionHead from '../SectionHead';

describe('SectionHead', () => {
  it('renders title and description', () => {
    render(<SectionHead title="Heading" description="supporting copy" />);
    expect(screen.getByText('Heading')).toBeTruthy();
    expect(screen.getByText('supporting copy')).toBeTruthy();
  });
});
