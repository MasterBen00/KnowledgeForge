import { beforeEach, describe, expect, it, vi } from 'vitest'

import { api } from '@/lib/api'

describe('api client', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('requests a magic link with credentials', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ message: 'sent' }), {
        status: 200,
        headers: { 'content-type': 'application/json' },
      }),
    )

    const response = await api.requestMagicLink('owner@example.com')

    expect(response.message).toBe('sent')
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/auth/magic-link'),
      expect.objectContaining({ credentials: 'include', method: 'POST' }),
    )
  })
})
