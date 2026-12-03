import { createContext, useContext } from 'react'
import type { Lang, T } from './translations'

export interface LanguageContextValue {
  lang: Lang
  t: T
  toggle: () => void
}

export const LanguageContext = createContext<LanguageContextValue | null>(null)

export function useLang() {
  const ctx = useContext(LanguageContext)
  if (!ctx) throw new Error('useLang must be used inside LanguageProvider')
  return ctx
}
