const { GoogleGenAI } = require('@google/genai');
const fs = require('fs');
const path = require('path');

require('dotenv').config();

const apiKey = process.env.GEMINI_API_KEY;
if (!apiKey) { console.error('No GEMINI_API_KEY found in .env'); process.exit(1); }

const ai = new GoogleGenAI({ apiKey });

const prompt = `
A vibrant, high-quality vertical social media poster (9:16 ratio) for a Filipino restaurant called "Pares Original Clark" celebrating Philippine Independence Day, June 12, 2025.

Design details:
- Bold festive composition with strong patriotic Philippine colors: deep navy blue (#0038A8), bright red (#CE1126 and #E41C1B), white, and golden yellow (#FCD116)
- Background: rich gradient from deep navy blue at the top to dark maroon red at the bottom
- Large glowing golden 8-ray Philippine sun as the dominant hero element in the center-upper area, radiating dramatic light
- Three golden stars arranged in a triangle formation near the sun (referencing the Philippine flag)
- Colorful fiesta pennant bunting banners strung across the top in red, blue, yellow, white
- Bold large text "INDEPENDENCE DAY" in white Impact-style font, centered and prominent
- Below it: "JUNE 12 · 2025" in bright red bold lettering
- Tagline text: "Ipagdiwang natin. Sama-sama." in italic white text
- At the bottom: circular logo badge area with "PARES ORIGINAL · EST. 1989" text, on a dark red scalloped/cloud-shaped footer
- Text: "Clark Freeport Zone, Pampanga" at the very bottom
- Overall mood: festive, patriotic, warm Filipino fiesta energy — like a proud local restaurant celebrating the national holiday
- Clean, bold, Instagram-ready composition — no lorem ipsum, no placeholder text
`;

async function generatePoster() {
  console.log('Generating Independence Day poster with Gemini Imagen...');

  const outDir = path.join(__dirname, 'output', 'independence-day-2025');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash-image',
      contents: prompt,
      config: {
        responseModalities: ['IMAGE'],
      },
    });

    let saved = false;
    for (const part of response.candidates[0].content.parts) {
      if (part.inlineData) {
        const imgBuffer = Buffer.from(part.inlineData.data, 'base64');
        const outPath = path.join(outDir, 'independence-day-poster.png');
        fs.writeFileSync(outPath, imgBuffer);
        console.log(`\nPoster saved to: ${outPath}`);
        saved = true;
        break;
      }
    }
    if (!saved) {
      const text = response.candidates[0].content.parts.find(p => p.text);
      console.error('No image in response. Model said:', text?.text || '(no text)');
      process.exit(1);
    }
  } catch (err) {
    console.error('Generation failed:', err.message || err);
    process.exit(1);
  }
}

generatePoster();
