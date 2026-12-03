import { Group, Paper, Text } from '@mantine/core'
import { IconBulb, IconLeaf } from '@tabler/icons-react'

export function InsightCard({ type, body }: { type: string; body: string }) {
  const isReinforcement = type === 'reinforcement'
  return (
    <Paper
      p="sm"
      radius="md"
      style={{
        background: isReinforcement
          ? 'color-mix(in srgb, var(--mantine-color-teal-9) 40%, transparent)'
          : 'color-mix(in srgb, var(--mantine-color-blue-9) 40%, transparent)',
      }}
    >
      <Group gap="xs" wrap="nowrap" align="flex-start">
        {isReinforcement
          ? <IconLeaf size={16} color="var(--mantine-color-teal-4)" style={{ marginTop: 2, flexShrink: 0 }} />
          : <IconBulb size={16} color="var(--mantine-color-blue-4)" style={{ marginTop: 2, flexShrink: 0 }} />
        }
        <Text size="sm">{body}</Text>
      </Group>
    </Paper>
  )
}
