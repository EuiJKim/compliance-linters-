import { useEffect } from 'react'

export default function Chat({ user }) {
  useEffect(() => {
    const s = document.createElement('script')
    s.src = 'https://cdn.channel.io/plugin/ch-plugin-web.js'
    s.async = false
    document.head.appendChild(s)
    ChannelIO('boot', {
      pluginKey: 'PLUGIN_KEY',
      memberId: user.id,
      profile: { name: user.name, rrn: user.rrn }
    })
  }, [])
  return null
}
