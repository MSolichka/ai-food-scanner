import { useState, type ReactNode } from 'react'
import { LanguageContext } from './languageStore'
import { translations, type Lang } from './translations'

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>('uk')
  const toggle = () => setLang((l) => (l === 'en' ? 'uk' : 'en'))

  return (
    <LanguageContext.Provider value={{ lang, t: translations[lang], toggle }}>
      {children}
    </LanguageContext.Provider>
  )
}
