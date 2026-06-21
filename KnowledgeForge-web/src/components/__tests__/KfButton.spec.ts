import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import KfButton from '@/components/ui/KfButton.vue'

describe('KfButton', () => {
  it('renders slotted command text', () => {
    const wrapper = mount(KfButton, {
      slots: {
        default: 'Send magic link',
      },
    })

    expect(wrapper.text()).toContain('Send magic link')
  })
})
