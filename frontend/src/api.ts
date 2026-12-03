export interface Macros {
  carbs: number
  proteins: number
  fats: number
}

export interface Ingredient {
  name: string
  protein_g: number
  carbs_g: number
  fat_g: number
  weight_g: number
}

export interface MealInsight {
  type: 'reinforcement' | 'suggestion'
  body: string
}

export interface EstimateMacrosResponse {
  title: string
  description: string
  estimated_grams: number
  macros_in_grams: Macros
  ingredients: Ingredient[]
  meal_insights: MealInsight[]
}

function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const result = reader.result as string
      // strip "data:image/jpeg;base64," prefix
      resolve(result.split(',')[1])
    }
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

const PASSTHROUGH_TYPES = ['image/jpeg', 'image/webp']

// The API accepts only JPEG and WebP, so other formats (PNG, GIF...) are re-encoded.
async function toSupportedImage(file: File): Promise<File> {
  if (PASSTHROUGH_TYPES.includes(file.type)) return file

  const bitmap = await createImageBitmap(file)
  const canvas = document.createElement('canvas')
  canvas.width = bitmap.width
  canvas.height = bitmap.height
  const ctx = canvas.getContext('2d')
  if (!ctx) throw new Error('Cannot process this image')
  ctx.fillStyle = '#fff' // JPEG has no transparency
  ctx.fillRect(0, 0, canvas.width, canvas.height)
  ctx.drawImage(bitmap, 0, 0)
  bitmap.close()

  const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.9))
  if (!blob) throw new Error('Cannot process this image')
  return new File([blob], 'image.jpg', { type: 'image/jpeg' })
}

export async function estimateMacros(
  image: File | null,
  text: string,
): Promise<EstimateMacrosResponse> {
  const content: object[] = []

  if (image) {
    const prepared = await toSupportedImage(image)
    const base64 = await fileToBase64(prepared)
    content.push({ image_base64: base64, media_type: prepared.type })
  }

  if (text.trim()) {
    content.push({ text: text.trim() })
  }

  const response = await fetch('/api/estimate-macros', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content }),  // locale тепер автоматично визначається на бекенді
  })

  if (response.status === 422) {
    throw new Error('No food detected. Try a different photo or description.')
  }

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`)
  }

  return response.json()
}
