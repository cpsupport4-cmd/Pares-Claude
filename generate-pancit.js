const { GoogleGenAI } = require('@google/genai');
const fs = require('fs');
const path = require('path');

require('dotenv').config();

const apiKey = process.env.GEMINI_API_KEY;
if (!apiKey) { console.error('No GEMINI_API_KEY found in .env'); process.exit(1); }

const ai = new GoogleGenAI({ apiKey });

const prompt = `
A vibrant, high-quality vertical food photograph (4:5 portrait) of Filipino Pancit Canton Bihon Guisado for a restaurant Instagram post.

The dish:
- A generous heaping plate of Filipino stir-fried noodles combining canton (thick egg noodles) and bihon (thin rice vermicelli), glistening with savory soy-based sauce
- Loaded with colorful sauteed vegetables: julienned carrots, green cabbage, snap peas, bell peppers, and sliced onions
- Topped with pieces of pork, shrimp, and sliced chicken
- Garnished with green onions and calamansi (Filipino lime) wedges on the side
- Steam gently rising off the freshly cooked noodles

Photography style:
- Warm, appetizing restaurant lighting, cozy and inviting
- Shot slightly from above at an appetizing angle, shallow depth of field
- Rich, saturated color; the noodles are the glossy, textured hero
- Dark, moody wooden table background that makes the food pop
- Authentic, mouth-watering documentary food-photography feel, not staged stock
- Instagram-ready, no text, no logos, no watermark — just a real, beautiful photographic scene
`;

async function generate() {
  console.log('Generating Pancit Canton Bihon Guisado image with Gemini...');

  const outDir = path.join(__dirname, 'assets', 'wednesday-cravings');
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });

  try {
    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash-image',
      contents: prompt,
      config: { responseModalities: ['IMAGE'] },
    });

    let saved = false;
    for (const part of response.candidates[0].content.parts) {
      if (part.inlineData) {
        const imgBuffer = Buffer.from(part.inlineData.data, 'base64');
        const outPath = path.join(outDir, 'pancit-canton-bihon.png');
        fs.writeFileSync(outPath, imgBuffer);
        console.log(`\nImage saved to: ${outPath}`);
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

generate();
