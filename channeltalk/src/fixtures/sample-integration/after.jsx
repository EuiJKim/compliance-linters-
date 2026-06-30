'use client'
import { useEffect } from 'react'

export default function Chat({ user, consent }) {
  useEffect(() => {
    const s = document.createElement('script')
    s.src = 'https://cdn.channel.io/plugin/ch-plugin-web.js'
    s.async = true
    document.head.appendChild(s)
    if (consent.marketing) {
      ChannelIO('boot', {
        pluginKey: 'PLUGIN_KEY',
        memberId: user.id,
        memberHash: user.channelHash,
        profile: { name: user.name, email: user.email }
      })
    }
  }, [])
  return null
}
